"""Tests for the texts. Run them with:  python3 -m unittest"""

import re
import unittest

from typing_speed.texts import MINUTE_TEXT_LENGTH, TEXTS, TEXTS_RU, minute_text


class RussianTextTests(unittest.TestCase):
    def test_every_level_has_russian_texts(self):
        self.assertEqual(list(TEXTS_RU), list(TEXTS))
        for texts in TEXTS_RU.values():
            self.assertTrue(texts)

    def test_russian_texts_can_be_typed_on_a_russian_layout(self):
        typeable = re.compile(r"[а-яёА-ЯЁ0-9 .,:;!?%*()_\"-]+")
        for texts in TEXTS_RU.values():
            for text in texts:
                self.assertTrue(typeable.fullmatch(text), text)



class MinuteTextTests(unittest.TestCase):
    def test_minute_text_is_long_enough(self):
        for texts in TEXTS.values():
            self.assertGreaterEqual(len(minute_text(texts)), MINUTE_TEXT_LENGTH)


if __name__ == "__main__":
    unittest.main()
