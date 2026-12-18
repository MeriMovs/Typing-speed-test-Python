"""Saving and reading the best scores. Both versions share one scores.json."""

import json
import math
from datetime import date
from pathlib import Path

from typing_speed.texts import LEVELS

# Kept in the project folder, next to the files that start the game.
SCORES_FILE = Path(__file__).resolve().parent.parent / "scores.json"
TOP_SCORES_SHOWN = 5


def load_scores(path=SCORES_FILE):
    """Read the saved scores. A missing or damaged file means no scores yet."""
    try:
        scores = json.loads(path.read_text())
    except (OSError, ValueError):
        return []
    return scores if isinstance(scores, list) else []


def save_score(level, wpm, accuracy, path=SCORES_FILE):
    """Add a score to the file and return True if it beats the level's best."""
    scores = load_scores(path)
    best = best_score(scores, level)  # The best before this round is added.
    scores.append({
        "level": level,
        "wpm": round(wpm, 1),
        "accuracy": round(accuracy, 1),
        "date": date.today().isoformat(),
    })
    path.write_text(json.dumps(scores, indent=2))
    return best is None or wpm > best


def best_score(scores, level):
    """Return the highest WPM for a level, or None if it has no scores."""
    return max((s["wpm"] for s in scores if s["level"] == level), default=None)


def top_scores(scores, count=TOP_SCORES_SHOWN):
    """Return the fastest scores, best first."""
    return sorted(scores, key=lambda s: s["wpm"], reverse=True)[:count]


def is_valid_score(level, wpm, accuracy):
    """Check a score that came from outside before it goes in the file."""
    if not isinstance(level, str) or level not in LEVELS:
        return False
    for value in (wpm, accuracy):
        # type() rather than isinstance(), because True and False also count
        # as ints. NaN and infinity cannot be saved as JSON.
        if type(value) not in (int, float) or not math.isfinite(value):
            return False
    return wpm >= 0 and 0 <= accuracy <= 100
