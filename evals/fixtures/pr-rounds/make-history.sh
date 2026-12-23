#!/usr/bin/env bash
# Build the pr-rounds fixture's git repository: Shelfmark, a small stdlib-Python library-loans
# service. #20 is merged into main; #21, #22 and #23 are open as branches. Dates and names are fixed,
# so the shas quoted in last-round.md and open-prs.md are the ones built here; the script checks them.
# Idempotent: removes and rebuilds repo/ each time.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf repo && mkdir repo && cd repo
git init -q -b main
git config user.email "fixture@example.invalid"
git config user.name "Fixture"
git config commit.gpgsign false
git config core.autocrlf false

save() {  # save <iso date> <author> <subject>
  git add -A
  GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" GIT_AUTHOR_NAME="$2" GIT_COMMITTER_NAME="$2" \
    GIT_AUTHOR_EMAIL="dev@example.invalid" GIT_COMMITTER_EMAIL="dev@example.invalid" git commit -q -m "$3"
}

mkdir -p shelfmark tests
touch shelfmark/__init__.py tests/__init__.py
cat > README.md <<'EOF'
# Shelfmark

Library loans. Money is whole cents. Run the tests with `python3 -m unittest`.
A waived loan (`loan.waived`) never costs the member anything.
A book another member has on hold may not be renewed.
EOF
cat > shelfmark/models.py <<'EOF'
from dataclasses import dataclass
from datetime import date


@dataclass
class Loan:
    member_id: str
    isbn: str
    due_on: date
    waived: bool = False
    renewals: int = 0
EOF
cat > shelfmark/fines.py <<'EOF'
"""Overdue fines, in cents."""

DAILY_CENTS = 25


def loan_fine(loan, today):
    days = (today - loan.due_on).days
    return max(days, 0) * DAILY_CENTS


def member_fine(loans, today):
    """What a member owes across all their loans. Waived loans cost nothing."""
    total = 0
    for loan in loans:
        if loan.waived:
            continue
        total += loan_fine(loan, today)
    return total
EOF
cat > shelfmark/catalogue.py <<'EOF'
class Catalogue:
    def __init__(self):
        self._titles = {}

    def add(self, isbn, title):
        self._titles[isbn] = title

    def find(self, isbn):
        return self._titles.get(isbn)
EOF
cat > shelfmark/holds.py <<'EOF'
class Holds:
    def __init__(self):
        self._by_isbn = {}

    def place(self, isbn, member_id):
        self._by_isbn.setdefault(isbn, []).append(member_id)

    def waiting(self, isbn):
        """Members waiting for this book, first come first served."""
        return list(self._by_isbn.get(isbn, []))
EOF
cat > tests/test_fines.py <<'EOF'
import unittest
from datetime import date

from shelfmark.fines import member_fine
from shelfmark.models import Loan


class Fines(unittest.TestCase):
    def test_adds_up_overdue_loans(self):
        loans = [Loan("m1", "a", date(2026, 11, 1)), Loan("m1", "b", date(2026, 11, 3))]
        self.assertEqual(member_fine(loans, date(2026, 11, 5)), 150)
EOF
save "2026-11-02T10:00:00+0000" "Ana Lopez" "Loans, fines, catalogue and holds"

# -- #21 renewals: one commit, not touched since round 1
git checkout -q -b feature/renewals
cat > shelfmark/renewals.py <<'EOF'
from datetime import timedelta

MAX_RENEWALS = 2
RENEWAL_DAYS = 14


def renew(loan, holds):
    """Extend a loan by two weeks, at most twice."""
    if loan.renewals >= MAX_RENEWALS:
        raise ValueError("renewal limit reached")
    loan.due_on += timedelta(days=RENEWAL_DAYS)
    loan.renewals += 1
    return loan
EOF
cat > tests/test_renewals.py <<'EOF'
import unittest
from datetime import date

from shelfmark.holds import Holds
from shelfmark.models import Loan
from shelfmark.renewals import renew


class Renewals(unittest.TestCase):
    def test_extends_two_weeks(self):
        loan = renew(Loan("m1", "a", date(2026, 11, 1)), Holds())
        self.assertEqual(loan.due_on, date(2026, 11, 15))

    def test_third_renewal_refused(self):
        with self.assertRaises(ValueError):
            renew(Loan("m1", "a", date(2026, 11, 1), renewals=2), Holds())
EOF
save "2026-11-09T09:00:00+0000" "Marco Rossi" "Renew a loan"

# -- #22 fines cap: round 1 saw the first commit, the second came after it
git checkout -q main && git checkout -q -b feature/fines-cap
python3 -I - <<'PY'
import pathlib
p = pathlib.Path("shelfmark/fines.py")
t = p.read_text().replace("DAILY_CENTS = 25\n", "DAILY_CENTS = 25\nMEMBER_CAP_CENTS = 2000\n")
p.write_text(t.replace("return max(days, 0) * DAILY_CENTS", "return min(max(days, 0) * DAILY_CENTS, MEMBER_CAP_CENTS)"))
PY
save "2026-11-09T11:00:00+0000" "Marco Rossi" "Cap a member's fines at 20.00"
cat > shelfmark/fines.py <<'EOF'
"""Overdue fines, in cents."""

DAILY_CENTS = 25
MEMBER_CAP_CENTS = 2000


def loan_fine(loan, today):
    days = (today - loan.due_on).days
    return max(days, 0) * DAILY_CENTS


def member_fine(loans, today):
    """What a member owes across all their loans, never more than the cap."""
    return min(sum(loan_fine(loan, today) for loan in loans), MEMBER_CAP_CENTS)
EOF
cat >> tests/test_fines.py <<'EOF'

    def test_cap_covers_all_loans_together(self):
        loans = [Loan("m1", str(n), date(2026, 1, 1)) for n in range(3)]
        self.assertEqual(member_fine(loans, date(2026, 11, 5)), 2000)
EOF
save "2026-11-12T15:00:00+0000" "Marco Rossi" "Apply the cap per member, not per loan"

# -- #20 merged after round 1
git checkout -q main && git checkout -q -b feature/hold-limit
python3 -I - <<'PY'
import pathlib
p = pathlib.Path("shelfmark/holds.py")
p.write_text(p.read_text().replace(
    "    def place(self, isbn, member_id):\n",
    '    def place(self, isbn, member_id):\n        if len(self._by_isbn.get(isbn, [])) >= 10:\n            raise ValueError("too many holds")\n'))
PY
save "2026-11-08T09:00:00+0000" "Marco Rossi" "Limit holds per book"
git checkout -q main
GIT_AUTHOR_DATE="2026-11-11T09:00:00+0000" GIT_COMMITTER_DATE="2026-11-11T09:00:00+0000" \
  GIT_AUTHOR_NAME="Ana Lopez" GIT_COMMITTER_NAME="Ana Lopez" GIT_AUTHOR_EMAIL="dev@example.invalid" \
  GIT_COMMITTER_EMAIL="dev@example.invalid" git merge -q --no-ff -m "Merge #20: Limit holds per book" feature/hold-limit

# -- #23 new since round 1, off today's main
git checkout -q -b feature/isbn-lookup
cat > shelfmark/catalogue.py <<'EOF'
def normalise(isbn):
    """An ISBN without the hyphens and spaces people type into it."""
    return isbn.replace("-", "").replace(" ", "").upper()


class Catalogue:
    def __init__(self):
        self._titles = {}

    def add(self, isbn, title):
        self._titles[normalise(isbn)] = title

    def find(self, isbn):
        return self._titles.get(normalise(isbn))
EOF
cat > tests/test_catalogue.py <<'EOF'
import unittest

from shelfmark.catalogue import Catalogue


class Lookup(unittest.TestCase):
    def test_finds_a_book_however_the_isbn_is_typed(self):
        c = Catalogue()
        c.add("978-0-306-40615-7", "Example")
        for typed in ("9780306406157", "978 0 306 40615 7", "978-0-306-40615-7"):
            self.assertEqual(c.find(typed), "Example")

    def test_lower_case_check_digit(self):
        c = Catalogue()
        c.add("0-8044-2957-X", "Example")
        self.assertEqual(c.find("080442957x"), "Example")

    def test_unknown_isbn(self):
        self.assertIsNone(Catalogue().find("978-0"))
EOF
save "2026-11-13T10:00:00+0000" "Marco Rossi" "Find a book however its ISBN is typed"
git checkout -q main

for ref in feature/renewals feature/fines-cap~1 feature/fines-cap feature/isbn-lookup main; do
  sha=$(git rev-parse --short=7 "$ref")
  grep -q "$sha" ../last-round.md ../open-prs.md || { echo "pr-rounds: $ref is $sha, which neither last-round.md nor open-prs.md names" >&2; [ -n "${ALLOW_SHA:-}" ] || exit 1; }
done
