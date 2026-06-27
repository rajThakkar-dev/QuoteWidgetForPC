# Daily Quote Widget

A tiny desktop widget that shows one motivational quote per day on
your Windows screen. The quote changes automatically at midnight —
same quote stays up all day.

**It only shows up on your empty Desktop.** As soon as you open or
switch to any app (browser, File Explorer, games, etc.) it
automatically hides itself. It reappears the moment you minimize
everything or press `Win + D` ("Show Desktop").

## Files

- `quote_widget.py` — the app itself
- `quotes.txt` — your quotes, one per line. Edit this directly in
  Notepad anytime to add/remove/edit quotes.
- `Start Quote Widget.bat` — double-click to launch the widget
- `Enable Auto-Start.bat` — run once to make the widget start
  automatically every time you log in to Windows
- `settings.json` — created automatically; remembers the widget's
  position on screen

## Setup (one-time)

1. **Install Python** (skip if already installed):
   - Go to https://www.python.org/downloads/
   - Download and run the installer
   - ⚠️ On the first install screen, check the box **"Add python.exe to PATH"**
     before clicking Install

2. **Put this folder somewhere permanent**, e.g.
   `C:\Users\YourName\QuoteWidget\`
   (Don't leave it in Downloads or a temp folder — it needs to stay put.)

3. **Run it**: double-click `Start Quote Widget.bat`
   A small quote box should appear in the top-left of your screen.

4. **(Optional) Auto-start with Windows**: double-click
   `Enable Auto-Start.bat` once. From now on the widget appears
   automatically every time you log in — you won't need to launch it
   manually again.

## Using it

- **Drag** the widget anywhere on screen by clicking and dragging it —
  its position is remembered.
- **Right-click** the widget for a menu:
  - ➕ **Add Quote** — type a new quote, it gets saved to `quotes.txt`
  - ⏭ **Next Quote (today only)** — preview a different quote without
    waiting for tomorrow (resets back to the date-based quote at midnight)
  - 📂 **Open Quotes File Location** — opens the folder so you can edit
    `quotes.txt` directly
  - ✖ **Close Widget**

- **Editing quotes.txt by hand**: just open it in Notepad, one quote
  per line, save, and the widget will pick it up (you may need to
  right-click → Next Quote, or it'll show automatically tomorrow).

## How "1 quote per day" works

The app picks a quote based on today's date, so:
- It's the same quote all day even if you restart your PC or the app
- It automatically rotates to a new quote at midnight, no need to
  open the app
- It won't repeat the exact same sequence every month — the daily
  pick is shuffled based on the date itself

## Customizing appearance

Open `quote_widget.py` in Notepad (or any text editor) and look near
the top of the file for `DEFAULT_SETTINGS` — you can change:
- `bg_color` — background color (hex code)
- `fg_color` — text color
- `font_size` — text size
- `opacity` — 0.0 (invisible) to 1.0 (fully solid)
- `width` — widget width in pixels

Delete `settings.json` and relaunch if you want it to reset to these
defaults after changing them.

## Uninstalling

- Delete the Startup shortcut: press `Win + R`, type
  `shell:startup`, hit Enter, and delete `Quote Widget.lnk`
- Delete the whole project folder
