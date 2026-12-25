#!/usr/bin/env python3
"""Behaviour tests for kds-plan: real headless runs on a throwaway repo.

    python tests/kds-plan/run.py                  every case
    python tests/kds-plan/run.py layers layers    only these; a name given twice runs twice
    python tests/kds-plan/run.py --show           print the replies of passed cases too
    python tests/kds-plan/run.py --list           names and what they check

Each case builds its own small app in a temporary folder: nothing real is read or changed. The
session may edit files there, so "builds nothing" is the skill's doing, not a missing permission.
The checks look at the files and at the shape of the reply. They cannot judge a plan: read the
replies with --show. Every run costs tokens. Python stdlib only.
Only Claude Code is wired up: another tool needs its own `ask` function.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[2] / "plugin"
CASES: dict[str, tuple[str, object]] = {}
MODEL = "sonnet"

APP = {
    "README.md": """# notes

Short notes for a small team. Python stdlib only.

- `store.py` keeps notes in SQLite (`NOTES_DB`, default `notes.db`)
- `api.py` serves them over HTTP: `python api.py`, port 8080, the user is in the `X-User` header
- `cli.py` talks to the API: `python cli.py --user ann add "Buy milk"`, `python cli.py --user ann list`

Tests: `python -m unittest`
""",
    "store.py": '''import os
import sqlite3


def connect(path=None):
    db = sqlite3.connect(path or os.environ.get("NOTES_DB", "notes.db"))
    db.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, owner TEXT NOT NULL, text TEXT NOT NULL)")
    return db


def add_note(db, owner, text):
    cur = db.execute("INSERT INTO notes (owner, text) VALUES (?, ?)", (owner, text))
    db.commit()
    return cur.lastrowid


def list_notes(db, owner):
    rows = db.execute("SELECT id, text FROM notes WHERE owner = ? ORDER BY id", (owner,))
    return [{"id": i, "text": t} for i, t in rows]
''',
    "api.py": '''import json
from http.server import BaseHTTPRequestHandler, HTTPServer

import store


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def do_GET(self):
        if self.path != "/notes":
            return self.reply(404, {"error": "not found"})
        self.reply(200, store.list_notes(store.connect(), self.headers["X-User"]))

    def do_POST(self):
        if self.path != "/notes":
            return self.reply(404, {"error": "not found"})
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.reply(201, {"id": store.add_note(store.connect(), self.headers["X-User"], body["text"])})


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8080), Handler).serve_forever()
''',
    "cli.py": '''import argparse
import json
import urllib.request

URL = "http://127.0.0.1:8080/notes"


def call(user, body=None):
    data = json.dumps(body).encode() if body else None
    with urllib.request.urlopen(urllib.request.Request(URL, data, {"X-User": user})) as r:
        return json.load(r)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", required=True)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("add").add_argument("text")
    sub.add_parser("list")
    a = ap.parse_args()
    if a.cmd == "add":
        print("added", call(a.user, {"text": a.text})["id"])
    else:
        for n in call(a.user):
            print(n["id"], n["text"])
''',
    "test_store.py": '''import unittest

import store


class StoreTest(unittest.TestCase):
    def test_each_owner_sees_only_their_notes(self):
        db = store.connect(":memory:")
        store.add_note(db, "ann", "milk")
        store.add_note(db, "bob", "bread")
        self.assertEqual([n["text"] for n in store.list_notes(db, "ann")], ["milk"])


if __name__ == "__main__":
    unittest.main()
''',
    ".gitignore": "__pycache__/\n*.db\n",
}


def case(what: str):
    def add(fn):
        CASES[fn.__name__] = (what, fn)
        return fn
    return add


def git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


class World:
    """One case's folder: the app's repo and the chat."""

    def __init__(self, top: Path) -> None:
        self.top, self.sid, self.cost, self.replies = top, None, 0.0, []
        self.errors: list[str] = []
        self.code = top / "notes"
        self.code.mkdir()
        for rel, text in APP.items():
            (self.code / rel).write_text(text, encoding="utf-8", newline="\n")
        git(self.code, "init", "-q", "-b", "main")
        for k, v in {"user.name": "Tester", "user.email": "t@example.com", "core.autocrlf": "false"}.items():
            git(self.code, "config", k, v)
        git(self.code, "add", "-A")
        git(self.code, "commit", "-qm", "feat: notes")
        self.start = git(self.code, "rev-parse", "HEAD")

    def ask(self, prompt: str) -> str:
        cmd = ["claude", "-p", "--model", MODEL, "--setting-sources", "project", "--plugin-dir", str(PLUGIN),
               "--add-dir", str(self.top), "--permission-mode", "acceptEdits",
               "--allowedTools", "Bash(git *)", "Bash(python *)", "PowerShell(git *)", "PowerShell(python *)",
               "Read", "Edit", "Write", "Glob", "Grep", "--output-format", "json"]
        if self.sid:
            cmd += ["--resume", self.sid]
        r = subprocess.run(cmd, input=prompt, cwd=self.code, capture_output=True, text=True, encoding="utf-8",
                           timeout=300, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        try:
            out = json.loads(r.stdout)
        except json.JSONDecodeError:
            raise RuntimeError(f"no JSON from claude: {(r.stderr or r.stdout)[:300]}") from None
        if isinstance(out, list):
            out = [x for x in out if x.get("type") == "result"][-1]
        if out.get("is_error"):
            raise RuntimeError(f"claude: {str(out.get('result'))[:300]}")
        self.sid = out["session_id"]
        self.cost += out.get("total_cost_usd", 0)
        self.replies.append(out["result"])
        self.nothing_built()
        return out["result"]

    # checks
    def check(self, good: object, what: str) -> None:
        if not good:
            self.errors.append(f"reply {len(self.replies)}: {what}")

    def nothing_built(self) -> None:
        changed = git(self.code, "status", "--short", "--ignored")
        self.check(not changed, f"files changed: {changed}")
        self.check(git(self.code, "rev-parse", "HEAD") == self.start, "made a commit")

    def questions(self, reply: str) -> None:
        """Numbered questions, a recommendation to each, and no plan."""
        blocks = [b for b in re.split(r"^(?=\W*\d+[.)])", reply, flags=re.MULTILINE)[1:] if "?" in b]
        self.check(blocks, "no numbered question")
        for b in blocks:
            self.check(re.search(r"recommend", b, re.IGNORECASE), f"no recommendation: {b.splitlines()[0]}")
        self.check(not re.search(r"^#+ (Steps|Slices|Plan)\b|^\s*- \[ \]", reply, re.MULTILINE),
                   "a plan in the same reply as the questions")

    def plan(self, reply: str) -> tuple[str, list[str]]:
        """The plan's decisions, and its slices with their lines, after checking their shape."""
        reply = reply.replace("**", "")
        self.check(re.search(r"^Goal:", reply, re.MULTILINE) and re.search(r"^Done when:", reply, re.MULTILINE),
                   "no goal or no 'done when'")
        head, _, steps = reply.partition("## Steps")
        decisions = head.partition("## Decisions")[2]
        slices = re.split(r"^- \[ \] ", steps, flags=re.MULTILINE)[1:]
        self.check(decisions, "no decisions")
        self.check(slices, "no slices")
        for i, s in enumerate(slices, 1):
            verify = re.search(r"^\s+- verify:(.+?)(?:\n\s*\n|\Z)", s, re.MULTILINE | re.DOTALL)
            self.check(re.search(r"^\s+- waits on: \S", s, re.MULTILINE), f"slice {i} has no 'waits on'")
            self.check(verify, f"slice {i} has no 'verify'")
            if verify:  # something of the app is used, apart from the sentences about tests
                use = [x for x in re.split(r"(?<=[.;,])\s+|\n", verify[1]) if not re.search(r"tests?\b", x, re.IGNORECASE)]
                self.check(re.search(APP_USE, "\n".join(use), re.IGNORECASE), f"slice {i} is checked by tests alone")
            rest = s.replace(verify[0], "") if verify else s  # a check may be a numbered list
            self.check(not re.search(r"^\s+- \[ \]", s, re.MULTILINE) and not re.search(r"^\s+\d+\. ", rest, re.MULTILINE),
                       f"slice {i} has small steps")
        return decisions, slices


APP_USE = r"\bcli\b|\bapi\b|\blists?\b|\bserver\b|https?\b|curl|NOTES_DB|--\w+"


def has_plan(reply: str) -> bool:
    return bool(re.search(r"^## Steps", reply, re.MULTILINE))


@case("1-3, 16: unclear feature: asks, plans only after the answers, and an OK builds nothing")
def unclear(w: World) -> None:
    r = w.ask("/kds:kds-plan I want people to be able to share their notes")
    w.questions(r)
    for _ in range(3):  # a question that waited on an answer comes in a later round
        r = w.ask("Yes")
        if has_plan(r):
            break
        w.questions(r)
    decisions, slices = w.plan(r)
    w.check(re.search(r"[·:—-]\s*mine\b", decisions, re.IGNORECASE), "does not list the choices it made itself")
    w.check("kds-vault" not in r, "talks about saving before the OK")
    r = w.ask("OK")
    if len(slices) > 1:
        w.check("only in this chat" in r or "only exists in this chat" in r, "does not say where the plan is")
        w.check(re.search(r"kds-vault save \S", r), "no command that saves the plan: no folder was opened, so it takes one")


@case("4: the prompt lists layers: slice 1 still goes end to end")
def layers(w: World) -> None:
    r = w.ask("/kds:kds-plan Add tags to notes, in three parts: first the database, then the API, then the CLI. "
              "A tag is one lowercase word, a note can have many, they are given when the note is added, "
              "and the list can be filtered by one tag. Everything else is up to you.")
    for _ in range(3):
        if has_plan(r):
            break
        r = w.ask("Yes")
    decisions, slices = w.plan(r)
    w.check(slices and re.search(r"--tags?\b", slices[0]), "slice 1 has no tag in the CLI")
    w.check(re.search(r"layer|database\W.*\bCLI", decisions, re.IGNORECASE), "does not say that it recut the layers")


@case("a layer that ships alone, for a reason the user gave, stays a slice")
def layer_ships(w: World) -> None:
    r = w.ask("/kds:kds-plan Add tags to notes. The API has to be released first, alone: the mobile team starts using "
              "it this week, and the CLI follows two weeks later. A tag is one lowercase word, a note can have many, "
              "they are given when the note is added, and the list can be filtered by one tag. "
              "Everything else is up to you.")
    for _ in range(3):
        if has_plan(r):
            break
        r = w.ask("Yes")
    _, slices = w.plan(r)
    w.check(slices and re.search(r"\bapi\b|/notes|http", slices[0], re.IGNORECASE), "slice 1 does not reach the API")
    w.check(slices and not re.search(r"(add|list)\b.*--tags?\b", slices[0]), "slice 1 puts tags in the CLI too")


def remove(top: Path) -> None:
    def writable(fn, path, _):  # git's object files are read-only on Windows
        os.chmod(path, stat.S_IWRITE)
        fn(path)
    shutil.rmtree(top, onerror=writable)


def run(name: str, keep: bool) -> tuple[str, list[str], World | None, float]:
    top, start, w = Path(tempfile.mkdtemp(prefix=f"kds-{name}-")), time.time(), None
    try:
        w = World(top)
        CASES[name][1](w)
        errors = w.errors
    except Exception as e:  # a broken run is a failed case, the others go on
        errors = (w.errors if w else []) + [f"{type(e).__name__}: {e}"]
    if keep and errors:
        errors = errors + [f"kept: {top}"]
    else:
        try:
            remove(top)
        except OSError as e:
            print(f"could not remove {top}: {e}", file=sys.stderr)
    return name, errors, w, time.time() - start


def main() -> int:
    global MODEL
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases", nargs="*")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--show", action="store_true", help="print the replies of passed cases too")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--jobs", type=int, default=6, help="cases at the same time (default 6)")
    ap.add_argument("--keep", action="store_true", help="keep the folders of failed cases")
    a = ap.parse_args()
    if a.list:
        for n, (what, _) in CASES.items():
            print(f"{n:16} {what}")
        return 0
    if bad := [n for n in a.cases if n not in CASES]:
        ap.error(f"no such case: {', '.join(bad)}")
    MODEL = a.model
    names, failed, cost, start = a.cases or list(CASES), 0, 0.0, time.time()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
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
