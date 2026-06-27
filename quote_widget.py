"""
Daily Quote Widget
-------------------
A small desktop widget that shows one motivational quote per day.
The quote changes automatically at midnight.

- Only visible when you're looking at your empty Desktop. It
  automatically hides as soon as you open or switch to any app
  (browser, Explorer, games, etc.), and reappears when you minimize
  everything or hit Win+D / "Show Desktop".
- Quotes are stored in `quotes.txt` (one quote per line). You can edit
  that file directly with Notepad, OR add quotes from inside the app.
- The same quote is shown all day, picked deterministically based on
  the date, so it won't change if you restart the app.
- Drag the widget anywhere on your screen. Right-click it for options
  (Add Quote, Skip to Next, Edit Quotes File, Close).

Requirements: Python 3.8+ on Windows (uses ctypes/Windows API for
desktop detection; tkinter ships with standard Windows installs)
"""

import tkinter as tk
from tkinter import simpledialog, messagebox
import os
import sys
import datetime
import random
import json
import ctypes
from ctypes import wintypes

APP_DIR = os.path.dirname(os.path.abspath(__file__))
QUOTES_FILE = os.path.join(APP_DIR, "quotes.txt")
SETTINGS_FILE = os.path.join(APP_DIR, "settings.json")

DEFAULT_QUOTES = [
    "The only way to do great work is to love what you do.",
    "Success is not final, failure is not fatal: it is the courage to continue that counts.",
    "Believe you can and you're halfway there.",
    "Your limitation—it's only your imagination.",
    "Push yourself, because no one else is going to do it for you.",
    "Great things never come from comfort zones.",
    "Dream it. Wish it. Do it.",
    "Stay positive, work hard, make it happen.",
    "Little things make big days.",
    "It's going to be hard, but hard does not mean impossible.",
    "Don't wait for opportunity. Create it.",
    "The key to success is to focus on goals, not obstacles.",
]

DEFAULT_SETTINGS = {
    "x": 40,
    "y": 40,
    "width": 320,
    "bg_color": "#1e1e2e",
    "fg_color": "#f5f5f5",
    "font_size": 13,
    "opacity": 0.92,
}


def ensure_quotes_file():
    if not os.path.exists(QUOTES_FILE):
        with open(QUOTES_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(DEFAULT_QUOTES) + "\n")


def load_quotes():
    ensure_quotes_file()
    with open(QUOTES_FILE, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f.readlines()]
    quotes = [q for q in lines if q]  # drop blank lines
    if not quotes:
        quotes = DEFAULT_QUOTES
    return quotes


def add_quote(text):
    text = text.strip()
    if not text:
        return
    with open(QUOTES_FILE, "a", encoding="utf-8") as f:
        f.write(text + "\n")


def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            merged = DEFAULT_SETTINGS.copy()
            merged.update(data)
            return merged
        except Exception:
            pass
    return DEFAULT_SETTINGS.copy()


def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=2)
    except Exception:
        pass





def quote_for_today(quotes, override_index=None):
    """Pick a quote deterministically based on today's date, unless an
    override index is given (used by 'Skip to Next')."""
    if override_index is not None:
        return quotes[override_index % len(quotes)]
    today = datetime.date.today()
    seed = int(today.strftime("%Y%m%d"))
    rng = random.Random(seed)
    return rng.choice(quotes)


class QuoteWidget:
    def __init__(self, root):
        self.root = root
        self.settings = load_settings()
        self.quotes = load_quotes()
        self.manual_index = None  # set when user clicks "Next Quote"
        self.current_date = datetime.date.today()

        root.overrideredirect(True)       # borderless
        try:
            root.attributes("-alpha", self.settings.get("opacity", 0.92))
        except tk.TclError:
            pass

        self.is_visible = True
        self.menu_open = False

        root.geometry(f"+{self.settings['x']}+{self.settings['y']}")
        root.configure(bg=self.settings["bg_color"])

        self.frame = tk.Frame(root, bg=self.settings["bg_color"], padx=16, pady=14)
        self.frame.pack(fill="both", expand=True)

        self.date_label = tk.Label(
            self.frame,
            text="",
            font=("Segoe UI", 9),
            fg="#9a9ab0",
            bg=self.settings["bg_color"],
            anchor="w",
        )
        self.date_label.pack(fill="x")

        self.quote_label = tk.Label(
            self.frame,
            text="",
            font=("Segoe UI", self.settings["font_size"], "bold"),
            fg=self.settings["fg_color"],
            bg=self.settings["bg_color"],
            wraplength=self.settings["width"] - 32,
            justify="left",
            anchor="w",
        )
        self.quote_label.pack(fill="both", expand=True, pady=(6, 0))

        # Dragging
        self.frame.bind("<Button-1>", self.start_drag)
        self.frame.bind("<B1-Motion>", self.do_drag)
        self.quote_label.bind("<Button-1>", self.start_drag)
        self.quote_label.bind("<B1-Motion>", self.do_drag)
        self.date_label.bind("<Button-1>", self.start_drag)
        self.date_label.bind("<B1-Motion>", self.do_drag)

        # Right-click menu
        self.menu = tk.Menu(root, tearoff=0)
        self.menu.add_command(label="➕ Add Quote", command=self.prompt_add_quote)
        self.menu.add_command(label="⏭  Next Quote (today only)", command=self.next_quote)
        self.menu.add_command(label="📂 Open Quotes File Location", command=self.open_quotes_folder)
        self.menu.add_separator()
        self.menu.add_command(label="✖ Close Widget", command=root.destroy)

        self.frame.bind("<Button-3>", self.show_menu)
        self.quote_label.bind("<Button-3>", self.show_menu)
        self.date_label.bind("<Button-3>", self.show_menu)

        self.refresh_display()
        self.schedule_midnight_check()
        self.schedule_visibility_check()

    # ---------- Dragging ----------
    def start_drag(self, event):
        self._drag_x = event.x
        self._drag_y = event.y

    def do_drag(self, event):
        x = self.root.winfo_x() + (event.x - self._drag_x)
        y = self.root.winfo_y() + (event.y - self._drag_y)
        self.root.geometry(f"+{x}+{y}")
        self.settings["x"] = x
        self.settings["y"] = y
        save_settings(self.settings)

    # ---------- Menu actions ----------
    def show_menu(self, event):
        self.menu_open = True
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()
            self.menu_open = False

    def prompt_add_quote(self):
        self.menu_open = True
        try:
            text = simpledialog.askstring("Add Quote", "Enter your new quote:", parent=self.root)
            if text:
                add_quote(text)
                self.quotes = load_quotes()
                messagebox.showinfo("Added", "Quote added! It may show up on a future day,\nor click 'Next Quote' to preview it now.")
        finally:
            self.menu_open = False

    def next_quote(self):
        # Cycle to next quote for the rest of today only
        if self.manual_index is None:
            self.manual_index = 0
        else:
            self.manual_index = (self.manual_index + 1) % len(self.quotes)
        self.refresh_display()

    def open_quotes_folder(self):
        try:
            os.startfile(APP_DIR)  # Windows only
        except Exception:
            messagebox.showinfo("Quotes file", f"Your quotes file is at:\n{QUOTES_FILE}")



    # ---------- Display ----------
    def refresh_display(self):
        self.quotes = load_quotes()
        quote = quote_for_today(self.quotes, self.manual_index)
        self.quote_label.config(text=f"“{quote}”")
        self.date_label.config(text=datetime.date.today().strftime("%A, %B %d"))
        self.resize_to_fit()

    def resize_to_fit(self):
        """Grow the window's height (and width, up to a cap) so the
        current quote is never clipped, no matter how long it is."""
        width = self.settings["width"]

        # Let tkinter compute how tall the wrapped text actually needs
        # to be at the current width.
        self.quote_label.config(wraplength=width - 32)
        self.root.update_idletasks()

        needed_height = self.frame.winfo_reqheight()

        # If a single very long word/quote still wants an enormous
        # height (because the width is too narrow), widen the box
        # instead, up to a sane max, before giving up and letting it
        # wrap further.
        max_width = 560
        while needed_height > 420 and width < max_width:
            width += 40
            self.quote_label.config(wraplength=width - 32)
            self.root.update_idletasks()
            needed_height = self.frame.winfo_reqheight()

        new_height = max(80, needed_height)
        self.root.geometry(f"{width}x{new_height}")

        if width != self.settings["width"]:
            self.settings["width"] = width
            save_settings(self.settings)

    def schedule_midnight_check(self):
        # Check every 60 seconds whether the date has rolled over
        def check():
            today = datetime.date.today()
            if today != self.current_date:
                self.current_date = today
                self.manual_index = None  # reset manual override for new day
                self.refresh_display()
            self.root.after(60_000, check)

        self.root.after(60_000, check)

    def schedule_visibility_check(self):
        # Keep the widget at the bottom of the Z-order (just above the desktop)
        try:
            user32 = ctypes.windll.user32
            HWND_BOTTOM = 1
            SWP_NOSIZE = 1
            SWP_NOMOVE = 2
            SWP_NOACTIVATE = 16
            FLAGS = SWP_NOSIZE | SWP_NOMOVE | SWP_NOACTIVATE
        except Exception:
            user32 = None

        def check():
            if not self.menu_open:
                if user32:
                    try:
                        my_hwnd = self.root.winfo_id()
                        user32.SetWindowPos(my_hwnd, HWND_BOTTOM, 0, 0, 0, 0, FLAGS)
                    except Exception:
                        self.root.lower()
                else:
                    self.root.lower()
            self.root.after(500, check)

        self.root.after(500, check)


def main():
    ensure_quotes_file()
    root = tk.Tk()
    app = QuoteWidget(root)
    root.mainloop()


if __name__ == "__main__":
    main()