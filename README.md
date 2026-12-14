# ROD Skills — Ratchet-Oriented Development

[![CI][ci-badge]][ci-runs]
![Python 3.10–3.13](https://img.shields.io/badge/python-3.10%E2%80%933.13-blue)
![Typed: mypy strict](https://img.shields.io/badge/typed-mypy%20strict-informational)

[繁體中文](README.zh-TW.md)

ROD (Ratchet-Oriented Development) helps AI agents make software changes in a way that is
observable, testable, reversible, and safe to improve over time. This repository contains the root
ROD skill plus two specialized companion skills: `rod-architecture` and `rod-goal-loop`.

Core principle: **AI may propose. Fitness must prove. Policy must permit. Release must be
reversible. Baseline only moves forward.**

## Skills Included

This repository includes the root ROD skill and two specialized companion skills:

0. **ROD**
   Use as the umbrella entry point for the skill pack. It helps agents choose between structural
   architecture guidance and measurable goal-loop execution.

1. **ROD Architecture**
   Use when creating new systems or making structural changes. It helps agents design Stable Core
   boundaries, Evolvable Surfaces, fitness checks, observability, rollback paths, and
   promotion gates.

2. **ROD Goal Loop**
   Use when the user gives a repair, optimization, quality, performance, or "make this pass" target.
   It defines a Goal Contract and loops through Observe, Diagnose, Plan, Patch, Verify, Compare, and
   Decide until the goal is complete or a stop condition is reached.

The root `SKILL.md` and `skill.json` define the umbrella skill pack entry point.

## Core Features

- Adds Ratchet-Oriented Architecture guidance for designing new systems with protected Stable Core
  boundaries and versioned Evolvable Surfaces.
- Adds a Goal Contract loop for measurable repair, optimization, and verification tasks.
- Helps AI agents separate Stable Core from Evolvable Surfaces.
- Turns meaningful changes into small, observable, testable, and reversible patches.
- Requires behavior-changing prompts, workflows, RAG/KAG settings, policies, configs, and AI outputs
  to have fitness checks.
- Encourages bug fixes to become regression tests.
- Provides a manifest validation CLI for checking integrations before use.

## Directory Structure

```text
rod-skill/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.yml
│   │   ├── config.yml
│   │   └── feature_request.yml
│   ├── workflows/
│   │   └── ci.yml
│   ├── dependabot.yml
│   └── pull_request_template.md
├── config/
│   └── rod.defaults.json
├── docs/
│   ├── integration.md
│   ├── integration.zh-TW.md
│   ├── manifest-contract.md
│   └── manifest-contract.zh-TW.md
├── schemas/
│   └── skill.schema.json
├── skills/
│   ├── rod-architecture/
│   │   ├── SKILL.md
│   │   └── skill.json
│   └── rod-goal-loop/
│       ├── SKILL.md
│       └── skill.json
├── src/
│   └── rod_skill/
│       ├── __init__.py
│       ├── cli.py
│       ├── config.py
│       ├── manifest.py
│       └── py.typed
├── tests/
│   ├── test_cli.py
│   ├── test_env_substitution.py
│   ├── test_format_integrity.py
│   ├── test_manifest.py
│   └── test_skill_requirements.py
├── .editorconfig
├── .env.example
├── .gitattributes
├── .gitignore
├── .pre-commit-config.yaml
├── CONTRIBUTING.md
├── LICENSE
├── Makefile
├── README.md
├── README.zh-TW.md
├── SECURITY.md
├── SKILL.md
├── pyproject.toml
└── skill.json
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/MarkTaylorTsai/rod-skill.git
cd rod-skill
```

### 2. Create a Python virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install the package

For normal use:

```bash
pip install -e .
```

For development and tests:

```bash
pip install -e '.[dev]'
python -m pytest -q
```

### 4. Validate the manifests

Use the module form because it works even when your Python script directory is not on `PATH`:

```bash
python -m rod_skill.cli validate skill.json
python -m rod_skill.cli validate skills/rod-architecture/skill.json
python -m rod_skill.cli validate skills/rod-goal-loop/skill.json
```

`validate` accepts several manifests at once, and `--all` validates `skill.json` plus every skill
listed in `config/rod.defaults.json`:

```bash
python -m rod_skill.cli validate --all
```

Validation checks the required fields and their types, and that the entrypoint `SKILL.md` and every
file marked `required: true` exist. Run these commands from the repository root.

Optional, if your Python script directory is on `PATH`:

```bash
rod-skill validate skill.json
```

Or use the convenience Makefile targets:

```bash
make test      # pytest
make lint      # ruff
make validate  # rod-skill validate --all
make check     # all three
```

## Security Notice: Environment Variables and Sensitive Credentials

Do not hardcode API keys, tokens, private keys, passwords, production endpoints, internal paths, or
any sensitive information in `skill.json`, `SKILL.md`, source code, or README files.

Recommended practice:

1. Store sensitive values in a local `.env` file or in your deployment platform's Secrets /
   Environment Variables.
2. Add `.env` to `.gitignore` and never commit it.
3. Commit only `.env.example` to document required variables without real values.
4. Use `${ENV_VAR}` or `${ENV_VAR:-default}` in manifests or external config so the
   integration layer can substitute values at runtime.

Example:

```bash
cp .env.example .env
# Edit .env, but do not commit it.
```

On Linux / macOS:

```bash
set -a
source .env
set +a
```

This project does not require any API key by default. If your own agent platform adds external APIs,
model providers, private databases, or private services, always load credentials from environment
variables or a secret manager. Never hardcode them.

## Skill Compatibility Checklist

This repository is designed to be portable across skill-style agent runtimes.

- Each skill has a `SKILL.md` entrypoint.
- Each skill has a `skill.json` manifest.
- Root skill and subskills are independently validatable, including a check that every required
  file exists.
- Runtime defaults to no shell, no filesystem write, and no network access.
- Configuration examples avoid secrets.
- Tests guard against malformed JSON, malformed front matter, hidden Unicode, and single-line blob
  formatting.
- `schemas/skill.schema.json` documents the portable manifest shape used by this repository.

This repository uses a portable manifest format. If you are targeting a specific skill registry or
agent platform, run that platform's official schema validation before publishing.

## Usage Examples

### Example 1: ROD Architecture for structural design

**Input**

```text
Design a new AI support system that can evolve prompts, retrieval settings, and workflow
rules safely.
```

**Expected ROD Architecture Summary**

```text
ROD Architecture Summary:
- Changed: Proposed initial ROD-friendly project structure and registries.
- Stable Core protected: Auth, tenant boundaries, secrets, audit logs, and promotion paths.
- Evolvable Surfaces: Prompts, retrieval config, workflow rules, evals, and feature flags.
- Fitness: Unit tests, retrieval evals, workflow scenario tests, and citation checks.
- Observability: Trace IDs, structured workflow events, retrieval metrics, and eval reports.
- Rollback: Versioned configs and prompt/workflow registry rollback.
- Remaining gaps: Production release approval policy still needs owner review.
```

### Example 2: ROD Architecture for RAG configuration design

**Input**

```text
Plan how legal QA top_k, reranking, and citation policy should be configurable and testable.
```

**Expected ROD Architecture Summary**

```text
ROD Architecture Summary:
- Changed: Designed retrieval settings as versioned Evolvable Surfaces.
- Stable Core protected: Jurisdiction filters, citation policy gates, and audit logs.
- Evolvable Surfaces: top_k, reranker model, rerank_top_n, freshness boost, and authority boost.
- Fitness: Recall@K, citation support, jurisdiction match, latency, and unsupported claim rate.
- Observability: retrieval_performed, citation_gate_failed, and eval_case_created events.
- Rollback: Restore previous retrieval config version.
- Remaining gaps: More jurisdiction-specific golden cases are needed.
```

### Example 3: ROD Goal Loop for test repair

**Input**

```text
Fix the failing test suite and keep iterating until tests pass or you find a blocker.
```

**Expected ROD Goal Loop Summary**

```text
ROD Goal Loop Summary:
- Goal: Test suite passes without weakening tests.
- Final decision: complete
- Changed:
- Surface:
- Risk:
- Iterations:
- Verification:
- Completion evidence:
- Rollback:
- Remaining gaps:
```

### Example 4: Render a resolved manifest

**Input**

```bash
rod-skill render skills/rod-architecture/skill.json
```

**Output**

```json
{
  "id": "rod-architecture",
  "name": "ROD Architecture",
  "version": "1.0.0",
  "entrypoint": {
    "type": "markdown",
    "path": "skills/rod-architecture/SKILL.md"
  }
}
```

The actual output includes the complete manifest, with keys sorted. If the manifest contains values such as
`${ROD_SKILL_MODE:-standard}`, the helper resolves them using the current environment or
the provided default value.

## Integration

Choose the manifest that matches the task:

- Use root `skill.json` for the umbrella ROD entry point when the runtime should pick the right
  sub-skill itself; its `SKILL.md` routes structural work to ROD Architecture and measurable goals to
  ROD Goal Loop.
- Use `skills/rod-architecture/skill.json` for new systems, architecture design, structural changes,
  and refactor planning.
- Use `skills/rod-goal-loop/skill.json` for measurable repair, optimization, quality, performance,
  prompt, RAG/KAG, workflow, or test-fixing goals.

Keep environment variable substitution in the integration layer. Do not put secrets directly in any
manifest.

See [`docs/integration.md`](docs/integration.md) for more details.

## Development

Install the dev tools once, then use the Makefile targets:

```bash
python -m pip install -e '.[dev]'
```

| Command | What it does |
| --- | --- |
| `make check` | Everything CI runs: ruff lint + format check, mypy `--strict`, pytest, `validate --all` |
| `make test` | Run the test suite |
| `make cov` | Run the tests with a branch-coverage report |
| `make lint` | `ruff check` and `ruff format --check` |
| `make format` | Apply ruff fixes and formatting |
| `make typecheck` | `mypy --strict` on `src/` |
| `make validate` | `rod-skill validate --all` |
| `make build` | Build the sdist and wheel into `dist/` |

Optional: `pre-commit install` runs ruff on every commit (see `.pre-commit-config.yaml`).

Other helper commands:

```bash
rod-skill render skills/rod-goal-loop/skill.json  # manifest after ${ENV} substitution
rod-skill config --json                            # resolved ROD_SKILL_* settings
rod-skill --version
```

`validate --all` resolves the skill paths from the repository that holds the defaults file, so it
also works from another directory when `ROD_SKILL_DEFAULTS_PATH` is an absolute path.

### Continuous integration

GitHub Actions (`.github/workflows/ci.yml`) runs on every pull request to `main`:

- **Lint and type-check**: ruff lint, ruff format check, mypy strict.
- **Test**: pytest with coverage on Python 3.10, 3.11, 3.12 and 3.13, then `validate --all`.
- **Build**: builds the wheel, installs it in a clean venv and runs the CLI.

Dependabot keeps pip and GitHub Actions dependencies up to date weekly.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md). Report security problems privately as described in
[SECURITY.md](SECURITY.md).

## License

MIT License. See [`LICENSE`](LICENSE).

[ci-badge]: https://github.com/MarkTaylorTsai/rod-skill/actions/workflows/ci.yml/badge.svg
[ci-runs]: https://github.com/MarkTaylorTsai/rod-skill/actions/workflows/ci.yml
