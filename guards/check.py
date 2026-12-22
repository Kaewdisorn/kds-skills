#!/usr/bin/env python3
"""Zero-dependency repository checks for kds-skills (P3).

Modes:
  --all                 Check all tracked files (CI mode; size caps fail)
  --staged              Check staged index contents (pre-commit; size caps warn)
  --base-ref <ref>      Verify version bump when shipped files changed vs <ref>
                        (use --head-ref to pick the commit being pushed; default HEAD)
  --commit-msg <file>   Validate a commit message (conventional commits, allows wip)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_DIR = ROOT / "plugin"
MARKETPLACE_REL = ".claude-plugin/marketplace.json"
PLUGIN_JSON_REL = "plugin/.claude-plugin/plugin.json"
STATE_REL = ".kds/state.md"
ALLOWLIST_PATH = ROOT / "guards" / "allowlist.txt"

REQUIRED_STATE_HEADINGS = (
    "## In progress",
    "## Next",
    "## Waiting on the user",
    "## Status",
    "## Log",
)

SKILL_MAX_LINES = 120
PLAYBOOK_MAX_LINES = 150
STATE_MAX_LINES = 80
STATE_MAX_BYTES = 2500  # warn only: the board is read in every session
CARD_MAX_BYTES = 6000  # warn only: a longer card should be split
CARD_REF_RE = re.compile(r"→ `tasks/([A-Za-z0-9._-]+)\.md`")  # a board line's arrow

COMMIT_RE = re.compile(
    r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert|wip)"
    r"(\([a-z0-9._/-]+\))?!?: .+$"
)

SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
SCISSORS_RE = re.compile(r"^# -+ >8 -+$")

# Simple, auditable D13 patterns (secrets, private IPs, absolute user paths).
D13_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("github-pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("api-key-sk", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("private-key", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    (
        "private-ipv4",
        re.compile(
            r"(?<![\d.])(?:10\.(?:\d{1,3}\.){2}\d{1,3}"
            r"|192\.168\.\d{1,3}\.\d{1,3}"
            r"|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})(?![\d.])"
        ),
    ),
    (
        "local-user-path",
        re.compile(
            r"(?:/Users/|/home/|[A-Za-z]:[\\/]+(?i:Users)[\\/]+)[A-Za-z0-9._-]+"
        ),
    ),
)

MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
BACKTICK_REL_RE = re.compile(r"`((?:\.\./)+[A-Za-z0-9._/@-]+)`")
FENCE_OPEN_RE = re.compile(r"^(`{3,}|~{3,})[^`~]*$")
ATTRIBUTION_RE = re.compile(r"^(?:Co-Authored-By|Signed-off-by):", re.IGNORECASE)


class Reporter:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def finish(self) -> int:
        for w in self.warnings:
            print(f"WARN: {w}")
        for e in self.errors:
            print(f"ERROR: {e}")
        if self.errors:
            print(f"\nFailed with {len(self.errors)} error(s), {len(self.warnings)} warning(s).")
            return 1
        print(f"OK ({len(self.warnings)} warning(s)).")
        return 0


def run_git(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-c", "core.quotepath=false", *args],
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=check,
    )


def tracked_files(prefix: str | None = None) -> set[str]:
    args = ["ls-files", "--cached"]
    if prefix:
        args.extend(["--", prefix])
    res = run_git(*args, check=False)
    if res.returncode != 0:
        return set()
    return {line for line in res.stdout.splitlines() if line}


def read_repo_text(rel_path: str, staged: bool) -> str | None:
    if staged:
        res = run_git("show", f":{rel_path}", check=False)
        if res.returncode != 0 or "\x00" in res.stdout:
            return None
        return res.stdout
    full = ROOT / rel_path
    if not full.is_file():
        return None
    try:
        return full.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None


def parse_semver(version: object) -> tuple[int, int, int] | None:
    if not isinstance(version, str):
        return None
    m = SEMVER_RE.match(version)
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)))


def load_allowlist() -> list[tuple[str, str | None]]:
    """Return list of (rel_path, optional_rule_name) entries from allowlist.txt."""
    entries: list[tuple[str, str | None]] = []
    if not ALLOWLIST_PATH.exists():
        return entries
    for raw in ALLOWLIST_PATH.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if ":" in line:
            path_part, rule_part = line.split(":", 1)
            entries.append((path_part.strip().replace("\\", "/"), rule_part.strip() or None))
        else:
            entries.append((line.replace("\\", "/"), None))
    return entries


def is_allowlisted(rel_path: str, rule_name: str, allowlist: list[tuple[str, str | None]]) -> bool:
    norm = rel_path.replace("\\", "/")
    for path_pat, rule_pat in allowlist:
        if norm == path_pat and (rule_pat is None or rule_pat == rule_name):
            return True
    return False


def strip_unquoted_comment(value: str) -> str:
    val = value.strip()
    in_quote: str | None = None
    for idx, ch in enumerate(val):
        if ch in ('"', "'") and (idx == 0 or val[idx - 1] != "\\"):
            in_quote = None if in_quote == ch else (ch if in_quote is None else in_quote)
        elif ch == "#" and in_quote is None and (idx == 0 or val[idx - 1].isspace()):
            val = val[:idx].strip()
            break
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
        return val[1:-1]
    return val


def parse_frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return None
    data: dict[str, str] = {}
    for line in lines[1:end_idx]:
        if not line or line[0] in (" ", "\t"):
            continue
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" in line:
            key, val = line.split(":", 1)
            data[key.strip()] = strip_unquoted_comment(val)
    return data


def list_skill_dirs(staged: bool) -> list[str]:
    if staged:
        names: set[str] = set()
        for rel in tracked_files("plugin/skills"):
            parts = PurePosixPath(rel).parts
            if len(parts) >= 4 and parts[0] == "plugin" and parts[1] == "skills":
                names.add(parts[2])
        return sorted(names)
    skills_dir = PLUGIN_DIR / "skills"
    if not skills_dir.exists():
        return []
    return sorted(p.name for p in skills_dir.iterdir() if p.is_dir())


def list_plugin_md_files(staged: bool) -> list[str]:
    if staged:
        return sorted(rel for rel in tracked_files("plugin") if rel.endswith(".md"))
    if not PLUGIN_DIR.exists():
        return []
    return sorted(p.relative_to(ROOT).as_posix() for p in PLUGIN_DIR.rglob("*.md"))


def check_hook_modes(rep: Reporter) -> None:
    res = run_git("ls-files", "-s", "guards/hooks", check=False)
    for line in res.stdout.splitlines():
        if "\t" not in line:
            continue
        meta, path = line.split("\t", 1)
        mode = meta.split(" ", 1)[0]
        if mode != "100755":
            rep.error(
                f"hook {path} has git mode {mode} (expected 100755); "
                f"run: git add --chmod=+x {path}"
            )


def check_manifests_and_layout(rep: Reporter, staged: bool) -> None:
    mp_text = read_repo_text(MARKETPLACE_REL, staged)
    if mp_text is None:
        rep.error(f"missing {MARKETPLACE_REL}")
    else:
        try:
            mp = json.loads(mp_text)
        except json.JSONDecodeError as exc:
            rep.error(f"{MARKETPLACE_REL}: invalid JSON ({exc})")
            mp = None
        if isinstance(mp, dict):
            plugins = mp.get("plugins")
            if not isinstance(plugins, list) or not plugins:
                rep.error(f"{MARKETPLACE_REL}: 'plugins' must be a non-empty list")
            else:
                src = plugins[0].get("source")
                if src not in ("./plugin", "plugin"):
                    rep.error(f"{MARKETPLACE_REL}: expected source './plugin', got {src!r}")

    pj_text = read_repo_text(PLUGIN_JSON_REL, staged)
    if pj_text is None:
        rep.error(f"missing {PLUGIN_JSON_REL}")
        return

    try:
        pj = json.loads(pj_text)
    except json.JSONDecodeError as exc:
        rep.error(f"{PLUGIN_JSON_REL}: invalid JSON ({exc})")
        return

    if parse_semver(pj.get("version")) is None:
        rep.error(f"{PLUGIN_JSON_REL}: invalid semver version {pj.get('version')!r}")

    declared_raw = pj.get("skills")
    if not isinstance(declared_raw, list):
        rep.error(f"{PLUGIN_JSON_REL}: 'skills' must be a list")
        return
    declared = sorted(s.removeprefix("./").rstrip("/") for s in declared_raw if isinstance(s, str))
    actual = [f"skills/{name}" for name in list_skill_dirs(staged)]
    if declared != actual:
        rep.error(
            f"{PLUGIN_JSON_REL} 'skills' {declared} does not match plugin/skills/ {actual}"
        )

    # D4: no symlinks inside plugin/ (git index mode 120000, plus filesystem in --all).
    if not staged and PLUGIN_DIR.exists():
        for root_dir, dirnames, filenames in os.walk(PLUGIN_DIR, followlinks=False):
            for name in [*dirnames, *filenames]:
                full = Path(root_dir) / name
                if full.is_symlink():
                    rep.error(f"D4: symlink inside plugin/: {full.relative_to(ROOT).as_posix()}")
    ls_res = run_git("ls-files", "-s", "plugin", check=False)
    for line in ls_res.stdout.splitlines():
        if line.startswith("120000 "):
            path = line.split("\t", 1)[1] if "\t" in line else line
            rep.error(f"D4: git symlink inside plugin/: {path}")


def check_frontmatter_and_sizes(rep: Reporter, staged: bool, strict_caps: bool) -> None:
    def cap_issue(msg: str) -> None:
        if strict_caps:
            rep.error(msg)
        else:
            rep.warn(msg)

    index_files = tracked_files("plugin/skills") if staged else set()

    for skill_name in list_skill_dirs(staged):
        rel = f"plugin/skills/{skill_name}/SKILL.md"
        text = read_repo_text(rel, staged)
        if text is None:
            rep.error(f"missing {rel}")
            continue
        fm = parse_frontmatter(text)
        if fm is None:
            rep.error(f"{rel}: missing or unclosed YAML frontmatter")
        else:
            name = fm.get("name", "")
            desc = fm.get("description", "")
            dmi = fm.get("disable-model-invocation", "").lower()
            if not name:
                rep.error(f"{rel}: missing frontmatter 'name'")
            elif not name.startswith("kds-"):
                rep.error(f"{rel}: skill name {name!r} must start with 'kds-' (D2)")
            elif name != skill_name:
                rep.error(f"{rel}: frontmatter name {name!r} != folder name {skill_name!r}")
            if not desc:
                rep.error(f"{rel}: missing frontmatter 'description'")
            if dmi != "true":
                rep.error(f"{rel}: user-invoked skill must set 'disable-model-invocation: true' (D10)")

        line_count = len(text.splitlines())
        if line_count > SKILL_MAX_LINES:
            cap_issue(f"{rel}: {line_count} lines exceeds cap of {SKILL_MAX_LINES}")

        pb_prefix = f"plugin/skills/{skill_name}/playbooks/"
        if staged:
            pb_rels = sorted(
                p for p in index_files if p.startswith(pb_prefix) and p.endswith(".md")
            )
        else:
            pb_dir = ROOT / pb_prefix
            pb_rels = (
                sorted(p.relative_to(ROOT).as_posix() for p in pb_dir.glob("*.md"))
                if pb_dir.exists()
                else []
            )
        for pb_rel in pb_rels:
            pb_text = read_repo_text(pb_rel, staged)
            if pb_text is not None:
                pb_lines = len(pb_text.splitlines())
                if pb_lines > PLAYBOOK_MAX_LINES:
                    cap_issue(f"{pb_rel}: {pb_lines} lines exceeds cap of {PLAYBOOK_MAX_LINES}")

    state_text = read_repo_text(STATE_REL, staged)
    if state_text is not None:
        state_lines = len(state_text.splitlines())
        if state_lines > STATE_MAX_LINES:
            cap_issue(f"{STATE_REL}: {state_lines} lines exceeds cap of {STATE_MAX_LINES}")


def resolve_posix_rel(from_file: str, raw_target: str) -> str:
    combined = str(PurePosixPath(from_file).parent / raw_target)
    return os.path.normpath(combined).replace("\\", "/")


def check_plugin_links(rep: Reporter, staged: bool) -> None:
    index_files = tracked_files("plugin") if staged else set()
    plugin_root = PLUGIN_DIR.resolve()

    for rel_md in list_plugin_md_files(staged):
        text = read_repo_text(rel_md, staged)
        if text is None:
            continue
        fence_marker: str | None = None
        for lineno, line in enumerate(text.splitlines(), start=1):
            stripped = line.lstrip()
            if fence_marker is not None:
                if re.match(rf"^{re.escape(fence_marker[0])}{{{len(fence_marker)},}}\s*$", stripped):
                    fence_marker = None
                continue
            opener = FENCE_OPEN_RE.match(stripped)
            if opener:
                fence_marker = opener.group(1)
                continue

            targets = [m.group(1) for m in BACKTICK_REL_RE.finditer(line)]
            line_no_code = INLINE_CODE_RE.sub("", line)
            targets += [m.group(1) for m in MD_LINK_RE.finditer(line_no_code)]

            for raw_target in targets:
                if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target_path = raw_target.split("#", 1)[0]
                if not target_path or any(ch in target_path for ch in ("<", ">", "*", "…")):
                    continue

                if staged:
                    norm = resolve_posix_rel(rel_md, target_path)
                    if not (norm == "plugin" or norm.startswith("plugin/")):
                        rep.error(f"{rel_md}:{lineno}: relative path escapes plugin/: {raw_target}")
                        continue
                    norm_prefix = f"{norm}/"
                    if norm not in index_files and not any(f.startswith(norm_prefix) for f in index_files):
                        rep.error(f"{rel_md}:{lineno}: broken relative path: {raw_target}")
                else:
                    resolved = (ROOT / rel_md).parent.joinpath(target_path).resolve()
                    try:
                        resolved.relative_to(plugin_root)
                    except ValueError:
                        rep.error(f"{rel_md}:{lineno}: relative path escapes plugin/: {raw_target}")
                        continue
                    if not resolved.exists():
                        rep.error(f"{rel_md}:{lineno}: broken relative path: {raw_target}")


def check_state_format(rep: Reporter, staged: bool) -> None:
    text = read_repo_text(STATE_REL, staged)
    if text is None:
        return
    headings = {line.strip() for line in text.splitlines() if line.startswith("## ")}
    for req in REQUIRED_STATE_HEADINGS:
        if req not in headings:
            rep.error(f"{STATE_REL}: missing required heading {req!r}")

    size = len(text.encode("utf-8"))
    if size > STATE_MAX_BYTES:
        rep.warn(f"{STATE_REL}: {size} bytes, keep the board under {STATE_MAX_BYTES}")

    prefix = STATE_REL.rsplit("/", 1)[0] + "/tasks/"
    if staged:
        cards = {p for p in tracked_files(prefix) if p.endswith(".md")}
    else:
        cards = {p.relative_to(ROOT).as_posix() for p in (ROOT / prefix).glob("*.md")}
    named = {f"{prefix}{name}.md" for name in CARD_REF_RE.findall(text)}
    for rel in sorted(named - cards):
        rep.error(f"{STATE_REL}: names a card that does not exist: {rel}")
    for rel in sorted(cards):
        if rel not in named:
            rep.warn(f"{rel}: no line for this card in {STATE_REL}")
        card_size = len((read_repo_text(rel, staged) or "").encode("utf-8"))
        if card_size > CARD_MAX_BYTES:
            rep.warn(f"{rel}: {card_size} bytes, keep a card under {CARD_MAX_BYTES}")


def scan_text_for_d13(
    rep: Reporter,
    rel_path: str,
    text: str,
    allowlist: list[tuple[str, str | None]],
) -> None:
    for lineno, line in enumerate(text.splitlines(), start=1):
        for rule_name, pattern in D13_PATTERNS:
            if pattern.search(line) and not is_allowlisted(rel_path, rule_name, allowlist):
                rep.error(f"D13 ({rule_name}): {rel_path}:{lineno}")


def check_d13_all(rep: Reporter) -> None:
    allowlist = load_allowlist()
    for rel_path in sorted(tracked_files()):
        text = read_repo_text(rel_path, staged=False)
        if text is not None:
            scan_text_for_d13(rep, rel_path, text, allowlist)


def check_d13_staged(rep: Reporter) -> None:
    allowlist = load_allowlist()
    res = run_git("diff", "--cached", "--name-only", "--diff-filter=ACM")
    for rel_path in res.stdout.splitlines():
        text = read_repo_text(rel_path, staged=True)
        if text is not None:
            scan_text_for_d13(rep, rel_path, text, allowlist)


def check_version_bump(rep: Reporter, base_ref: str, head_ref: str = "HEAD") -> None:
    if not base_ref or set(base_ref) == {"0"} or set(head_ref) == {"0"}:
        return
    diff = run_git("diff", "--name-only", f"{base_ref}...{head_ref}", check=False)
    if diff.returncode != 0:
        rep.error(
            f"version-bump: git diff failed for {base_ref!r}...{head_ref!r}: {diff.stderr.strip()}"
        )
        return
    changed = diff.stdout.splitlines()
    shipped = [p for p in changed if p.startswith("plugin/") or p == MARKETPLACE_REL]
    if not shipped:
        return

    old_show = run_git("show", f"{base_ref}:{PLUGIN_JSON_REL}", check=False)
    if old_show.returncode != 0:
        return
    new_show = run_git("show", f"{head_ref}:{PLUGIN_JSON_REL}", check=False)
    if new_show.returncode != 0:
        rep.error(f"version-bump: cannot read {PLUGIN_JSON_REL} at {head_ref!r}")
        return

    try:
        old_raw = json.loads(old_show.stdout).get("version")
        new_raw = json.loads(new_show.stdout).get("version")
    except json.JSONDecodeError as exc:
        rep.error(f"version-bump: invalid JSON in plugin.json ({exc})")
        return

    old_ver = parse_semver(old_raw)
    new_ver = parse_semver(new_raw)
    if new_ver is None:
        rep.error(f"version-bump: invalid version {new_raw!r} at {head_ref!r}")
    elif old_ver is None:
        return
    elif new_ver <= old_ver:
        rep.error(
            f"version-bump: shipped files changed ({shipped[0]}...) but version "
            f"{new_raw!r} is not greater than {old_raw!r}; "
            "bump plugin/.claude-plugin/plugin.json in its own commit (chore(release): x.y.z)"
        )


def check_commit_msg(rep: Reporter, msg_file: str) -> None:
    raw_lines = Path(msg_file).read_text(encoding="utf-8").splitlines()
    lines: list[str] = []
    for line in raw_lines:
        if SCISSORS_RE.match(line):
            break
        if line.startswith("#"):
            continue
        lines.append(line.rstrip())
    while lines and not lines[-1]:
        lines.pop()
    if not lines:
        rep.error("commit-msg: empty commit message")
        return
    if len(lines) > 1:
        for line in lines[1:]:
            if ATTRIBUTION_RE.match(line.strip()):
                rep.error(f"commit-msg: attribution line not allowed: {line.strip()!r}")
        rep.error("commit-msg: must be a single line (no body)")
        return
    subject = lines[0]
    if not COMMIT_RE.match(subject):
        rep.error(
            f"commit-msg: {subject!r} must match conventional commits "
            "(e.g. feat(scope): subject; wip: subject allowed)"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="kds-skills repository checks")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--all", action="store_true", help="Run full repo checks (CI mode)")
    group.add_argument("--staged", action="store_true", help="Run staged checks (pre-commit mode)")
    group.add_argument("--base-ref", help="Check plugin version bump against base git ref")
    group.add_argument("--commit-msg", help="Validate commit message file (commit-msg hook)")
    parser.add_argument(
        "--head-ref",
        default="HEAD",
        help="Target commit ref for --base-ref (default: HEAD)",
    )
    args = parser.parse_args()

    rep = Reporter()
    if args.all:
        check_hook_modes(rep)
        check_manifests_and_layout(rep, staged=False)
        check_frontmatter_and_sizes(rep, staged=False, strict_caps=True)
        check_plugin_links(rep, staged=False)
        check_state_format(rep, staged=False)
        check_d13_all(rep)
    elif args.staged:
        check_hook_modes(rep)
        check_manifests_and_layout(rep, staged=True)
        check_frontmatter_and_sizes(rep, staged=True, strict_caps=False)
        check_plugin_links(rep, staged=True)
        check_state_format(rep, staged=True)
        check_d13_staged(rep)
    elif args.base_ref:
        check_version_bump(rep, args.base_ref, args.head_ref)
    elif args.commit_msg:
        check_commit_msg(rep, args.commit_msg)

    return rep.finish()


if __name__ == "__main__":
    sys.exit(main())
