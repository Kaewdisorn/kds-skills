# Prior art

> Ideas taken from other packs, all written new · read this for P6 (engineering playbooks); `docs/plan.md` keeps only the rule · full copies of both sources: `ref/`

## Ideas taken

- **pstack** (`github.com/cursor/plugins`, folder `pstack`, MIT): one entry skill that matches a task to a playbook and copies its steps into the todo list · subagents read a `worker.md` first · a checkable exit condition before an autonomous run · append-only decision log (`ts, phase, decision, why, evidence, result`) · verify a prior session's claims again on resume · help and setup skills beside the entry · `architect`, `blast-radius`, `interrogate` for engineering.
- **mattpocock/skills** (`github.com/mattpocock/skills`, MIT): one `.claude-plugin/` manifest used by several tools · a setup skill run once per repo · version kept in sync by a script · `grill-with-docs`, `to-spec`, `to-tickets`, `codebase-design`, `tdd`, `diagnosing-bugs`, `code-review`, `pr` for engineering.
- Ours, not from either: evidence levels `read` / `ran` / `live` (pstack has verdicts VERIFIED / NOT VERIFIED / INCONCLUSIVE and a "live lane", not this scale) · state as files in a store · asking before irreversible work.
- Not taken: pstack's "never ask the human" (we ask before irreversible work) · tool-bound loops (Cursor `/loop`, cloud agents) in the core · many user-invoked skills.


If any text is ever copied, keep its MIT notice.
