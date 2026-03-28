# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

A macOS automation that orders a 12oz whole milk cappuccino from the Birch Coffee Mac app (an iOS app running via Mac Catalyst). It uses screen OCR + coordinate-based clicking — there is no API.

## Running the Script

```bash
# Place a real order
python3 coffee_automation.py

# Test without placing order (stops before Submit)
python3 coffee_automation.py --test

# Print click coordinates without clicking anything
python3 coffee_automation.py --dry-run
```

The script must be run with a Python that has **Accessibility permission** granted in System Settings → Privacy & Security → Accessibility. The framework Python at `/Library/Frameworks/Python.framework/Versions/3.13/bin/python3` is the one in use.

## Architecture

**`coffee_automation.py`** — single-file orchestration:
- Uses `pyautogui` for all clicking and scrolling (avoids osascript accessibility issues)
- Uses `screencapture` + the compiled `find_text` binary for OCR-based element location
- Uses `open -a "Birch Coffee"` to launch/focus the app (no osascript needed)
- `run_applescript` is kept only for the final iMessage send (Messages.app automation, not accessibility)

**`find_text` / `find_text.swift`** — compiled Swift binary using Apple's Vision framework (`VNRecognizeTextRequest`) for on-screen text recognition. Input: image path + search string. Output: normalized `x,y` coordinates or `NOT_FOUND`.

## Ordering Flow

Steps are defined in `STEPS` list. OCR is used for steps that may appear at unpredictable positions:
1. **Location** — scrolls list until "96" or "columbus" found, clicks card
2. **Cappuccino** — finds "cappuccino" text, clicks ADD button to its right (x=0.87)
3. **12 OZ** — fixed coordinate
4. **Whole Milk** — OCR finds "whole milk", clicks circle on right (x=0.92)
5. **Add Item** — fixed coordinate (bottom button)
6. **Review Cart** — fixed coordinate (bottom button)
7. **Wallet + Checkout** — scrolls to find "use your" text, clicks circle (x=0.92), then scrolls to find "Checkout" button
8. **Submit** — OCR finds "Submit" on the congrats/points screen

## Dependencies

```bash
pip3 install pyautogui Pillow
```

`find_text` must be compiled before use:
```bash
swiftc find_text.swift -o find_text
```

## Trigger

A macOS Shortcut named "Order Birch Coffee" runs the script via:
```applescript
do shell script "/Library/Frameworks/Python.framework/Versions/3.13/bin/python3 /Users/bridgetdipalermo/coffee-automation/coffee_automation.py"
```

The shortcut is pinned to the menu bar for one-click ordering.

## Window Position

The Birch Coffee app window is consistently at position `(591, 113)` size `(288, 541)`. `get_window_bounds()` tries Quartz first, falls back to these hardcoded values.
