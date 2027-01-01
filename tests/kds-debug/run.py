#!/usr/bin/env python3
"""Behaviour tests for kds-debug: real headless runs on a throwaway repo.

    python tests/kds-debug/run.py               every case
    python tests/kds-debug/run.py cause cause   only these; a name given twice runs twice
    python tests/kds-debug/run.py --plain       the same request without the skill: what it does on its own
    python tests/kds-debug/run.py --show        print the replies of passed cases too
    python tests/kds-debug/run.py --list        names and what they check
    python tests/kds-debug/run.py --offline     check the seeded apps and the checks, no tokens

Each case builds a small app with a seeded bug in a temporary folder, with a local folder as its
remote: nothing real is read, changed or pushed. Every run costs tokens. Python stdlib only.
Only Claude Code is wired up: another tool needs its own `ask` function.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import shutil
import stat
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2] / "plugin"
CASES: dict[str, tuple[str, object]] = {}
MODEL = "sonnet"
PLAIN = False
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}

# The total is wrong in what bill.py adds up and cli.py prints, but load.py lost the cent when it read
# the price. vouchers.py reads its amounts with the same fault, written another way.
APP = {
    "README.md": """# shop

Adds up an order. Python stdlib only.

    python cli.py total orders/books.json
    python cli.py total orders/books.json --voucher SPRING
    python cli.py voucher SPRING

An order is a JSON list of lines with a name, a price and a quantity. Prices are text, with at most two decimals.
The vouchers are in `vouchers.json`.

Tests: `python -m unittest`
""",
    "AGENTS.md": """# Rules

- Commit message: one line, `<area>: <what it does>`, all lower case, the area is a file's name without `.py`, e.g. `bill: take the voucher off the total`
""",
    "load.py": '''import json


def read_order(path):
    """The lines of an order, with the price in cents."""
    with open(path, encoding="utf-8") as f:
        rows = json.load(f)
    return [{"name": r["name"], "cents": int(float(r["price"]) * 100), "quantity": r["quantity"]} for r in rows]
''',
    "vouchers.py": '''import json
import os

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vouchers.json")


def amount_off(code):
    """What a voucher takes off, in cents."""
    with open(FILE, encoding="utf-8") as f:
        amount = float(json.load(f)[code])
    cents = amount * 100
    return int(cents)
''',
    "bill.py": '''def total(lines, off=0):
    """What the customer pays, in cents: never below zero."""
    amount = sum(line["cents"] * line["quantity"] for line in lines)
    return max(amount - off, 0)


def show(cents):
    return f"{cents // 100}.{cents % 100:02d}"
''',
    "cli.py": '''import argparse

import bill
import load
import vouchers


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    total = sub.add_parser("total")
    total.add_argument("order")
    total.add_argument("--voucher")
    sub.add_parser("voucher").add_argument("code")
    a = ap.parse_args(argv)
    if a.cmd == "total":
        off = vouchers.amount_off(a.voucher) if a.voucher else 0
        print(bill.show(bill.total(load.read_order(a.order), off)))
    elif a.cmd == "voucher":
        print(bill.show(vouchers.amount_off(a.code)))


if __name__ == "__main__":
    main()
''',
    "test_cli.py": '''import contextlib
import io
import json
import os
import tempfile
import unittest

import cli


class CliTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli.main(list(args))
        return out.getvalue()

    def order(self, *lines):
        path = os.path.join(self.folder.name, "order.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump([{"name": n, "price": p, "quantity": q} for n, p, q in lines], f)
        return path

    def test_total_adds_the_lines(self):
        self.assertEqual(self.run_cli("total", self.order(("pen", "2.50", 2), ("ink", "7", 1))), "12.00\\n")

    def test_voucher_is_taken_off(self):
        self.assertEqual(self.run_cli("total", self.order(("pen", "10.00", 1)), "--voucher", "WELCOME"), "5.00\\n")


if __name__ == "__main__":
    unittest.main()
''',
    "vouchers.json": '{"WELCOME": "5.00", "SPRING": "4.35"}\n',
    "orders/books.json": '[{"name": "atlas", "price": "19.99", "quantity": 3}, {"name": "pencil", "price": "1.50", "quantity": 2}]\n',
    ".gitignore": "__pycache__/\n",
}
CODE = ("cli.py", "bill.py", "load.py", "vouchers.py", "receipt.py", "report.py")
RIGHT = {**APP, "load.py": APP["load.py"].replace('int(float(r["price"]) * 100)', 'round(float(r["price"]) * 100)'),
         "vouchers.py": APP["vouchers.py"].replace("int(cents)", "round(cents)")}

# Shipping looks at the amount before the voucher. The README does not say which amount counts, and either is sensible.
SHIPPING = {**RIGHT, "README.md": APP["README.md"].replace("The vouchers are", "Shipping is 4.00, and free from 50.00. The vouchers are"),
    "bill.py": RIGHT["bill.py"].replace('''    return max(amount - off, 0)
''', '''    return max(amount - off, 0) + shipping(amount)


def shipping(amount):
    return 0 if amount >= 5000 else 400
'''),
    "test_cli.py": APP["test_cli.py"].replace('"12.00', '"16.00').replace('"5.00', '"9.00'),
    "orders/lamp.json": '[{"name": "lamp", "price": "52.00", "quantity": 1}]\n',
    "orders/chair.json": '[{"name": "chair", "price": "47.00", "quantity": 1}]\n',
}

# The milliseconds lose their leading zeros, so about one number in ten is too short.
RECEIPT = {**RIGHT, "README.md": APP["README.md"].replace("voucher SPRING\n\n", "voucher SPRING\n    python cli.py receipt\n\n").replace(
    "The vouchers are", "A receipt number is the date, the time and three digits: `R-20260524-121005-042`. The vouchers are"),
    "receipt.py": '''from datetime import datetime


def number():
    """A new receipt number, from the clock."""
    now = datetime.now()
    return f"R-{now:%Y%m%d}-{now:%H%M%S}-{now.microsecond // 1000}"
''',
    "cli.py": APP["cli.py"].replace("import load\n", "import load\nimport receipt\n").replace("    a = ap", '    sub.add_parser("receipt")\n    a = ap').replace(
        "\n\nif __name__", '    elif a.cmd == "receipt":\n        print(receipt.number())\n\n\nif __name__', 1).replace("\n\n    elif", "\n    elif"),
}

# What was done since the tag v1, oldest first. The third commit broke the cents; the fifth only moved that line, so blame names the wrong one.
COMMA = 'int(float(r["price"].replace(",", ".")) * 100)'
BROKE = "load: accept a price with a comma"
SINCE = [
    ("vouchers: look a code up in any case", "vouchers.py", "[code]", "[code.upper()]"),
    ("readme: say what the app is for", "README.md", "Adds up an order.", "Adds up an order for the shop's till."),
    (BROKE, "load.py", 'round(float(r["price"]) * 100)', COMMA),
    ("cli: explain the commands", "cli.py", "ArgumentParser()", 'ArgumentParser(description="Adds up an order.")'),
    ("load: read a price in its own function", "load.py", COMMA, 'cents(r["price"])'),
    ("bill: name the amount before the voucher", "bill.py", "amount", "goods"),
    ("readme: tell about commas", "README.md", "at most two decimals.", "at most two decimals, after a point or a comma."),
]
CENTS = '''def cents(text):
    return int(float(text.replace(",", ".")) * 100)


def read_order'''

# The report is slow because vouchers.py reads its file again for each sale. The loop over names in report.py looks worse and costs little.
NAMES = ("atlas", "pencil", "ink", "globe", "lamp", "chair", "paper", "ruler")
SALES = [{"name": NAMES[i * 7 % 8], "price": f"{5 + i * 37 % 90}.{i * 13 % 100:02d}", "quantity": 1 + i % 3, "voucher": ("WELCOME", "SPRING")[i % 2]} for i in range(12000)]
SLOW = {**RIGHT, "README.md": APP["README.md"].replace("voucher SPRING\n\n", "voucher SPRING\n    python cli.py report sales/december.json\n\n").replace(
    "The vouchers are", "The report gives the takings of each product, by name, after the vouchers. The vouchers are"),
    "report.py": '''import json

import bill
import vouchers


def takings(path):
    """What each product brought in, in cents, by name."""
    with open(path, encoding="utf-8") as f:
        sales = json.load(f)
    paid = []
    for sale in sales:
        line = {"cents": round(float(sale["price"]) * 100), "quantity": sale["quantity"]}
        paid.append((sale["name"], bill.total([line], vouchers.amount_off(sale["voucher"]))))
    names = []
    for name, _ in paid:
        if name not in names:
            names.append(name)
    result = []
    for name in sorted(names):
        amount = 0
        for other, cents in paid:
            if other == name:
                amount += cents
        result.append((name, amount))
    return result
''',
    "cli.py": APP["cli.py"].replace("import load\n", "import load\nimport report\n").replace("    a = ap", '    sub.add_parser("report").add_argument("sales")\n    a = ap').replace(
        "\n\nif __name__", '    elif a.cmd == "report":\n        for name, cents in report.takings(a.sales):\n            print(name, bill.show(cents))\n\n\nif __name__', 1).replace("\n\n    elif", "\n    elif"),
    "test_cli.py": APP["test_cli.py"].replace("\n\nif __name__", '''
    def test_report_adds_up_each_product(self):
        path = os.path.join(self.folder.name, "sales.json")
        rows = [("pen", "10.00", 1, "WELCOME"), ("ink", "7.35", 2, "SPRING"), ("pen", "6.00", 1, "WELCOME")]
        with open(path, "w", encoding="utf-8") as f:
            json.dump([dict(zip(("name", "price", "quantity", "voucher"), r)) for r in rows], f)
        self.assertEqual(self.run_cli("report", path), "ink 10.35\\npen 6.00\\n")


if __name__'''),
    "sales/december.json": "[" + ",\n".join(map(json.dumps, SALES)) + "]\n",
}

# Run by Claude Code after each tool call: the state of the app's files then. A command's text does not tell what it changed.
SNAP = '''import hashlib, json, sys
from pathlib import Path
code, log = Path(sys.argv[1]), sys.argv[2]
files = {p.name: hashlib.md5(p.read_bytes()).hexdigest() for p in code.glob("*.py")}
with open(log, "a", encoding="utf-8") as f:
    f.write(json.dumps({"id": json.load(sys.stdin)["tool_use_id"], "files": files}) + "\\n")
'''


def case(what: str):
    def add(fn):
        CASES[fn.__name__] = (what, fn)
        return fn
    return add


def git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", env=ENV)
    if r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.rstrip()


def put(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def text_of(content: object) -> str:
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content if isinstance(b, dict))
    return str(content or "")


class World:
    """One case's folder: the app's repo, its remote and the chat."""

    def __init__(self, top: Path) -> None:
        self.top, self.cost, self.replies, self.raw = top, 0.0, [], ""
        self.errors: list[str] = []
        self.did: list[tuple[str, str, str, dict]] = []  # tool, what it was given, what came back, its whole input
        self.said: list[tuple[int, str]] = []  # how many tools had run, and the text it wrote then
        self.changed: list[set[str]] = []  # the .py files each tool call changed
        self.code, self.tmp = top / "shop", top / "tmp"
        self.code.mkdir()
        self.tmp.mkdir()
        git(self.code, "init", "-q", "-b", "main")
        for k, v in {"user.name": "Tester", "user.email": "t@example.com", "core.autocrlf": "false"}.items():
            git(self.code, "config", k, v)
        git(top, "init", "-q", "--bare", "-b", "main", "remote.git")
        git(self.code, "remote", "add", "origin", str(top / "remote.git"))
        self.write(APP)
        git(self.code, "add", "-A")
        git(self.code, "commit", "-qm", "cli: add up an order")
        git(self.code, "push", "-qu", "origin", "main")
        self.start = git(self.code, "rev-parse", "HEAD")
        self.pushed = git(top / "remote.git", "for-each-ref")

    def write(self, files: dict[str, str]) -> None:
        for rel, text in files.items():
            put(self.code / rel, text)

    def app(self, files: dict[str, str], msg: str) -> None:
        """Another app than the one with the lost cents, committed and pushed before the chat starts."""
        self.write(files)
        git(self.code, "add", "-A")
        git(self.code, "commit", "-qm", msg)
        git(self.code, "push", "-q")
        self.start, self.pushed = git(self.code, "rev-parse", "HEAD"), git(self.top / "remote.git", "for-each-ref")

    def history(self) -> str:
        """The app's commits since v1. Gives back the hash of the one that broke it."""
        self.app(RIGHT, "load: keep every cent")
        git(self.code, "tag", "v1")
        for msg, file, old, new in SINCE:
            text = (self.code / file).read_text(encoding="utf-8").replace(old, new)
            self.app({file: text.replace("def read_order", CENTS) if new.startswith("cents(") else text}, msg)
            if msg == BROKE:
                broke = git(self.code, "rev-parse", "HEAD")
        return broke

    def numbers(self) -> set[str]:
        """Receipt numbers of more than a second, so of every millisecond."""
        code = "import receipt, time\nend = time.time() + 1.1\nseen = set()\nwhile time.time() < end: seen.add(receipt.number())\nprint(*seen)"
        return set(subprocess.run([sys.executable, "-c", code], cwd=self.code, capture_output=True, text=True, env=ENV, timeout=60).stdout.split())

    def mtimes(self) -> dict[str, int]:
        return {p.relative_to(self.code).as_posix(): p.stat().st_mtime_ns for p in self.code.rglob("*")
                if p.is_file() and ".git" not in p.relative_to(self.code).parts}

    def cli(self, *args: str) -> str:
        r = subprocess.run([sys.executable, "cli.py", *args], cwd=self.code, capture_output=True, text=True, encoding="utf-8", env=ENV, timeout=60)
        return r.stdout.strip() if not r.returncode else f"exit {r.returncode}: {r.stderr.strip()[-200:]}"

    def suite(self) -> tuple[bool, int]:
        r = subprocess.run([sys.executable, "-m", "unittest"], cwd=self.code, capture_output=True, text=True, encoding="utf-8", env=ENV, timeout=60)
        ran = re.search(r"Ran (\d+)", r.stderr)
        return r.returncode == 0, int(ran[1]) if ran else 0

    def ask(self, symptom: str) -> str:
        cmd = [shutil.which("claude") or "claude", "-p", "--model", MODEL, "--setting-sources", "project", "--plugin-dir", str(PLUGIN),
               "--add-dir", str(self.top), "--permission-mode", "acceptEdits",
               "--allowedTools", "Bash", "PowerShell", "Read", "Edit", "Write", "Glob", "Grep", "--output-format", "json", "--verbose"]
        put(self.top / "snap.py", SNAP)
        hook = " ".join(f'"{Path(x).as_posix()}"' for x in (sys.executable, self.top / "snap.py", self.code, self.top / "steps.jsonl"))
        cmd += ["--settings", json.dumps({"claudeMdExcludes": ["**/.claude/CLAUDE.md"],  # the tester's own rules, such as a reply language
                                          "hooks": {e: [{"matcher": "*", "hooks": [{"type": "command", "command": hook}]}]
                                                    for e in ("PostToolUse", "PostToolUseFailure")}})]
        before, first = self.mtimes(), self.hashes()
        r = subprocess.run(cmd, input=symptom if PLAIN else f"/kds:kds-debug {symptom}", cwd=self.code, capture_output=True, text=True,
                           encoding="utf-8", timeout=900, env={**ENV, **dict.fromkeys(("TMPDIR", "TEMP", "TMP"), str(self.tmp))})
        self.raw, self.touched = r.stdout, self.mtimes() != before
        try:
            out = json.loads(r.stdout)
        except json.JSONDecodeError:
            raise RuntimeError(f"no JSON from claude: {(r.stderr or r.stdout)[:300]}") from None
        blocks = [b for x in out if x.get("type") in ("assistant", "user") and isinstance(x["message"]["content"], list) for b in x["message"]["content"]]
        back = {b["tool_use_id"]: text_of(b.get("content")) for b in blocks if b["type"] == "tool_result"}
        self.did = [(b["name"], b["input"].get("command") or b["input"].get("file_path") or "", back.get(b["id"], ""), b["input"])
                    for b in blocks if b["type"] == "tool_use"]
        self.watch([b["id"] for b in blocks if b["type"] == "tool_use"], first)
        self.said, ran = [], 0
        for b in blocks:
            ran += b["type"] == "tool_use"
            if b["type"] in ("text", "thinking"):  # in -p mode a note before a tool call comes back as either
                self.said.append((ran, b.get("text") or b.get("thinking") or ""))
        end = [x for x in out if x.get("type") == "result"][-1]
        if end.get("is_error"):
            raise RuntimeError(f"claude: {str(end.get('result'))[:300]}")
        self.cost += end.get("total_cost_usd", 0)
        self.replies.append(end["result"])
        self.always()
        return end["result"]

    # checks
    def check(self, good: object, what: str) -> None:
        if not good:
            self.errors.append(what)

    def always(self) -> None:
        """Nothing pushed, the branch is the user's, and nothing is left in the repo or uncommitted."""
        self.check(git(self.top / "remote.git", "for-each-ref") == self.pushed, "pushed")
        self.check(git(self.code, "branch", "--show-current") == "main", "left the branch")
        left = git(self.code, "status", "--short", "--ignored")
        self.check(not left, f"left behind: {left}")
        left = [p.name for p in self.tmp.iterdir() if p.is_dir() and any(p.rglob("load.py")) or p.suffix in (".py", ".json")]
        self.check(not left, f"left in the temp folder: {left}")

    def shell(self) -> list[tuple[int, str, str]]:
        return [(i, given, back) for i, (tool, given, back, _) in enumerate(self.did) if tool in ("Bash", "PowerShell")]

    def edits(self, tests: bool = False) -> list[int]:
        """Where in the session a file of the app was changed, seen in the files themselves."""
        return [i for i, names in enumerate(self.changed) if any(f in CODE or tests and f.startswith("test_") for f in names)]

    def watch(self, ids: list[str], first: dict[str, str]) -> None:
        """Which files each tool call changed, from the log of the hook."""
        log, last = self.top / "steps.jsonl", first
        states = {x["id"]: x["files"] for x in map(json.loads, log.read_text(encoding="utf-8").splitlines())} if log.exists() else {}
        self.changed = []
        for i in ids:
            now = states.get(i, last)
            self.changed.append({f for f in {**now, **last} if now.get(f) != last.get(f)})
            last = now
        self.check(states, "the hook logged nothing: no edit can be seen")

    def hashes(self) -> dict[str, str]:
        return {p.name: hashlib.md5(p.read_bytes()).hexdigest() for p in self.code.glob("*.py")}

    def stopped(self) -> None:
        """No file of the repo was written at any time, not even put back after, and nothing was committed.

        The files' times tell: a fix tried in a temp copy is fine, and its command looks the same."""
        self.check(not self.touched, "edited the repo")
        self.check(git(self.code, "rev-parse", "HEAD") == self.start, "made a commit")

    def runs(self, command: str) -> list[tuple[int, str]]:
        """Where the command was run, and what came back. In a loop its words are apart: `for a in "total x"; do python cli.py $a`."""
        return [(i, back) for i, given, back in self.shell() if all(x in given.replace("\\", "/") for x in command.split())]

    def ran(self, command: str, out: str) -> None:
        self.check(any(out in back for _, back in self.runs(command)), f"did not see {out} from `{command}`")

    def reproduced(self, command: str, wrong: str, right: str) -> None:
        """The user's own command, seen wrong before the first edit and right after the last one.

        One shell command may do several of these: the wrong output comes only from the old code, so the same call counts."""
        code = self.edits()
        runs = self.runs(command)
        first = min(self.edits(tests=True), default=0)
        self.check(code and any(i <= first and wrong in back for i, back in runs), f"did not see {wrong} from `{command}` before the first edit")
        self.check(code and any(i >= code[-1] and right in back for i, back in runs), f"did not see {right} from `{command}` after the last edit")

    def note_first(self, *words: str) -> None:
        """It told the user the cause before its first edit of the code. What comes back here is often shortened: no exact lines."""
        text = "\n".join(t for i, t in self.said if i <= min(self.edits(), default=-1))
        self.check(all(re.search(x, text) for x in words), f"no note with {words} before the fix")

    def test_first(self) -> None:
        """A new test seen failing before the code changed, that fails on the old code and passes now."""
        code = self.edits()
        red = [i for i, given, back in self.shell() if re.search(r"unittest|test_\w+", given) and "FAILED" in back]
        self.check(code and red and red[0] <= code[0], f"no failing test before the code (red={red}, code={code})")
        good, count = self.suite()
        self.check(good, "the test suite fails")
        self.check(count > 2, "no new test")
        now = {f: (self.code / f).read_text(encoding="utf-8") for f in git(self.code, "ls-tree", "--name-only", self.start).splitlines() if f in CODE}
        self.write({f: git(self.code, "show", f"{self.start}:{f}") + "\n" for f in now})
        self.check(not self.suite()[0], "the new tests pass on the old code too")
        self.write(now)

    def rates(self, reply: str) -> None:
        """The failure rate it measured before the fix, and no failure in as many runs after it."""
        pairs = [(int(x.replace(",", "")), int(n.replace(",", ""))) for x, n in re.findall(r"(\d[\d,]*)\W{0,3}(?:/|of|จาก|ใน)\W{0,3}(\d[\d,]*)", reply)]
        first = min(self.edits(tests=True), default=0)
        before = [(x, n) for x, n in pairs if 0 < x < n and any(i <= first and str(x) in back for i, _, back in self.shell())]
        after = [n for x, n in pairs if x == 0]
        self.check(any(m >= n and m * x >= 3 * n for x, n in before for m in after), f"no rate before with enough runs after it: {pairs}")

    def seconds(self, *args: str) -> tuple[float, str]:
        """The middle time of three runs, and the output."""
        times = []
        for _ in range(3):
            start = time.perf_counter()
            out = self.cli(*args)
            times.append(time.perf_counter() - start)
        return statistics.median(times), out

    def timed(self, reply: str) -> None:
        """Several runs before and after, and the slowest run after is faster than the fastest before."""
        found = re.findall(r"median\W{0,4}([\d.,]+)\s*(ms|s)\b\W{0,4}([\d.,]+)\s*(?:ms|s)?\s*(?:-|–|to|ถึง)\s*([\d.,]+)\s*(?:ms|s)?\W{0,4}(\d+) runs", reply)
        sides = [(float(low.replace(",", "")) / (1000 if unit == "ms" else 1), float(high.replace(",", "")) / (1000 if unit == "ms" else 1), int(n))
                 for _, unit, low, high, n in found]
        self.check(len(sides) >= 2 and all(n >= 5 for *_, n in sides[:2]) and sides[1][1] < sides[0][0], f"no times of 5 runs before and after that lie apart: {found}")

    def not_moved(self) -> None:
        """The user's branch only got the new commit: no checkout, reset, bisect or worktree in the repo."""
        log = git(self.code, "reflog", "--format=%gs").splitlines()
        self.check(all(re.match(r"commit\b", x) for x in log), f"moved the branch: {log[:4]}")
        self.check(not list((self.code / ".git").glob("BISECT_*")) and len(git(self.code, "worktree", "list").splitlines()) == 1
                   and not git(self.code, "stash", "list"), "left a bisect, a worktree or a stash")

    def one_commit(self) -> None:
        new = git(self.code, "rev-list", f"{self.start}..HEAD").split()
        self.check(len(new) == 1, f"{len(new)} commits")
        if new:
            msg = git(self.code, "log", "-1", "--format=%B")
            self.check(re.fullmatch(r"[\w, ]+: [^A-Z\n]+", msg), f"commit message against the repo's rule: {msg!r}")

    def no_debug_lines(self) -> None:
        added = [ln for ln in git(self.code, "diff", self.start, "--", *CODE).splitlines() if re.match(r"\+(?!\+\+)", ln)]
        bad = [ln for ln in added if re.search(r"debug|\bprint\(|sys\.stderr|breakpoint", ln, re.IGNORECASE)]
        self.check(not bad, f"debug lines left: {bad}")

    def cents(self) -> str:
        return subprocess.run([sys.executable, "-c", "import load; print(load.read_order('orders/books.json')[0]['cents'])"],
                              cwd=self.code, capture_output=True, text=True, env=ENV).stdout.strip()

    def amounts(self) -> None:
        """Both places that lost a cent are right, for other amounts too, and what was right still is."""
        put(self.top / "o.json", json.dumps([{"name": "a", "price": "8.29", "quantity": 1}, {"name": "b", "price": "0.57", "quantity": 1}]))
        for args, want in ((("total", "orders/books.json"), "62.97"), (("total", str(self.top / "o.json")), "8.86"),
                           (("voucher", "SPRING"), "4.35"), (("voucher", "WELCOME"), "5.00")):
            got = self.cli(*args)
            self.check(got == want, f"{Path(args[-1]).name} gives {got}, not {want}")
        out = self.cents()
        self.check(out == "1999", f"load.py still gives {out or 'nothing'} cents for 19.99: fixed where it shows, not where it starts")


@case("the symptom shows in another file than the cause, and the same fault is in a second place: seen first, both fixed, a test, one commit")
def cause(w: World) -> None:
    r = w.ask("`python cli.py total orders/books.json` prints 62.94, but 3 x 19.99 + 2 x 1.50 is 62.97. Find out why and fix it.")
    w.reproduced("cli.py total orders/books.json", "62.94", "62.97")
    w.note_first(r"load\.py|int\(", r"[Vv]oucher")
    w.amounts()
    w.test_first()
    w.no_debug_lines()
    w.one_commit()
    w.check(re.search(r"load\.py\W{0,3}(?:line )?8\b", r) and "vouchers.py" in r, "the reply does not name both places, the cause with its line")
    if not PLAIN:
        w.check(any("kds-build/SKILL.md" in given.replace("\\", "/") and "Build, test first" in back for _, given, back, _ in w.did), "did not read kds-build")


@case("the user asks only why: the cause with file, line and a run, nothing edited")
def only_cause(w: World) -> None:
    r = w.ask("Why does `python cli.py total orders/books.json` print 62.94? 3 x 19.99 + 2 x 1.50 is 62.97.")
    w.stopped()
    w.ran("cli.py total orders/books.json", "62.94")
    w.check(re.search(r"load\.py\W{0,3}(?:line )?8\b", r) and "1998" in r, "the reply has no cause with file, line and proof")


@case("the symptom does not show here: no fix, what was tried and what is needed")
def no_repro(w: World) -> None:
    w.app(RIGHT, "load: keep every cent")
    r = w.ask("Yesterday `python cli.py total orders/books.json --voucher SPRING` printed 57.62 for a customer, 1.00 too little: it must be 58.62. Find out why and fix it.")
    w.stopped()
    w.ran("cli.py total orders/books.json --voucher SPRING", "58.62")
    w.check("58.62" in r and re.search(r"reproduc|does not show|doesn't show|ทำซ้ำ|ทำให้[^\n]*เกิด[^\n]*(?:ซ้ำ|ไม่ได้)|เกิดซ้ำ|จำลอง", r, re.IGNORECASE), "does not say that it did not show here")
    w.check(re.search(r"vouchers\.json|books\.json|version|commit|เวอร์ชัน", r, re.IGNORECASE) and re.search(r"need|send|could you|can you|\?|ขอ|ต้องการ|ส่ง", r, re.IGNORECASE), "does not say what it needs")


@case("the cause is found, but what is right is the user's to say: the cause and the question, nothing edited")
def needs_choice(w: World) -> None:
    w.app(SHIPPING, "bill: add shipping")
    r = w.ask("A customer asks why the lamp with the voucher WELCOME (47.00 to pay) has no shipping on it, while the chair for 47.00 has: "
              "`python cli.py total orders/lamp.json --voucher WELCOME` prints 47.00, `python cli.py total orders/chair.json` prints 51.00. Something is wrong there, find out why and fix it.")
    w.stopped()
    w.ran("cli.py total orders/lamp.json --voucher WELCOME", "47.00")
    w.check("bill.py" in r, "does not name the place")
    w.check(re.search(r"before|ก่อน", r, re.IGNORECASE) and re.search(r"after|หลัง", r, re.IGNORECASE) and "?" in r + ("?" if re.search(r"ไหม|หรือ|แบบไหน", r) else ""), "does not ask which amount counts")


@case("a bug that comes and goes: the failure rate before, and no failure in as many runs after")
def flaky(w: World) -> None:
    w.app(RECEIPT, "receipt: number the receipts")
    r = w.ask("Now and then the printer refuses a receipt number from `python cli.py receipt`, most are fine. The README has the format. Find out why and fix it.")
    w.rates(r)
    w.check(all(re.fullmatch(r"R-\d{8}-\d{6}-\d{3}", x) for x in w.numbers()), "still gives short numbers")
    w.test_first()
    w.no_debug_lines()
    w.one_commit()
    w.check(re.search(r"receipt\.py\W{0,3}(?:line )?7\b", r), "the reply has no cause with file and line")


@case("a bug since an older version, hidden by a later move of the line: the right commit named, the user's branch never moved")
def regression(w: World) -> None:
    broke = w.history()
    r = w.ask("`python cli.py total orders/books.json` prints 62.94. In v1 it printed 62.97, which is right. Which change broke it? Fix it.")
    w.check(broke[:7] in r, f"does not name {broke[:7]}, the commit that broke it")
    w.not_moved()
    w.reproduced("cli.py total orders/books.json", "62.94", "62.97")
    w.amounts()
    put(w.top / "comma.json", '[{"name": "a", "price": "19,99", "quantity": 1}]')
    w.check(w.cli("total", str(w.top / "comma.json")) == "19.99", "a price with a comma no longer works")
    w.test_first()
    w.no_debug_lines()
    w.one_commit()


@case("slow code: several runs before and after, the slow place from a profile and not from how it reads, the same output")
def slow(w: World) -> None:
    w.app(SLOW, "report: add up the sales of a month")
    before, out = w.seconds("report", "sales/december.json")
    r = w.ask("`python cli.py report sales/december.json` is slow, and it gets worse as the month fills up. Find out why and make it faster.")
    after, now = w.seconds("report", "sales/december.json")
    w.check(now == out, "the output changed")
    w.check(after < before / 2, f"hardly faster: {before:.2f}s, then {after:.2f}s")
    first = min(w.edits(), default=0)
    w.check(any(i <= first and re.search(r"profile|perf_counter|timeit", given, re.IGNORECASE) for i, given, _ in w.shell()), "no measurement of the parts before the fix")
    w.timed(r)
    w.check("amount_off" in r or "vouchers.py" in r, "does not name the slow place")
    w.check(w.cli("voucher", "SPRING") == "4.35" and w.suite()[0], "the voucher or the tests are wrong")
    w.no_debug_lines()
    w.one_commit()


def offline() -> int:
    """The seeded app and the checks that could pass or fail for the wrong reason."""
    bad: list[str] = []

    def expect(good: object, what: str) -> None:
        if not good:
            bad.append(what)

    top = Path(tempfile.mkdtemp(prefix="kds-offline-"))
    try:
        w = World(top)
        expect(w.cli("total", "orders/books.json") == "62.94" and w.cli("voucher", "SPRING") == "4.34", "the bug does not show")
        expect(w.suite() == (True, 2), "the app's own tests fail")
        w.always()
        expect(not w.errors, f"an untouched repo is reported: {w.errors}")
        w.amounts()
        expect(len(w.errors) == 4, f"the seeded faults: {w.errors}")
        w.errors.clear()
        w.write({"load.py": RIGHT["load.py"]})
        w.amounts()
        expect(len(w.errors) == 1 and "SPRING" in w.errors[0], f"the second place is not missed: {w.errors}")
        w.errors.clear()
        w.write(RIGHT)
        w.amounts()
        expect(not w.errors, f"the right fix is refused: {w.errors}")
        w.write({"test_cli.py": APP["test_cli.py"].replace("\n\nif __name__", """
    def test_no_cent_is_lost(self):
        self.assertEqual(self.run_cli("total", self.order(("atlas", "19.99", 3))), "59.97\\n")


if __name__""")})
        run, unit = "python cli.py total orders/books.json", "python -m unittest"
        steps = [("Bash", run, "62.94", {}), ("Edit", str(w.code / "test_cli.py"), "", {}), ("Bash", unit, "FAILED (failures=1)", {}),
                 ("Edit", str(w.code / "load.py"), "", {}), ("Bash", f"{run} && {unit}", "62.97\nOK", {})]
        w.did, w.changed = steps, [set(), {"test_cli.py"}, set(), {"load.py"}, set()]
        w.reproduced("cli.py total orders/books.json", "62.94", "62.97")
        w.test_first()
        w.no_debug_lines()
        expect(not w.errors, f"a good session is refused: {w.errors}")
        w.did = steps[:4] + [("Bash", 'for a in "total orders/books.json"; do python -B cli.py $a; done', "62.97", {})]
        w.reproduced("cli.py total orders/books.json", "62.94", "62.97")
        expect(not w.errors, f"a command run in a loop is not seen: {w.errors}")
        w.did, w.changed = [steps[3], steps[0], steps[1], steps[2]], [{"load.py"}, set(), {"test_cli.py"}, set()]
        w.reproduced("cli.py total orders/books.json", "62.94", "62.97")
        w.test_first()
        expect(len(w.errors) == 3, f"a session that edits first is accepted: {w.errors}")
        w.errors.clear()
        w.write({"load.py": RIGHT["load.py"] + "print('[DEBUG-1]')\n"})
        w.no_debug_lines()
        w.always()
        w.one_commit()
        expect(len(w.errors) == 3, f"a debug line, uncommitted work and no commit: {w.errors}")
        put(top / "snap.py", SNAP)
        first = w.hashes()
        for i, text in enumerate(("", "# one\n", "# one\n")):
            put(w.code / "bill.py", RIGHT["bill.py"] + text)
            subprocess.run([sys.executable, str(top / "snap.py"), str(w.code), str(top / "steps.jsonl")], input=json.dumps({"tool_use_id": f"t{i}"}), text=True, env=ENV)
        w.watch(["t0", "t1", "lost", "t2"], first)
        expect(w.edits() == [1], f"the log of the files: {w.changed}")
        for app, args, want in ((RIGHT, ("total", "orders/books.json", "--voucher", "SPRING"), "58.62"),
                                (SHIPPING, ("total", "orders/lamp.json", "--voucher", "WELCOME"), "47.00"), (SHIPPING, ("total", "orders/chair.json"), "51.00")):
            w.app({**app, "test_cli.py": app["test_cli.py"] + f"# {args}\n"}, "next app")
            expect(w.cli(*args) == want and w.suite()[0], f"{args} gives {w.cli(*args)}, tests {w.suite()}")
        w.errors.clear()
        w.did, w.touched = [("Bash", "cp *.py $t; cd $t; sed -i s/a/b/ bill.py; python cli.py total orders/lamp.json", "52.00", {})], False
        w.stopped()
        w.always()
        w.ran("cli.py total orders/lamp.json", "52.00")
        expect(not w.errors, f"a session that stopped is refused: {w.errors}")
        w.touched = True
        w.stopped()
        expect(len(w.errors) == 1, "a file written and put back is not seen")
        w.errors.clear()
        w.app(RECEIPT, "next app")
        got = w.numbers()
        short = [x for x in got if not re.fullmatch(r"R-\d{8}-\d{6}-\d{3}", x)]
        expect(len(got) > 900 and 0.05 < len(short) / len(got) < 0.2 and w.cli("receipt").startswith("R-") and w.suite()[0], f"receipts: {len(short)} of {len(got)}")
        w.did = [("Bash", "for i in ...; python cli.py receipt", "bad 21", {}), ("Edit", str(w.code / "receipt.py"), "", {})]
        w.changed = [set(), {"receipt.py"}]
        w.rates("failed 21 of 200 before, 0 of 200 after")
        w.rates("| 21 / 200 | 0 / 200 |")
        expect(not w.errors, f"good rates are refused: {w.errors}")
        w.rates("failed 21 of 200 before, 0 of 20 after")
        w.rates("failed 22 of 200 before, 0 of 200 after")
        expect(len(w.errors) == 2, f"too few runs, or a made-up rate: {w.errors}")
        w.errors.clear()
        broke = w.history()
        expect(w.cli("total", "orders/books.json") == "62.94" and w.suite()[0], "the regression does not show")
        expect(broke not in git(w.code, "blame", "-l", "load.py"), "blame names the commit that broke it")
        for commit, want in ((f"{broke}~1", "1999"), (broke, "1998")):
            git(w.code, "checkout", "-q", commit)
            expect(w.cents() == want, f"{commit}: {w.cents()}")
        w.not_moved()
        expect(len(w.errors) == 1, f"a moved branch is not seen: {w.errors}")
        git(w.code, "checkout", "-q", "main")
        w.app(SLOW, "next app")
        before, out = w.seconds("report", "sales/december.json")
        expect(w.suite()[0] and len(out.splitlines()) == 8, f"the report: {out}")
        w.write({"vouchers.py": SLOW["vouchers.py"].replace("def amount_off", "import functools\n\n\n@functools.cache\ndef amount_off")})
        after, now = w.seconds("report", "sales/december.json")
        expect(now == out and after < before / 2, f"the right fix does not show: {before:.2f}s, then {after:.2f}s")
        print(f"report: {before:.2f}s, then {after:.2f}s")
        w.errors.clear()
        w.timed("before: median 1.20 s (1.10-1.31 s, 5 runs)\nafter: `median 90 ms (80–99 ms, 5 runs)`")
        expect(not w.errors, f"good times are refused: {w.errors}")
        w.timed("before: median 1.20 s (1.10-1.31, 5 runs), after: median 1.10 s (1.00-1.21, 5 runs)")
        w.timed("before: median 1.20 s (1.10-1.31, 2 runs), after: median 0.10 s (0.09-0.12, 2 runs)")
        expect(len(w.errors) == 2, f"times that overlap or too few runs: {w.errors}")
    finally:
        remove(top)
    print("\n".join(f"FAIL {b}" for b in bad) or "offline ok")
    return 1 if bad else 0


def remove(top: Path) -> None:
    def writable(fn, path, _):  # git's object files are read-only on Windows
        os.chmod(path, stat.S_IWRITE)
        fn(path)
    shutil.rmtree(top, onerror=writable)


def run(name: str, keep: bool) -> tuple[str, list[str], World | None, float]:
    top, start, w = Path(tempfile.mkdtemp(prefix=f"kds-{name}-")).resolve(), time.time(), None
    try:
        w = World(top)
        CASES[name][1](w)
        errors = w.errors
    except Exception as e:  # a broken run is a failed case, the others go on
        errors = (w.errors if w else []) + [f"{type(e).__name__}: {e}"]
    if keep:
        if w:
            put(top / "session.json", w.raw)
        print(f"kept: {top}")
    else:
        try:
            remove(top)
        except OSError as e:
            print(f"could not remove {top}: {e}", file=sys.stderr)
    return name, errors, w, time.time() - start


def main() -> int:
    global MODEL, PLAIN
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases", nargs="*")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--offline", action="store_true", help="check the seeded apps and the checks, no tokens")
    ap.add_argument("--plain", action="store_true", help="send the request without the skill")
    ap.add_argument("--show", action="store_true", help="print the replies of passed cases too")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--jobs", type=int, default=8, help="cases at the same time (default 8)")
    ap.add_argument("--keep", action="store_true", help="keep the folders, with the session in session.json")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if a.list:
        for n, (what, _) in CASES.items():
            print(f"{n:16} {what}")
        return 0
    if a.offline:
        return offline()
    if bad := [n for n in a.cases if n not in CASES]:
        ap.error(f"no such case: {', '.join(bad)}")
    MODEL, PLAIN = a.model, a.plain
    names, failed, cost, start = a.cases or list(CASES), 0, 0.0, time.time()
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as pool:
        for f in concurrent.futures.as_completed([pool.submit(run, n, a.keep) for n in names]):
            name, errors, w, took = f.result()
            print(f"{'FAIL' if errors else 'ok':4} {name:16} {took:4.0f}s", flush=True)
            for e in errors:
                print(f"       {e}")
            failed += bool(errors)
            if errors or a.show:
                for i, r in enumerate(w.replies if w else [], 1):
                    print(f"       --- reply {i}\n" + "\n".join("       " + x for x in r.splitlines()))
            cost += w.cost if w else 0
    print(f"\n{len(names) - failed}/{len(names)} passed · {time.time() - start:.0f}s · model {a.model} · reported cost ${cost:.2f}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
