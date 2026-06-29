"""
run_study.py - Master study runner
Runs all 5 spatial ability tests using a Latin square to counterbalance
order across participants, reducing practice/fatigue carry-over effects.

Usage:
    python run_study.py

The researcher enters the participant ID on-screen at the start.
All tests share the same PsychoPy window throughout the session.
Output CSVs are saved to output/[participant_id]/

Latin square (5x5 balanced):
  Row selected = (participant_number - 1) % 5
  Participant number is derived from the numeric suffix of the ID,
  or from a counter file if the ID is non-numeric.
"""

import os
import sys
from psychopy import visual, core, event

# ── Import each test's main function ──────────────────────────────────────────
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, script_dir)

from SBST  import run_sbst
from PILOT import run_pilot
from PSVT  import run_psvt
from MRT   import run_mrt
from LEFT  import run_left


# ── Latin square for 5 tests ───────────────────────────────────────────────────
# Each row is a complete, balanced ordering of the 5 tests.
# Rows cycle so that across every 5 participants each test appears
# in each position exactly once.
_ALL_TESTS = ["SBST", "PILOT", "PSVT", "MRT", "LEFT"]

LATIN_SQUARE = [
    ["SBST",  "PILOT", "PSVT",  "MRT",  "LEFT"],   # order 1
    ["PILOT", "PSVT",  "MRT",   "LEFT", "SBST"],   # order 2
    ["PSVT",  "MRT",   "LEFT",  "SBST", "PILOT"],  # order 3
    ["MRT",   "LEFT",  "SBST",  "PILOT","PSVT"],   # order 4
    ["LEFT",  "SBST",  "PILOT", "PSVT", "MRT"],    # order 5
]

_RUNNER = {
    "SBST":  run_sbst,
    "PILOT": run_pilot,
    "PSVT":  run_psvt,
    "MRT":   run_mrt,
    "LEFT":  run_left,
}

# Counter file path — tracks how many sessions have been run so far.
_COUNTER_FILE = os.path.join(script_dir, "output", ".session_counter")


def _read_counter():
    """Return the current session count (0-indexed). Creates file if absent."""
    os.makedirs(os.path.dirname(_COUNTER_FILE), exist_ok=True)
    if os.path.exists(_COUNTER_FILE):
        try:
            with open(_COUNTER_FILE) as f:
                return int(f.read().strip())
        except (ValueError, IOError):
            pass
    return 0


def _increment_counter(n):
    """Write n+1 back to the counter file."""
    with open(_COUNTER_FILE, "w") as f:
        f.write(str(n + 1))


def get_test_order(participant_id):
    """
    Determine the test order for this participant.

    Strategy:
      1. If the ID ends with digits, use those digits as the participant number.
      2. Otherwise use the global session counter (auto-increments each run).

    Returns a list of 5 test-name strings.
    """
    # Try to extract a number from the end of the participant ID
    suffix = ""
    for ch in reversed(participant_id):
        if ch.isdigit():
            suffix = ch + suffix
        else:
            break

    if suffix:
        p_num = int(suffix)
    else:
        p_num = _read_counter() + 1   # 1-indexed

    row_index = (p_num - 1) % len(LATIN_SQUARE)
    return LATIN_SQUARE[row_index], p_num, row_index + 1


# ── Participant ID input screen ────────────────────────────────────────────────

def get_participant_id(win):
    """
    Display a simple text-input screen for the researcher to type the
    participant ID. Backspace works; Enter/Return confirms.
    Returns the entered string (stripped).
    """
    prompt = visual.TextStim(
        win,
        text="Enter Participant ID and press Enter:",
        pos=(0, 60),
        color="black",
        height=28,
        units="pix",
        wrapWidth=800
    )
    pid_display = visual.TextStim(
        win,
        text="",
        pos=(0, -20),
        color="black",
        height=36,
        units="pix"
    )

    typed = []

    while True:
        keys = event.getKeys(
            keyList=[
                "a","b","c","d","e","f","g","h","i","j","k","l","m",
                "n","o","p","q","r","s","t","u","v","w","x","y","z",
                "0","1","2","3","4","5","6","7","8","9",
                "minus","underscore","period",
                "backspace","return","escape"
            ]
        )
        for key in keys:
            if key == "escape":
                win.close()
                core.quit()
            elif key == "return":
                pid = "".join(typed).strip()
                if pid:
                    return pid
            elif key == "backspace":
                if typed:
                    typed.pop()
            elif key == "minus":
                typed.append("-")
            elif key == "underscore":
                typed.append("_")
            elif key == "period":
                typed.append(".")
            else:
                typed.append(key)

        pid_display.text = "".join(typed)

        win.clearBuffer()
        prompt.draw()
        pid_display.draw()
        win.flip()


# ── End screen ─────────────────────────────────────────────────────────────────

def show_end_screen(win):
    msg = visual.TextStim(
        win,
        text="Session complete. Thank you.",
        color="black",
        height=36,
        units="pix"
    )
    msg.draw()
    win.flip()
    event.waitKeys(keyList=["space", "escape"])


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    # Open a single fullscreen window shared across all tests
    win = visual.Window(
        fullscr=True,
        color="white",
        units="pix",
        allowGUI=False
    )

    # ── Get participant ID ─────────────────────────────────────────────────────
    win.setMouseVisible(True)
    participant_id = get_participant_id(win)

    # ── Determine test order via Latin square ──────────────────────────────────
    test_order, p_num, ls_row = get_test_order(participant_id)

    # Create output directory
    output_dir = os.path.join(script_dir, "output", participant_id)
    os.makedirs(output_dir, exist_ok=True)

    print(f"[run_study] Participant: {participant_id}")
    print(f"[run_study] Participant number (for Latin square): {p_num}")
    print(f"[run_study] Latin square row: {ls_row}  →  order: {' → '.join(test_order)}")
    print(f"[run_study] Output directory: {output_dir}")

    # Save the order used so it can be referenced in analysis
    order_path = os.path.join(output_dir, f"{participant_id}_test_order.txt")
    with open(order_path, "w") as f:
        f.write(f"participant_id: {participant_id}\n")
        f.write(f"participant_number: {p_num}\n")
        f.write(f"latin_square_row: {ls_row}\n")
        f.write(f"test_order: {', '.join(test_order)}\n")

    # ── Run tests in Latin-square order ───────────────────────────────────────
    for i, test_name in enumerate(test_order):
        print(f"[run_study] Starting {test_name}...")
        is_last = (i == len(test_order) - 1)
        _RUNNER[test_name](participant_id, win=win, final=is_last)

    # Increment counter (used when IDs have no numeric suffix)
    _increment_counter(_read_counter())

    # ── End screen ─────────────────────────────────────────────────────────────
    show_end_screen(win)
    win.close()
    print("[run_study] Session complete.")


if __name__ == "__main__":
    main()
