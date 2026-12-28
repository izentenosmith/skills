#!/usr/bin/env python3
"""secretscan — where a diff may add a secret, as `file:line: kind`. It never prints the matched text.

    python3 -I secretscan.py --base <commit> [--repo .]    # <commit> to the work tree: commits plus uncommitted edits
    gh pr diff <n> | python3 -I secretscan.py -            # a diff on stdin

Reads added lines only. Each hit is a candidate, not a finding: a name like `token` is often harmless. The last
line says how many added lines were read, so an empty diff can't pass for a clean one. Untracked files aren't in
a git diff; they are listed on stderr as not scanned. Stdlib only, Python 3.10+, read-only.

Exit: 0 done, with or without hits · 2 usage (not a repo, unknown base, no diff on stdin).
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys

# First match wins, so the known formats come before the names.
KINDS = [
    ("private key", r"BEGIN [A-Z ]*PRIVATE KEY"),
    ("AWS access key id", r"\b(?:AKIA|ASIA)[0-9A-Z]{8,}"),
    ("GitHub token", r"\b(?:gh[pousr]_|github_pat_)\w{16,}"),
    ("Slack token", r"\bxox[abprs]-[\w-]{8,}"),
    ("GitLab token", r"\bglpat-[\w-]{16,}"),
    ("npm token", r"\bnpm_[A-Za-z0-9]{20,}"),
    ("Stripe key", r"\b(?:sk|rk|whsec)_(?:(?:live|test)_)?[A-Za-z0-9]{16,}"),
    ("Google API key", r"\bAIza[\w-]{30,}"),
    ("Anthropic or OpenAI key", r"\bsk-(?:ant|proj|svcacct)-[\w-]{16,}|\bsk-[A-Za-z0-9]{32,}"),
    ("JWT", r"\beyJ[\w-]{8,}\.eyJ[\w-]{8,}"),
    ("credentials in a URL", r"://[^/\s:@\"']+:[^/\s@\"']+@"),
    ("connection string", r"(?i)connection_?string|\bjdbc:"),
    ("password", r"(?i)passw(?:or)?d|passphrase|pwd"),
    ("API or private key", r"(?i)(?:api|private|access)[_-]?key"),
    ("secret or token", r"(?i)secret|token"),
]
KINDS = [(kind, re.compile(p)) for kind, p in KINDS]
HUNK = re.compile(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
ESCAPES = {"a": 7, "b": 8, "t": 9, "n": 10, "v": 11, "f": 12, "r": 13, '"': 34, "\\": 92}


def new_path(field):
    """The path in a `+++ ` line. git C-quotes a path with special characters, and ends one with a space in a tab."""
    field = field.rstrip("\r")
    if field.startswith('"'):
        raw = re.sub(r'\\([0-7]{3}|[abtnvfr"\\])',
                     lambda m: chr(ESCAPES[m[1]] if m[1] in ESCAPES else int(m[1], 8)),
                     field.rstrip("\t")[1:-1].encode().decode("latin-1"))
        field = raw.encode("latin-1", "replace").decode(errors="replace")
        field = re.sub(r"[\x00-\x1f]", "?", field)      # keep a hit on one line
    else:
        field = field.removesuffix("\t")
    return field.removeprefix("b/")


def scan(diff):
    """([(file, line, kind)], added lines read). The hunk header's counts say which lines are content, so an added
    line that itself starts with `++ ` is never taken for a file header."""
    hits, added, path, old, new, line = [], 0, None, 0, 0, 0
    for text in diff.split("\n"):
        if old > 0 or new > 0:
            if text.startswith("+"):
                added += 1
                kind = next((k for k, p in KINDS if p.search(text, 1)), None)
                if kind:
                    hits.append((path, line, kind))
                line, new = line + 1, new - 1
            elif text.startswith("-"):
                old -= 1
            elif not text.startswith("\\"):             # context; `\ No newline at end of file` counts for neither
                line, old, new = line + 1, old - 1, new - 1
        elif text.startswith("+++ "):
            path = new_path(text[4:])
        elif m := HUNK.match(text):
            old, line, new = int(m[1] or 1), int(m[2]), int(m[3] or 1)
    return hits, added


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True)
    if r.returncode:
        raise Usage(f"git {args[0]}: {r.stderr.decode(errors='replace').strip()[:300]}")
    return r.stdout.decode(errors="replace")


class Usage(Exception):
    pass


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("diff", nargs="?", choices=["-"], help="read a unified diff from stdin")
    ap.add_argument("--base", help="commit to diff the work tree against, usually the merge-base")
    ap.add_argument("--repo", default=".")
    a = ap.parse_args(argv)
    if bool(a.diff) == bool(a.base):
        ap.error("give --base <commit>, or - to read a diff from stdin")
    try:
        if a.base:
            top = git(a.repo, "rev-parse", "--show-toplevel").removesuffix("\n")
            base = git(top, "rev-parse", "--verify", "--end-of-options", f"{a.base}^{{commit}}").strip()
            diff = git(top, "diff", "-U0", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames",
                       "--src-prefix=a/", "--dst-prefix=b/", base, "--")
            for f in filter(None, git(top, "ls-files", "-z", "--others", "--exclude-standard").split("\0")):
                print(f"not scanned (untracked): {f!r}", file=sys.stderr)
        else:
            diff = sys.stdin.buffer.read().decode(errors="replace")
            if not diff.strip():
                raise Usage("no diff on stdin")
    except Usage as e:
        print(f"secretscan: {e}", file=sys.stderr)
        return 2
    hits, added = scan(diff)
    for path, line, kind in hits:
        print(f"{path}:{line}: {kind}")
    print(f"{len(hits)} candidate(s) in {added} added line(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
