"""One round of the game: what was typed, the timing, WPM and accuracy."""

import textwrap
import time

# Typing speed is measured in "standard words" of 5 characters, so that long
# and short words count fairly.
CHARS_PER_WORD = 5


class TypingTest:
    """Keeps track of one round: the text, what was typed, and the timing."""

    def __init__(self, target, clock=time.monotonic):
        # The clock can be replaced, so tests do not have to really wait.
        self.target = target
        self.typed = ""
        self.clock = clock
        self.start_time = None  # Set on the first key press.
        self.end_time = None    # Set when the last character is typed.
        # Every key press counts, even one that is later deleted, so a fixed
        # mistake still lowers the accuracy.
        self.correct_keys = 0
        self.total_keys = 0

    def type_char(self, char):
        """Record one typed character. The timer starts on the first one."""
        if self.finished:
            return
        if self.start_time is None:
            self.start_time = self.clock()

        # Compare with the character that should come next in the text.
        self.total_keys += 1
        if char == self.target[len(self.typed)]:
            self.correct_keys += 1
        self.typed += char

        if len(self.typed) == len(self.target):
            self.end_time = self.clock()

    def backspace(self):
        """Delete the last character. The original mistake still counts."""
        if not self.finished:
            self.typed = self.typed[:-1]

    @property
    def finished(self):
        """True once the whole text has been typed."""
        return self.end_time is not None

    @property
    def elapsed(self):
        """Seconds since the first key press."""
        if self.start_time is None:
            return 0.0
        end = self.end_time if self.finished else self.clock()
        return end - self.start_time

    @property
    def correct_chars(self):
        """How many characters on screen match the text right now."""
        return sum(1 for typed, wanted in zip(self.typed, self.target)
                   if typed == wanted)

    @property
    def wpm(self):
        """Words per minute, counting only correct characters."""
        if self.elapsed == 0:
            return 0.0
        return (self.correct_chars / CHARS_PER_WORD) / (self.elapsed / 60)

    @property
    def accuracy(self):
        """Percentage of all key presses that were right the first time."""
        if self.total_keys == 0:
            return 100.0
        return self.correct_keys / self.total_keys * 100

    @property
    def mistakes(self):
        """How many key presses were wrong, including fixed ones."""
        return self.total_keys - self.correct_keys


def wrap_text(text, width):
    """Split text into lines, keeping every character (spaces included).

    Joining the lines gives back the original text, so a position in the text
    can be matched to a position on the screen.
    """
    return textwrap.wrap(text, width, drop_whitespace=False)
