# Prior art

> What kds takes from pstack (the model) and mattpocock/skills (fills gaps) · D19 · copies in `ref/` (`ref/README.md`) · adapted text names its source and keeps the MIT notice

## pstack (`ref/pstack/`) → kds

| pstack | kds | How |
| --- | --- | --- |
| `skills/setup-pstack` | `kds-setup` (done, `0.2.0`) | adapted · values per tool (`<tool>:<model>`), plus `vault_root` and the repo `verify:` offer |
| `skills/poteto-mode` | `kds-mode` (done, `0.3.0`) | adapted · task in the same message, routing by task type, principles index |
| `skills/poteto-mode/worker.md`, `agents/poteto-agent.md` | `kds-mode/worker.md` | adapted · plus kickoff and result fields (`docs/design.md` §2) |
| playbooks `session-pickup`, `pause-safely`, `investigation`, `bug-fix`, `feature`, `refactoring`, `autonomous-run`, `opening-a-pr` | `kds-mode/playbooks/` (D15) | adapted · state comes from the kds store |
| playbook `multi-phase-plan` + mattpocock `to-tickets` + `figure-it-out` loop | playbook `plan`, `<store>/plans/` (D22) | adapted · vertical slices, OK before the first slice, breakdown only when a slice starts |
| `skills/figure-it-out`, `skills/show-me-your-work` | playbook `figure-it-out`, `decisions.md` | adapted |
| `skills/interrogate` | review panel (D20), playbook `interrogate` | adapted · seats may run on another tool |
| `skills/principle-*` | principles index in `kds-mode`, `references/principles/` | adapted · read on demand |
| `skills/poteto-help` | `kds-help` (done, `0.4.0`) | adapted · reads `kds-mode` Route at answer time, never runs work (D10), one status line · `references/prompting.md` + `recipes.md` merged into `kds-help/references/prompts.md` |
| other skills and playbooks (`arena`, `swarm`, `perf-issue`, `hillclimb`, `babysit`, `shipping`, …) | later, one at a time | — |
| `/loop`, cloud agents, Bugbot, automations, `cursor-team-kit` skills | — | Cursor-only: adapter or cut |
| "never block on the human" | D16 | kept for reversible work; irreversible steps still ask |

## mattpocock/skills (`ref/mattpocock-skills/`) → kds

| mattpocock | kds | How |
| --- | --- | --- |
| one `.claude-plugin/` manifest read by several tools | D3 | done in `0.1.0` |
| version kept in sync by a script | `guards/check.py` version bump check | done |
| `to-tickets` | slices in the `plan` playbook (D22) | adapted · "what can I demo" per slice, expand–contract for wide refactors |
| `grilling` (via `grill-me`, `grill-with-docs`) | first step of the `plan` playbook (D22) | adapted · rounds over the decision frontier, recommended answers, facts looked up · ADRs and glossary (`domain-modeling`) left out for now |
| `tdd`, `diagnosing-bugs`, `to-spec` | `bug-fix`, `feature` playbooks (D15) | adapted where pstack has no match · `to-spec` not used yet |

## Ours, in neither

Evidence levels `read` / `ran` / `live` · state as files in a configurable store (D6) · several tools in one config (D21) · asking before irreversible work.
