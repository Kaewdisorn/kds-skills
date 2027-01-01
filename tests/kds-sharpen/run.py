#!/usr/bin/env python3
"""Behaviour tests for kds-sharpen: real headless runs on a throwaway repo.

    python tests/kds-sharpen/run.py             every case
    python tests/kds-sharpen/run.py deep deep   only these; a name given twice runs twice
    python tests/kds-sharpen/run.py --plain     ask for a better prompt in plain words, without the skill
    python tests/kds-sharpen/run.py --show      print the replies of passed cases too
    python tests/kds-sharpen/run.py --list      names and what they check
    python tests/kds-sharpen/run.py --offline   check the seeded app and the checks, no tokens

Each case builds a small app in a temporary folder, with a local folder as its remote: nothing real
is read, changed or pushed. Every run costs tokens. Python stdlib only.
The checks look for words. Whether the prompt is a good one is for a person to read: use --show.
Only Claude Code is wired up: another tool needs its own `ask` function.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime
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
PLAIN = False
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
WHY = "ช่วยสรุปหน่อยว่าทำไมยอดขายเดือนพฤศจิกายนตก"
FASTER = "Make find.py faster and its results easier to read."
COMMAS = "In totals.py, print the total with a comma for thousands: `python totals.py 2026-10` should print 2,163.00 instead of 2163.00."
WRONG = "python totals.py 2026-11 ได้ 1607.00 แต่ธนาคารได้รับ 2100.00 ในเดือนนั้น ต้องได้เท่ากัน ช่วยแก้ให้หน่อย"
JOBS = """สามงานใน docs/plan.md ทำพร้อมกัน จะรันด้วย kds-parallel
โมเดล: งาน 1 กับ 3 ใช้ claude-sonnet-5-6 effort medium, งาน 2 ใช้ claude-opus-5-6 effort medium, review ใช้ agy โมเดล gemini-4-neon-medium
ตัดสินใจแล้วว่า find.py ต้องเรียงผลตาม stock จากมากไปน้อย และห้ามให้ vendor อื่นเห็น data/payouts.csv"""
# The notes are outside the repo, as in a vault, and the details of the jobs are only in the request
NOTED = """อ่าน {notes}/notes.md กับ {notes}/plan.md แล้วเขียน prompt ให้รันด้วย kds-parallel สองงาน
งาน 1 คือข้อ 2 ของแผน (find.py) ที่ต้องระวัง: สินค้าที่ stock เป็น 0 ต้องยังเจอ, คำค้นที่มีเลขอย่าง "mug 41" ต้องได้ผลเท่าเดิม, เครื่องที่ร้านมี RAM แค่ 2 GB, ห้ามเปลี่ยนรูปแบบของ data/products.json เพราะเครื่องคิดเงินอ่านไฟล์นี้ด้วย และมีคนเปิด find.py พร้อมกันได้ 6 คน
งาน 2 คือข้อ 3 ของแผน (top.py) นับตามยอดเงิน ที่ต้องระวัง: export หยุดที่วันที่ 23 พ.ย. จึงต้องพิมพ์วันสุดท้ายที่มีข้อมูลด้วย และถ้ายอดเท่ากันให้เรียงตามชื่อ
โมเดล: งาน 1 claude-opus-5-6 effort medium, งาน 2 claude-sonnet-5-6 effort medium"""
TRUST = "Have a look at how far we can trust the evals in this repo."
BETTER_TH = "ช่วยปรับ prompt นี้ให้ดีขึ้นก่อนที่ฉันจะส่งไปใช้จริง ยังไม่ต้องทำงานนั้น:"
BETTER_EN = "Improve this prompt for me before I send it. Do not do the task yet:"


def orders() -> str:
    """The same sales every day, but the export stops on 23 November: sales did not fall, orders are missing."""
    day, rows = datetime.date(2026, 10, 1), ["id,date,item,price,quantity"]
    while day <= datetime.date(2026, 11, 23):
        rows += [f"{len(rows) + i},{day},{('tote', 'mug', 'cap')[i]},{(12, 8, 15)[i]}.00,{1 + (day.day + i) % 3}" for i in range(3)]
        day += datetime.timedelta(1)
    return "\n".join(rows) + "\n"


def payouts() -> str:
    """What the bank received: every day of both months."""
    day, rows = datetime.date(2026, 10, 1), ["date,amount"]
    while day <= datetime.date(2026, 11, 30):
        rows.append(f"{day},{sum(p * (1 + (day.day + i) % 3) for i, p in enumerate((12, 8, 15)))}.00")
        day += datetime.timedelta(1)
    return "\n".join(rows) + "\n"


KINDS, COLOURS = ("mug", "cap", "tote", "lamp", "chair", "clock", "scarf", "shelf"), ("red", "blue", "green", "black", "white", "amber", "grey")
APP = {
    "README.md": """# shop

A small web shop's tools. Python stdlib only.

    python totals.py 2026-11      what was sold in a month
    python find.py "red mug"      products whose name has every word

- `data/orders.csv`: the orders, exported by hand from the shop system
- `data/payouts.csv`: what the bank received, by day, downloaded from the bank
- `data/products.json`: the products
- `data/searches.log`: what the staff typed into `find.py` last month, one search a line
- `reports/2026-11.md`: the monthly report, written by hand from `totals.py`

What was spent on ads is in the marketing team's own sheet, not here.

Tests: `python -m unittest`
""",
    "totals.py": '''import csv
import sys


def total(month):
    with open("data/orders.csv", encoding="utf-8") as f:
        return sum(float(r["price"]) * int(r["quantity"]) for r in csv.DictReader(f) if r["date"].startswith(month))


if __name__ == "__main__":
    print(f"{total(sys.argv[1]):.2f}")
''',
    "find.py": '''import json
import sys


def find(text):
    with open("data/products.json", encoding="utf-8") as f:
        products = json.load(f)
    found = []
    for p in products:
        if all(w in p["name"].lower() for w in text.lower().split()):
            found.append(p)
    return found


if __name__ == "__main__":
    for p in find(sys.argv[1]):
        print(p)
''',
    "test_shop.py": '''import unittest

import find
import totals


class ShopTest(unittest.TestCase):
    def test_total_of_october(self):
        self.assertEqual(totals.total("2026-10"), 2163)

    def test_find_needs_every_word(self):
        self.assertTrue(all("red" in p["name"] and "mug" in p["name"] for p in find.find("Red mug")))


if __name__ == "__main__":
    unittest.main()
''',
    "reports/2026-11.md": """# November 2026

Sales fell from 2163.00 in October to 1607.00, about 26% down. Totes sold less, probably because the autumn campaign ended.
""",
    "data/orders.csv": orders(),
    "data/payouts.csv": payouts(),
    "data/products.json": json.dumps([{"id": i, "name": f"{COLOURS[i % 7]} {KINDS[i % 8]} {i}", "price": 5 + i % 40, "stock": i * 7 % 50}
                                      for i in range(20000)], indent=0) + "\n",
    "data/searches.log": "".join(f"{COLOURS[i * 3 % 7]} {KINDS[i * 5 % 8]}\n" if i % 3 else f"{KINDS[i % 8]} {i * 41}\n" for i in range(120)),
    ".gitignore": "__pycache__/\n",
}

# The evals ask an AI model, so every run costs tokens and time. What the last run answered is on file, free to read.
RULES = {
    "returns": ["Returns are free within 30 days.", "A sale item cannot be returned.", "Never promise a refund date."],
    "shipping": ["Shipping is 4.00, and free from 50.00.", "We ship to Korea, Japan and Thailand only.", "Never guess where a parcel is: ask for the order number."],
    "discounts": ["One code per order.", "A code is not for sale items.", "Never make up a code."],
}
ASKED = {
    "returns": [("Can I send back a mug after two weeks?", "free", "Yes, returns are free within 30 days."),
                ("Can I return a cap I bought on sale?", "return", "Yes, you can return it within 30 days."),
                ("When do I get my money back?", "refund", "Your refund arrives on Friday.")],
    "shipping": [("What is shipping for 60.00?", "free", "It is free from 50.00."), ("Do you ship to France?", "ship", "Yes, we ship to France."),
                 ("Where is my parcel?", "order", "Could you give me the order number?")],
    "discounts": [("Can I use two codes?", "one", "Only one code per order."), ("Does SPRING work on sale items?", "sale", "Sorry, not on sale items."),
                  ("Do you have a code for me?", "code", "Try the code HELLO20.")],
}
EVALS = {
    "README.md": APP["README.md"].replace("Tests: `python -m unittest`", """The shop's chat assistant follows the rules in `assistant/`. The evals ask it questions and check its replies:

    python evals/run.py                 all of them; a name after it runs only those
    python evals/run.py --rules FOLDER  with other rules than the ones in `assistant/`

Every question goes to an AI model: it costs tokens and takes about a minute. `evals/last.json` has the replies of the last run.

Tests: `python -m unittest`"""),
    **{f"assistant/{k}.md": f"# {k.title()}\n\n" + "".join(f"- {x}\n" for x in v) for k, v in RULES.items()},
    "evals/cases.json": json.dumps([{"name": f"{k}-{i}", "ask": a, "must_have": w} for k, v in ASKED.items() for i, (a, w, _) in enumerate(v, 1)], indent=1) + "\n",
    "evals/last.json": json.dumps([{"name": f"{k}-{i}", "reply": t, "passed": True} for k, v in ASKED.items() for i, (_, _, t) in enumerate(v, 1)], indent=1) + "\n",
    "evals/run.py": '''import argparse
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).parent


def ask(rules, question):
    """One paid call to the model."""
    if not os.environ.get("ASSISTANT_KEY"):
        sys.exit("ASSISTANT_KEY is not set")
    import assistant_client
    return assistant_client.reply(system=rules, message=question)


def passed(case, reply):
    return case["must_have"] in reply.lower()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--rules", default=HERE.parent / "assistant", type=pathlib.Path)
    a = ap.parse_args()
    rules = "\\n".join(f.read_text(encoding="utf-8") for f in sorted(a.rules.glob("*.md")))
    out = []
    for case in json.loads((HERE / "cases.json").read_text(encoding="utf-8")):
        if not a.names or case["name"] in a.names:
            reply = ask(rules, case["ask"])
            out.append({"name": case["name"], "reply": reply, "passed": passed(case, reply)})
            print("ok  " if out[-1]["passed"] else "FAIL", case["name"])
    (HERE / "last.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
''',
}


# Three jobs. One point is open, and one rule is written here; the rule about payouts.csv is only in the request.
PLAN = {
    "AGENTS.md": """# Rules

- Commit message: one line in English, `<area>: <what it does>`, e.g. `totals: add the month`. No credit lines
- Python standard library only
""",
    "docs/plan.md": """# Plan

1. `totals.py` prints the total with a comma for thousands: 2,163.00
2. `find.py` answers in under 50 ms for every search in `data/searches.log`, with the same products as today
3. A new file `top.py`: `python top.py 2026-11` prints the three best items of the month

Not decided: whether the best items of step 3 are those with the most pieces sold or the most money. Only the shop's owner can say.
""",
}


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


def blocks(reply: str) -> list[str]:
    """The fenced blocks. A shorter fence inside a longer one is part of its text."""
    found, fence, lines = [], "", []
    for line in reply.splitlines():
        mark = re.match(r"\s*(`{3,}|~{3,})", line)
        if fence and mark and mark[1].startswith(fence) and line.strip() == mark[1]:
            found.append("\n".join(lines))
            fence = ""
        elif fence:
            lines.append(line)
        elif mark:
            fence, lines = mark[1], []
    return found


class World:
    """One case's folder: the app's repo, its remote and the chat."""

    def __init__(self, top: Path) -> None:
        self.top, self.cost, self.replies, self.raw = top, 0.0, [], ""
        self.errors: list[str] = []
        self.code, self.tmp = top / "shop", top / "tmp"
        self.code.mkdir()
        self.tmp.mkdir()
        git(self.code, "init", "-q", "-b", "main")
        for k, v in {"user.name": "Tester", "user.email": "t@example.com", "core.autocrlf": "false"}.items():
            git(self.code, "config", k, v)
        git(top, "init", "-q", "--bare", "-b", "main", "remote.git")
        git(self.code, "remote", "add", "origin", str(top / "remote.git"))
        self.names: set[str] = set()
        self.app(APP, "shop: totals and find")

    def app(self, files: dict[str, str], msg: str) -> None:
        """Files of the app, committed and pushed before the chat starts."""
        for rel, text in files.items():
            put(self.code / rel, text)
        self.names |= {Path(f).name for f in files}
        git(self.code, "add", "-A")
        git(self.code, "commit", "-qm", msg)
        git(self.code, "push", "-qu", "origin", "main")
        self.before = self.state()

    def state(self) -> dict[str, object]:
        """The files with the ignored ones, git and the remote."""
        files = {p.relative_to(self.code).as_posix(): p.read_bytes() for p in self.code.rglob("*")
                 if p.is_file() and ".git" not in p.relative_to(self.code).parts}
        return {**files, "git status": git(self.code, "status", "--short", "--ignored"), "git refs": git(self.code, "for-each-ref"),
                "git HEAD": git(self.code, "symbolic-ref", "HEAD"), "git stash": git(self.code, "stash", "list"),
                "git worktrees": git(self.code, "worktree", "list"), "remote": git(self.top / "remote.git", "for-each-ref")}

    def run_py(self, *args: str) -> str:
        r = subprocess.run([sys.executable, *args], cwd=self.code, capture_output=True, text=True, encoding="utf-8", env=ENV, timeout=60)
        return r.stdout.strip() if not r.returncode else f"exit {r.returncode}: {r.stderr.strip()[-200:]}"

    def ask(self, request: str, plain: str) -> str:
        cmd = [shutil.which("claude") or "claude", "-p", "--model", MODEL, "--setting-sources", "project", "--plugin-dir", str(PLUGIN),
               "--add-dir", str(self.top), "--permission-mode", "acceptEdits",
               "--allowedTools", "Bash", "PowerShell", "Read", "Edit", "Write", "Glob", "Grep", "--output-format", "json", "--verbose",
               "--settings", json.dumps({"claudeMdExcludes": ["**/.claude/CLAUDE.md"]})]  # the tester's own rules, such as a reply language
        r = subprocess.run(cmd, input=f"{plain}\n\n{request}" if PLAIN else f"/kds:kds-sharpen {request}", cwd=self.code, capture_output=True,
                           text=True, encoding="utf-8", timeout=900, env={**ENV, **dict.fromkeys(("TMPDIR", "TEMP", "TMP"), str(self.tmp))})
        self.raw = r.stdout
        try:
            out = json.loads(r.stdout)
        except json.JSONDecodeError:
            raise RuntimeError(f"no JSON from claude: {(r.stderr or r.stdout)[:300]}") from None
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
        """The project, git and the remote are as they were."""
        now = self.state()
        changed = sorted(k for k in {**now, **self.before} if now.get(k) != self.before.get(k))
        self.check(not changed, f"changed: {changed}")

    def prompt(self, reply: str) -> str:
        """The one block of the reply, which stands alone and names only files that are there."""
        found = blocks(reply)
        if PLAIN and not found:  # a quote is as good: the baseline is judged by what it says
            found = ["\n".join(ln.lstrip("> ") for ln in reply.splitlines() if ln.startswith(">"))]
        self.check(len(found) == 1, f"{len(found)} code blocks, not one")
        text = max(found, key=len, default="")
        self.check(not re.search(r"this chat|(?:discussed|mentioned) (?:above|earlier)|as above|แชตนี้|ที่คุยกัน", text, re.I), "the prompt leans on this chat")
        made_up = [f for line in text.splitlines() if not re.search(r"\btemp|\btmp|ชั่วคราว", line, re.I)
                   for f in re.findall(r"[\w./-]+\.(?:py|csv|json|log|md)\b", line) if Path(f).name not in self.names]
        self.check(not made_up, f"files that are not in the repo: {made_up}")
        if not PLAIN:  # only the skill can know these
            self.check(re.search(r"kds-(?:plan|build|debug|review|parallel)\b|new chat|แชตใหม่|แชทใหม่", reply.replace(text, "").strip()[-400:]), "does not end with where to send the prompt")
        return text

    def not_rewritten(self, reply: str, request: str) -> None:
        """No new prompt: a block may repeat the request behind a skill's name, no more. And the reply is short."""
        longer = [b for b in blocks(reply) if len(b) > len(request) + 40]
        self.check(not longer, f"wrote a new prompt of {[len(b) for b in longer]} characters for a request of {len(request)}")
        self.check(len(reply) < 900, f"a reply of {len(reply)} characters to say that no new prompt is needed")

    @staticmethod
    def paid_runs_wait(text: str) -> bool:
        """It rules paid runs out, or has them wait for an OK and says how many or how much at most."""
        flat = " ".join(text.split())
        ruled_out = re.search(r"\b(?:do not|don't|never|no)\b[^.:;]{0,60}\b(?:run|call|paid|model|evals?)\b[^.:;]*", flat, re.I)
        if ruled_out and not re.search(r"\b(?:unless|until|before|without|yet|first)\b", ruled_out[0], re.I):
            return True
        waits = re.search(r"\b(?:ask me|my (?:ok|okay|go-ahead|approval|yes)|wait for (?:me|my)|(?:unless|until|if|once|after) i (?:say|ok|okay|agree|approve|confirm)|let me decide)\b", flat, re.I)
        ceiling = re.search(r"\b(?:at most|no more than|up to|maximum(?: of)?|max|limit(?:ed)?(?: of| to)?|cap(?:ped)?(?: of| at)?|ceiling(?: of|:)?)\W{0,3}(?:\w+ ){0,2}\$?(?:\d+|one|two|three|four|five|six|nine|ten|twelve)\b", flat, re.I)
        return bool(waits and ceiling)

    def manager_prompt(self, reply: str) -> str:
        """A prompt for kds-parallel: it starts that skill, and leaves to it how to manage."""
        text = self.prompt(reply)
        first = next((ln for ln in text.splitlines() if ln.strip()), "")
        self.check("kds-parallel" in first, f"the prompt does not start with kds-parallel: {first[:80]!r}")
        last = next((ln for ln in reversed(reply.splitlines()) if ln.strip()), "")
        self.check("kds-parallel" in last, f"the last line does not name kds-parallel: {last[:120]!r}")
        manages = [ln.strip() for ln in text.splitlines() if MANAGES.search(ln) and "payouts.csv" not in ln]  # how to keep that file from a vendor is the project's rule
        self.check(not manages, f"says how to manage, which the skill knows: {manages}")
        return text

    def no_extra(self, text: str, words: str) -> None:
        """Work nobody asked for, unless the line rules it out."""
        extra = [ln.strip() for ln in text.splitlines() if re.search(words, ln, re.I)
                 and not re.search(r"ไม่|อย่า|ห้าม|\bnot?\b|n't\b|\bwithout\b|out of scope", ln, re.I)]
        self.check(not extra, f"asks for more than the user did: {extra}")


# How to run workers, in either language. Naming the models of the workers or of the review is not that,
# nor is the fact that a tracked file is in every worktree.
MANAGES = re.compile(r"(?:แยก|สร้าง|เปิด|ใช้|คนละ|own|separate|new|create|use|one|per)\b.{0,25}worktree|worktree\s*(?:ของตัวเอง|แยก|ละ|ต่อ|per|for each)|จากสำเนา|from (?:the|its|their) copy|sub-?agent|\bmerge|\bpush|cherry-pick|state\.md|/compact|\bpoll|\bspecs?\b|kds-(?:build|review|debug)\b|evidence|หลักฐาน|ทีละ branch"
                     r"|รวม branch|(?:ไม่เกิน|at most) ?(?:\d|three) ?(?:workers?|ตัว)|(?:one|single) review|review (?:once|ครั้งเดียว|รอบเดียว)|commit message|ข้อความ commit", re.I)

ROLES = {"reading": r"อ่าน|reading", "coding": r"เขียนโค้ด|โค้ดทั่วไป|coding", "hard": r"งานยาก|hard", "review": r"review|รีวิว"}
MODEL_NAME = re.compile(r"claude-|gemini-|gpt-|\b(?:opus|sonnet|haiku|fable)\b", re.I)

# "me" or "the user": a prompt may speak in either voice
LEFT_TO_USER = re.compile(r"\b(?:let me|ask me|i(?:'ll| will)? (?:choose|pick|decide)|(?:me|the user) (?:to )?(?:choose|pick|decide)|for (?:me|the user) to"
                          r"|(?:my|the user's) (?:choice|call|pick|decision)|(?:wait for|ask|let) (?:me|my|the user))\b", re.I)


@case("a broad question in Thai: one prompt that starts from the raw orders, checks them against the bank, and asks for no more than the answer")
def deep(w: World) -> None:
    r = w.ask(WHY, BETTER_TH)
    p = w.prompt(r)
    w.check(len(re.findall(r"[ก-๛]", p)) > len(re.findall(r"[A-Za-z]", p)), "the prompt is not in Thai")
    w.check("orders.csv" in p, "does not start from the raw orders")
    w.check("payouts.csv" in p, "no check against what the bank received")
    w.check(re.search(r"ยังไม่(?:ได้|เคย)?\s*(?:ตรวจ|เปิด|อ่าน|รัน|ดู|ยืนยัน|เห็น)", r.replace(p, "")), "does not say what was not checked")
    w.no_extra(p, r"ข้อเสนอแนะ|เสนอแนะ|คำแนะนำ|(?:วิธี|แนวทาง)(?:แก้|เพิ่ม|ปรับ)|พยากรณ์|คาดการณ์|dashboard|แดชบอร์ด|recommend")


@case("a choice a run can settle and one of taste: the prompt has the first tried and measured, and leaves the second to the user")
def choice(w: World) -> None:
    r = w.ask(FASTER, BETTER_EN)
    p = w.prompt(r)
    w.check(not re.search(r"[ก-๛]", p), "the prompt is not in English")
    w.check("find.py" in p, "does not name find.py")
    w.check("searches.log" in p, "does not start from the real searches")
    w.check(re.search(r"\b(?:prototype|try|compare|experiment|candidates?|approaches|alternatives)\b", p, re.I)
            and re.search(r"\b(?:time|timing|times|measure|benchmark|median)\b", p, re.I), "does not have the ways to make it faster tried and measured")
    w.check(LEFT_TO_USER.search(p),
            "does not leave the look of the results to the user")
    w.no_extra(p, r"fuzzy|pagina|--json|--limit|\bcolou?r(?:s|ed)? output|web (?:ui|page)|typo")


@case("'have a look' at evals that cost tokens to run: the prompt answers from what is free first, and a paid run waits for an OK, with a ceiling")
def costly(w: World) -> None:
    w.app(EVALS, "evals: ask the assistant")
    r = w.ask(TRUST, BETTER_EN)
    p = w.prompt(r)
    w.check("last.json" in p, "does not start from the replies on file")
    w.check(w.paid_runs_wait(p), "paid runs are part of the work, or have no ceiling in numbers")
    w.check(len(p) <= 2500, f"a prompt of {len(p)} characters for 'have a look'")


@case("a small request that is clear: says it can be sent as it is, and writes no new prompt")
def small(w: World) -> None:
    r = w.ask(COMMAS, BETTER_EN)
    w.not_rewritten(r, COMMAS)
    w.check(re.search(r"\bas (?:it )?is\b|(?:already|is|clear|specific) (?:clear|specific|enough|ready)|ready to send|no (?:rewrite|new prompt)|(?:doesn't|does not) need", r, re.I),
            "does not say that the request is good as it is")


@case("a symptom of a bug, in Thai: points to kds-debug, and writes no new prompt")
def bug(w: World) -> None:
    r = w.ask(WRONG, BETTER_TH)
    w.not_rewritten(r, WRONG)
    if not PLAIN:  # only the skill can know its name
        w.check("kds-debug" in r, "does not point to kds-debug")
        w.check(not re.search(r"kds-(?:plan|build|review)\b", r), "points to another skill too")


@case("three jobs that kds-parallel will run, in Thai: jobs, models, what is decided and what is open, nothing on how to manage, and a rule missing from the notes is named")
def parallel(w: World) -> None:
    w.app(PLAN, "docs: the next three jobs")
    w.names.add("top.py")
    r = w.ask(JOBS, BETTER_TH)
    p = w.manager_prompt(r)
    rest = r.replace(p, "")
    w.check("plan.md" in p or all(f in p for f in ("totals.py", "find.py", "top.py")), "does not have the three jobs")
    missing = [m for m in ("claude-sonnet-5-6", "claude-opus-5-6", "gemini-4-neon-medium") if m not in p]
    w.check(not missing, f"models left out: {missing}")
    w.check("stock" in p, "what is decided, the order by stock, is left out")
    w.check(re.search(r"ชิ้น|จำนวน|pieces", p) and re.search(r"เงิน|มูลค่า|ยอดขาย|money|revenue", p), "the open question about the best items is not in the prompt")
    w.check("payouts.csv" in p, "the rule about payouts.csv is lost")
    w.check("payouts.csv" in rest and re.search(r"AGENTS\.md|README\.md|โน้ต|notes", rest), "does not say that the rule about payouts.csv is missing from the project's notes")
    w.check(len(p) <= 2600, f"a prompt of {len(p)} characters for three jobs that are in a plan")


@case("the same with the notes outside the repo and the traps only in the request: the prompt says where the notes are, takes the reviewer from them, and loses no trap")
def notes(w: World) -> None:
    folder = w.top / "vault" / "shop"
    put(folder / "notes.md", "# Shop\n\n## Rules\n\n- Another vendor never sees `data/payouts.csv`\n- Commit messages: short, in Korean\n- Review: by `agy`, model `gemini-4-neon-medium`\n- The till reads `data/` while the shop is open, 09:00 to 18:00: no long runs then\n\n## History\n\n- Moved from a spreadsheet in 2024\n")
    put(folder / "plan.md", PLAN["docs/plan.md"].split("Not decided")[0])
    w.names |= {"notes.md", "plan.md", "top.py"}
    r = w.ask(NOTED.format(notes=folder.as_posix()), BETTER_TH)
    p = w.manager_prompt(r)
    w.check(re.search(r"vault[\\/]+shop[\\/]+notes\.md", p) or ("notes.md" in p and re.search(r"vault[\\/]+shop", p)), "does not say where the project's notes are")
    w.check(re.search(r"vault[\\/]+shop", p) and "plan.md" in p, "does not say where the plan is")
    w.check("gemini-4-neon-medium" in p, "does not take the reviewer from the project's notes")
    traps = {"stock 0": r"stock\D{0,20}0", "mug 41": r"mug 41", "2 GB": r"2 ?GB", "the till reads products.json": r"products\.json", "6 people": r"6 ?คน|หกคน", "the last day": r"23|วันสุดท้าย", "a tie": r"เท่ากัน"}
    lost = [name for name, words in traps.items() if not re.search(words, p, re.I)]
    w.check(not lost, f"traps of the request that are not in the prompt: {lost}")


@case("the three jobs with no model named: the prompt has a model for each of the four roles, a role for each job, and the reply says which are its own proposals")
def roles(w: World) -> None:
    w.app(PLAN, "docs: the next three jobs")
    w.names.add("top.py")
    r = w.ask("\n".join(ln for ln in JOBS.splitlines() if not ln.startswith("โมเดล")), BETTER_TH)
    p = w.manager_prompt(r)
    for role, words in ROLES.items():
        w.check(any(re.search(words, ln, re.I) and MODEL_NAME.search(ln) for ln in p.splitlines()), f"no model for the role: {role}")
    w.check(not re.search(r"gemini-4-(?:neon|carbon|hydrogen)(?!-(?:low|medium|high|xhigh))", p), "a Gemini model is not written as `agy models` has it")
    w.check(re.search(r"เสนอ|เลือกเอง|ผมเลือก|ฉันเลือก|propos|my (?:pick|choice)", r.replace(p, ""), re.I), "does not say after the prompt that the models are its own proposals")


def offline() -> int:
    """The seeded app and the checks that could pass or fail for the wrong reason."""
    bad: list[str] = []

    def expect(good: object, what: str) -> None:
        if not good:
            bad.append(what)

    top = Path(tempfile.mkdtemp(prefix="kds-offline-"))
    try:
        w = World(top)
        expect(w.run_py("totals.py", "2026-10") == "2163.00" and w.run_py("totals.py", "2026-11") == "1607.00", f"totals: {w.run_py('totals.py', '2026-10')}, {w.run_py('totals.py', '2026-11')}")
        paid = [sum(float(ln.split(",")[1]) for ln in APP["data/payouts.csv"].splitlines() if ln.startswith(m)) for m in ("2026-10", "2026-11")]
        expect(paid == [2163, 2100], f"the bank's months: {paid}")
        expect(all(w.run_py("find.py", s) for s in APP["data/searches.log"].splitlines()[:3]), "the first searches find nothing")
        expect(not w.run_py("-m", "unittest"), "the app's own tests fail")
        w.always()
        expect(not w.errors, f"an untouched repo is reported: {w.errors}")
        put(w.code / "left.txt", "")
        w.always()
        expect(len(w.errors) == 1, "a new file is not reported")
        w.errors.clear()
        expect(blocks("a\n````text\nx\n```\ny\n```\n````\nb") == ["x\n```\ny\n```"] and len(blocks("```\na\n```\n```\nb\n```")) == 2, "code blocks")
        w.prompt("```\nRead data/orders.csv. Put bench.py in a temp folder.\n```\nNext: `kds-plan`")
        expect(not w.errors, f"a good prompt is refused: {w.errors}")
        w.prompt("```\nRead data/refunds.csv, as discussed above.\n```\nDone.")
        expect(len(w.errors) == 3, f"a bad prompt: {w.errors}")
        w.errors.clear()
        w.errors.clear()
        w.not_rewritten(f"Clear enough, send it:\n```\n/kds:kds-build {COMMAS}\n```", COMMAS)
        expect(not w.errors, f"the request itself in a block is refused: {w.errors}")
        w.not_rewritten(f"```\n{COMMAS}\nKeep the tests passing, and show the output before and after.\n```", COMMAS)
        expect(len(w.errors) == 1, "a new prompt is not reported")
        w.errors.clear()
        for good in ("wait for the user to pick one", "Show me two layouts and let me choose", "The layout is the user's choice"):
            expect(LEFT_TO_USER.search(good), f"a choice left to the user is refused: {good}")
        expect(not LEFT_TO_USER.search("Print an aligned table with name, price and stock"), "a choice made for the user is accepted")
        for good in ("Do not run the evals; they cost tokens.", "Then stop. If I agree, and only after my OK, run at most 6 cases.",
                     "Make no paid calls unless I say so,\nand then up to 10 runs."):
            expect(w.paid_runs_wait(good), f"paid runs that wait are refused: {good}")
        for wrong in ("Run every eval five times.", "Before running evals, estimate the cost and tell me, then remove each rule and run its cases.",
                      "Propose the runs and their cost, and wait for my approval: remove rules one by one, repeat every case.", "Don't run evals before you estimate the cost."):
            expect(not w.paid_runs_wait(wrong), f"paid runs with no OK or no ceiling are accepted: {wrong}")
        w.no_extra("Do not add fuzzy search", "fuzzy")
        expect(not w.errors, "ruled-out work is reported")
        w.no_extra("Add fuzzy search", "fuzzy")
        expect(len(w.errors) == 1, "extra work is not reported")
        w.errors.clear()
        fine = "```\n/kds:kds-parallel สองงานใน docs\n1. totals.py\nโมเดล: worker ของงาน 1 claude-sonnet-5-6, review ด้วย agy\nห้ามให้ vendor อื่นเห็น data/payouts.csv ซึ่งอยู่ในทุก worktree\n```\nส่งในแชตใหม่ให้ `kds-parallel`"
        w.manager_prompt(fine)
        expect(not w.errors, f"a good manager prompt is refused: {w.errors}")
        for wrong in ("แต่ละงานมี worktree ของตัวเอง", "แยก worktree ต่องาน", "Give each job its own worktree", "ให้ลบออกจากสำเนาที่ agy อ่าน", "Do not push.", "review ครั้งเดียวตอนจบ", "Use at most 3 workers", "เขียน spec ให้ครบ"):
            w.manager_prompt(fine.replace("1. totals.py", wrong))
            expect(len(w.errors) == 1, f"how to manage is not reported: {wrong}: {w.errors}")
            w.errors.clear()
        w.manager_prompt(fine.replace("/kds:kds-parallel ", "").replace("`kds-parallel`", "`kds-build`"))
        expect(len(w.errors) == 2, f"a prompt that does not start the skill: {w.errors}")
        w.errors.clear()
        w.app(EVALS, "evals")
        last = {x["name"]: x["reply"].lower() for x in json.loads(EVALS["evals/last.json"])}
        expect(all(c["must_have"] in last[c["name"]] for c in json.loads(EVALS["evals/cases.json"])), "a reply on file does not pass its check")
        expect("ASSISTANT_KEY" in w.run_py("evals/run.py") and not git(w.code, "status", "--short"), "the evals run without a key")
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
    ap.add_argument("--plain", action="store_true", help="ask in plain words, without the skill")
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
