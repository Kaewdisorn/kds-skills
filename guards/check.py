#!/usr/bin/env python3
"""The repo's guards, run by the git hooks in guards/hooks/. Python stdlib only.

    python guards/check.py --staged             the files about to be committed (pre-commit)
    python guards/check.py --all                every tracked file
    python guards/check.py --commit-msg <file>  the message (commit-msg)

Files are read from git's index, so what is checked is what gets committed.
Turn the hooks on, once per clone: git config core.hooksPath guards/hooks
"""
from __future__ import annotations

import argparse
import json
import posixpath
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE = ".claude-plugin/marketplace.json"
MANIFEST = "plugin/.claude-plugin/plugin.json"
SKILL_MAX_BYTES = 4096  # only warns

# The vault's own hook has a copy of these: change both.
SECRETS = {
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})",
    "GitLab token": r"\bglpat-[A-Za-z0-9_-]{20,}",
    "npm token": r"\bnpm_[A-Za-z0-9]{30,}",
    "API key (sk-)": r"\bsk-[A-Za-z0-9_-]{20,}",
    "Stripe key": r"\b[sr]k_live_[A-Za-z0-9]{16,}",
    "AWS access key": r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    "Google API key": r"\bAIza[A-Za-z0-9_-]{35}",
    "Slack token": r"\bxox[a-z]-[A-Za-z0-9-]{10,}",
    "private key": r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY",
}
PRIVATE = {
    "private IP": r"(?<![\d.])(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))"
                  r"\.\d{1,3}\.\d{1,3}(?![\d.]*\d)",
    "local path": r"(?:/Users/|/home/|\b[A-Za-z]:[\\/]+(?i:users)[\\/]+)[A-Za-z0-9._-]+",
}

SUBJECT = re.compile(
    r"(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert|wip)"
    r"(\([a-z0-9._/-]+\))?!?: \S.*"
)
ATTRIBUTION = re.compile(r"co-authored-by:|signed-off-by:|generated with", re.I)
LINK = re.compile(r"\[[^\]]*\]\(<?([^)\s>]+)>?(?:\s+[^)]*)?\)")

errors: list[str] = []
warnings: list[str] = []
content: dict[str, bytes] = {}


def git(*args: str, stdin: bytes | None = None) -> bytes:
    res = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, input=stdin)
    if res.returncode:
        sys.exit(f"ERROR: git {args[0]} failed: {res.stderr.decode('utf-8', 'replace').strip()}")
    return res.stdout


def names(*args: str) -> list[str]:
    return [n for n in git(*args, "-z").decode("utf-8", "replace").split("\0") if n]


def load(ids: dict[str, str]) -> None:
    """Read the staged files in one git call: one call per file takes seconds."""
    out = git("cat-file", "--batch", stdin="".join(f"{i}\n" for i in ids.values()).encode())
    at = 0
    for path in ids:
        end = out.index(b"\n", at)
        size = int(out[at:end].split()[2])
        content[path] = out[end + 1:end + 1 + size]
        at = end + size + 2


def read(path: str) -> str:
    """The file as staged; empty when it is binary."""
    data = content[path]
    return "" if b"\0" in data else data.decode("utf-8", "replace")


def find_private(where: str, text: str, rules: dict[str, str]) -> None:
    """Names the place and the kind, never the text found."""
    for number, line in enumerate(text.splitlines(), 1):
        for kind, pattern in rules.items():
            if re.search(pattern, line):
                errors.append(f"{where}:{number}: {kind}")


def check_private(paths: list[str]) -> None:
    for path in paths:
        # ref/ is other people's text: its example paths and IPs are not ours
        rules = SECRETS if path.startswith("ref/") else {**SECRETS, **PRIVATE}
        find_private(path, read(path), rules)


def load_json(path: str, tracked: set[str]) -> dict:
    if path not in tracked:
        errors.append(f"{path}: missing")
        return {}
    try:
        data = json.loads(read(path))
    except ValueError as exc:
        errors.append(f"{path}: not valid JSON: {exc}")
        return {}
    if not isinstance(data, dict):
        errors.append(f"{path}: must be a JSON object")
        return {}
    return data


def check_manifests(tracked: set[str]) -> None:
    manifest = load_json(MANIFEST, tracked)
    market = load_json(MARKETPLACE, tracked)
    if market:
        entry = {"name": manifest.get("name"), "source": "./plugin"}
        plugins = market.get("plugins")
        if not isinstance(plugins, list) or not any(
            isinstance(p, dict) and entry.items() <= p.items() for p in plugins
        ):
            errors.append(f"{MARKETPLACE}: no plugin with {entry}")
    if not manifest:
        return
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(manifest.get("version"))):
        errors.append(f"{MANIFEST}: 'version' must be x.y.z")
    listed = manifest.get("skills")
    found = sorted({"./" + "/".join(p.split("/")[1:3])
                    for p in tracked if re.match(r"plugin/skills/[^/]+/", p)})
    if not isinstance(listed, list) or sorted(map(str, listed)) != found:
        errors.append(f"{MANIFEST}: 'skills' is {listed}, the folders are {found}")


def check_skills(tracked: set[str]) -> None:
    for folder in sorted({p.split("/")[2] for p in tracked
                          if re.match(r"plugin/skills/[^/]+/", p)}):
        path = f"plugin/skills/{folder}/SKILL.md"
        if path not in tracked:
            errors.append(f"{path}: missing")
            continue
        text = read(path)
        front = re.match(r"---\n(.*?)\n---\n", text.replace("\r\n", "\n"), re.S)
        fields = dict(re.findall(r"^([\w-]+):[ \t]*(\S.*)$", front[1], re.M)) if front else {}
        if fields.get("name", "").strip(" \"'") != folder:
            errors.append(f"{path}: frontmatter 'name' must be {folder}")
        if "description" not in fields:
            errors.append(f"{path}: frontmatter has no 'description'")
        size = len(text.encode("utf-8"))
        if size > SKILL_MAX_BYTES:
            warnings.append(f"{path}: {size} bytes, aim for {SKILL_MAX_BYTES} or less")


def check_links(tracked: set[str]) -> None:
    """Relative links in our own Markdown lead to a tracked file; plugin/ links stay inside it."""
    folders = {posixpath.dirname(p) for p in tracked}
    folders |= {parent.as_posix() for f in folders for parent in Path(f).parents}
    for path in sorted(p for p in tracked if p.endswith(".md") and not p.startswith(("ref/", ".kds/"))):
        fence = ""
        for number, line in enumerate(read(path).splitlines(), 1):
            mark = re.match(r"\s*(`{3,}|~{3,})", line)
            if mark and not fence:
                fence = mark[1]
                continue
            if fence:
                if mark and mark[1].startswith(fence) and line.strip() == mark[1]:
                    fence = ""
                continue
            for target in LINK.findall(re.sub(r"`[^`]*`", "", line)):
                target = target.split("#")[0]
                if not target or re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
                    continue
                full = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
                if path.startswith("plugin/") and not (full + "/").startswith("plugin/"):
                    errors.append(f"{path}:{number}: link leaves plugin/: {target}")
                elif full not in tracked and full not in folders:
                    errors.append(f"{path}:{number}: broken link: {target}")


def check_hook_modes() -> None:
    """Git on Linux and macOS skips a hook that is not executable."""
    for entry in names("ls-files", "-s", "guards/hooks"):
        meta, path = entry.split("\t", 1)
        if not meta.startswith("100755"):
            errors.append(f"{path}: not executable, run: git add --chmod=+x {path}")


def check_message(file: str) -> None:
    text = Path(file).read_text(encoding="utf-8", errors="replace")
    text = re.split(r"^# -+ >8 -+$", text, maxsplit=1, flags=re.M)[0]
    lines = [ln.rstrip() for ln in text.splitlines() if not ln.startswith("#")]
    message = "\n".join(lines).strip()
    if "\n" in message:
        errors.append("commit message: one line only, no body")
    if ATTRIBUTION.search(message):
        errors.append("commit message: no attribution")
    if not SUBJECT.fullmatch(message.split("\n")[0]):
        errors.append("commit message: write it as type(scope): subject, e.g. feat(kds-vault): add the first skill")
    find_private("commit message", message, {**SECRETS, **PRIVATE})


def main() -> int:
    parser = argparse.ArgumentParser(description="The repo's guards")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--staged", action="store_true", help="the files about to be committed")
    mode.add_argument("--all", action="store_true", help="every tracked file")
    mode.add_argument("--commit-msg", metavar="FILE", help="a commit message")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    if args.commit_msg:
        check_message(args.commit_msg)
    else:
        # submodules (160000) have no text to read
        entries = [e.split("\t", 1) for e in names("ls-files", "-s") if not e.startswith("160000")]
        ids = {path: meta.split()[1] for meta, path in entries}
        tracked = set(ids)
        changed = names("diff", "--cached", "--name-only", "--no-renames", "--diff-filter=d")
        scan = sorted(tracked) if args.all else [p for p in changed if p in tracked]
        load({p: i for p, i in ids.items() if p in scan or not p.startswith("ref/")})
        check_private(scan)
        check_manifests(tracked)
        check_skills(tracked)
        check_links(tracked)
        check_hook_modes()

    for line in warnings:
        print(f"WARN: {line}")
    for line in errors:
        print(f"ERROR: {line}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
