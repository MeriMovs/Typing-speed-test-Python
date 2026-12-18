"""Typing Speed Test - the terminal version.

Run it with:  python3 typing_speed_test.py

Pick a level, type the text shown on screen, and get your speed in words per
minute (WPM) and your accuracy. The best scores are saved in scores.json.
The game itself lives in the typing_speed package.
"""

from typing_speed.terminal import main

if __name__ == "__main__":
    main()
