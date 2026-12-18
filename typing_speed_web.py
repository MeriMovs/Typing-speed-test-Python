"""Typing Speed Test - the same game in your web browser.

Run it with:  python3 typing_speed_web.py

This starts a small server on your own computer and opens the game in your
browser. Texts and scores are shared with the terminal version. Press Ctrl+C
in the terminal to stop the server. The server lives in the typing_speed
package.
"""

from typing_speed.server import main

if __name__ == "__main__":
    main()
