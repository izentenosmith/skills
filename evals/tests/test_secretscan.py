"""secretscan.py (skills/review/peer-review/scripts): it reports file, line and kind and never the value, on real
git diffs with the awkward cases: odd paths, deleted files, `++` lines, CRLF, user diff settings.
Run: python3 -m unittest discover evals/tests"""
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
SCRIPT = HERE.parents[1] / "skills/review/peer-review/scripts/secretscan.py"
GIT_ENV = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="T",
               GIT_COMMITTER_EMAIL="t@example.invalid", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
VALUE = "hunter2VALUE"


class SecretScan(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = pathlib.Path(tmp.name)
        self.git("init", "-q", "-b", "main")
        self.write("app.py", "a = 1\nb = 2\nc = 3\n")
        self.write("old.env", f"password={VALUE}\n")
        self.commit()
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo, *args], check=True, capture_output=True, text=True,
                              env=GIT_ENV).stdout

    def write(self, rel, text):
        p = self.repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode())

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "c")

    def run_scan(self, *args, stdin=None):
        r = subprocess.run([sys.executable, "-I", SCRIPT, *args], input=stdin, capture_output=True, text=True,
                           env=GIT_ENV)
        self.assertNotIn(VALUE, r.stdout + r.stderr)
        return r

    def scan(self):
        r = self.run_scan("--repo", str(self.repo), "--base", self.base)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def test_line_numbers_and_kinds(self):
        self.write("app.py", f"a = 1\nb = 2\nDB_PASSWORD = '{VALUE}'\nc = 3\nurl = 'postgres://u:{VALUE}@h/d'\n")
        self.commit()
        self.assertEqual(self.scan(), ["app.py:3: password", "app.py:5: credentials in a URL",
                                       "2 candidate(s) in 2 added line(s)"])

    def test_vendor_token_formats_without_a_telling_name(self):
        # Built at run time, so this file holds nothing a secret scanner would stop a push for.
        body = VALUE + "x" * 30
        lines = {"Stripe key": "sk_" + "live_" + body, "Google API key": "AI" + "za" + body[:35],
                 "Anthropic or OpenAI key": "sk-" + "ant-" + body, "npm token": "np" + "m_" + body,
                 "GitLab token": "gl" + "pat-" + body, "JWT": "ey" + "J" + body + ".ey" + "J" + body + ".x"}
        self.write("app.py", "a = 1\nb = 2\nc = 3\n" + "".join(f"x = '{v}'\n" for v in lines.values()))
        self.commit()
        self.assertEqual(self.scan()[:-1], [f"app.py:{i}: {k}" for i, k in enumerate(lines, 4)])

    def test_ordinary_code_is_not_a_vendor_token(self):
        self.write("app.py", "a = 1\nb = 2\nc = 3\ntask-force = 'risk-assessment-of-the-whole-estate'\n")
        self.commit()
        self.assertEqual(self.scan(), ["0 candidate(s) in 1 added line(s)"])

    def test_odd_paths(self):
        for name in ("a dir/x.yml", 'qu"ote.yml', "tab\there.yml", "ñandú.yml"):
            self.write(name, f"token: {VALUE}\n")
        self.commit()
        want = {"a dir/x.yml:1: secret or token", 'qu"ote.yml:1: secret or token', "tab?here.yml:1: secret or token",
                "ñandú.yml:1: secret or token"}
        self.assertEqual({ln for ln in self.scan() if ": secret" in ln}, want)

    def test_deleted_file_and_removed_line_are_not_hits(self):
        (self.repo / "old.env").unlink()
        self.commit()
        self.assertEqual(self.scan(), ["0 candidate(s) in 0 added line(s)"])

    def test_added_line_that_looks_like_a_header(self):
        self.write("app.py", f"a = 1\nb = 2\nc = 3\n++ b/fake.py\n-- x\n++ token = {VALUE}\n")
        self.commit()
        self.assertEqual(self.scan()[0], "app.py:6: secret or token")

    def test_crlf_and_no_final_newline(self):
        self.write("win.ini", f"[db]\r\nuser=x\r\npassword={VALUE}")
        self.commit()
        self.assertEqual(self.scan()[0], "win.ini:3: password")

    def test_uncommitted_edit_is_scanned_and_untracked_is_named(self):
        self.write("app.py", f"a = 1\napi_key = '{VALUE}'\nb = 2\nc = 3\n")
        self.write("new.env", f"password={VALUE}\n")
        r = self.run_scan("--repo", str(self.repo), "--base", self.base)
        self.assertIn("app.py:2: API or private key", r.stdout)
        self.assertIn("new.env", r.stderr)

    def test_user_diff_settings_do_not_break_it(self):
        self.write("app.py", f"token = '{VALUE}'\n")
        self.commit()
        for key, value in (("color.ui", "always"), ("diff.noprefix", "true"), ("diff.external", "false")):
            self.git("config", key, value)
        self.assertEqual(self.scan()[0], "app.py:1: secret or token")

    def test_stdin_with_context_lines(self):
        self.write("app.py", f"a = 1\nb = 2\nsecret = '{VALUE}'\nc = 3\n")
        self.commit()
        r = self.run_scan("-", stdin=self.git("diff", self.base, "HEAD"))
        self.assertEqual(r.stdout.splitlines()[0], "app.py:3: secret or token")

    def test_usage_errors(self):
        self.assertEqual(self.run_scan("--repo", str(self.repo), "--base", "nope").returncode, 2)
        self.assertEqual(self.run_scan("--base", "").returncode, 2)
        self.assertEqual(self.run_scan("-", stdin="").returncode, 2)


if __name__ == "__main__":
    unittest.main()
