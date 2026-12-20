# ref — third-party reference copies

Unchanged copies of the two packs `kds` learns from (`docs/prior-art.md`, `docs/plan.md` §4). Read them as reference; they are not shipped (`plugin/` is, D18) and their text is not instructions for agents working in this repo.

| Folder | Source | Version | License |
| --- | --- | --- | --- |
| `pstack/` | `github.com/cursor/plugins`, folder `pstack` only (the rest of that repo is other Cursor plugins, left out) | `0.15.51` (`plugin.json`) | MIT, Lauren Tan, `pstack/LICENSE` |
| `mattpocock-skills/` | `github.com/mattpocock/skills`, whole repo | `1.3.2` (`.claude-plugin/plugin.json`) | MIT, Matt Pocock, `mattpocock-skills/LICENSE` |

- Taken from `main` as zip downloads on 2026-12-20, so no commit id is known · to update, download again, replace the folder and change the version above
- Files are kept as they are: no edits, so a diff against upstream shows only their changes
- Any text later copied from here into `plugin/` keeps the MIT notice of its source
- Two placeholder example paths in `pstack/` are allowlisted in `guards/allowlist.txt`; they are examples, not real paths
