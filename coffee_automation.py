#!/usr/bin/env python3
"""
Birch Coffee auto-order: 12oz Cappuccino, Whole Milk @ 96th & Columbus
Uses macOS accessibility + coordinate-based clicking.

Usage:
    python3 coffee_automation.py           # place the order
    python3 coffee_automation.py --dry-run # print coords without clicking
    python3 coffee_automation.py --test    # run all steps EXCEPT Place Order (safe to verify)
"""

import os
import subprocess
import sys
import time
import pyautogui

DRY_RUN = "--dry-run" in sys.argv
TEST_MODE = "--test" in sys.argv

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
FIND_TEXT  = os.path.join(SCRIPT_DIR, "find_text")
SCREENSHOT = "/tmp/birch_screen.png"

# Relative click positions (x%, y%) within the window.
# Steps 1, 2, 4 are handled via OCR — placeholders kept for --dry-run.
STEPS = [
    (0.50, 0.55, "Select 96th & Columbus (Upper West) location", 3.5),
    (0.87, 0.83, "Tap ADD next to Cappuccino",                   3.5),
    (0.92, 0.49, "Select 12 OZ size",                            1.5),
    (0.92, 0.75, "Select Whole Milk",                            1.5),
    (0.50, 0.93, "Tap Add Item ($6.00)",                         2.5),
    (0.50, 0.93, "Tap Review Cart",                              3.0),
    (0.50, 0.93, "Tap Checkout",                                 3.0),
    (0.50, 0.93, "Tap Submit",                                    2.5),
]


def run_applescript(script: str) -> str:
    """Used only for non-accessibility calls (e.g. iMessage)."""
    result = subprocess.run(["osascript", "-e", script],
                            capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())
    return result.stdout.strip()


def get_window_bounds() -> tuple[int, int, int, int]:
    """Return (x, y, w, h) using Quartz — no accessibility needed."""
    try:
        import Quartz
        windows = Quartz.CGWindowListCopyWindowInfo(
            Quartz.kCGWindowListOptionOnScreenOnly,
            Quartz.kCGNullWindowID
        )
        for w in windows:
            if w.get("kCGWindowOwnerName") == "White":
                b = w["kCGWindowBounds"]
                return int(b["X"]), int(b["Y"]), int(b["Width"]), int(b["Height"])
    except ImportError:
        pass
    # Fallback: use hardcoded last-known position
    print("         (using last known window position)")
    return 591, 113, 288, 541


def launch_and_reset():
    """Open Birch Coffee, wait until running, bring to front."""
    subprocess.run(["open", "-a", "Birch Coffee"], check=True)

    # Wait up to 15s for the process to appear
    for _ in range(15):
        result = subprocess.run(["pgrep", "-x", "White"], capture_output=True)
        if result.returncode == 0:
            break
        time.sleep(1.0)
    else:
        raise RuntimeError("Birch Coffee did not launch within 15 seconds.")

    time.sleep(2.0)
    # Bring to front by opening again
    subprocess.run(["open", "-a", "Birch Coffee"], check=True)
    time.sleep(0.5)


def take_window_screenshot(wx, wy, ww, wh):
    """Bring app to front and screenshot the window area."""
    subprocess.run(["open", "-a", "Birch Coffee"], check=True)
    time.sleep(0.4)
    subprocess.run(["screencapture", "-C", "-R", f"{wx},{wy},{ww},{wh}", SCREENSHOT], check=True)


def find_text_on_screen(search: str) -> tuple[float, float] | None:
    """Run OCR on the last window screenshot. Returns (norm_x, norm_y) or None."""
    result = subprocess.run([FIND_TEXT, SCREENSHOT, search], capture_output=True, text=True)
    out = result.stdout.strip()
    if out == "NOT_FOUND" or not out:
        return None
    x, y = out.split(",")
    return float(x), float(y)


def click(x: int, y: int):
    """Click using pyautogui — avoids osascript accessibility requirement."""
    pyautogui.click(x, y)


def find_and_click_location(wx, wy, ww, wh) -> bool:
    """Scroll through location list to find 96th & Columbus and click it."""
    for attempt in range(50):
        take_window_screenshot(wx, wy, ww, wh)
        pos = find_text_on_screen("96")
        if pos is None:
            pos = find_text_on_screen("columbus")
        if pos:
            norm_x, norm_y = pos
            abs_x = int(wx + ww * norm_x)
            abs_y = int(wy + wh * norm_y)
            print(f"         found at ({abs_x}, {abs_y}) — clicking")
            click(abs_x, abs_y)
            return True
        print(f"         not visible, scrolling down (attempt {attempt + 1})...")
        cx = wx + ww // 2
        cy = wy + wh // 2
        pyautogui.scroll(-15, x=cx, y=cy)
        time.sleep(0.4)
    return False


def find_and_click_cappuccino(wx, wy, ww, wh) -> bool:
    """Find Cappuccino via OCR and click the ADD button to its right."""
    take_window_screenshot(wx, wy, ww, wh)
    pos = find_text_on_screen("cappuccino")
    if pos:
        norm_x, norm_y = pos
        abs_x = int(wx + ww * 0.87)
        abs_y = int(wy + wh * norm_y)
        print(f"         found Cappuccino — clicking ADD at ({abs_x}, {abs_y})")
        click(abs_x, abs_y)
        return True
    print("         ERROR: Could not find Cappuccino on menu.")
    return False


def find_and_click_button(wx, wy, ww, wh, label: str) -> bool:
    """Scroll down until OCR finds a button label, then click it."""
    cx = wx + ww // 2
    cy = wy + wh // 2
    for attempt in range(10):
        take_window_screenshot(wx, wy, ww, wh)
        pos = find_text_on_screen(label.lower())
        if pos:
            norm_x, norm_y = pos
            abs_x = int(wx + ww * 0.50)
            abs_y = int(wy + wh * norm_y)
            print(f"         found '{label}' — clicking at ({abs_x}, {abs_y})")
            click(abs_x, abs_y)
            return True
        print(f"         '{label}' not visible, scrolling down (attempt {attempt + 1})...")
        pyautogui.scroll(-10, x=cx, y=cy)
        time.sleep(0.5)
    print(f"         ERROR: Could not find '{label}' button.")
    return False


def find_and_click_whole_milk(wx, wy, ww, wh) -> bool:
    """Find Whole Milk via OCR and click its radio button."""
    take_window_screenshot(wx, wy, ww, wh)
    pos = find_text_on_screen("whole milk")
    if pos is None:
        pos = find_text_on_screen("whole")
    if pos:
        norm_x, norm_y = pos
        # Radio button is on the right edge, same row as the text
        abs_x = int(wx + ww * 0.92)
        abs_y = int(wy + wh * norm_y)
        print(f"         found Whole Milk — clicking at ({abs_x}, {abs_y})")
        click(abs_x, abs_y)
        return True
    print("         ERROR: Could not find Whole Milk option.")
    return False


def main():
    print("=" * 45)
    print("  Birch Coffee Auto-Order")
    print("  12oz Cappuccino · Whole Milk · 96th & Columbus")
    if DRY_RUN:
        print("  [DRY RUN — no clicks will be made]")
    if TEST_MODE:
        print("  [TEST MODE — stops before Place Order]")
    print("=" * 45)
    print()

    launch_and_reset()

    wx, wy, ww, wh = get_window_bounds()
    print(f"Window: ({wx}, {wy})  size: {ww}x{wh}\n")

    # Tap ORDER tab to reset to locations screen
    order_tab_x = int(wx + ww * 0.12)
    order_tab_y = int(wy + wh * 0.97)
    print(f"Step 0: Reset to locations screen (ORDER tab)")
    print(f"         clicking ({order_tab_x}, {order_tab_y})")
    if not DRY_RUN:
        click(order_tab_x, order_tab_y)
        time.sleep(2.0)
    print()

    steps = STEPS[:-1] if TEST_MODE else STEPS

    for i, (rx, ry, label, wait) in enumerate(steps, 1):
        print(f"Step {i}: {label}")

        if DRY_RUN:
            abs_x = int(wx + ww * rx)
            abs_y = int(wy + wh * ry)
            print(f"         clicking ({abs_x}, {abs_y})")
            time.sleep(0.1)
            continue

        if i == 1:
            if not find_and_click_location(wx, wy, ww, wh):
                print("ERROR: Could not find 96th & Columbus.")
                sys.exit(1)
        elif i == 2:
            if not find_and_click_cappuccino(wx, wy, ww, wh):
                sys.exit(1)
        elif i == 4:
            if not find_and_click_whole_milk(wx, wy, ww, wh):
                sys.exit(1)
        elif i == 7:
            # Scroll down to find "Use your wallet" row and click the circle on the right
            cx = wx + ww // 2
            cy = wy + wh // 2
            found_wallet = False
            for attempt in range(10):
                take_window_screenshot(wx, wy, ww, wh)
                wallet_pos = find_text_on_screen("use your")
                if wallet_pos is None:
                    wallet_pos = find_text_on_screen("use your wallet")
                if wallet_pos:
                    abs_x = int(wx + ww * 0.92)
                    abs_y = int(wy + wh * wallet_pos[1])
                    print(f"         found wallet row — clicking circle at ({abs_x}, {abs_y})")
                    click(abs_x, abs_y)
                    time.sleep(1.5)
                    found_wallet = True
                    break
                print(f"         wallet not visible, scrolling down (attempt {attempt + 1})...")
                pyautogui.scroll(-10, x=cx, y=cy)
                time.sleep(0.5)
            if not found_wallet:
                print("         WARNING: could not find wallet toggle, continuing anyway...")
            # Now scroll to and click Checkout
            if not find_and_click_button(wx, wy, ww, wh, "Checkout"):
                sys.exit(1)
        elif i == 8:
            if not find_and_click_button(wx, wy, ww, wh, "Submit"):
                sys.exit(1)
        else:
            abs_x = int(wx + ww * rx)
            abs_y = int(wy + wh * ry)
            print(f"         clicking ({abs_x}, {abs_y})")
            click(abs_x, abs_y)

        time.sleep(wait)

    print()
    if DRY_RUN:
        print("Dry run complete. Run without --dry-run to place the order.")
    elif TEST_MODE:
        print("Test complete — stopped before Place Order.")
        print("If each screen looked correct, run without --test to order for real.")
    else:
        print("Done! Check the Birch Coffee app to confirm your order.")
        run_applescript("""
            tell application "Messages"
                set targetService to 1st service whose service type = iMessage
                set targetBuddy to buddy "9173598412" of targetService
                send "GO GET YO COFFEE ☕" to targetBuddy
            end tell
        """)


if __name__ == "__main__":
    main()
