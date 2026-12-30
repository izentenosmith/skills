"""xray.py (skills/review/code-xray/scripts): function names and colour settings, in a repo and in a worktree, with
nothing written to either; and the co-change fallbacks that peer-review and pr-prep carry agree with it.
Run: python3 -m unittest discover evals/tests"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
REVIEW = HERE.parents[1] / "skills/review"
SCRIPT = REVIEW / "code-xray/scripts/xray.py"
FALLBACKS = [REVIEW / "peer-review/history-signals.md", REVIEW / "pr-prep/self-review.md"]
GIT_ENV = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="T",
               GIT_COMMITTER_EMAIL="t@example.invalid", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")


def fallback(doc):
    """The co-change script inside a reference file."""
    return next(b for b in re.findall(r"```python\n(.*?)```", doc.read_text(), re.S) if "cochange.py" in b)


class Repo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.repo = self.root / "r"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, check=True, capture_output=True, text=True,
                              env=GIT_ENV).stdout

    def commit(self, **files):
        for name, text in files.items():
            (self.repo / f"{name}.py").write_text(text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "c")

    def xray(self, *args, cwd=None):
        r = subprocess.run([sys.executable, "-I", SCRIPT, *args], cwd=cwd or self.repo, capture_output=True, text=True,
                           env=dict(GIT_ENV, TMPDIR=str(self.root)))
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout


class FunctionNames(Repo):
    def setUp(self):
        super().setUp()
        for i in range(4):
            self.commit(m=f"class A:\n    def one(self):\n        return 1\n\n    def two(self):\n        x = 0\n"
                          f"        y = 0\n        z = 0\n        w = 0\n        return {i}\n")

    def test_methods_are_named_and_nothing_is_written(self):
        self.assertRegex(self.xray("xray", "m.py"), r"`def two\(self\):` \| 3")
        self.assertFalse((self.repo / ".git/info/attributes").exists())
        self.assertEqual(list(self.root.glob("xray-*")), [])
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_in_a_worktree(self):
        wt = self.root / "wt"
        self.git("worktree", "add", "-q", str(wt), "-b", "side")
        self.assertIn("`def two(self):`", self.xray("xray", "m.py", cwd=wt))

    def test_colour_forced_on(self):
        self.git("config", "color.ui", "always")
        self.git("config", "color.diff", "always")
        self.assertIn("`def two(self):`", self.xray("xray", "m.py"))


class Subfolder(Repo):
    def test_run_from_a_subfolder_reads_the_whole_repo(self):
        (self.repo / "svc").mkdir()
        for i in range(4):
            (self.repo / "svc/m.py").write_text(f"def one():\n    return {i}\n")
            self.git("add", "-A")
            self.git("commit", "-q", "-m", "c")
        self.assertIn("`svc/m.py`", self.xray("hotspots", "--repo", "svc"))
        for name in ("m.py", "svc/m.py"):
            for cmd in ("xray", "trend"):
                self.assertIn("`svc/m.py`", self.xray(cmd, name, "--repo", "svc"))


class CoChangeFallbacks(Repo):
    def setUp(self):
        super().setUp()
        for i in range(25):
            self.commit(a=str(i), b=str(i), gone=str(i), **({"half": str(i)} if i % 2 else {}))
        (self.repo / "gone.py").unlink()
        self.git("commit", "-qam", "drop gone")
        self.commit(**{f"f{i}": "x" for i in range(60)}, a="mass")       # a mass commit counts for nothing
        self.git("switch", "-q", "-c", "feature")
        for i in range(12):                                              # the branch's own commits don't count
            self.commit(a=f"new {i}")

    def test_same_partners_and_degree_as_xray(self):
        self.xray("pr", "--base", "main", "--json", str(self.root / "x.json"))
        x = json.loads((self.root / "x.json").read_text())
        self.assertEqual([(c["file"], c["partner"], c["shared"], c["degree"]) for c in x["missing_cochanges"]],
                         [("a.py", "b.py", 25, 1.0)])
        for doc in FALLBACKS:
            with self.subTest(doc=doc.name):
                script = self.root / "cochange.py"
                script.write_text(fallback(doc))
                out = subprocess.run([sys.executable, "-I", script, "main"], cwd=self.repo, check=True, text=True,
                                     capture_output=True, env=GIT_ENV).stdout.splitlines()
                self.assertEqual(out[0].split()[0], str(x["meta"]["commits_in_window"]))
                self.assertEqual(out[1:], ["a.py -> b.py: 25 of 25 commits, degree 100%"])

    def test_uncommitted_edits_are_part_of_the_change(self):
        self.git("switch", "-q", "main")
        (self.repo / "a.py").write_text("uncommitted")
        for extra, want in (([], ["a.py"]), (["--head", "HEAD"], [])):
            with self.subTest(extra=extra):
                out = self.root / "x.json"
                self.xray("pr", "--base", "main", *extra, "--json", str(out))
                x = json.loads(out.read_text())
                self.assertEqual([r["file"] for r in x["changed"]], want)
                self.assertEqual([c["partner"] for c in x["missing_cochanges"]], ["b.py"] if want else [])
        self.assertEqual(self.git("status", "--porcelain"), " M a.py\n")

    def test_uncommitted_new_and_deleted_files(self):
        self.git("switch", "-q", "main")
        (self.repo / "a.py").unlink()
        (self.repo / "new.py").write_text("x = 1\n")
        self.git("add", "new.py")
        out = self.root / "x.json"
        self.xray("pr", "--base", "main", "--json", str(out))
        self.assertEqual({r["file"]: r["status"] for r in json.loads(out.read_text())["changed"]},
                         {"a.py": "D", "new.py": "A"})

    def test_same_exclusions(self):
        lists = [SCRIPT.read_text().split("EXCLUDE = ")[1]] + [fallback(d).split("SKIP = ")[1] for d in FALLBACKS]
        first, *rest = [re.findall(r'"([^"]+)"', t.split("]\n")[0]) for t in lists]
        for other in rest:
            self.assertEqual(first, other)


if __name__ == "__main__":
    unittest.main()
