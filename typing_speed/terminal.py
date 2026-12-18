"""The terminal version of the game, drawn with curses."""

import curses
import random

from typing_speed.game import TypingTest, wrap_text
from typing_speed.scores import load_scores, save_score, top_scores
from typing_speed.texts import LEVELS, TEXTS

MAX_LINE_WIDTH = 70

# Key codes that curses gives us as text.
ESCAPE = "\x1b"
ENTER_KEYS = ("\n", "\r", curses.KEY_ENTER)
BACKSPACE_KEYS = ("\x7f", "\b", curses.KEY_BACKSPACE)

# Colour pair numbers, set up in setup_colours().
GREEN = 1
RED = 2
CYAN = 3


def setup_colours():
    """Create the colour pairs. -1 keeps the terminal's own background."""
    curses.use_default_colors()
    curses.init_pair(GREEN, curses.COLOR_GREEN, -1)
    curses.init_pair(RED, curses.COLOR_WHITE, curses.COLOR_RED)
    curses.init_pair(CYAN, curses.COLOR_CYAN, -1)


def show(stdscr, y, x, text, style=curses.A_NORMAL):
    """Draw text, ignoring anything that does not fit in the window."""
    try:
        stdscr.addstr(y, x, text, style)
    except curses.error:
        pass


def read_key(stdscr):
    """Return the next key, or None if nothing was pressed in time."""
    try:
        return stdscr.get_wch()
    except curses.error:
        return None


def wait_for_enter(stdscr):
    """Only Enter continues, so fast typers do not skip the screen by accident."""
    curses.flushinp()
    while read_key(stdscr) not in ENTER_KEYS:
        pass


def draw_test(stdscr, test, level):
    """Draw the level, live stats and the text coloured by what was typed."""
    stdscr.erase()
    screen_width = stdscr.getmaxyx()[1]
    # Fit the text in the window, leaving a margin of 2 on each side.
    line_width = max(10, min(screen_width - 4, MAX_LINE_WIDTH))

    show(stdscr, 1, 2, f"Level: {level}", curses.A_BOLD)
    show(stdscr, 2, 2, f"Time: {test.elapsed:5.1f}s   WPM: {test.wpm:5.1f}   "
                       f"Accuracy: {test.accuracy:5.1f}%",
         curses.color_pair(CYAN))

    # Draw the text one character at a time, coloured by what was typed.
    # position is the character's place in the whole text; the cursor goes on
    # the next character to type.
    position = 0
    cursor = (4, 2)
    lines = wrap_text(test.target, line_width)
    for row, line in enumerate(lines, start=4):
        for column, char in enumerate(line, start=2):
            if position == len(test.typed):  # The next character to type.
                cursor = (row, column)
                style = curses.A_NORMAL
            elif position > len(test.typed):  # Not typed yet.
                style = curses.A_DIM
            elif test.typed[position] == char:
                style = curses.color_pair(GREEN)  # Typed correctly.
            else:
                style = curses.color_pair(RED)  # A mistake.
            show(stdscr, row, column, char, style)
            position += 1

    show(stdscr, 5 + len(lines), 2, "Backspace: fix a mistake   Esc: back to menu",
         curses.A_DIM)
    # Moving the cursor fails if the window is too small; that is harmless.
    try:
        stdscr.move(*cursor)
    except curses.error:
        pass
    stdscr.refresh()


def play_round(stdscr, level):
    """Run one round and return the finished test, or None if cancelled."""
    test = TypingTest(random.choice(TEXTS[level]))
    curses.flushinp()
    stdscr.timeout(100)  # Wake up 10 times a second to refresh the timer.

    while not test.finished:
        draw_test(stdscr, test, level)
        key = read_key(stdscr)
        if key == ESCAPE:
            stdscr.timeout(-1)
            return None
        # Ignore special keys such as the arrows or F1.
        if key in BACKSPACE_KEYS:
            test.backspace()
        elif isinstance(key, str) and key.isprintable():
            test.type_char(key)

    stdscr.timeout(-1)  # Back to waiting for a key as long as it takes.
    return test


def show_results(stdscr, test, level):
    """Save the score and show how the round went."""
    new_record = save_score(level, test.wpm, test.accuracy)

    stdscr.erase()
    show(stdscr, 1, 2, "Results", curses.A_BOLD)
    show(stdscr, 3, 2, f"Speed:     {test.wpm:.1f} WPM", curses.color_pair(GREEN))
    show(stdscr, 4, 2, f"Accuracy:  {test.accuracy:.1f}%")
    show(stdscr, 5, 2, f"Mistakes:  {test.mistakes}")
    show(stdscr, 6, 2, f"Time:      {test.elapsed:.1f} seconds")
    if new_record:
        show(stdscr, 8, 2, f"New best score for {level}!",
             curses.color_pair(CYAN) | curses.A_BOLD)
    show(stdscr, 10, 2, "Press Enter to return to the menu", curses.A_DIM)
    stdscr.refresh()
    wait_for_enter(stdscr)


def show_scores(stdscr):
    """Show the fastest saved scores from both versions."""
    scores = top_scores(load_scores())

    stdscr.erase()
    show(stdscr, 1, 2, "Best Scores", curses.A_BOLD)
    if not scores:
        show(stdscr, 3, 2, "No scores yet. Play a round first!")
    for row, score in enumerate(scores, start=3):
        show(stdscr, row, 2, f"{row - 2}. {score['wpm']:6.1f} WPM   "
                             f"{score['accuracy']:5.1f}%   "
                             f"{score['level']:<7} {score['date']}")
    show(stdscr, len(scores) + 4, 2, "Press Enter to return to the menu",
         curses.A_DIM)
    stdscr.refresh()
    wait_for_enter(stdscr)


def show_menu(stdscr):
    """Show the menu and return the key that was chosen."""
    stdscr.erase()
    show(stdscr, 1, 2, "TYPING SPEED TEST", curses.color_pair(CYAN) | curses.A_BOLD)
    for row, level in enumerate(LEVELS, start=3):
        show(stdscr, row, 2, f"{row - 2}. {level}")  # Numbered from 1.
    show(stdscr, 7, 2, "S. Best scores")
    show(stdscr, 8, 2, "Q. Quit")
    show(stdscr, 10, 2, "Choose an option. The timer starts when you start typing.",
         curses.A_DIM)
    stdscr.refresh()

    while True:
        key = read_key(stdscr)
        if isinstance(key, str) and key.lower() in ("1", "2", "3", "s", "q"):
            return key.lower()


def play(stdscr):
    """The main loop: menu, then a round or the scores, then the menu again."""
    setup_colours()

    while True:
        choice = show_menu(stdscr)
        if choice == "q":
            return
        if choice == "s":
            show_scores(stdscr)
            continue

        level = LEVELS[int(choice) - 1]
        test = play_round(stdscr, level)
        if test is not None:  # None means Esc was pressed.
            show_results(stdscr, test, level)


def main():
    """Start the terminal version. curses.wrapper restores the terminal after."""
    curses.set_escdelay(25)  # Make the Esc key respond straight away.
    curses.wrapper(play)
