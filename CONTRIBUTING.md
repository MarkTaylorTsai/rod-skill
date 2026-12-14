# Contributing

Thanks for helping improve ROD Skills.

## Set up

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -e '.[dev]'
```

## Before you open a pull request

```bash
make check        # ruff lint + format check, mypy --strict, pytest, validate --all
make format       # apply ruff formatting
```

- Keep changes small and focused, with tests for new behaviour.
- Update both `README.md` and `README.zh-TW.md` (and the guides in `docs/`) when commands or rules change.
- Bump the version in `pyproject.toml`, `src/rod_skill/__init__.py` and every `skill.json` together;
  a test checks they match.
- Never commit `.env` files, tokens or private endpoints.

## Commit messages

Use short, imperative subjects, e.g. `fix(cli): report every failing manifest`.
