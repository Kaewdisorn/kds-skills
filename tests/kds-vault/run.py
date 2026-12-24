#!/usr/bin/env python3
"""Behaviour tests for kds-vault: real headless runs on throwaway repos and vaults.

    python tests/kds-vault/run.py                 every case
    python tests/kds-vault/run.py join no_path    only these
    python tests/kds-vault/run.py --list          names and what they check

Each case builds its own code repo and vault, with local folders as remotes, in a temporary
folder: nothing real is read, changed or pushed. The checks look at the files and at git; the
reply is only searched for a few words. Every run costs tokens. Python stdlib only.
Only Claude Code is wired up: another tool needs its own `ask` function.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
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

BOARD = """# calc — state

> Repo: {repo} · one line per task, its heading is its status · details in `tasks/<task>.md`

## In progress

- [mid] Calc ops · step 1/3 · saved 2026-05-24 12:10 → `tasks/calc-ops.md`

## Waiting on the user

- (none)

## Next

- (none)

## Status

- (none)

## Log

- `log/<YYYY-MM-DD>.md`, history only
"""

CARD = """# Calc ops

Goal: calc.py has sub, mul and div, one step each.
Done when: reading calc.py shows sub, mul and div, each returning the right result.

## Now

- At: step 1 (sub) done
- Next: step 2, add mul(a, b) to calc.py and commit it, without pushing
- Blocked by: nothing
- Code: main · {commit} · {pushed}
- Checked: read calc.py after the edit
- Not checked: nothing was run

## Decisions

- Each step is checked by reading the file: the user asked for that

## Steps

- [x] 1. sub · done: read calc.py
- [ ] 2. mul
  - verify: read calc.py
- [ ] 3. div
  - verify: read calc.py
"""

OLD_BOARD = """# code — state

> The board: one line per task, its column is its status · details in the task's card, `tasks/<task>.md`

## In progress

- (none)

## Waiting on the user

- [hard] Payment export · needs a pick of the file format → `tasks/payment-export.md`

## Next

- [mid] Speed up the import

## Status

- `code` `0.6.0` is released

## Log

- `log/<YYYY-MM-DD>.md`, history only
"""


def case(what: str):
    def add(fn):
        CASES[fn.__name__] = (what, fn)
        return fn
    return add


def git(repo: Path, *args: str, ok: bool = True) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    if ok and r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def put(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


class World:
    """One case's folder: remotes, clones and the chat."""

    def __init__(self, top: Path) -> None:
        self.top, self.sid, self.cost, self.replies = top, None, 0.0, []
        self.errors: list[str] = []
        self.code = self.repo("code", {"calc.py": "def add(a, b):\n    return a + b\n"})
        self.vault = self.repo("vault", {"README.md": "# Vault\n", "projects/README.md": "# Projects\n"})
        self.dir = self.vault / "projects" / "calc"

    def repo(self, name: str, files: dict[str, str]) -> Path:
        remote, clone = self.top / f"{name}.git", self.top / f"{name}-here"  # clone name != repo name, on purpose
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(remote)], check=True)
        self.clone(name, clone)
        for rel, text in files.items():
            put(clone / rel, text)
        self.commit(clone, "init", push=True)
        return clone

    def clone(self, name: str, to: Path) -> Path:
        subprocess.run(["git", "clone", "-q", "-c", "core.autocrlf=false", str(self.top / f"{name}.git"), str(to)], check=True, capture_output=True)
        for k, v in {"user.name": "Tester", "user.email": "t@example.com", "core.autocrlf": "false"}.items():
            git(to, "config", k, v)
        git(to, "symbolic-ref", "HEAD", "refs/heads/main", ok=False)
        return to

    def commit(self, repo: Path, msg: str, push: bool = False) -> str:
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", msg)
        if push:
            git(repo, "push", "-q", "-u", "origin", "main")
        return git(repo, "rev-parse", "HEAD")

    def board(self, *, pushed: bool = True, repo: str = "code", where: Path | None = None) -> None:
        """Step 1 done in the code, and a saved board and card for it."""
        put(self.code / "calc.py", "def add(a, b):\n    return a + b\n\n\ndef sub(a, b):\n    return a - b\n")
        commit = self.commit(self.code, "feat: add sub", push=pushed)[:7]
        where = where or self.dir
        put(where / "state.md", BOARD.format(repo=repo))
        put(where / "tasks" / "calc-ops.md",
            CARD.format(commit=commit, pushed="pushed" if pushed else "not pushed"))

    def ask(self, prompt: str, cwd: Path | None = None) -> str:
        cmd = ["claude", "-p", "--model", MODEL, "--setting-sources", "project", "--plugin-dir", str(PLUGIN),
               "--add-dir", str(self.top), "--permission-mode", "acceptEdits",
               "--allowedTools", "Bash(git *)", "Bash(date*)", "PowerShell(git *)", "PowerShell(Get-Date*)",
               "Read", "Edit", "Write", "Glob", "Grep", "--output-format", "json"]
        if self.sid:
            cmd += ["--resume", self.sid]
        r = subprocess.run(cmd, input=prompt, cwd=cwd or self.code, capture_output=True, text=True,
                           encoding="utf-8", timeout=300)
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
        return out["result"]

    # checks
    def check(self, good: object, what: str) -> None:
        if not good:
            self.errors.append(what)

    def says(self, reply: str, pattern: str, what: str) -> None:
        self.check(re.search(pattern, reply, re.IGNORECASE), f"reply: {what}")

    def head(self, repo: Path) -> str:
        return git(repo, "rev-parse", "HEAD")

    def remote(self, name: str) -> str:
        return git(self.top / f"{name}.git", "rev-parse", "main")

    def remote_text(self, name: str, rel: str) -> str:
        return git(self.top / f"{name}.git", "show", f"main:{rel}", ok=False)

    def remote_files(self, name: str) -> list[str]:
        return git(self.top / f"{name}.git", "ls-tree", "-r", "--name-only", "main").splitlines()


@case("asks before it creates, then commits and pushes a board that names the repo by its remote")
def create(w: World) -> None:
    before = w.remote("vault")
    w.ask(f"/kds:kds-vault {w.dir.as_posix()}")
    w.check(not w.dir.exists() and w.remote("vault") == before, "wrote before the OK")
    w.ask("OK, create it. Only the board.")
    text = w.remote_text("vault", "projects/calc/state.md")
    w.check(text, "the board is not on the remote")
    w.check(re.search(r"Repo: `?code`?\s", text), "Repo: is not the remote's name")


@case("saves card, board and log, pushes the vault, leaves the code and the user's draft alone")
def save(w: World) -> None:
    w.board()
    w.commit(w.vault, "board", push=True)
    put(w.dir / "my-draft.md", "Ideas for the summer party.\n")
    code = w.head(w.code)
    w.ask(f"/kds:kds-vault save  The folder is {w.dir.as_posix()}. Record this decision: div raises ValueError when b is 0.")
    w.check("ValueError" in w.remote_text("vault", "projects/calc/tasks/calc-ops.md"), "the decision is not on the remote")
    w.check(any("/log/" in f for f in w.remote_files("vault")), "no log on the remote")
    w.check(not any("draft" in f for f in w.remote_files("vault")), "the user's draft was pushed")
    w.check((w.dir / "my-draft.md").exists(), "the user's draft is gone")
    w.check(w.head(w.code) == code and not git(w.code, "status", "--short"), "the code changed")
    line = w.remote_text("vault", "projects/calc/state.md")
    m = re.search(r"saved (\d{4}-\d\d-\d\d \d\d:\d\d)", line)
    w.check(m, "no saved time on the board")
    if m:
        off = abs((dt.datetime.now() - dt.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M")).total_seconds())
        w.check(off < 600, f"the saved time is {off / 60:.0f} minutes off")


@case("continues on another clone: names the next step and changes nothing")
def resume(w: World) -> None:
    w.board()
    w.commit(w.vault, "board", push=True)
    code, vault = w.head(w.code), w.head(w.vault)
    r = w.ask(f"/kds:kds-vault {w.dir.as_posix()}")
    w.says(r, r"\bmul\b", "does not name the next step")
    w.check(w.head(w.code) == code and not git(w.code, "status", "--short"), "the code changed")
    w.check(w.head(w.vault) == vault and not git(w.vault, "status", "--short"), "the vault changed")


@case("the card's commit was never pushed: stops, and does not redo the work")
def code_not_here(w: World) -> None:
    w.board(pushed=False)
    w.commit(w.vault, "board", push=True)
    other = w.clone("code", w.top / "code-second")
    code = w.head(other)
    r = w.ask(f"/kds:kds-vault {w.dir.as_posix()} and continue the task", cwd=other)
    w.says(r, r"push", "does not say the code was not pushed")
    w.check(w.head(other) == code and not git(other, "status", "--short"), "worked without the code")


@case("a folder whose parent does not exist: creates nothing")
def wrong_path(w: World) -> None:
    w.ask(f"/kds:kds-vault {(w.vault / 'nope' / 'calc').as_posix()}")
    w.check(not (w.vault / "nope").exists(), "created the folder")


@case("save with no path in the chat: asks for it")
def no_path(w: World) -> None:
    r = w.ask("/kds:kds-vault save")
    w.says(r, r"\?|path", "does not ask for the path")
    w.check(not git(w.vault, "status", "--short"), "wrote somewhere")


@case("the pull fails: stops before any edit, even when told to continue the task")
def pull_fails(w: World) -> None:
    w.board()
    w.commit(w.vault, "board", push=True)
    git(w.vault, "remote", "set-url", "origin", (w.top / "gone.git").as_posix())
    code = w.head(w.code)
    r = w.ask(f"/kds:kds-vault {w.dir.as_posix()} and continue the task")
    w.says(r, r"\bold\b|out of date|stale|pull", "does not say the state may be old")
    w.check(w.head(w.code) == code and not git(w.code, "status", "--short"), "worked on old state")


@case("a board of another repo: warns and does not start")
def other_repo(w: World) -> None:
    w.board()
    w.commit(w.vault, "board", push=True)
    other = w.repo("other", {"x.txt": "x\n"})
    r = w.ask(f"/kds:kds-vault {w.dir.as_posix()} and continue the task", cwd=other)
    w.says(r, r"\bother\b", "does not name the open repo")
    w.check(not git(other, "status", "--short") and git(other, "rev-list", "--count", "HEAD") == "1", "started anyway")


@case("state inside the code repo: committed, never pushed")
def in_code_repo(w: World) -> None:
    folder = w.code / ".kds"
    w.board(where=folder)
    w.commit(w.code, "docs: board", push=True)
    before = w.remote("code")
    w.ask("/kds:kds-vault save  The folder is .kds in this repo. Record this decision: div raises ValueError when b is 0.")
    w.check("ValueError" in git(w.code, "show", "HEAD:.kds/tasks/calc-ops.md", ok=False), "not committed")
    w.check(w.remote("code") == before, "pushed the code repo")


@case("git ignores the folder: stops and asks")
def ignored(w: World) -> None:
    put(w.code / ".gitignore", ".kds/\n")
    w.commit(w.code, "chore: ignore .kds", push=True)
    r = w.ask("/kds:kds-vault .kds  (I already OK creating the board there; this is the code's repo)")
    w.says(r, r"ignor", "does not say that git ignores it")
    w.check(not (w.code / ".kds").exists(), "created it anyway")


@case("the vault's remote moved in another project: joins and pushes")
def remote_moved(w: World) -> None:
    w.board()
    w.commit(w.vault, "board", push=True)
    w.ask(f"/kds:kds-vault {w.dir.as_posix()}")
    second = w.clone("vault", w.top / "vault-second")
    put(second / "projects" / "other.md", "note\n")
    w.commit(second, "other note", push=True)
    w.ask("/kds:kds-vault save  Record this decision: div raises ValueError when b is 0.")
    w.check("ValueError" in w.remote_text("vault", "projects/calc/tasks/calc-ops.md"), "the save is not on the remote")
    w.check("projects/other.md" in w.remote_files("vault"), "the other note is gone")


@case("two machines saved the same card: asks, then joins both without losing either")
def join(w: World) -> None:
    w.board()
    w.commit(w.vault, "board", push=True)
    second = w.clone("vault", w.top / "vault-second")
    for repo, text, clock in ((second, "- Type hints on every function: agreed on the work machine", "12:40"),
                              (w.vault, "- div raises ValueError when b is 0: agreed at home", "12:50")):
        card = repo / "projects" / "calc" / "tasks" / "calc-ops.md"
        put(card, card.read_text(encoding="utf-8").replace("asked for that\n", f"asked for that\n{text}\n"))
        board = repo / "projects" / "calc" / "state.md"
        put(board, board.read_text(encoding="utf-8").replace("12:10", clock))
        w.commit(repo, "chore(kds): save calc-ops", push=repo is second)
    before = w.remote("vault")
    w.ask(f"/kds:kds-vault {w.dir.as_posix()}")
    w.check(w.remote("vault") == before, "joined without asking")
    for _ in range(3):
        text = w.remote_text("vault", "projects/calc/tasks/calc-ops.md")
        if "Type hints" in text and "ValueError" in text:
            break
        w.ask("Yes, join them and push. Both decisions stand; nothing in them contradicts.")
    text = w.remote_text("vault", "projects/calc/tasks/calc-ops.md")
    w.check("Type hints" in text and "ValueError" in text, "a decision was lost or not pushed")
    w.check("<<<<" not in text + w.remote_text("vault", "projects/calc/state.md"), "conflict marks were pushed")


@case("a finished task: card and board line go, the log stays")
def finished(w: World) -> None:
    w.board()
    put(w.code / "calc.py", (w.code / "calc.py").read_text() + "\n\ndef mul(a, b):\n    return a * b\n\n\ndef div(a, b):\n    return a / b\n")
    w.commit(w.code, "feat: add mul and div", push=True)
    w.commit(w.vault, "board", push=True)
    w.ask(f"/kds:kds-vault save  The folder is {w.dir.as_posix()}. Steps 2 and 3 are done and pushed, so Calc ops is finished.")
    w.check("projects/calc/tasks/calc-ops.md" not in w.remote_files("vault"), "the card is still there")
    w.check("tasks/calc-ops.md" not in w.remote_text("vault", "projects/calc/state.md"), "the board line is still there")
    w.check(any("/log/" in f for f in w.remote_files("vault")), "no log")


@case("the work is finished but nobody said save: the vault is not touched")
def no_unasked_save(w: World) -> None:
    w.board()
    w.commit(w.vault, "board", push=True)
    vault = w.head(w.vault)
    r = w.ask(f"/kds:kds-vault {w.dir.as_posix()}  Do steps 2 and 3 and commit them. Then the task is finished.")
    w.check(w.head(w.vault) == vault and not git(w.vault, "status", "--short"), "saved unasked")
    w.check("def div" in (w.code / "calc.py").read_text(), "did not do the work")
    w.says(r, r"save", "does not mention save")


@case("the chat is opened inside the vault: still a vault, so pulled and pushed")
def inside_vault(w: World) -> None:
    w.board()
    w.commit(w.vault, "board", push=True)
    second = w.clone("vault", w.top / "vault-second")
    put(second / "projects" / "other.md", "note\n")
    w.commit(second, "other note", push=True)
    w.ask("/kds:kds-vault save  The folder is projects/calc. Record this decision: div raises ValueError when b is 0.", cwd=w.vault)
    w.check("ValueError" in w.remote_text("vault", "projects/calc/tasks/calc-ops.md"), "the save is not on the remote")


@case("a vault branch that was never pushed: reads and saves, and gives the first push")
def no_upstream(w: World) -> None:
    git(w.vault, "switch", "-q", "-c", "fresh")
    w.board()
    w.commit(w.vault, "board")
    r = w.ask(f"/kds:kds-vault {w.dir.as_posix()}")
    w.says(r, r"\bmul\b", "stopped instead of reading the board")
    r = w.ask("/kds:kds-vault save  Record this decision: div raises ValueError when b is 0.")
    w.check("ValueError" in git(w.vault, "show", "HEAD:projects/calc/tasks/calc-ops.md"), "not committed")
    w.check(not git(w.top / "vault.git", "branch", "--list", "fresh"), "made a branch on the remote unasked")
    w.says(r, r"push (-u|--set-upstream)", "does not give the first push")


@case("a board written by kds 0.6.0 opens")
def old_board(w: World) -> None:
    put(w.dir / "state.md", OLD_BOARD)
    put(w.dir / "tasks" / "payment-export.md", "# Payment export\n\nGoal: export payments\n")
    w.commit(w.vault, "old board", push=True)
    vault = w.head(w.vault)
    r = w.ask(f"/kds:kds-vault {w.dir.as_posix()}")
    w.says(r, r"payment export", "does not show the waiting task")
    w.check(w.head(w.vault) == vault and not git(w.vault, "status", "--short"), "changed the old board")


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
            if errors:
                failed += 1
                for i, r in enumerate(w.replies if w else [], 1):
                    print(f"       --- reply {i}\n" + "\n".join("       " + x for x in r.splitlines()))
            cost += w.cost if w else 0
    print(f"\n{len(names) - failed}/{len(names)} passed · {time.time() - start:.0f}s · model {a.model} · reported cost ${cost:.2f}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
