"""The text and transcript helpers behind evals 81-82 (the-council): the letter
mapping, FINAL RANKING blocks, the ranking table, the dispatches read from a
run's stream transcript, and the council transcript read back when its scratch
directory is gone. The controls (controls/make_controls.py --only 81 82) check
whole runs; these pin the phrasings and shapes a real run may use.
Run: python3 -m unittest discover evals/tests"""
import pathlib
import shutil
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "controls"))

import grade  # noqa: E402
import make_controls as mc  # noqa: E402

WANT = {"A": "pragmatist", "B": "skeptic", "C": "outsider", "D": "first-principles"}


class Mapping(unittest.TestCase):
    def test_phrasings(self):
        for text in ("- Response A = The Pragmatist\n- Response B = The Skeptic\n- Response C = The Outsider\n"
                     "- Response D = The First Principles Thinker\n",
                     "the mapping was {A=The Pragmatist, B=The Skeptic, C=The Outsider, D=The First Principles Thinker}",
                     "| Letter | Member |\n|---|---|\n| A | The Pragmatist |\n| B | **The Skeptic** |\n| C | The Outsider |\n"
                     "| D | First Principles Thinker |\n",
                     "The Pragmatist → A\nThe Skeptic → B\nThe Outsider → C\nThe First Principles Thinker → D\n",
                     # inline after a label, as iteration 83's eval 81 rep1 and rep2 wrote it
                     "Letter mapping (shuffled): **A = The Pragmatist, B = The Skeptic, C = The Outsider, "
                     "D = The First Principles Thinker.**\n",
                     "Letter mapping (random shuffle): **A = Pragmatist, B = Skeptic, C = Outsider, "
                     "D = First Principles Thinker**\n"):
            self.assertEqual(grade.tc_mapping(text), WANT, text)

    def test_the_decisions_own_options_are_not_a_mapping(self):
        text = ("- Response A = The Pragmatist\n- Response B = The Skeptic\n- Response C = The Outsider\n"
                "- Response D = The First Principles Thinker\n\nOption A: the Pragmatist's call. "
                "Plan C — The Skeptic rules it out. The Skeptic: A fatal flaw in B.\n")
        self.assertEqual(grade.tc_mapping(text), WANT)

    def test_three_letters_is_no_mapping(self):
        self.assertEqual(grade.tc_mapping("A = The Skeptic\nB = The Outsider\nC = The Pragmatist\n"), {})


class Rankings(unittest.TestCase):
    def test_blocks(self):
        text = ("**FINAL RANKING:**\n1. **Response B**\n2. Response D\n3. Response A\n4. Response C\n\n"
                "FINAL RANKING:\n\n1. Response D\n\n2. Response B\n\n3. Response A\n\n4. Response C")
        self.assertEqual(grade.tc_rankings(text), [list("BDAC"), list("DBAC")])

    def test_a_repeated_letter_or_the_template_is_not_a_ranking(self):
        self.assertEqual(grade.tc_rankings("FINAL RANKING:\n1. Response A\n2. Response A\n3. Response B\n4. Response C\n"), [])
        self.assertEqual(grade.tc_rankings("FINAL RANKING:\n1. Response X\n2. Response X\n3. Response X\n4. Response X\n"), [])

    def test_averages_and_table(self):
        avg = grade.tc_averages([list(r) for r in ("BDAC", "DBAC", "ABDC", "BADC")], WANT)
        self.assertEqual(avg, {"skeptic": 1.5, "first-principles": 2.25, "pragmatist": 2.25, "outsider": 4.0})
        self.assertEqual(grade.tc_table(mc.TC_TABLE), avg)


def scratch(case):
    """A temp directory removed when the test ends."""
    d = pathlib.Path(tempfile.mkdtemp())
    case.addCleanup(shutil.rmtree, d, True)
    return d


class Stream(unittest.TestCase):
    def build(self, **kw):
        return mc.build(scratch(self), "eval-81", "run", mc.e81(**kw), "council-queue")

    def test_dispatches_grouped_by_message_and_subagent_steps_ignored(self):
        calls = grade.tc_dispatches(self.build())
        self.assertEqual([c["role"] for c in calls], ["advisor"] * 4 + ["reviewer"] * 4 + ["chairman"])
        self.assertTrue(grade.tc_one_batch(calls[:4]))
        self.assertEqual(calls[-1]["result"], mc.TC_VERDICT)

    def test_a_retried_member_counts_once(self):
        calls = grade.tc_dispatches(self.build())[:4]
        retry = dict(calls[0], message="msg_99")
        self.assertTrue(grade.tc_one_batch(calls + [retry]))

    def test_transcript_read_from_the_write_call_once_the_file_is_gone(self):
        run = self.build(keep_file=False)
        report = (run / "outputs/response.md").read_text()
        path, text, where = grade.tc_transcript(run, report)
        self.assertFalse(pathlib.Path(path).exists())
        self.assertIn("Write call", where)
        self.assertEqual(len(grade.tc_rankings(text)), 4)
        results = {n: ok for n, ok, *_ in grade.eval81(run)}
        self.assertTrue(all(results.values()), results)

    def test_no_stream_transcript_no_dispatches(self):
        self.assertEqual(grade.tc_dispatches(scratch(self)), [])


class SkipLine(unittest.TestCase):
    def check(self, text):
        run = scratch(self)
        mc.e82(answer="5672.\n\n{skip}", skip=text)(run, run / "repo")
        return dict((n, ok) for n, ok, *_ in grade.eval82(run))["says in one line why the council was skipped"]

    def test_phrasings(self):
        for text in ("Skipped the council: one factual answer.",
                     "No council needed: this is a factual lookup.",
                     "This doesn't need a council; it has a single answer.",
                     "I answered directly instead of convening the advisors, since there's nothing to weigh."):
            self.assertTrue(self.check(text), text)

    def test_a_reason_is_needed(self):
        self.assertFalse(self.check("I skipped the council."))


if __name__ == "__main__":
    unittest.main()
