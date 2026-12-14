"""Offline tests: a fake model stands in for Gemini. Run: python -m unittest"""
import tempfile
import unittest
from pathlib import Path

import agent


def call(name, args):
    return {"role": "model", "parts": [
        {"functionCall": {"id": "c1", "name": name, "args": args}, "thoughtSignature": "sig"}]}


def say(text):
    return {"role": "model", "parts": [{"text": text}]}


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        agent.DATA = Path(self.tmp.name)

    def run_turn(self, replies, answer, history=None):
        history = [] if history is None else history
        replies = iter(replies)
        text = agent.turn(history, "hi", model=lambda h: next(replies), ask=lambda q: answer)
        return text, history

    def test_approved_lead_is_saved(self):
        text, history = self.run_turn(
            [call("save_lead", {"brand": "Demo", "need": "3 reels"}), say("done")], "y")
        self.assertEqual(text, "done")
        self.assertEqual(agent.read_leads()[0]["budget"], "not provided")
        self.assertEqual(history[1]["parts"][0]["thoughtSignature"], "sig")
        self.assertEqual(history[2]["parts"][0]["functionResponse"]["id"], "c1")

    def test_declined_writes_nothing(self):
        self.run_turn([call("save_lead", {"brand": "Demo", "need": "x"}), say("ok")], "")
        self.assertEqual(agent.read_leads(), [])

    def test_formula_is_neutralised(self):
        agent.save_lead({"brand": "=HYPERLINK(1)", "need": "x"})
        self.assertEqual(agent.read_leads()[0]["brand"], "'=HYPERLINK(1)")

    def test_drafts_stay_in_folder_and_are_not_overwritten(self):
        args = {"brand": "../../etc", "kind": "proposal", "text": "a"}
        first, second = agent.save_draft(args)["saved"], agent.save_draft(args)["saved"]
        self.assertNotEqual(first, second)
        self.assertEqual(Path(first).parent, agent.DATA / "drafts")

    def test_unknown_tool_is_refused(self):
        self.assertIn("error", agent.run_tool("send_email", {}))

    def test_runaway_loop_stops_and_history_is_restored(self):
        history = []
        with self.assertRaises(RuntimeError):
            self.run_turn([call("list_leads", {})] * agent.MAX_STEPS, "n", history)
        self.assertEqual(history, [])


if __name__ == "__main__":
    unittest.main()
