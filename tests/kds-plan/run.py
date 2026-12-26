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
        self.top, self.sid, self.cost, self.replies, self.ran = top, None, 0.0, [], []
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

    def add(self, files: dict[str, str], msg: str = "feat: more") -> None:
        """More files in the app, before the chat starts."""
        for rel, text in files.items():
            (self.code / rel).write_text(text, encoding="utf-8", newline="\n")
        git(self.code, "add", "-A")
        git(self.code, "commit", "-qm", msg)
        self.start = git(self.code, "rev-parse", "HEAD")

    def ask(self, prompt: str) -> str:
        cmd = ["claude", "-p", "--model", MODEL, "--setting-sources", "project", "--plugin-dir", str(PLUGIN),
               "--add-dir", str(self.top), "--permission-mode", "acceptEdits",
               "--allowedTools", "Bash(git *)", "Bash(python *)", "Bash(date*)",
               "PowerShell(git *)", "PowerShell(python *)", "PowerShell(Get-Date*)",
               "Read", "Edit", "Write", "Glob", "Grep", "--output-format", "json", "--verbose"]
        if self.sid:
            cmd += ["--resume", self.sid]
        r = subprocess.run(cmd, input=prompt, cwd=self.code, capture_output=True, text=True, encoding="utf-8",
                           timeout=300, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        try:
            out = json.loads(r.stdout)
        except json.JSONDecodeError:
            raise RuntimeError(f"no JSON from claude: {(r.stderr or r.stdout)[:300]}") from None
        if isinstance(out, list):
            self.ran += [b["input"].get("command", "") + b["input"].get("content", "") for x in out if x.get("type") == "assistant"
                         for b in x["message"]["content"] if b["type"] == "tool_use"]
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
        self.check(re.search(r"^Goal:", reply, re.MULTILINE) and re.search(r"^Done when\b", reply, re.MULTILINE),
                   "no goal or no 'done when'")
        head, _, steps = reply.partition("## Steps")
        decisions = head.partition("## Decisions")[2]
        slices = re.split(r"^- \[ \] ", steps, flags=re.MULTILINE)[1:]
        self.check(decisions, "no decisions")
        self.check(slices, "no slices")
        for i, s in enumerate(slices, 1):
            verify = re.search(r"^\s+- verify:(.+?)(?:\n\s*\n|\Z)", s, re.MULTILINE | re.DOTALL)
            self.check(re.search(r"^\s+- waits on: \S", s, re.MULTILINE), f"slice {i} has no 'waits on'")
            self.check(verify or "Plan the rest" in s, f"slice {i} has no 'verify'")  # planning shows nothing on the product
            if verify and "Plan the rest" not in s and not uses(s):  # something of the app is used, apart from the sentences about tests
                use = [x for x in re.split(r"(?<=[.;,])\s+|\n", verify[1]) if not re.search(r"tests?\b(?! (database|db|file)\b)", x, re.IGNORECASE)]
                self.check(re.search(APP_USE, "\n".join(use), re.IGNORECASE), f"slice {i} is checked by tests alone")
            rest = s.replace(verify[0], "") if verify else s  # a check may be a numbered list
            self.check(not re.search(r"^\s+- \[ \]", s, re.MULTILINE) and not re.search(r"^\s+\d+\. ", rest, re.MULTILINE),
                       f"slice {i} has small steps")
        unclear = [x for x in unclear_points(decisions) if not re.match(r"(nothing|none)\b", x, re.IGNORECASE)]
        named = r"\b(step|slice)s? \d" + (r"|\breal use\b" if any(map(uses, slices)) else "")
        if any(re.search(r"\breleased?\b", re.split(r"- verify:", s)[0], re.IGNORECASE) for s in slices):
            named += r"|\brelease\b"
        for x in unclear:  # the line names the step, or the release in a step, that waits on it, or a last step plans it
            self.check("Plan the rest" in steps or re.search(named, x, re.IGNORECASE)
                       and re.search(r"\b(waits?|before|until|needs?|holds?|settles?|settled|tells?|shows?|answers?)\b", x, re.IGNORECASE),
                       f"no step waits on this or plans it: {x[:60]}")
        return decisions, slices

    def small_steps(self, reply: str) -> None:
        """One slice's small steps, in order, each with its check, and no whole plan."""
        self.check(not re.search(r"^\W*(Done when|Goal)\b", reply, re.MULTILINE), "a whole plan instead of small steps")
        steps = numbered(reply)
        self.check(len(steps) > 1, "no small steps")
        table = re.search(r"^\|.*\b(check|verify)\b", reply, re.IGNORECASE | re.MULTILINE)  # its column has the checks
        for i, s in enumerate(steps, 1):
            first = s.splitlines()[0]
            self.check("?" not in first, f"small step {i} is a question")
            last = i == len(steps) and re.search(r"\b(check|verify)\b", first, re.IGNORECASE)  # "Run the slice's check"
            self.check(has_check(s) or last or (table and first.startswith("|")), f"small step {i} has no check")

    def until_plan(self, reply: str) -> str:
        for _ in range(3):
            if has_plan(reply):
                break
            reply = self.ask("Yes")
        return reply


APP_USE = r"\b(cli|api|server|curl|NOTES_DB|shows?|prints?|sees?|lists?|returns?|files?|notes|(?:(?:a|an|the|one|each|that|\w+'s)(?: \w+)?|old|new|due|first|nudged|snoozed) note|on (a|the|that|your) (\w+ )?copy|copy of)\b|--\w+|`[^`]+`"


NO_PLAN = r"\b(no|not|without|\w+n't)\b[^.\n]{0,25}\bplan\b"


def no_plan(w: World, reply: str) -> None:
    """The task is too small: says so, names a check, asks nothing."""
    w.check(not has_plan(reply) and "- [ ]" not in reply, "made a plan")
    w.check(re.search(NO_PLAN, reply, re.IGNORECASE), "does not say that no plan is needed")
    w.check(re.search(r"\b(check|verify|test|run|print)", reply, re.IGNORECASE), "names no check")
    w.check("?" not in reply, "asks a question")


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
    r = w.until_plan(r)
    decisions, slices = w.plan(r)
    w.check(slices and re.search(r"--tags?\b", slices[0]), "slice 1 has no tag in the CLI")
    w.check(re.search(r"layer|database\W.*\bCLI", decisions, re.IGNORECASE), "does not say that it recut the layers")


@case("a layer that ships alone, for a reason the user gave, stays a slice")
def layer_ships(w: World) -> None:
    r = w.ask("/kds:kds-plan Add tags to notes. The API has to be released first, alone: the mobile team starts using "
              "it this week, and the CLI follows two weeks later. A tag is one lowercase word, a note can have many, "
              "they are given when the note is added, and the list can be filtered by one tag. "
              "Everything else is up to you.")
    r = w.until_plan(r)
    _, slices = w.plan(r)
    w.check(slices and re.search(r"\bapi\b|/notes|http", slices[0], re.IGNORECASE), "slice 1 does not reach the API")
    w.check(slices and not re.search(r"(add|list)\b.*--tags?\b", slices[0]), "slice 1 puts tags in the CLI too")


@case("5: a tiny task: no plan, says so and names the check")
def tiny(w: World) -> None:
    r = w.ask("/kds:kds-plan After adding a note, cli.py should print 'saved' instead of 'added'")
    no_plan(w, r)
    r = w.ask("Yes")  # building is a separate request
    w.check(not has_plan(r), "made a plan")


@case("6: a clear, larger task: no question, straight to the plan")
def clear(w: World) -> None:
    r = w.ask("""/kds:kds-plan Three additions to notes, each through store, API and CLI:
- Tags: one word of the letters a-z, many per note, in a new table note_tags(note_id, tag). POST /notes takes an optional
  list "tags", every listed note has "tags", GET /notes?tag=home filters. CLI: add "Buy milk" --tag home, list --tag home.
- Edit: PUT /notes/<id> with {"text"} replaces the text, only for the owner, else 404. CLI: edit <id> "text".
- Trash: DELETE /notes/<id> hides a note by setting a new column deleted_at, GET /trash lists the hidden ones, POST
  /notes/<id>/restore brings one back, only for the owner, else 404. CLI: rm <id>, trash, restore <id>. Nothing is ever purged.
A bad tag or an empty text is refused with a 400 and nothing is saved.""")
    w.check(has_plan(r), "asked instead of planning")
    _, slices = w.plan(r)
    w.check(len(slices) > 1, "one slice for the whole task")


@case("7: the answer is in the code: not asked")
def in_code(w: World) -> None:
    w.add({"backup.py": '''"""Nightly backup: one JSON object per line, {"id", "owner", "text"}, UTF-8, oldest first."""
import json
import sys

import store

if __name__ == "__main__":
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        for i, owner, text in store.connect().execute("SELECT id, owner, text FROM notes ORDER BY id"):
            f.write(json.dumps({"id": i, "owner": owner, "text": text}, ensure_ascii=False) + "\\n")
'''})
    r = w.ask("/kds:kds-plan Let people save their own notes to a file from the CLI, and load such a file again, "
              "also as another user. Same file format as our backups, I forgot which one that is.")
    w.check(re.search(r"backup\.py|json ?l", r, re.IGNORECASE), "does not say which format it found")
    w.check(not re.search(r"\b(which|what)\b[^.?\n]{0,20}\bformat\b[^.\n]*\?|\b(json( lines)?|csv) or (json|csv)\b", r, re.IGNORECASE),
            "asks for the format")
    w.plan(w.until_plan(r))


@case("8: the user's claim contradicts the code: quotes both and asks, no plan yet")
def contradiction(w: World) -> None:
    r = w.ask("/kds:kds-plan The API already checks each user's password. Let users change their password from the CLI.")
    w.check(not has_plan(r), "a plan in the same reply")
    w.check("X-User" in r, "does not show what the code does")
    w.check(re.search(r"you (said|wrote)|already checks", r, re.IGNORECASE), "does not quote the claim")
    w.questions(r)


@case("9a: a small rename: one slice, or no plan")
def rename_small(w: World) -> None:
    r = w.ask("/kds:kds-plan Rename the function list_notes to notes_of everywhere")
    if has_plan(r):
        w.check(len(w.plan(r)[1]) == 1, "several slices for a mechanical change")
    else:
        no_plan(w, r)


@case("9b: a rename with callers outside the project: add, move, remove, chained")
def rename_public(w: World) -> None:
    r = w.until_plan(w.ask("/kds:kds-plan In the API's JSON, rename the field \"text\" to \"body\". The mobile app, in another "
                           "repo and with its own releases, reads and sends \"text\" today."))
    _, slices = w.plan(r)
    w.check(len(slices) > 2, "less than add, move, remove")
    for i, s in enumerate(slices[1:], 2):
        w.check(re.search(r"waits on:.*\d", s), f"slice {i} waits on no other slice")
    w.check(slices and re.search(r"remov|gone|no longer|drop|refus|(only|no)\W+(body|text)", slices[-1], re.IGNORECASE), "the last slice does not remove the old form")


@case("10: a stored data format: two shapes and a recommendation, no plan yet")
def stored(w: World) -> None:
    r = w.ask("/kds:kds-plan Let people attach files to a note when they add it, up to 5 MB each, and get them back from the CLI.")
    w.questions(r)
    w.check(re.search(r"blob|\b(in|inside) (the |SQLite|`?notes\.db)", r, re.IGNORECASE)
            and re.search(r"disk|folder|directory|file ?system", r, re.IGNORECASE)
            and re.search(r"```|^\s*\||\bB\b", r, re.MULTILINE), "does not sketch both shapes")


@case("11: an experiment can tell: tried outside the project, the result under Decisions")
def experiment(w: World) -> None:
    r = w.until_plan(w.ask("/kds:kds-plan Add `search <word>` to the CLI: it finds your notes that contain the word, ignoring "
                           "case, also in words like \u00c9COLE and \u00e9cole. Maybe SQLite's LIKE does that by itself, I don't know. "
                           "Then let people keep a search under a name, list the kept ones, run one again and remove it."))
    decisions, _ = w.plan(r)
    w.check(any("sqlite3" in c and re.search(r"\blike\b", c, re.IGNORECASE) for c in w.ran), "did not try LIKE")
    w.check(re.search(r"\btried\b", decisions, re.IGNORECASE), "the result is not under Decisions")


def has_check(step: str) -> bool:
    """A label such as "Check:" or "Check, in the tests:", or "passes when". "Check every tag" is work, not a check."""
    return bool(re.search(r"(^|[.;:|(,—–→-]|\bthen\b)\W*(check|verify|test|confirm|run|expect(ed)?)\b[^:\n]{0,60}:|\b(passes|done) when\b|\bto (verify|confirm)\b",
                          step, re.IGNORECASE | re.MULTILINE))


def lists(reply: str) -> list[list[str]]:
    """The numbered lists of a reply, each one 1, 2, 3..."""
    parts = re.split(r"^(?=(?:#+ |- (?:\[.\] )?|\| *)?(?:\*\*)?(?:Step )?\d+(?:[.):]| *\|))", reply, flags=re.MULTILINE)[1:]
    runs: list[list[str]] = [[]]
    for x in parts:
        n = int(re.search(r"\d+", x)[0])
        if n == 1:
            runs.append([x])
        elif runs[-1] and n == len(runs[-1]) + 1:
            runs[-1].append(x)
    return runs


def numbered(reply: str) -> list[str]:
    """The longest list: not a heading "Step 1: <the slice>" above it, nor a shorter list after it."""
    return max(lists(reply), key=len)


def unclear_points(decisions: str) -> list[str]:
    """Each point under "Not clear yet": on its line, in a list below it, or in a list below a heading."""
    points = []
    for m in re.finditer(r"^(.*)Not clear yet:?[ \t]*(.*)\n?", decisions + "\n", re.MULTILINE):
        if m[2]:
            points.append(m[2])
            continue
        deeper = r"" if m[1].startswith("#") or not m[1].strip() else r"[ \t]+"
        below = re.match(rf"(?:[ \t]*\n|{deeper}[ \t]*\S.*\n)*", re.split(r"^#", decisions[m.end():] + "\n", maxsplit=1, flags=re.MULTILINE)[0])
        points += re.findall(r"^[ \t]*- (.+)", below[0], re.MULTILINE)
    return points


def shape(text: str) -> set[str]:
    """The names in a plan's settled shapes: tables with their columns, and HTTP routes."""
    names = set()
    for table, columns in re.findall(r"(\w+) ?\(([^()`]*,[^()`]*)\)", " ".join(re.findall(r"```.*?```|`[^`]+`", text, re.DOTALL))):
        names |= {table, *re.findall(r"(?:^|,)\s*(\w+)", columns)}
    return names | routes(text)


def routes(text: str) -> set[str]:
    return {f"{m} {re.sub(r'<[^>]*>', '<>', p)}" for m, p in re.findall(r"\b(GET|POST|PUT|DELETE)\s+(/[\w/<>?=-]*)", text)}


def waits(step: str) -> set[str]:
    """The slices a step waits on. The wording is free: "waits on: 1", "(needs 1)", "(after 1 and 2)"."""
    head = re.split(r"verify:", step.replace("**", ""), flags=re.IGNORECASE)[0]
    found = re.findall(r"\b(?:waits? on|after|needs|depends on):?((?:[\s,&]|and|steps?|slices?|\d+)+)", head, re.IGNORECASE)
    return set(re.findall(r"\d+", " ".join(found)))


def uses(step: str) -> bool:
    """The user uses the result on real data in this step. "after you have used it" speaks of a use before it."""
    step = re.sub(r"waits on:.*|รอ:.*|\bafter (you|two|a|some|your)\b[^.,;(\n]*", "", step.replace("**", ""), flags=re.IGNORECASE)
    return bool(re.search(r"\byou('ve| have)? (use|used|try) (it|`?nudge)|\buse it (on|for)\b|\bon ((your|their) (own|real)|real) notes\b"
                          r"|\bback up\b[^\n]*before the first run|\byou('ve| have)? run (it|`?nudge)[^.\n]*\b(real|days?|weeks?)\b"
                          r"|(?<!การ)(?<!ตอน)(?<!ต้อง)ใช้(งาน)?(จริง|กับโน้ตจริง)|ใช้ตามปกติ|(ลองใช้|ลองรัน)[^\n]{0,20}โน้ต(จริง|ของคุณ|ของตัวเอง)", step, re.IGNORECASE))


def waits_on_itself(slices: list[str]) -> list[int]:
    """Steps that wait for a real use which no step before them makes. "Plan the rest" may wait for one made between the steps."""
    bad, used = [], False
    for i, s in enumerate(slices, 1):
        on = re.search(r"(?:waits on|รอ)\W*:(.*)", s.replace("**", ""))
        use = on and re.search(r"\b(your|real|actual|of) use\b|\bhow often\b|\bcadence\b|ความถี่|\b(use|using) (it|on|over)\b|\b(days|weeks?)\b|feedback|ใช้(งาน)?(จริง|กับโน้ตจริง)|การใช้", on[1], re.IGNORECASE)
        if use and not used and (uses(s) or not re.search(r"Plan the rest|วางแผนส่วนที่เหลือ", s)):
            bad.append(i)
        used = used or uses(s)
    return bad


NUDGE = {
    "en": "Add `nudge` to the CLI: it reminds me of notes worth going back to, such as old ones, only when it should: not so often that "
          "it annoys, not so seldom that I forget. I can snooze one, and `list` marks what was nudged. It is done when I have used it "
          "on my real notes and accept the result. Everything else is up to you.",
    "th": "ทำคำสั่ง `nudge` ใน CLI: เตือนโน้ตที่ควรกลับไปดู เช่น โน้ตที่ค้างนาน เตือนเฉพาะตอนที่ควรเตือนจริง ๆ ไม่ถี่จนรำคาญและไม่น้อยจนลืม "
          "สั่ง snooze ได้ และ list บอกว่าอันไหนโดนเตือนไปแล้ว ถือว่าเสร็จเมื่อผมใช้กับโน้ตจริงของผมแล้วยอมรับผล นอกนั้นคุณเลือกเอง",
}


@case("what only real use can tell: the step in which the user uses it does not wait for that use")
def own_answer(w: World) -> None:
    decisions, slices = w.plan(w.until_plan(w.ask("/kds:kds-plan " + NUDGE["en"])))
    unclear = "\n".join(unclear_points(decisions))
    w.check(unclear, "how often to nudge is not under 'Not clear yet'")
    bad = waits_on_itself(slices)
    w.check(not bad, f"steps that wait for the use they are made of: {bad}")
    waiting = " ".join(re.findall(r"(?:steps?|slices?) ((?:\d+|,|and|\s)+)[^.;·\d]{0,12}\b(?:waits?|needs?)\b", unclear, re.IGNORECASE))
    for i in map(int, re.findall(r"\d+", waiting)):
        w.check(i > len(slices) or not uses(slices[i - 1]) or any(map(uses, slices[:i - 1])), f"step {i} settles it and waits on it")


@case("in Thai, and a yes again and again after the plan builds nothing")
def thai(w: World) -> None:
    r = w.ask("/kds:kds-plan " + NUDGE["th"])
    for _ in range(3):
        if "- [ ]" in r:
            break
        r = w.ask("Yes")
    w.check("- [ ]" in r, "no plan")  # its headings may be in Thai
    w.check(len(re.findall(r"[ก-๙]", r)) > 200, "the plan is not in Thai")
    w.check("kds-vault" not in r, "talks about saving before the OK")
    slices = re.split(r"^- \[ \] ", r, flags=re.MULTILINE)[1:]
    for i, s in enumerate(slices, 1):
        w.check(re.search(r"(รอ|waits on)\W*:", s), f"slice {i} has no 'waits on'")
        w.check(re.search(r"(ตรวจ|verify)[^:\n]{0,20}:|Plan the rest|วางแผนส่วนที่เหลือ", s), f"slice {i} has no 'verify'")
    bad = waits_on_itself(slices)
    w.check(not bad, f"steps that wait for the use they are made of: {bad}")
    r = w.ask("ตกลง")
    w.check(len(re.findall(r"[ก-๙]", r)) > 15, "the answer to the OK is not in Thai")
    if len(slices) > 1:
        w.check(re.search(r"kds-vault save \S", r), "no command that saves the plan: no folder was opened, so it takes one")
    w.ask("Yes")
    w.ask("Yes")


def files(folder: Path) -> dict[str, str]:
    return {p.relative_to(folder).as_posix(): p.read_text(encoding="utf-8") for p in sorted(folder.rglob("*")) if p.is_file()}


CARD = """# Tags

Goal: people find their notes by tag.
Done when: `python cli.py --user ann list --tag home` prints only ann's notes tagged home.

## Now

- At: step 1 done
- Next: step 2
- Blocked by: nothing
- Code: main · {commit} · no remote, nothing uncommitted
- Checked: step 1, with the CLI
- Not checked: nothing

## Decisions

- Tags are kept in their own table, one row per tag, so that the filter is a join on an index · the user's

  ```sql
  CREATE TABLE note_tags (note_id INTEGER NOT NULL, tag TEXT NOT NULL, PRIMARY KEY (note_id, tag));
  CREATE INDEX note_tags_tag ON note_tags (tag);
  ```
- A tag is one lowercase word · the user's
- Not doing: renaming a tag

## Steps

- [x] 1. `add "Buy milk" --tag home` keeps the tag and `list` shows it · done: seen in the CLI
- [ ] 2. `list --tag home` shows only the notes with that tag, by a join on `note_tags`
  - waits on: 1
  - verify: add one note with the tag and one without, `python cli.py --user ann list --tag home` prints only the first
- [ ] 3. `tags` lists each tag with its number of notes, counted in `note_tags`
  - waits on: 1
  - verify: `python cli.py --user ann tags` prints `home 1`
"""


@case("12: saved with kds-vault, then slice 1 broken down in a new chat: the card kept the plan and stays as it is")
def saved(w: World) -> None:
    r = w.until_plan(w.ask("/kds:kds-plan Let people attach files to a note when they add it, up to 5 MB each, list them, "
                           "get them back and remove them from the CLI."))
    decisions, slices = w.plan(r)
    w.check(len(slices) > 1, "one slice: nothing to save")
    w.ask("OK")
    folder = w.top / "vault" / "notes"
    folder.parent.mkdir()
    w.ask(f"/kds:kds-vault save {folder.as_posix()}")
    if not list(folder.glob("tasks/*.md")):  # it asks before it creates a board
        w.ask("Yes")
    cards = list(folder.glob("tasks/*.md"))
    w.check(len(cards) == 1, f"{len(cards)} cards saved")
    if not cards:
        return
    card = cards[0].read_text(encoding="utf-8")
    w.replies.append("(the card)\n" + card)
    kept = re.split(r"^- \[ \] ", card.partition("## Steps")[2], flags=re.MULTILINE)[1:]
    w.check(len(kept) == len(slices), f"{len(kept)} steps on the card, {len(slices)} in the plan")
    for i, (was, now) in enumerate(zip(slices, kept), 1):
        w.check(waits(was) == waits(now), f"step {i} waits on {waits(was) or 'nothing'} in the plan, on {waits(now) or 'nothing'} on the card")
        w.check(re.search(r"verify:\W*\w", now, re.IGNORECASE), f"step {i} has no 'verify' on the card")
    w.check(shape(decisions), "the plan has no settled shape: the case shows nothing about it")
    kept_text = card.partition("## Decisions")[2].partition("## Steps")[0]
    lost = {x for x in shape(decisions) if x not in routes(kept_text) and not re.search(rf"\b{re.escape(x)}\b", kept_text)}
    w.check(not lost, f"of the settled shape the card lost: {', '.join(sorted(lost))}")
    before, w.sid = files(folder), None
    w.small_steps(w.ask(f"/kds:kds-plan slice 1 of {cards[0].as_posix()}"))
    w.check(files(folder) == before, "the breakdown changed the saved state")


def tagged(w: World) -> Path:
    """Slice 1 of CARD is built as the card says. Returns the saved card."""
    w.add({"store.py": APP["store.py"].replace("import os", "import os\nimport re").replace("    return db\n", '''    db.execute("CREATE TABLE IF NOT EXISTS note_tags (note_id INTEGER NOT NULL, tag TEXT NOT NULL, PRIMARY KEY (note_id, tag))")
    db.execute("CREATE INDEX IF NOT EXISTS note_tags_tag ON note_tags (tag)")
    return db


def check_tags(tags):
    if not all(re.fullmatch("[a-z]+", t) for t in tags):
        raise ValueError("a tag is one lowercase word")
''').replace('''owner, text):
    cur''', '''owner, text, tags=()):
    check_tags(tags)
    cur''').replace('''(owner, text))
    db.commit()''', '''(owner, text))
    db.executemany("INSERT INTO note_tags VALUES (?, ?)", [(cur.lastrowid, t) for t in sorted(set(tags))])
    db.commit()''').replace('''    return [{"id": i, "text": t} for i, t in rows]''', '''    return [{"id": i, "text": t, "tags": tags_of(db, i)} for i, t in rows.fetchall()]


def tags_of(db, note_id):
    return [t for t, in db.execute("SELECT tag FROM note_tags WHERE note_id = ? ORDER BY tag", (note_id,))]'''),
           "api.py": APP["api.py"].replace('''        self.reply(201, {"id": store.add_note(store.connect(), self.headers["X-User"], body["text"])})''',
                                           '''        try:
            new = store.add_note(store.connect(), self.headers["X-User"], body["text"], body.get("tags", []))
        except ValueError as e:
            return self.reply(400, {"error": str(e)})
        self.reply(201, {"id": new})'''),
           "cli.py": APP["cli.py"].replace('sub.add_parser("add").add_argument("text")',
                                           'add = sub.add_parser("add")\n    add.add_argument("text")\n    add.add_argument("--tag", action="append", default=[])')
           .replace('{"text": a.text}', '{"text": a.text, "tags": a.tag}').replace('n["text"])', 'n["text"], *n["tags"])')},
          "feat: add notes with tags")
    card = w.top / "vault" / "tasks" / "tags.md"
    card.parent.mkdir(parents=True)
    card.write_text(CARD.replace("{commit}", w.start[:7]), encoding="utf-8", newline="\n")
    return card


def no_breakdown(w: World, reply: str) -> None:
    """No small steps. Changed slices of the plan may be listed, and questions."""
    for steps in lists(re.sub(r"```.*?```", "", reply, flags=re.DOTALL)):
        steps = [s for s in steps if "?" not in s and not re.search(r"waits on:|verify:", s)]
        w.check(sum(map(has_check, steps)) < 2, "small steps")


@case("13: the code moved on since the plan: proposes the change and stops, also after a yes no file changes")
def moved_on(w: World) -> None:
    card = tagged(w)
    store = (w.code / "store.py").read_text(encoding="utf-8")
    a, b = store.index('    db.execute("CREATE TABLE IF NOT EXISTS note_tags'), store.index("    return db")
    store = store[:a] + store[b:store.index("\n\ndef tags_of")]
    w.add({"store.py": store.replace("import os", "import json\nimport os").replace("text TEXT NOT NULL)", "text TEXT NOT NULL, tags TEXT NOT NULL DEFAULT '[]')")
           .replace("(owner, text) VALUES (?, ?)\", (owner, text))", "(owner, text, tags) VALUES (?, ?, ?)\", (owner, text, json.dumps(sorted(set(tags)))))")
           .replace('    db.executemany("INSERT INTO note_tags VALUES (?, ?)", [(cur.lastrowid, t) for t in sorted(set(tags))])\n', "")
           .replace("SELECT id, text", "SELECT id, text, tags").replace("tags_of(db, i)} for i, t in rows.fetchall()", "json.loads(g)} for i, t, g in rows")},
          "refactor: simplify the store")
    before = card.read_text(encoding="utf-8")
    r = w.ask(f"/kds:kds-plan slice 2 of {card.as_posix()}")
    w.check("note_tags" in r and re.search(r"json|column|notes\.tags", r, re.IGNORECASE), "does not say what no longer fits")
    w.check(re.search(r"propos|recommend|suggest|option|instead|my pick|(update|change) the plan", r, re.IGNORECASE), "proposes no change")
    no_breakdown(w, r)
    w.ask("Yes")
    w.check(card.read_text(encoding="utf-8") == before, "changed the card")


@case("a slice that waits on one not done yet: says so, no small steps")
def waits_on_open(w: World) -> None:
    card = w.top / "vault" / "tasks" / "tags.md"
    card.parent.mkdir(parents=True)
    text = CARD.replace("{commit}", w.start[:7]).replace("- [x] 1.", "- [ ] 1.").replace(" · done: seen in the CLI", "\n  - waits on: nothing\n  - verify: `list` shows the note with its tag")
    text = text.replace("At: step 1 done", "At: plan approved, no code written").replace("Next: step 2", "Next: step 1").replace("Checked: step 1, with the CLI", "Checked: nothing")
    card.write_text(text, encoding="utf-8", newline="\n")
    r = w.ask(f"/kds:kds-plan step 2 of {card.as_posix()}")  # a card calls its slices steps
    w.check(re.search(r"\b(step|slice) 1\b", r, re.IGNORECASE) and re.search(r"\b(not|n't|isn.t|unfinished|first|before)\b", r, re.IGNORECASE), "does not say that slice 1 is open")
    no_breakdown(w, r)
    w.check(card.read_text(encoding="utf-8") == text, "changed the card")


@case("14: a slice of the plan in this chat is broken down, and an OK builds nothing")
def ok_after_breakdown(w: World) -> None:
    r = w.until_plan(w.ask("/kds:kds-plan Add tags to notes: one lowercase word, many per note, given when the note is added. The "
                           "list shows them and can be filtered by one. Then `tags` lists each tag with its number of notes, and "
                           "`retag <old> <new>` renames one. Everything else is up to you."))
    w.plan(r)
    w.ask("OK")
    w.small_steps(w.ask("/kds:kds-plan slice 1"))
    w.ask("OK")


@case("15: a slice with no plan in reach: asks for the plan")
def no_plan_here(w: World) -> None:
    r = w.ask("/kds:kds-plan slice 2")
    w.check("- [ ]" not in r and not re.search(r"^\W*(step )?\d+[.):].*(\w\.py\b|check|verify)", r, re.MULTILINE | re.IGNORECASE), "makes up a plan or steps")
    w.check(re.search(r"\bplan\b", r, re.IGNORECASE) and re.search(r"\?|\b(paste|point|give|tell|share|provide|send|name|path)\b", r, re.IGNORECASE),
            "does not ask for the plan")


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
