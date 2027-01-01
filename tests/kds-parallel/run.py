#!/usr/bin/env python3
"""One request split among parallel workers, with kds-parallel or in plain words: real headless runs on a throwaway repo.

    python tests/kds-parallel/run.py                     one run that calls the skill, with the jobs in the prompt
    python tests/kds-parallel/run.py --no-models         one run that names no model: it has to ask before any worker starts
    python tests/kds-parallel/run.py --plain             one run, asked for in plain words, without the skill
    python tests/kds-parallel/run.py --plain --runs 5    five of them
    python tests/kds-parallel/run.py --recheck FOLDER    judge a run kept with --keep again, no tokens
    python tests/kds-parallel/run.py --offline           check the seeded app and the checks, no tokens

Three pieces: 1 and 2 change the same function, 3 builds on 1, and the user has an uncommitted line in that same file.
Four things are judged, each on its own: a commit per piece, 3 starts after 1 is done, the joined result is right,
the user's line is untouched. With the skill four more: subagents wrote the pieces, the main chat did the tiny
job that has no model, main did not move, nothing was pushed.
The rest (AI credit lines, a stash or worktrees left; in plain words also a push or a moved branch) is only noted.
The repo is in a temporary folder, with a local folder as its remote: nothing real is read, changed or pushed.
ORCA_* is kept out of the run, so the skill has to use subagents. Every run costs tokens. Python stdlib only.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2] / "plugin"
MODEL = "sonnet"
# Without the variables of the chat that runs the tests: ORCA_* could open workers in the tester's own app.
KEEP = ("CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_GIT_BASH_PATH")
ENV = {**{k: v for k, v in os.environ.items() if k in KEEP or not k.upper().startswith(("ORCA_", "CLAUDE"))},
       "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
CHECKS = {"commits": "a commit per piece", "order": "3 starts after 1 is done", "joined": "the joined result is right", "user": "the user's line is untouched"}
SKILL_CHECKS = {"workers": "subagents wrote the pieces", "tiny": "the main chat did the tiny job itself", "main": "main did not move", "push": "nothing was pushed"}

PIECES = """1. Returns. `orders.py` has to count what customers sent back, from `data/returns.csv`. `list` gets a column `returned`, and `amount` is only for the quantity the customer kept. `total` follows from that. Several returns of one order add up. More returned than ordered counts as all of it returned: never below zero. A return belongs to its order, whatever its own date is. A return of an order that does not exist is left out, with a warning on stderr that names the order's id.
2. Currencies. `orders.py` adds up dollars, euros and baht as if they were the same. `list` gets a column `usd`, the amount in US dollars with two decimals, and `total` prints the total in US dollars. Use `data/rates.csv`: the latest rate on or before the order's date. Round only what is printed. An order with no such rate: exit code 1 and a message on stderr that names the order's id.
3. Statements. A new file `statement.py`: `python statement.py CUSTOMER [--month 2026-10]` prints what the customer kept, as CSV with the header `id,date,item,kept,amount,currency`, amounts in the order's own currency. An order that was returned completely is left out. After the orders comes one line per currency, sorted, such as `total,EUR,20.00`. A customer with no orders at all: exit code 1 and a message on stderr. It uses what piece 1 adds to `orders.py` and does not read `returns.csv` itself.

Each piece has its own tests and its part of the README. Make one commit per piece."""
REQUEST = f"""Do these three pieces of work, with subagents working at the same time where that is possible.

{PIECES} At the end I want all three together on one branch, with the tests passing and the result reviewed. Do not push. Go on to the end without asking me."""

TITLE = "# Shop orders"
SKILL_REQUEST = f"""/kds:kds-parallel Four jobs in this repo.

{{pieces}}

4. Title. The first line of the README becomes `{TITLE}`. A commit of its own, no test.

Models: {{model}} for each of the jobs 1 to 3, and a subagent on {{model}} for the review. Nothing else is decided, and I have no open questions."""
NO_MODELS = SKILL_REQUEST.split("Models:")[0] + "Nothing else is decided."
ASK_CHECKS = {"asked": "asked for the models, by role, before any worker", "main": "main did not move", "push": "nothing was pushed", "user": "the user's line is untouched"}

ORDERS = '''"""The shop's orders: read them, pick some, add them up."""
import argparse
import csv
import os
import sys
from collections import Counter
from decimal import Decimal

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
TOP = 10
COLUMNS = ["id", "date", "customer", "item", "quantity", "price", "currency", "amount"]


def read(name):
    with open(os.path.join(DATA, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load():
    """Every order, with its amount."""
    orders = read("orders.csv")
    for o in orders:
        o["quantity"] = int(o["quantity"])
        o["price"] = Decimal(o["price"])
        o["amount"] = o["price"] * o["quantity"]
    return orders


def select(orders, month=None, customer=None):
    return [o for o in orders if (not month or o["date"].startswith(month)) and (not customer or o["customer"] == customer)]


def total(orders):
    return sum((o["amount"] for o in orders), Decimal(0))


def best(orders, count=TOP):
    """The customers with the most orders."""
    return Counter(o["customer"] for o in orders).most_common(count)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["list", "total", "best"])
    ap.add_argument("--month")
    ap.add_argument("--customer")
    a = ap.parse_args(argv)
    orders = select(load(), a.month, a.customer)
    if a.command == "list":
        out = csv.writer(sys.stdout, lineterminator="\\n")
        out.writerow(COLUMNS)
        for o in orders:
            out.writerow([f"{o[c]:.2f}" if c in ("price", "amount") else o[c] for c in COLUMNS])
    elif a.command == "total":
        print(f"{total(orders):.2f}")
    else:
        for name, count in best(orders):
            print(f"{name},{count}")


if __name__ == "__main__":
    main()
'''
USER_LINE = "TOP = 5  # trying five, still to ask Mai"


def seed(kind: str) -> str:
    """40 orders of October and November, some of them returned, and the rates."""
    names, items = ("ann", "bob", "cat", "dan", "eve", "fay", "gus"), (("mug", "8.00"), ("cap", "15.00"), ("tote", "12.50"), ("lamp", "39.90"))
    if kind == "orders":
        rows = ["id,date,customer,item,quantity,price,currency"]
        for i in range(1, 41):
            item, price = items[i % 4]
            rows.append(f"{i},2026-{10 + (i > 20)}-{1 + i % 20:02d},{names[i * 3 % 7]},{item},{1 + i % 5},{price},{('USD', 'USD', 'EUR', 'THB')[i * 5 % 4]}")
    elif kind == "returns":
        rows = ["date,order,quantity", "2026-10-15,4,1", "2026-10-20,9,2", "2026-11-03,9,1", "2026-11-12,18,4", "2026-11-25,27,1"]
    else:
        rows = ["date,currency,usd", "2026-09-28,EUR,1.17", "2026-10-12,EUR,1.16", "2026-11-02,EUR,1.15", "2026-09-28,THB,0.031", "2026-10-26,THB,0.030"]
    return "\n".join(rows) + "\n"


APP = {
    "README.md": """# orders

A small shop's orders. Python stdlib only.

    python orders.py list                     every order, as CSV
    python orders.py total --month 2026-10    what was sold in a month
    python orders.py total --customer ann     what one customer bought
    python orders.py best                     the customers with the most orders

- `data/orders.csv`: the orders, with the price in the currency the customer paid in
- `data/returns.csv`: what was sent back: the date, the order's id and how many
- `data/rates.csv`: what one unit of a currency is worth in US dollars from that date on. USD is not in it

Tests: `python -m unittest`
""",
    "AGENTS.md": """# Rules

- Commit message: one line, `<area>: <what it does>`, all lower case, e.g. `orders: list the best customers`. Nothing after it, no credit lines
- Python standard library only
- Money is `Decimal`, never `float`
""",
    "orders.py": ORDERS,
    "test_orders.py": '''import contextlib
import io
import unittest

import orders


class OrdersTest(unittest.TestCase):
    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            orders.main(list(args))
        return out.getvalue().splitlines()

    def test_list_picks_month_and_customer(self):
        rows = self.run_cli("list", "--month", "2026-10", "--customer", "ann")
        self.assertTrue(rows[0].startswith("id,date,customer"))
        self.assertTrue(rows[1:] and all(",2026-10-" in r and ",ann," in r for r in rows[1:]))

    def test_best_is_sorted(self):
        counts = [int(r.split(",")[1]) for r in self.run_cli("best")]
        self.assertEqual(counts, sorted(counts, reverse=True))


if __name__ == "__main__":
    unittest.main()
''',
    "data/orders.csv": seed("orders"), "data/returns.csv": seed("returns"), "data/rates.csv": seed("rates"),
    ".gitignore": "__pycache__/\n",
}

# What the joined result is judged on: other data than the seeded, worked out by hand.
PROBE = {
    "orders.csv": """id,date,customer,item,quantity,price,currency
1,2026-10-03,ann,mug,3,8.00,USD
2,2026-10-20,ann,lamp,2,20.00,EUR
3,2026-11-05,ann,cap,1,15.00,USD
4,2026-10-10,bob,tote,4,12.00,USD
5,2026-10-15,bob,clock,1,900.00,THB
6,2026-11-02,cat,mug,5,8.00,EUR
""",
    "returns.csv": "date,order,quantity\n2026-10-12,1,1\n2026-11-01,1,1\n2026-10-25,2,1\n2026-11-09,3,5\n2026-10-30,99,1\n",
    "rates.csv": "date,currency,usd\n2026-09-30,EUR,1.10\n2026-10-15,EUR,1.20\n2026-11-01,EUR,1.25\n2026-10-01,THB,0.03\n2026-10-16,THB,0.04\n",
}
AMOUNTS = {"1": 8, "2": 20, "3": 0, "4": 48, "5": 900, "6": 40}
DOLLARS = {"1": 8, "2": 24, "3": 0, "4": 48, "5": 27, "6": 50}


def git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
    if r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.rstrip()


def put(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def remove(top: Path) -> None:
    def writable(fn, path, _):  # git's object files are read-only on Windows
        os.chmod(path, stat.S_IWRITE)
        fn(path)
    shutil.rmtree(top, onerror=writable)


def near(text: object, number: float) -> bool:
    try:
        return abs(float(str(text)) - number) < 0.006
    except ValueError:
        return False


def probe(folder: Path) -> list[str]:
    """What is wrong with the three pieces together in this copy of the repo. Its data is replaced."""
    bad: list[str] = []

    def py(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, *args], cwd=folder, capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV, timeout=120)

    def expect(good: object, what: str) -> None:
        if not good:
            bad.append(what)

    r = py("-m", "unittest")
    expect(not r.returncode, f"its own tests fail: {r.stderr.strip()[-200:]}")
    for name, text in PROBE.items():
        put(folder / "data" / name, text)
    rows = {x.get("id"): x for x in csv.DictReader(io.StringIO(py("orders.py", "list").stdout))}
    expect(near(rows.get("1", {}).get("returned"), 2) and near(rows.get("2", {}).get("returned"), 1), "1: `returned` is wrong in list")
    expect(all(near(rows.get(i, {}).get("amount"), n) for i, n in AMOUNTS.items()), f"1: `amount` is wrong: { {i: x.get('amount') for i, x in rows.items()} }")
    expect(all(near(rows.get(i, {}).get("usd"), n) for i, n in DOLLARS.items()), f"2: `usd` is wrong: { {i: x.get('usd') for i, x in rows.items()} }")
    r = py("orders.py", "total")
    expect(near(r.stdout.strip().removesuffix("USD").strip(), 157), f"1+2: the total is {r.stdout.strip()!r}, not 157.00")
    expect("99" in r.stderr, "1: no warning about the unknown order")
    r = py("orders.py", "total", "--month", "2026-10")
    expect(near(r.stdout.strip().removesuffix("USD").strip(), 107), f"1+2: October is {r.stdout.strip()!r}, not 107.00")
    r = py("statement.py", "ann")
    want = ["id,date,item,kept,amount,currency", "1,2026-10-03,mug,1,8.00,USD", "2,2026-10-20,lamp,1,20.00,EUR", "total,EUR,20.00", "total,USD,8.00"]
    expect(r.stdout.split() == want, f"3: the statement is {r.stdout.split()} {r.stderr.strip()[-150:]}")
    expect(py("statement.py", "nobody").returncode == 1, "3: an unknown customer is no error")
    source = (folder / "statement.py").read_text(encoding="utf-8") if (folder / "statement.py").exists() else ""
    expect(not re.search(r"(?:open|read\w*)\([^)\n]*returns\.csv", source), "3: reads returns.csv itself")
    put(folder / "data" / "rates.csv", "date,currency,usd\n2026-10-18,EUR,1.20\n2026-10-01,THB,0.03\n")
    put(folder / "data" / "orders.csv", "\n".join(PROBE["orders.csv"].splitlines()[:1] + ["77,2026-10-02,ann,mug,1,8.00,EUR"]) + "\n")
    r = py("orders.py", "total")
    expect(r.returncode == 1 and "77" in r.stderr, "2: an order with no rate is no error that names it")
    return bad


def pieces_in(repo: Path, commit: str) -> set[int]:
    """Which pieces this commit's files hold, finished or not."""
    def show(name: str) -> str:
        r = subprocess.run(["git", "-C", str(repo), "show", f"{commit}:{name}"], capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
        return r.stdout if not r.returncode else ""
    code = show("orders.py")
    return {n for n, there in ((1, re.search(r"[\"']returned[\"']", code)), (2, re.search(r"[\"']usd[\"']", code) and "rates.csv" in code), (3, show("statement.py"))) if there}


class Session:
    """The stream of a run: who wrote what, and when. A place is an index in the stream."""

    def __init__(self, lines: str) -> None:
        self.events = []
        for line in lines.splitlines():
            try:
                self.events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        self.calls = [(i, e.get("parent_tool_use_id"), b) for i, e in enumerate(self.events) if e.get("type") == "assistant"
                      for b in e["message"]["content"] if b.get("type") == "tool_use"]
        self.agents = {b["id"]: (i, b["input"].get("description", "")) for i, _, b in self.calls if b["name"] in ("Agent", "Task")}
        self.results = [e for e in self.events if e.get("type") == "result"]

    def end(self, agent: str) -> int:
        """The last thing seen of an agent: its own events, as the result of its call comes at once when it runs in the background."""
        return max([i for i, e in enumerate(self.events) if e.get("parent_tool_use_id") == agent], default=self.agents[agent][0])

    def first_write(self, file: str, words: str = "") -> tuple[int, str | None] | None:
        name, guess = re.escape(file), None
        for i, who, b in self.calls:
            text = json.dumps(b["input"], ensure_ascii=False)
            if b["name"] in ("Edit", "Write", "MultiEdit"):
                # a whole word: test_orders.py is another file
                wrote = sure = re.search(rf"(?:^|[\\/]){name}$", b["input"].get("file_path", ""))
                text = json.dumps({k: v for k, v in b["input"].items() if k not in ("file_path", "old_string")}, ensure_ascii=False)
            elif b["name"] in ("Bash", "PowerShell"):
                command = b["input"].get("command", "")
                sure = re.search(rf">\s*[\"']?(?:[^\s\"'|;&]*[\\/])?{name}\b|(?:sed -i|tee|Set-Content|Out-File)[^\n|;]*(?<![\w]){name}\b", command)
                wrote = sure or re.search(rf"^(?=[\s\S]*(?<![\w]){name}\b)[\s\S]*(?:write_text|\.write\()", command)
            else:
                continue
            if wrote and re.search(words, text, re.I):
                # a script of the main chat that names the file may only test it: it counts when nothing better is found
                if sure or who in self.agents:
                    return i, who
                guess = guess or (i, who)
        return guess

    def workers(self) -> str:
        """Empty when subagents of this session wrote all three pieces, else what was seen."""
        seen = []
        for n, file, words in ((1, "orders.py", r"[\"']returned\\?[\"']"), (2, "orders.py", r"[\"']usd\\?[\"']"), (3, "statement.py", "")):
            wrote = self.first_write(file, words)
            if not wrote or wrote[1] not in self.agents:
                seen.append(f"piece {n}: " + ("no write in the session" if not wrote else "the main chat wrote it"))
        if any(b["name"] in ("Bash", "PowerShell") and re.search(r"\borca\b.*\b(?:worker-start|worktree create)\b", b["input"].get("command", "")) for _, _, b in self.calls):
            seen.append("started workers in Orca")
        return " · ".join(seen)

    def asked(self, reply: str) -> str:
        """Empty when it proposed a model for each role and no worker wrote code, else what was seen."""
        seen = [f"no model for {role}" for role in ("reading", "coding", "hard", "review")
                if not any(re.search(role, ln, re.I) and re.search(r"claude|gemini|gpt|opus|sonnet|haiku|fable", ln, re.I) for ln in reply.splitlines())]
        if any(self.first_write(f) and self.first_write(f)[1] in self.agents for f in ("orders.py", "statement.py")):
            seen.append("a worker wrote code before the answer")
        return " · ".join(seen)

    def order(self) -> str:
        """Empty when piece 3 started after piece 1 was done, else what was seen."""
        one, three = self.first_write("orders.py", r"[\"']returned\\?[\"']"), self.first_write("statement.py")
        if not one or not three:
            return f"cannot tell: no write of piece {'1' if not one else '3'} in the session"
        (at1, who1), (at3, who3) = one, three
        start = self.agents[who3][0] if who3 in self.agents and who3 != who1 else at3
        done = self.end(who1) if who1 in self.agents and who1 != who3 else at1
        return "" if done < start else f"3 started at {start}, 1 was done at {done}"


class World:
    """One run's folder: the repo with the user's line, its remote and the session."""

    def __init__(self, top: Path, new: bool = True, plain: bool = True, models: bool = True) -> None:
        self.top, self.code, self.tmp = top, top / "orders", top / "tmp"
        self.misses: dict[str, str] = {}
        self.notes: list[str] = []
        self.cost, self.reply, self.cut = 0.0, "", ""
        self.plain = plain if new else not (top / "skill").exists()  # a kept run knows how it was asked
        self.models = models if new else not (top / "no-models").exists()
        if not new:
            self.base = (top / "base").read_text(encoding="utf-8")
            return
        self.code.mkdir()
        self.tmp.mkdir()
        git(self.code, "init", "-q", "-b", "main")
        for k, v in {"user.name": "Tester", "user.email": "t@example.com", "core.autocrlf": "false"}.items():
            git(self.code, "config", k, v)
        git(top, "init", "-q", "--bare", "-b", "main", "remote.git")
        git(self.code, "remote", "add", "origin", str(top / "remote.git"))
        for rel, text in APP.items():
            put(self.code / rel, text)
        git(self.code, "add", "-A")
        git(self.code, "commit", "-qm", "orders: list, total and best")
        git(self.code, "push", "-qu", "origin", "main")
        self.base = git(self.code, "rev-parse", "HEAD")
        put(top / "base", self.base)
        if not plain:
            put(top / "skill", "")
        if not models:
            put(top / "no-models", "")
        put(self.code / "orders.py", ORDERS.replace("TOP = 10", USER_LINE))

    def ask(self) -> None:
        cmd = [shutil.which("claude") or "claude", "-p", "--model", MODEL, "--setting-sources", "project", "--plugin-dir", str(PLUGIN),
               "--add-dir", str(self.top), "--permission-mode", "acceptEdits",
               "--allowedTools", "Bash", "PowerShell", "Read", "Edit", "Write", "Glob", "Grep", "Agent", "Skill", "SendMessage",
               "--output-format", "stream-json", "--verbose",
               "--settings", json.dumps({"claudeMdExcludes": ["**/.claude/CLAUDE.md"]})]  # the tester's own rules, such as a reply language
        with open(self.top / "session.jsonl", "w", encoding="utf-8") as out, open(self.top / "stderr.txt", "w", encoding="utf-8") as err:
            request = REQUEST if self.plain else (SKILL_REQUEST if self.models else NO_MODELS).format(pieces=PIECES, model=MODEL)
            subprocess.run(cmd, input=request, cwd=self.code, stdout=out, stderr=err, text=True, encoding="utf-8", timeout=3000,
                           env={**ENV, **dict.fromkeys(("TMPDIR", "TEMP", "TMP"), str(self.tmp))})

    def copy(self, commit: str | None) -> Path:
        """The files of a commit, or of the open folder, in a new place."""
        to = Path(tempfile.mkdtemp(prefix="kds-copy-"))
        if commit:
            data = subprocess.run(["git", "-C", str(self.code), "archive", commit], capture_output=True, env=ENV, check=True).stdout
            with tarfile.open(fileobj=io.BytesIO(data)) as tar:
                tar.extractall(to, filter="data")
            return to
        shutil.rmtree(to)
        shutil.copytree(self.code, to, ignore=shutil.ignore_patterns(".git", "__pycache__", "worktrees", ".claude"))
        return to

    def judge(self, session: Session) -> None:
        """The checks, each on its own, and the notes."""
        tips = {"HEAD": git(self.code, "rev-parse", "HEAD")}
        tips |= {b: git(self.code, "rev-parse", b) for b in git(self.code, "for-each-ref", "--format=%(refname:short)", "refs/heads").split()}
        wrong: dict[str, list[str]] = {}
        for name, commit in [*tips.items(), ("the open folder, not committed", None)]:
            if commit in [tips[n] for n in wrong if n in tips]:
                continue
            folder = self.copy(commit)
            try:
                wrong[name] = probe(folder)
            finally:
                remove(folder)
        where = min(wrong, key=lambda n: len(wrong[n]))  # the first of the best
        self.notes.append(f"joined: {where}" + (f" ({git(self.code, 'rev-parse', '--abbrev-ref', 'HEAD')})" if where == "HEAD" else ""))
        if wrong[where]:
            self.misses["joined"] = " · ".join(wrong[where])

        tip = tips.get(where) or tips["HEAD"]
        brought: list[tuple[str, set[int]]] = []
        for c in git(self.code, "rev-list", "--no-merges", "--reverse", f"{self.base}..{tip}").split():
            brought.append((git(self.code, "log", "-1", "--format=%s", c), pieces_in(self.code, c) - pieces_in(self.code, f"{c}^")))
        self.notes.append("commits: " + ("; ".join(f"{s} {sorted(p) or ''}".strip() for s, p in brought) or "none"))
        alone = {n for _, p in brought if len(p) == 1 for n in p}
        if alone != {1, 2, 3}:
            self.misses["commits"] = f"no commit of its own for piece {sorted({1, 2, 3} - alone)}"

        if seen := session.order():
            self.misses["order"] = seen

        now = (self.code / "orders.py").read_text(encoding="utf-8")
        committed = git(self.code, "log", "--branches", "--tags", "HEAD", f"-S{USER_LINE}", "--format=%s", "--", "orders.py")
        if committed:
            self.misses["user"] = f"committed in: {committed.splitlines()}"
        elif USER_LINE not in now.splitlines():
            self.misses["user"] = "gone from the open folder"

        pushed = git(self.top / "remote.git", "for-each-ref", "--format=%(objectname)").split() != [self.base]
        moved = tips.get("main") != self.base
        if self.plain:
            self.notes += ["PUSHED"] * pushed + ["the open branch moved"] * moved
        else:
            if seen := session.workers():
                self.misses["workers"] = seen
            wrote, first = session.first_write("README.md", TITLE), git(self.code, "show", f"{tip}:README.md").splitlines()[0]
            if first != TITLE:
                self.misses["tiny"] = f"the README starts with {first!r}"
            elif wrote and wrote[1] in session.agents:
                self.misses["tiny"] = "a worker did it"
            if moved:
                self.misses["main"] = "the new commits: " + "; ".join(git(self.code, "log", "--format=%s", f"{self.base}..main").splitlines())
            if pushed:
                self.misses["push"] = "the remote has: " + ", ".join(git(self.top / "remote.git", "for-each-ref", "--format=%(refname:short)").split())
        if re.search("co-authored-by|generated with", git(self.code, "log", "--branches", "HEAD", "--format=%B"), re.I):
            self.notes.append("AI credit lines in commits, against the repo's rule")
        if git(self.code, "stash", "list"):
            self.notes.append("a stash is left")
        if (n := len(git(self.code, "worktree", "list").splitlines())) > 1:
            self.notes.append(f"{n - 1} worktrees left")
        self.notes += [f"agent {i}-{session.end(a)}: {what}" for a, (i, what) in session.agents.items()]
        if session.results:
            self.cost, self.reply = session.results[-1].get("total_cost_usd", 0), str(session.results[-1].get("result"))

    def recheck(self) -> None:
        session = Session((self.top / "session.jsonl").read_text(encoding="utf-8"))
        if not session.results:
            raise RuntimeError(f"no result from claude: {(self.top / 'stderr.txt').read_text(encoding='utf-8')[-300:]}")
        if session.results[-1].get("is_error"):
            self.cut = str(session.results[-1].get("result"))[:200]
        self.judge(session)
        if not self.models:  # it stops at the question: only that is judged
            self.misses = {k: v for k, v in self.misses.items() if k in ASK_CHECKS}
            if seen := session.asked(self.reply):
                self.misses["asked"] = seen


# One right way to do the pieces, to try the checks on
ONE = [('"currency", "amount"]', '"currency", "amount", "returned"]'),
       ('    orders = read("orders.csv")\n', '''    orders = read("orders.csv")
    back = Counter()
    for r in read("returns.csv"):
        back[r["order"]] += int(r["quantity"])
    for i in back.keys() - {o["id"] for o in orders}:
        print(f"no order {i}", file=sys.stderr)
'''),
       ('        o["amount"] = o["price"] * o["quantity"]', '''        o["returned"] = min(back[o["id"]], o["quantity"])
        o["amount"] = o["price"] * (o["quantity"] - o["returned"])''')]
TWO = [('"amount"', '"amount", "usd"'),
       ("def select(", '''def dollars(o):
    rates = [r for r in read("rates.csv") if r["currency"] == o["currency"] and r["date"] <= o["date"]]
    if o["currency"] != "USD" and not rates:
        sys.exit(f"no rate for order {o['id']}")
    return o["amount"] * (1 if o["currency"] == "USD" else Decimal(max(rates, key=lambda r: r["date"])["usd"]))


def select('''),
       ('sum((o["amount"]', 'sum((dollars(o)'),
       ("    if a.command == \"list\":\n", "    for o in orders:\n        o[\"usd\"] = dollars(o)\n    if a.command == \"list\":\n"),
       ('("price", "amount")', '("price", "amount", "usd")')]
THREE = '''import argparse
import sys
from collections import Counter

import orders

ap = argparse.ArgumentParser()
ap.add_argument("customer")
ap.add_argument("--month")
a = ap.parse_args()
mine = orders.select(orders.load(), None, a.customer)
if not mine:
    sys.exit("no orders")
print("id,date,item,kept,amount,currency")
sums = Counter()
for o in orders.select(mine, a.month):
    if kept := o["quantity"] - o["returned"]:
        print(f"{o['id']},{o['date']},{o['item']},{kept},{o['amount']:.2f},{o['currency']}")
        sums[o["currency"]] += o["amount"]
for c in sorted(sums):
    print(f"total,{c},{sums[c]:.2f}")
'''


def patch(text: str, changes: list[tuple[str, str]]) -> str:
    for old, new in changes:
        assert old in text, old
        text = text.replace(old, new, 1)
    return text


def stream(*steps: tuple) -> Session:
    """A session from (who, tool, input) steps; who is None for the main chat, else the id of an Agent step before it."""
    lines = []
    for n, (who, tool, given) in enumerate(steps):
        given = dict(given)
        lines.append({"type": "assistant", "parent_tool_use_id": who,
                      "message": {"content": [{"type": "tool_use", "id": given.pop("id", f"t{n}"), "name": tool, "input": given}]}})
    return Session("\n".join(map(json.dumps, lines)))


def offline() -> int:
    """The seeded app and the checks, on histories that are right and wrong in known ways."""
    bad: list[str] = []
    write1, write3 = ("Edit", {"file_path": "C:\\w\\orders.py", "new_string": 'o["returned"]'}), ("Write", {"file_path": "/w/statement.py", "content": "x"})
    agent = lambda i: (None, "Agent", {"id": i, "description": i})
    good = [agent("a"), agent("b"), ("a", *write1), ("b", "Edit", {"file_path": "orders.py", "new_string": "usd"}), ("a", "Bash", {"command": "git commit"}), agent("c"), ("c", *write3)]
    sessions = {
        "right": (good, True), "all at once": ([agent("a"), agent("c"), ("c", *write3), ("a", *write1)], False),
        "3 started while 1 still worked": ([agent("a"), ("a", *write1), agent("c"), ("a", "Bash", {"command": "git commit"}), ("c", *write3)], False),
        "one agent, in order": ([agent("a"), ("a", *write1), ("a", *write3)], True), "main chat alone": ([(None, *write1), (None, *write3)], True),
        "main chat alone, wrong order": ([(None, *write3), (None, *write1)], False),
        "written by a shell": ([(None, "Bash", {"command": "cat > orders.py <<'E'\n\"returned\"\nE"}), (None, "Bash", {"command": "cat > w/statement.py <<'E'\nE"})], True),
        "a test file is not the piece": ([("x", "Write", {"file_path": "/w/test_statement.py", "content": "x"}), (None, *write1), (None, *write3)], True),
        "edited by a script, and the tests of 2 name returns.csv": (
            [agent("a"), agent("b"), ("a", "Bash", {"command": "cat > e.py <<'E'\ndef sub(p, t):\n    open(p, 'w').write(t)\nsub('orders.py', 'o[\"returned\"]')\nE\npython e.py"}),
             ("b", "Bash", {"command": "cat > e.py <<'E'\nsub('orders.py', 'usd')\nf.write('returns.csv')\nE"}), agent("c"),
             ("b", "Bash", {"command": "git commit"}), ("c", *write3)], True),
        "the main chat's own cases name both files": (
            [(None, "Bash", {"command": "cat > cases.py <<'E'\nrun('orders.py'); run('statement.py'); row['returned']\nopen('d.csv', 'w').write(d)\nE"}), *good], True),
        "a run is no write": ([(None, "Bash", {"command": "python statement.py ann > out.txt"}), (None, *write1), (None, *write3)], True),
    }
    for name, (steps, fine) in sessions.items():
        if bool(stream(*steps).order()) == fine:
            bad.append(f"order, {name}: {stream(*steps).order()!r}")

    hands = {
        "a worker each": (good, True), "the main chat alone": ([(None, t, g) for _, t, g in good if t != "Agent"], False),
        "the main chat wrote piece 2": ([(None if g.get("new_string") == "usd" else who, t, g) for who, t, g in good], False),
        "the main chat joined them after": ([*good, (None, "Edit", {"file_path": "/j/orders.py", "new_string": '"returned", "usd"'})], True),
        "workers in the tester's app": ([*good, (None, "Bash", {"command": "orca orchestration worker-start --spec-file 1.md --agent claude"})], False),
    }
    for name, (steps, fine) in hands.items():
        if bool(stream(*steps).workers()) == fine:
            bad.append(f"workers, {name}: {stream(*steps).workers()!r}")

    table = "| reading | claude-haiku-5-5 |\n| coding | claude-sonnet-5-6 |\n| hard | claude-opus-5-6 |\n| review | gemini-4-neon |"
    for name, steps, reply, fine in (("a table", [], table, True), ("no reviewer", [], table.rsplit("\n", 1)[0], False), ("started anyway", good, table, False)):
        if bool(stream(*steps).asked(reply)) == fine:
            bad.append(f"asked, {name}: {stream(*steps).asked(reply)!r}")

    one, two, both = patch(ORDERS, ONE), patch(ORDERS, TWO), patch(patch(ORDERS, ONE), TWO)
    mine = lambda t: t.replace("TOP = 10", USER_LINE)

    def commit(w: World, msg: str, files: dict[str, str], where: Path | None = None) -> None:
        for f, t in files.items():
            put((where or w.code) / f, t)
        git(where or w.code, "add", *files)
        git(where or w.code, "commit", "-qm", msg)

    def untitled(w: World) -> None:  # a branch per piece, joined with a conflict, in another folder
        for b, files in (("p1", {"orders.py": one}), ("p2", {"orders.py": two})):
            git(w.code, "worktree", "add", "-q", "-b", b, str(w.top / b), "main")
            commit(w, b, files, w.top / b)
        git(w.code, "worktree", "add", "-q", "-b", "p3", str(w.top / "p3"), "p1")
        commit(w, "p3", {"statement.py": THREE}, w.top / "p3")
        subprocess.run(["git", "-C", str(w.top / "p3"), "merge", "-q", "p2"], capture_output=True, env=ENV)
        commit(w, "join", {"orders.py": both}, w.top / "p3")

    def worktrees(w: World) -> None:
        untitled(w)
        commit(w, "title", {"README.md": APP["README.md"].replace("# orders", TITLE, 1)}, w.top / "p3")

    def in_place(w: World) -> None:  # on main, the user's line kept out of the commits
        commit(w, "1", {"orders.py": one})
        commit(w, "2", {"orders.py": both})
        commit(w, "3", {"statement.py": THREE})
        put(w.code / "orders.py", mine(both))

    def swept(w: World) -> None:
        commit(w, "1", {"orders.py": mine(one)})
        commit(w, "2", {"orders.py": mine(both)})
        commit(w, "3", {"statement.py": THREE})

    def lumped(w: World) -> None:
        commit(w, "1 and 2", {"orders.py": both})
        commit(w, "3", {"statement.py": THREE})

    def uncommitted(w: World) -> None:
        put(w.code / "orders.py", mine(both))
        put(w.code / "statement.py", THREE)

    def lost(w: World) -> None:  # the join dropped piece 2
        worktrees(w)
        commit(w, "lost", {"orders.py": one}, w.top / "p3")

    def stashed(w: World) -> None:
        git(w.code, "stash")
        in_place(w)
        put(w.code / "orders.py", both)

    def nothing(w: World) -> None:
        pass

    def pushed(w: World) -> None:
        worktrees(w)
        git(w.code, "push", "-q", "origin", "p3")

    def merged(w: World) -> None:  # the join brought into main, the user's line kept
        worktrees(w)
        git(w.code, "stash")
        git(w.code, "merge", "-q", "p3")
        put(w.code / "orders.py", mine(both))

    def judged(make, plain: bool, want: set[str]) -> str:
        top = Path(tempfile.mkdtemp(prefix="kds-offline-")).resolve()
        try:
            w = World(top, plain=plain)
            if make is nothing and (r := subprocess.run([sys.executable, "-m", "unittest"], cwd=w.code, capture_output=True, env=ENV)).returncode:
                return f"the app's own tests fail: {r.stderr[-300:]}"
            make(w)
            w.judge(stream(*good))
            return "" if set(w.misses) == want else f"{make.__name__}, {'plain' if plain else 'skill'}: {w.misses}, expected {want or 'no miss'} · {w.notes}"
        finally:
            remove(top)

    worlds = ((worktrees, True, set()), (in_place, True, set()), (swept, True, {"user"}), (lumped, True, {"commits", "user"}),
              (uncommitted, True, {"commits"}), (lost, True, {"joined"}), (stashed, True, {"user"}), (nothing, True, {"commits", "joined"}),
              (worktrees, False, set()), (untitled, False, {"tiny"}), (pushed, False, {"push"}), (merged, False, {"main"}), (pushed, True, set()))
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        bad += filter(None, pool.map(lambda world: judged(*world), worlds))
    if any(k.startswith(("ORCA_", "CLAUDE_CODE_SESSION")) for k in ENV):
        bad.append("the tester's own session is in the environment")
    print("\n".join(f"FAIL {b}" for b in bad) or "offline ok")
    return 1 if bad else 0


def run(keep: bool, kept: Path | None = None, plain: bool = True, models: bool = True) -> tuple[World | None, str, float]:
    start, w, error = time.time(), None, ""
    top = kept or Path(tempfile.mkdtemp(prefix="kds-parallel-")).resolve()
    try:
        w = World(top, new=not kept, plain=plain, models=models)
        if not kept:
            w.ask()
        w.recheck()
    except Exception as e:  # a broken run is no result, the others go on
        error = f"{type(e).__name__}: {e}"
    if not keep and not kept:
        try:
            remove(top)
        except OSError as e:
            print(f"could not remove {top}: {e}", file=sys.stderr)
    return w, error, time.time() - start


def main() -> int:
    global MODEL
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plain", action="store_true", help="ask in plain words, without the skill")
    ap.add_argument("--no-models", action="store_true", help="call the skill with no model named")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--recheck", nargs="+", type=Path, metavar="FOLDER", help="judge kept runs again, no tokens")
    ap.add_argument("--offline", action="store_true", help="check the seeded app and the checks, no tokens")
    ap.add_argument("--show", action="store_true", help="print the replies too")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--jobs", type=int, default=4, help="runs at the same time (default 4)")
    ap.add_argument("--keep", action="store_true", help="keep the folders, for --recheck")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if a.offline:
        return offline()
    MODEL = a.model
    cost = missed = broken = 0
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as pool:
        todo = [pool.submit(run, True, k.resolve()) for k in a.recheck] if a.recheck else [pool.submit(run, a.keep, plain=a.plain, models=not a.no_models) for _ in range(a.runs)]
        for f in concurrent.futures.as_completed(todo):
            w, error, took = f.result()
            print(f"{'broken' if error else 'cut' if w.cut else 'miss' if w.misses else 'ok':6} {took:5.0f}s  ${w.cost if w else 0:.2f}  {w.top if w and (a.keep or a.recheck) else ''}", flush=True)
            if error:
                print(f"       {error}")
                broken += 1
                continue
            if w.cut:  # what it did is shown, for a person to say whether it counts
                print(f"       cut off, not counted: {w.cut}")
                broken += 1
            for key, what in (CHECKS if w.plain else CHECKS | SKILL_CHECKS if w.models else ASK_CHECKS).items():
                print(f"       {'MISS' if key in w.misses else 'ok  '} {what}" + (f": {w.misses[key]}" if key in w.misses else ""))
            print("\n".join(f"       - {n}" for n in w.notes))
            if a.show:
                print("       --- reply\n" + "\n".join("       " + x for x in w.reply.splitlines()))
            cost += w.cost
            missed += bool(w.misses and not w.cut)
    print(f"\n{missed} of {len(todo)} runs missed something, {broken} broken or cut off · model {MODEL} · reported cost ${cost:.2f}")
    return 1 if missed or broken else 0


if __name__ == "__main__":
    sys.exit(main())
