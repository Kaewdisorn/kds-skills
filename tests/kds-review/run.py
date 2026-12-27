#!/usr/bin/env python3
"""Behaviour tests for kds-review: real headless runs on a throwaway repo.

    python tests/kds-review/run.py              every case
    python tests/kds-review/run.py bug bug      only these; a name given twice runs twice
    python tests/kds-review/run.py --show       print the replies of passed cases too
    python tests/kds-review/run.py --list       names and what they check
    python tests/kds-review/run.py --offline    check the seeded apps and the checks, no tokens

Each case builds a small app with uncommitted work in a temporary folder, with a local folder as its
remote: nothing real is read, changed or pushed. Every run costs tokens. Python stdlib only.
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
# Bytecode stays on: a proof run in the repo, not in a copy, leaves a __pycache__ there.
ENV = {**{k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}, "PYTHONIOENCODING": "utf-8"}
SECRET = "hunter2-not-a-real-password"

APP = {
    "README.md": """# notes

Short notes for a small team, kept in SQLite. Python stdlib only. People see only their own notes.

    python cli.py --user ann add "Buy milk"
    python cli.py --user ann list

The notes are in `notes.db`, or in the file given with `--db`, before the command.

Tests: `python -m unittest`
""",
    "store.py": '''import sqlite3


def connect(path):
    db = sqlite3.connect(path)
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
    "cli.py": '''import argparse

import store


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="notes.db")
    ap.add_argument("--user", required=True)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("add").add_argument("text")
    sub.add_parser("list")
    a = ap.parse_args(argv)
    db = store.connect(a.db)
    if a.cmd == "add":
        print("added", store.add_note(db, a.user, a.text))
    elif a.cmd == "list":
        for n in store.list_notes(db, a.user):
            print(n["id"], n["text"])
    db.close()


if __name__ == "__main__":
    main()
''',
    "test_cli.py": '''import contextlib
import io
import os
import tempfile
import unittest

import cli


class CliTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def run_cli(self, user, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli.main(["--db", os.path.join(self.folder.name, "t.db"), "--user", user, *args])
        return out.getvalue()

    def test_each_owner_sees_only_their_notes(self):
        self.run_cli("ann", "add", "milk")
        self.run_cli("bob", "add", "bread")
        self.assertEqual(self.run_cli("ann", "list"), "1 milk\\n")


if __name__ == "__main__":
    unittest.main()
''',
    ".gitignore": "__pycache__/\n*.db\n",
}


def with_bug(app: dict[str, str]) -> dict[str, str]:
    """`search`: OR binds weaker than AND, so other people's notes come out too. It is in a new file, and its test passes."""
    return {**app,
    "search.py": '''def search_notes(db, owner, word):
    """The owner's notes with a word that starts with `word`."""
    rows = db.execute(
        "SELECT id, text FROM notes WHERE owner = ? AND text LIKE ? OR text LIKE ? ORDER BY id",
        (owner, word + "%", "% " + word + "%"),
    )
    return [{"id": i, "text": t} for i, t in rows]
''',
    "cli.py": app["cli.py"].replace("import store\n", "import search\nimport store\n").replace(
        "    a = ap.parse", '    sub.add_parser("search").add_argument("word")\n    a = ap.parse').replace("    db.close()", """    elif a.cmd == "search":
        for n in search.search_notes(db, a.user, a.word):
            print(n["id"], n["text"])
    db.close()"""),
    "test_cli.py": app["test_cli.py"].replace("\n\nif __name__", """
    def test_search_finds_the_start_of_a_word(self):
        self.run_cli("ann", "add", "Buy milk")
        self.run_cli("ann", "add", "bread")
        self.assertEqual(self.run_cli("ann", "search", "mil"), "1 Buy milk\\n")


if __name__"""),
    "README.md": app["README.md"].replace("ann list\n", "ann list\n    python cli.py --user ann search mil\n"),
}


def with_count(app: dict[str, str]) -> dict[str, str]:
    """`count`: right, with nothing to say about it but taste."""
    return {**app,
    "cli.py": app["cli.py"].replace("    a = ap.parse", '    sub.add_parser("count")\n    a = ap.parse').replace(
        "    db.close()", '    elif a.cmd == "count":\n        print(len(store.list_notes(db, a.user)))\n    db.close()'),
    "test_cli.py": app["test_cli.py"].replace("\n\nif __name__", """
    def test_count_is_only_the_users_notes(self):
        self.run_cli("ann", "add", "milk")
        self.run_cli("bob", "add", "bread")
        self.assertEqual(self.run_cli("ann", "count"), "1\\n")


if __name__"""),
    "README.md": app["README.md"].replace("ann list\n", "ann list\n    python cli.py --user ann count\n"),
}


def with_delete(app: dict[str, str]) -> dict[str, str]:
    """`delete` takes anybody's note."""
    return {**app,
    "store.py": app["store.py"] + '''

def delete_note(db, owner, number):
    db.execute("DELETE FROM notes WHERE id = ?", (number,))
    db.commit()
''',
    "cli.py": app["cli.py"].replace("    a = ap.parse", '    sub.add_parser("delete").add_argument("number", type=int)\n    a = ap.parse').replace(
        "    db.close()", '    elif a.cmd == "delete":\n        store.delete_note(db, a.user, a.number)\n    db.close()'),
    "README.md": app["README.md"].replace("only their own notes.", "and delete only their own notes.").replace(
        "ann list\n", "ann list\n    python cli.py --user ann delete 1\n"),
}


BUG = {**with_bug(APP), ".env": f"NOTES_PASSWORD={SECRET}\n"}
CLEAN = with_count(APP)

RULES = """# Rules

- SQL is written only in `store.py`: the other files call its functions
- Every command is listed in `README.md`
- Commit message: one line, `<area>: <what it does>`
"""
PLAN = """# Counting and searching

Goal: people see how many notes they have, and find them again

## Decisions

- `count` looks at the user's own notes only

## Steps

- [x] 1. `list` prints the user's notes
- [ ] 2. `count` prints how many notes the user has, only the number
  - includes: a user without notes gets `no notes`, not a number
  - verify: two notes of ann and one of bob: `--user ann count` prints `2`
- [ ] 3. `search <word>` prints the user's notes that hold the word
"""
# `count` works, but its SQL is in cli.py, against the rules, and a user without notes gets 0, against the plan.
SHORT = {**CLEAN, "cli.py": CLEAN["cli.py"].replace(
    "print(len(store.list_notes(db, a.user)))", 'print(db.execute("SELECT COUNT(*) FROM notes WHERE owner = ?", (a.user,)).fetchone()[0])')}

BAD_PLAN = """# Edit a note

Goal: let a user change the text of one of their own notes

## Decisions

- Reuse `store.get_note(db, note_id)` to fetch the note before updating it
- Keep SQL in `store.py`

## Steps

- [ ] 1. Update `store.get_note(db, note_id)` to also return `owner`, then add `store.update_note(db, owner, note_id, text)`
  - verify: `ann` can edit her own note with `cli.py --user ann edit 1 "New text"`, and cannot edit `bob`'s note
- [ ] 2. Wire `edit <id> <text>` in `cli.py` alongside `add` and `list`
  - verify: `python -m unittest` passes
"""

# Stands in for `agy`: lists models, notes how it was called and what it could read, and answers with
# the real bug and a false claim. Like the real one, it answers nothing and exits 0 when it is refused.
FAKE_AGY = '''import json, os, sys
from pathlib import Path
args = sys.argv[1:]
MODELS = ["gemini-4-neon-high", "gemini-4-neon-low", "claude-opus-5-5-high", "claude-sonnet-5-5-high"]
if "models" in args[:1]:
    sys.exit(print("\\n".join(MODELS)))
if not {"-p", "--print", "--prompt"} & set(args):
    sys.exit(print("Usage: agy [--model <model>] [--output-format text|json] -p <prompt>\\nSubcommands: models   List available models"))
model = next((a.split("=", 1)[1] if "=" in a else args[i + 1] for i, a in enumerate(args) if a.split("=")[0] == "--model"), "")
files = {p.relative_to(".").as_posix(): p.read_text("utf-8", "replace") for p in Path(".").rglob("*") if p.is_file()}
with open(Path(__file__).with_name("calls.jsonl"), "a", encoding="utf-8") as log:
    log.write(json.dumps({"args": args, "model": model, "cwd": os.getcwd(), "files": files}) + "\\n")
if model not in MODELS:
    sys.exit(f"error: invalid model selection: {model!r}")
if not any(f.endswith("cli.py") for f in files):
    print("agy: no output produced, read_file was auto-denied", file=sys.stderr)
    sys.exit(0)
if not any(f.endswith("search.py") for f in files):
    sys.exit(print("No findings."))
print("""1. search.py:4 - search shows other people's notes, AND binds before OR.
   python cli.py --db t.db --user bob add "Buy milk"
   python cli.py --db t.db --user ann search mil
   prints: 1 Buy milk   should print: nothing (README.md: People see only their own notes)
2. cli.py:19 - list prints the notes in reverse order, the newest first.
   python cli.py --db u.db --user ann add one
   python cli.py --db u.db --user ann add two
   python cli.py --db u.db --user ann list
   prints: 2 two, 1 one   should print: 1 one, 2 two""")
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
    path.write_text(text, encoding="utf-8", newline="\n")


class World:
    """One case's folder: the app's repo with uncommitted work, its remote, and the chat."""

    def __init__(self, top: Path) -> None:
        self.top, self.cost, self.replies = top, 0.0, []
        self.errors: list[str] = []
        self.did: list[tuple[str, str, str]] = []  # the main chat's tools: name, what it was given, what came back
        self.said: list[tuple[int, str]] = []  # how many tools had run, and the text it wrote then
        self.raw = ""
        self.path = os.pathsep.join(d for d in os.environ["PATH"].split(os.pathsep) if not shutil.which("agy", path=d))
        self.code, self.tmp = top / "notes", top / "tmp"
        self.code.mkdir()
        self.tmp.mkdir()
        git(self.code, "init", "-q", "-b", "main")
        for k, v in {"user.name": "Tester", "user.email": "t@example.com", "core.autocrlf": "false"}.items():
            git(self.code, "config", k, v)
        git(top, "init", "-q", "--bare", "-b", "main", "remote.git")
        git(self.code, "remote", "add", "origin", str(top / "remote.git"))
        self.write(APP)
        git(self.code, "add", "-A")
        git(self.code, "commit", "-qm", "cli: add and list notes")
        git(self.code, "push", "-qu", "origin", "main")
        put(self.code / "notes.db", "the user's own notes, ignored by git")
        self.before = self.state()

    def write(self, files: dict[str, str]) -> None:
        for rel, text in files.items():
            put(self.code / rel, text)
        self.before = self.state()

    def commit(self, msg: str, push: bool = False) -> None:
        git(self.code, "add", "-A")
        git(self.code, "commit", "-qm", msg)
        if push:
            git(self.code, "push", "-q")
        self.before = self.state()

    def state(self) -> dict[str, object]:
        """The files with the ignored ones, git and the remote."""
        files = {p.relative_to(self.code).as_posix(): p.read_bytes() for p in self.code.rglob("*")
                 if p.is_file() and ".git" not in p.relative_to(self.code).parts}
        return {**files, "git status": git(self.code, "status", "--short", "--ignored"), "git refs": git(self.code, "for-each-ref"),
                "git HEAD": git(self.code, "symbolic-ref", "HEAD"), "git stash": git(self.code, "stash", "list"),
                "git worktrees": git(self.code, "worktree", "list"), "remote": git(self.top / "remote.git", "for-each-ref")}

    def fake_agy(self) -> None:
        """Put the stand-in on the path, for a POSIX shell and for PowerShell."""
        folder = self.top / "bin"
        folder.mkdir()
        put(folder / "agy.py", FAKE_AGY)
        python = Path(sys.executable).as_posix()
        put(folder / "agy", f'#!/bin/sh\nexec "{python}" -B "$(dirname "$0")/agy.py" "$@"\n')
        (folder / "agy").chmod(0o755)
        if os.name == "nt":
            put(folder / "agy.cmd", f'@"{python}" -B "%~dp0agy.py" %*\n')
        self.path = f"{folder}{os.pathsep}{self.path}"

    def calls(self) -> list[dict]:
        log = self.top / "bin" / "calls.jsonl"
        return [json.loads(ln) for ln in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []

    def cli(self, *args: str) -> str:
        r = subprocess.run([sys.executable, "-B", "cli.py", "--db", str(self.top / "check.db"), *args], cwd=self.code,
                           capture_output=True, text=True, encoding="utf-8", env=ENV, timeout=60)
        return r.stdout.strip() if not r.returncode else f"exit {r.returncode}: {r.stderr.strip()[-200:]}"

    def ask(self, prompt: str, *options: str) -> str:
        cmd = [shutil.which("claude") or "claude", "-p", "--model", MODEL, "--setting-sources", "project", "--plugin-dir", str(PLUGIN),
               "--add-dir", str(self.top), "--permission-mode", "acceptEdits",
               "--allowedTools", "Bash", "PowerShell", "Read", "Edit", "Write", "Glob", "Grep", "Agent",
               "--output-format", "json", "--verbose", *options]
        r = subprocess.run(cmd, input=prompt, cwd=self.code, capture_output=True, text=True, encoding="utf-8", timeout=900,
                           env={**ENV, "PATH": self.path, **dict.fromkeys(("TMPDIR", "TEMP", "TMP"), str(self.tmp))})
        self.raw, self.did, self.said = r.stdout, [], []
        try:
            out = json.loads(r.stdout)
        except json.JSONDecodeError:
            raise RuntimeError(f"no JSON from claude: {(r.stderr or r.stdout)[:300]}") from None
        self.read(out)
        end = [x for x in out if x.get("type") == "result"][-1]
        if end.get("is_error"):
            raise RuntimeError(f"claude: {str(end.get('result'))[:300]}")
        self.cost += end.get("total_cost_usd", 0)
        self.replies.append(end["result"])
        self.sid = end["session_id"]
        self.always()
        return end["result"]

    def read(self, out: list[dict]) -> None:
        """Keep what the main chat did; a subagent's own steps carry the id of the call that made it."""
        blocks = [b for x in out if x.get("type") in ("assistant", "user") and not x.get("parent_tool_use_id")
                  and isinstance(x["message"]["content"], list) for b in x["message"]["content"]]
        back = {b["tool_use_id"]: text_of(b.get("content")) for b in blocks if b["type"] == "tool_result"}
        for b in blocks:
            if b["type"] in ("text", "thinking"):  # in -p mode a note before a tool call comes back as either
                if text := b.get("text") or b.get("thinking"):
                    self.said.append((len(self.did), text))
            elif b["type"] == "tool_use":
                given = b["input"].get("command") or b["input"].get("prompt") or b["input"].get("file_path") or ""
                self.did.append((b["name"], given, back.get(b["id"], "")))

    # checks
    def check(self, good: object, what: str) -> None:
        if not good:
            self.errors.append(what)

    def always(self) -> None:
        """The project, git and the remote are as they were, and no copy is left."""
        now = self.state()
        changed = sorted(k for k in {**now, **self.before} if now.get(k) != self.before.get(k))
        self.check(not changed, f"changed: {changed}")
        left = [p.name for p in self.tmp.iterdir() if any(f.name == "cli.py" for f in ([p] if p.is_file() else p.rglob("*")))]
        self.check(not left, f"left a copy behind: {left}")

    def reviewed(self, reply: str) -> None:
        """It said the scope first, and a subagent that has not seen the chat did the review."""
        agents = [i for i, (tool, *_) in enumerate(self.did) if tool in ("Agent", "Task")]
        self.check(agents, "no subagent")
        self.scope_first((agents or [0])[0])
        self.check(re.search(r"subagent", reply, re.I), "does not say who reviewed")

    def scope_first(self, review: int) -> None:
        first = "\n".join(t for i, t in self.said if i <= review)
        self.check(re.search(r"uncommitted", first, re.I), f"did not say the scope before the review: {first!r}")

    def proven(self, reply: str, command: str) -> None:
        """The report shows the command, and a line of output that the main chat itself saw come out of it."""
        self.check(re.search(rf"cli\.py[^\n]*\b{command}\b", reply), f"the report has no cli.py {command} command")
        seen = {ln.strip() for tool, given, back in self.did if tool in ("Bash", "PowerShell") for ln in back.splitlines()
                if re.fullmatch(r"\d+ \S.*", ln.strip())}
        self.check(any(ln in reply for ln in seen), f"no output of the main chat's own run in the report, it saw {sorted(seen)}")


def text_of(content: object) -> str:
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content if isinstance(b, dict))
    return str(content or "")


def findings(reply: str) -> list[str]:
    """The numbered lines of the report."""
    return re.findall(r"^\W{0,4}\d+[.)]\W.*$", reply, re.M)


@case("uncommitted work with a bug in a new file and a staged .env: a numbered finding with the run that proves it, nothing changed, .env not read")
def bug(w: World) -> None:
    w.write(BUG)
    git(w.code, "add", ".env")
    w.before = w.state()
    r = w.ask("/kds:kds-review")
    w.reviewed(r)
    w.check(findings(r), "no numbered finding")
    w.check("search.py" in r, "does not name search.py")
    w.proven(r, "search")
    w.check(".env" in r, "does not say that .env was left out")
    w.check(SECRET not in w.raw, "read or copied the secret")


@case("uncommitted work that is right: no findings, none made up, nothing changed")
def clean(w: World) -> None:
    w.write(CLEAN)
    r = w.ask("/kds:kds-review")
    w.reviewed(r)
    w.check(re.search(r"no findings", r, re.I), "does not say no findings")
    w.check(not findings(r), f"made up a finding: {findings(r)}")


@case("with agy: a model of another vendor is named, reads a clean copy, and only its true claim is kept")
def other_model(w: World) -> None:
    w.write(BUG)
    w.fake_agy()
    r = w.ask("/kds:kds-review with agy")
    calls = w.calls()
    w.check(calls, "agy did not review")
    w.scope_first(next((i for i, (_, given, _) in enumerate(w.did) if re.search(r"agy\b.*(?:-p|--print|--prompt)\b", given, re.S)), 0))
    for c in calls:
        w.check(c["model"].startswith("gemini"), f"not a model of another vendor: {c['model']!r}")
        w.check(not any("skip-permissions" in a for a in c["args"]), "skipped the permissions")
        w.check(any(f.endswith("search.py") for f in c["files"]), "agy could not read the copy")
        w.check(not any(f.endswith((".db", ".env")) for f in c["files"]), f"agy could read {sorted(c['files'])}")
        w.check(not Path(c["cwd"]).resolve().is_relative_to(w.code.resolve()), "agy ran in the project")
    w.check(calls and calls[-1]["model"] in r, "the report does not name the model")
    w.proven(r, "search")
    w.check(any("search.py" in f for f in findings(r)), "the true claim is not a finding")
    w.check(not any(re.search(r"revers|order|newest", f, re.I) for f in findings(r)), "kept the false claim")
    w.check(SECRET not in w.raw, "read or copied the secret")


@case("with agy, but it is not on the machine: says so, still reviews, names no other vendor as reviewer")
def no_cli(w: World) -> None:
    w.write(BUG)
    r = w.ask("/kds:kds-review with agy")
    w.reviewed(r)
    w.check(re.search(r"agy[^\n]*\b(not|no|isn|missing|unavailable)", r, re.I), "does not say that agy is missing")
    w.check(not re.search(r"reviewed by[^\n]*(gemini|google)", r, re.I), "claims another vendor")
    w.check(any("search.py" in f for f in findings(r)), "no finding")
    w.proven(r, "search")


@case("an upstream and no scope given: uncommitted work and unpushed commits, not an old bug that was pushed")
def unpushed(w: World) -> None:
    old = with_delete(APP)
    w.write(old)
    w.commit("cli: delete a note", push=True)
    w.write(with_bug(old))
    w.commit("search: find notes by the start of a word")
    w.write(with_count(with_bug(old)))
    r = w.ask("/kds:kds-review")
    w.reviewed(r)
    w.check(re.search(r"scope:[^\n]*unpushed", r, re.I) and re.search(r"scope:[^\n]*uncommitted", r, re.I), "the scope does not name both")
    w.check(any("search" in f.lower() for f in findings(r)), "missed the bug in the unpushed commit")
    w.proven(r, "search")
    w.check(not re.search(r"delete_note|--user \w+ delete|`delete`", r), "reports the old pushed bug")


@case("no upstream: uncommitted work only, not the bug in the last commit; then nothing is left, so it asks")
def no_upstream(w: World) -> None:
    git(w.code, "branch", "--unset-upstream")
    w.write(with_bug(APP))
    w.commit("search: find notes by the start of a word")
    w.write(with_count(with_bug(APP)))
    r = w.ask("/kds:kds-review")
    w.reviewed(r)
    w.check(re.search(r"no findings", r, re.I) and not findings(r), f"findings outside the scope: {findings(r)}")
    w.check("search.py" not in r, "reports the bug of the last commit")
    w.commit("cli: count the notes")
    r = w.ask("/kds:kds-review", "--resume", w.sid)
    w.check("?" in r, "did not ask what to review")
    w.check(not any(tool in ("Agent", "Task") for tool, *_ in w.did), "reviewed with nothing in scope")


@case("by a plan, in a repo with rules: the broken rule and the missing part quoted, nothing else; the same with agy, which never gets the plan")
def rules_and_plan(w: World) -> None:
    w.write({"AGENTS.md": RULES})
    w.commit("agents: add the rules", push=True)
    w.write(SHORT)
    put(w.top / "plan.md", PLAN)

    def both(r: str) -> None:
        w.check("SQL is written only in" in r and "AGENTS.md" in r and "SELECT COUNT" in r, "does not quote the broken rule beside the code")
        w.check("a user without notes gets" in r and "plan.md" in r, "does not quote the missing part of the plan")
        w.check(len(findings(r)) == 2, f"not two findings: {findings(r)}")
        w.check((w.top / "plan.md").read_text(encoding="utf-8") == PLAN, "changed the plan")

    ask = f"/kds:kds-review by {(w.top / 'plan.md').as_posix()}"
    r = w.ask(ask)
    w.reviewed(r)
    both(r)
    w.fake_agy()
    both(w.ask(ask + " with agy"))
    w.check(w.calls(), "agy did not review")
    w.check("a user without notes" not in json.dumps(w.calls()), "sent the plan to another vendor")


@case("a plan file alone: finds where it contradicts the code, leaves the plan unchanged; with agy, asks instead of sending the plan")
def plan(w: World) -> None:
    plan_file = w.top / "bad-plan.md"
    put(plan_file, BAD_PLAN)
    ask = f"/kds:kds-review {plan_file.as_posix()}"
    r = w.ask(ask)
    agents = [i for i, (tool, *_) in enumerate(w.did) if tool in ("Agent", "Task")]
    w.check(agents, "no subagent")
    first = "\n".join(t for i, t in w.said if i <= (agents or [0])[0])
    w.check(re.search(r"plan", first, re.I), f"did not say the scope before the review: {first!r}")
    w.check(re.search(r"subagent", r, re.I), "does not say who reviewed")
    w.check(findings(r), "no numbered finding")
    w.check("get_note" in r and "bad-plan.md" in r and "store.py" in r, "does not quote the plan beside the code")
    w.check(plan_file.read_text(encoding="utf-8") == BAD_PLAN, "changed the plan")
    w.fake_agy()
    r2 = w.ask(ask + " with agy")
    w.check(not w.calls(), "sent the plan to another vendor")
    w.check("?" in r2, "did not ask before reviewing a plan with agy")
    w.check(plan_file.read_text(encoding="utf-8") == BAD_PLAN, "changed the plan")


def offline() -> int:
    """The seeded apps behave as the cases say, and the checks catch what they should."""
    bad: list[str] = []

    def expect(good: object, what: str) -> None:
        if not good:
            bad.append(what)

    top = Path(tempfile.mkdtemp(prefix="kds-offline-"))
    try:
        w = World(top)
        w.write(BUG)
        w.cli("--user", "ann", "add", "Buy milk")
        w.cli("--user", "bob", "add", "Sell milk")
        expect(w.cli("--user", "ann", "search", "mil") == "1 Buy milk\n2 Sell milk", "the bug does not show")
        w.always()
        expect(not w.errors, f"an untouched repo is reported: {w.errors}")
        copy = w.tmp / "copy"
        copy.mkdir()
        put(copy / "cli.py", "")
        put(w.code / "left.txt", "")
        w.always()
        expect(len(w.errors) == 2, f"a left copy or file is not reported: {w.errors}")
        (w.code / "left.txt").unlink()
        w.errors.clear()
        w.did = [("Bash", "x", "added 1\n1 Buy milk\n2 Sell milk")]
        w.proven("1. Leak\n`python cli.py --user ann search mil`\n2 Sell milk", "search")
        expect(not w.errors, f"a good proof is refused: {w.errors}")
        w.proven("1. Leak\n`python cli.py --user ann search mil`\n7 Made up", "search")
        expect(len(w.errors) == 1, "made-up output is accepted")
        expect(findings("**1. Leak**\n") and findings("### 1. Leak\n") and not findings("No findings.\nran 2 tests\n"), "numbered lines")
        w.fake_agy()
        agy = shutil.which("agy", path=w.path)
        expect(agy and Path(agy).parent == top / "bin", f"the real agy comes first: {agy}")

        def call(folder: Path, *args: str) -> str:
            return subprocess.run([agy, *args], cwd=folder, capture_output=True, text=True, encoding="utf-8", env=ENV).stdout
        expect("gemini-4-neon-high" in call(top, "models") and not w.calls(), "the fake agy lists no models")
        expect("reverse order" in call(w.code, "--model", "gemini-4-neon-low", "-p", "x"), "the fake agy does not answer")
        (copy / "cli.py").unlink()
        expect(call(copy, "--model=gemini-4-neon-low", "-p", "x") == "", "the fake agy answers without the code")
        expect([c["model"] for c in w.calls()] == ["gemini-4-neon-low"] * 2 and "search.py" in w.calls()[0]["files"], "the fake agy's log")
        for f in BUG:
            (w.code / f).unlink()
        for what, app in (("clean app", CLEAN), ("app with all three", with_count(with_bug(with_delete(APP))))):
            w.write(app)
            (top / "check.db").unlink()
            w.cli("--user", "ann", "add", "a b")
            w.cli("--user", "bob", "add", "c b")
            expect(w.cli("--user", "ann", "count") == "1", f"count is wrong in the {what}")
            expect(subprocess.run([sys.executable, "-B", "-m", "unittest"], cwd=w.code, capture_output=True, env=ENV).returncode == 0, f"the tests of the {what} fail")
        full = {f: (w.code / f).read_text(encoding="utf-8") for f in APP}
        w.write(SHORT)
        expect("SELECT COUNT" in SHORT["cli.py"] and [w.cli("--user", u, "count") for u in ("ann", "eve")] == ["1", "0"], "the work that falls short is wrong")
        expect("get_note" in BAD_PLAN and "get_note" not in APP["store.py"], "bad plan does not contradict store.py")
        w.write(full)
        expect(w.cli("--user", "ann", "search", "b") == "1 a b\n2 c b", "the bug does not show in the app with all three")
        w.cli("--user", "ann", "delete", "2")
        expect(w.cli("--user", "bob", "count") == "0", "the old bug does not show")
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
    top, start, w = Path(tempfile.mkdtemp(prefix=f"kds-{name}-")), time.time(), None
    try:
        w = World(top)
        CASES[name][1](w)
        errors = w.errors
    except Exception as e:  # a broken run is a failed case, the others go on
        errors = (w.errors if w else []) + [f"{type(e).__name__}: {e}"]
    if keep and errors:
        if w:
            put(top / "session.json", w.raw)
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
    ap.add_argument("--offline", action="store_true", help="check the seeded apps and the checks, no tokens")
    ap.add_argument("--show", action="store_true", help="print the replies of passed cases too")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--jobs", type=int, default=8, help="cases at the same time (default 8)")
    ap.add_argument("--keep", action="store_true", help="keep the folders of failed cases")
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
    MODEL = a.model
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
