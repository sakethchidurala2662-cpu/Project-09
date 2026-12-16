"""Offline tests for chat-to-script conversion."""
import tempfile
import unittest
from pathlib import Path

import chat_to_script


class ChatToScriptTests(unittest.TestCase):
    def test_fenced_source_is_cleaned(self):
        source = "```python\nprint('hello')\n```"
        self.assertEqual(chat_to_script.clean_source(source), "print('hello')")

    def test_plain_source_is_preserved(self):
        source = "name = input('Name: ')"
        self.assertEqual(chat_to_script.clean_source(source), source)

    def test_source_is_saved_without_overwriting(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            first = chat_to_script.save_source("print('one')", output, "fixed")
            second = chat_to_script.save_source("print('two')", output, "fixed")
            self.assertNotEqual(first, second)
            self.assertEqual(first.read_text(encoding="utf-8"), "print('one')\n")
            self.assertTrue(first.stat().st_mode & 0o111)

    def test_empty_chat_is_not_generated(self):
        chat = chat_to_script.read_pasted_chat(
            ask=iter(["", "END"]).__next__
        )
        self.assertEqual(chat, "")


if __name__ == "__main__":
    unittest.main()
