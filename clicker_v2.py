#!/usr/bin/env python3
"""
Human‑like auto‑clicker

Usage:
    python clicker.py [-b BASE] [-j JITTER] [-r REPEAT]

    -b BASE      Base interval between clicks, in seconds (default: 2.0)
    -j JITTER    Maximum random jitter added/subtracted from BASE, in seconds
                 (default: 1.0 → actual sleep = BASE ± random(0, JITTER))
    -r REPEAT    How many full cycles to run.
                 Omit for an infinite loop (press Ctrl‑C to stop).

The script first asks you to type screen points (x y) one per line.
Enter a blank line when you’re done.
"""

import argparse
import random
import sys
import time

try:
    import pyautogui  # pip install pyautogui
except ImportError:
    sys.exit(
        "Missing dependency: pyautogui. Install it with:\n"
        "    pip install pyautogui"
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Human‑like auto‑clicker")
    parser.add_argument(
        "-b",
        "--base",
        type=float,
        default=2.0,
        help="Base interval (seconds) between clicks",
    )
    parser.add_argument(
        "-j",
        "--jitter",
        type=float,
        default=1.0,
        help="Maximum random jitter (seconds) added/subtracted from base interval",
    )
    parser.add_argument(
        "-r",
        "--repeat",
        type=int,
        default=None,
        help="Number of full cycles to run (default: infinite)",
    )
    parser.add_argument(
        "-c",
        "--min-clicks",
        type=int,
        default=1,
        help="Minimum number of clicks per point (default 1)",
    )
    parser.add_argument(
        "-C",
        "--max-clicks",
        type=int,
        default=3,
        help="Maximum number of clicks per point (default 3)",
    )
    return parser.parse_args()


def ask_points() -> list[tuple[int, int]]:
    """Interactively capture screen points.
    The user positions the mouse over a target point and presses <Enter>.
    Typing "done" (case‑insensitive) finishes the collection.
    Returns a list of (x, y) tuples.
    """
    print("\nCapture screen points interactively.")
    print("Move the mouse to the desired location and press <Enter>. Type 'done' to finish.\n")
    points: list[tuple[int, int]] = []
    while True:
        user_input = input("Press <Enter> to capture point (or type 'done'): ").strip().lower()
        if user_input == "done" or user_input == "":
            # If the user just pressed Enter without typing anything, capture current mouse position
            if user_input == "done":
                break
            x, y = pyautogui.position()
            points.append((x, y))
            print(f"  ✅ Captured point ({x}, {y})")
            continue
        else:
            # Any other input is treated as a command to finish
            if user_input:
                print("  ⚠️  Unrecognized input – type 'done' or just press <Enter> to capture.")
    if not points:
        sys.exit("❌ No points captured – exiting.")
    print(f"\n✅ Collected {len(points)} point(s).")
    return points


def human_sleep(base: float, jitter: float) -> None:
    """Sleep for `base` ± random(0, jitter) seconds."""
    delta = random.uniform(0, jitter)
    if random.choice([True, False]):
        pause = base + delta
    else:
        pause = max(0, base - delta)
    time.sleep(pause)


def main() -> None:
    args = parse_args()

    points = ask_points()

    # Ask for timing parameters if not supplied via CLI or to allow interactive changes
    try:
        base_input = input(f"Enter base interval in seconds [default {args.base}]: ").strip()
        if base_input:
            args.base = float(base_input)
    except ValueError:
        print("  ⚠️  Invalid number – using default base interval.")

    try:
        jitter_input = input(f"Enter jitter in seconds (max variation) [default {args.jitter}]: ").strip()
        if jitter_input:
            args.jitter = float(jitter_input)
    except ValueError:
        print("  ⚠️  Invalid number – using default jitter.")

    # Ask for click count range
    try:
        min_input = input(f"Enter minimum clicks per point [default {args.min_clicks}]: ").strip()
        if min_input:
            args.min_clicks = int(min_input)
    except ValueError:
        print("  ⚠️  Invalid number – using default minimum clicks.")

    try:
        max_input = input(f"Enter maximum clicks per point [default {args.max_clicks}]: ").strip()
        if max_input:
            args.max_clicks = int(max_input)
    except ValueError:
        print("  ⚠️  Invalid number – using default maximum clicks.")

    # Ensure min <= max
    if args.min_clicks > args.max_clicks:
        print("  ⚠️  Minimum clicks greater than maximum – swapping values.")
        args.min_clicks, args.max_clicks = args.max_clicks, args.min_clicks

    cycle = 0
    print("\n🚀 Starting auto‑clicking – press Ctrl‑C to stop.\n")
    try:
        while True:
            cycle += 1
            for idx, (x, y) in enumerate(points, start=1):
                # Determine random number of clicks for this point
                clicks = random.randint(args.min_clicks, args.max_clicks)
                print(f"[Cycle {cycle}] Point {idx}/{len(points)} will be clicked {clicks} time(s).")
                for n in range(clicks):
                    pyautogui.moveTo(x, y, duration=0.2)
                    pyautogui.click()
                    print(f"    Click {n+1}/{clicks} at ({x}, {y})")
                    human_sleep(args.base, args.jitter)
            if args.repeat is not None and cycle >= args.repeat:
                print("\n✅ Finished requested number of cycles.")
                break
    except KeyboardInterrupt:
        print("\n🛑 Clicker stopped by user.")

if __name__ == "__main__":
    main()
