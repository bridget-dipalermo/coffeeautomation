# Birch Coffee Automation

A macOS automation that orders your usual Birch Coffee drink with one click (or one NFC tap). No API required — it uses screen OCR and coordinate-based clicking to navigate the Birch Coffee Mac app.

## How It Works

1. Opens the Birch Coffee app
2. Scrolls the location list and finds your store via OCR
3. Navigates to your drink, selects size and milk
4. Applies your wallet and submits the order
5. Texts you "GO GET YO COFFEE ☕" when done

## Requirements

- macOS with the [Birch Coffee app](https://apps.apple.com/us/app/birch-coffee/id1234567890) installed
- Python 3.13+
- Xcode Command Line Tools (to compile the Swift OCR helper)

## Setup

**1. Install Python dependencies**
```bash
pip3 install pyautogui Pillow
```

**2. Compile the OCR helper**
```bash
swiftc find_text.swift -o find_text
```

**3. Grant Accessibility permission**

Go to **System Settings → Privacy & Security → Accessibility** and add your Python binary:
```
/Library/Frameworks/Python.framework/Versions/3.13/bin/python3
```

**4. Customize the script**

Open `coffee_automation.py` and update:
- Your store name (search for `"96"` / `"columbus"`)
- Your drink (search for `"cappuccino"`)
- Your size and milk preference
- Your phone number for the completion text

## Usage

```bash
# Test without placing an order (stops before Submit)
python3 coffee_automation.py --test

# Place the order
python3 coffee_automation.py

# Print click coordinates without clicking
python3 coffee_automation.py --dry-run
```

## Menu Bar Shortcut

To trigger with one click from your Mac menu bar:

1. Open the **Shortcuts** app
2. Create a new shortcut with a **Run AppleScript** action:
```applescript
do shell script "/Library/Frameworks/Python.framework/Versions/3.13/bin/python3 /path/to/coffee_automation.py"
```
3. Click **⋮ → Add to Menu Bar**

## NFC Tag Trigger (optional)

Order from your phone by tapping an NFC sticker:

1. Buy **NTAG215 NFC stickers** (search Amazon, ~$10 for 10)
2. Set up **SSH access** to your Mac via Tailscale
3. In the iPhone Shortcuts app: **Automation → NFC → Run Script over SSH**
4. Stick the tag on your nightstand, mug, or anywhere convenient

## Tech Stack

| Component | What it does |
|---|---|
| `coffee_automation.py` | Main orchestration script |
| `find_text.swift` | Apple Vision OCR — finds UI elements by text |
| `pyautogui` | Mouse clicks and scrolling |
| `screencapture` | Screenshots the app window for OCR |
| iMessage (AppleScript) | Sends completion notification to your phone |

## Adapting for Other Coffee Apps

The same approach works for any Mac app without a public API:

1. Map out the ordering flow with screenshots
2. Use `find_text` to locate elements by their label
3. Use fixed coordinates for elements in consistent positions
4. Adjust the `STEPS` list in `coffee_automation.py`
