# guards

Zero-dependency checks shared by CI (`.github/workflows/ci.yml`) and optional local git hooks (`guards/hooks/`).

## Run manually

```sh
python guards/check.py --all
python guards/check.py --staged
python guards/check.py --base-ref origin/main
```

## Enable optional git hooks

Hooks are opt-in and apply only to this clone:

```sh
git config core.hooksPath guards/hooks
```

To turn them off again:

```sh
git config --unset core.hooksPath
```

Included hooks:
- `pre-commit`: runs `guards/check.py --staged` (size caps warn only).
- `commit-msg`: enforces single-line conventional commits (no body, no attribution lines; `wip:` allowed for pause commits).
- `pre-push`: blocks force pushes to `main`, checks plugin version bump when shipped files change, and runs `claude plugin validate .` / `claude plugin validate plugin --strict` (warns and skips if `claude` is not installed).
