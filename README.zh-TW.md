# ROD Skills — Ratchet-Oriented Development

[![CI][ci-badge]][ci-runs]
![Python 3.10–3.13](https://img.shields.io/badge/python-3.10%E2%80%933.13-blue)
![Typed: mypy strict](https://img.shields.io/badge/typed-mypy%20strict-informational)

[English](README.md)

ROD（Ratchet-Oriented Development）協助 AI Agent 以可觀察、可測試、可回滾、可持續改進的方式修改軟體。
本 repo 包含 ROD 根技能，以及兩個專用子技能：`rod-architecture` 與 `rod-goal-loop`。

核心精神是：**AI 可以提出修改，但 fitness checks 必須證明修改有效，policy 必須允許，release 必須可回滾，baseline 只能往前推進。**

## 包含的 Skills

本 repo 包含 ROD 根技能，以及兩個專用子技能：

0. **ROD**
   作為整套 skill pack 的 umbrella entry point，協助 Agent 在結構性架構指引與可衡量的
   goal-loop 執行之間做選擇。

1. **ROD Architecture**
   用於建立新系統或進行結構性修改，協助 Agent 及早設計 Stable Core 邊界、Evolvable Surfaces、
   fitness checks、observability、rollback paths 與 promotion gates。

2. **ROD Goal Loop**
   用於使用者提出修復、優化、品質改善、效能改善或「做到測試通過」這類目標時。它會建立
   Goal Contract，並透過 Observe、Diagnose、Plan、Patch、Verify、Compare、Decide 循環，
   直到目標完成或遇到停止條件。

根目錄的 `SKILL.md` 與 `skill.json` 定義整套 skill pack 的 umbrella entry point。

## 核心功能

- 加入 Ratchet-Oriented Architecture 指引，協助新系統一開始就區分受保護的 Stable Core 與可版本化的
  Evolvable Surfaces。
- 加入 Goal Contract loop，用於可衡量的修復、優化與驗證任務。
- 協助 AI Agent 區分 Stable Core 與 Evolvable Surfaces。
- 將有意義的改動轉換成小型、可觀察、可測試、可回滾的 patch。
- 要求 prompt、workflow、RAG/KAG、policy、config、AI 輸出等行為改動具備 fitness checks。
- 支援 bug fix 轉換為 regression test 的工作模式。
- 提供 Manifest 驗證 CLI，方便整合前先檢查結構是否完整。

## 專案目錄結構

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

## 安裝與設定

### 1. 複製專案

```bash
git clone https://github.com/MarkTaylorTsai/rod-skill.git
cd rod-skill
```

### 2. 建立 Python 虛擬環境

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. 安裝套件

一般使用：

```bash
pip install -e .
```

開發與測試：

```bash
pip install -e '.[dev]'
python -m pytest -q
```

### 4. 驗證 Manifests

建議使用 module form，因為即使 Python script 目錄不在 `PATH` 中也能執行：

```bash
python -m rod_skill.cli validate skill.json
python -m rod_skill.cli validate skills/rod-architecture/skill.json
python -m rod_skill.cli validate skills/rod-goal-loop/skill.json
```

`validate` 可一次驗證多個 manifests；`--all` 會驗證 `skill.json` 以及
`config/rod.defaults.json` 中列出的每個 skill：

```bash
python -m rod_skill.cli validate --all
```

驗證會檢查必填欄位與型別，並確認 entrypoint `SKILL.md` 與所有標示 `required: true` 的檔案都存在。
請在 repository 根目錄執行這些指令。

如果你的 Python script 目錄已在 `PATH` 中，也可以選用：

```bash
rod-skill validate skill.json
```

也可以使用 Makefile 提供的便利目標：

```bash
make test      # pytest
make lint      # ruff
make validate  # rod-skill validate --all
make check     # 以上三項
```

## 安全提示：環境變數與敏感憑證

請不要把 API Key、Token、私鑰、帳密、production endpoint、內部路徑或任何敏感資訊寫死在
`skill.json`、`SKILL.md`、程式碼或 README 中。

建議做法：

1. 將敏感資訊放在本機 `.env` 或部署平台的 Secrets / Environment Variables。
2. 將 `.env` 加入 `.gitignore`，不要提交到 Git。
3. 專案中只提交 `.env.example`，用來提示需要哪些變數，但不要填真實值。
4. 在 Manifest 或外部 config 中使用 `${ENV_VAR}` 或 `${ENV_VAR:-default}` 形式，讓整合器於執行時替換。

範例：

```bash
cp .env.example .env
# 編輯 .env，但不要提交它
```

Linux / macOS 可用：

```bash
set -a
source .env
set +a
```

本專案目前不需要任何 API Key。若你在自己的 Agent 平台中加入外部 API、模型供應商或私有資料庫，
請一律使用環境變數或 secret manager 載入，不要 hardcode。

## Skill 相容性檢查表

本 repo 設計目標是可攜至不同 skill-style agent runtime。

- 每個 skill 都有 `SKILL.md` 作為入口。
- 每個 skill 都有 `skill.json` manifest。
- root skill 與 subskills 都可獨立驗證，並會檢查所有必要檔案是否存在。
- 預設 runtime 不要求 shell、filesystem write 或 network access。
- 設定範例不包含 secrets。
- 測試會防止 JSON 格式錯誤、front matter 錯誤、隱藏 Unicode、單行 blob 等問題。
- `schemas/skill.schema.json` 記錄本 repo 使用的可攜式 manifest 形狀。

本 repo 使用可攜式 manifest 格式。若要發布到特定 skill registry 或 agent platform，
請在發布前再執行該平台官方 schema 驗證。

## 使用範例

### 範例一：用 ROD Architecture 做結構設計

**Input**

```text
設計一個新的 AI support system，讓 prompts、retrieval settings 與 workflow rules 都能安全演進。
```

**預期 ROD Architecture Summary**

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

### 範例二：用 ROD Architecture 設計 RAG 配置

**Input**

```text
規劃 legal QA 的 top_k、reranking 與 citation policy 要如何配置化並可測試。
```

**預期 ROD Architecture Summary**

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

### 範例三：用 ROD Goal Loop 修復測試

**Input**

```text
Fix the failing test suite and keep iterating until tests pass or you find a blocker.
```

**預期 ROD Goal Loop Summary**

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

### 範例四：輸出解析後 Manifest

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

實際輸出會包含完整 Manifest 欄位（keys 依字母排序）；若 Manifest 中含有 `${ROD_SKILL_MODE:-standard}` 這類設定，
工具會使用目前環境變數或預設值解析。

## 整合方式

依任務選擇 manifest：

- 若希望 runtime 自行選擇子技能，使用 root `skill.json` 作為 ROD umbrella 入口；它的 `SKILL.md`
  會把結構性工作導向 ROD Architecture，把可衡量的目標導向 ROD Goal Loop。
- 使用 `skills/rod-architecture/skill.json` 處理新系統、架構設計、結構性修改與重構規劃。
- 使用 `skills/rod-goal-loop/skill.json` 處理可衡量的修復、優化、品質、效能、prompt、RAG/KAG、workflow 或測試修復目標。

請在整合層保留環境變數替換，不要在任何 manifest 中寫入密鑰。

更多細節請見 [`docs/integration.zh-TW.md`](docs/integration.zh-TW.md)。

## 開發

先安裝開發工具，再使用 Makefile 指令：

```bash
python -m pip install -e '.[dev]'
```

| 指令 | 用途 |
| --- | --- |
| `make check` | CI 會跑的全部檢查：ruff lint + 格式檢查、mypy `--strict`、pytest、`validate --all` |
| `make test` | 執行測試 |
| `make cov` | 執行測試並輸出分支覆蓋率 |
| `make lint` | `ruff check` 與 `ruff format --check` |
| `make format` | 套用 ruff 修正與格式化 |
| `make typecheck` | 對 `src/` 執行 `mypy --strict` |
| `make validate` | `rod-skill validate --all` |
| `make build` | 建置 sdist 與 wheel 到 `dist/` |

選用：`pre-commit install` 會在每次 commit 時執行 ruff（見 `.pre-commit-config.yaml`）。

其他 helper 指令：

```bash
rod-skill render skills/rod-goal-loop/skill.json  # 替換 ${ENV} 後的 manifest
rod-skill config --json                            # 解析後的 ROD_SKILL_* 設定
rod-skill --version
```

`validate --all` 會以 defaults 檔所在的 repository 為基準解析 skill 路徑，因此當
`ROD_SKILL_DEFAULTS_PATH` 是絕對路徑時，也能在其他目錄執行。

### 持續整合

GitHub Actions（`.github/workflows/ci.yml`）會在每個對 `main` 的 pull request 執行：

- **Lint 與型別檢查**：ruff lint、ruff 格式檢查、mypy strict。
- **測試**：在 Python 3.10、3.11、3.12、3.13 執行 pytest 與覆蓋率，再執行 `validate --all`。
- **建置**：建置 wheel，安裝到乾淨的 venv 並執行 CLI。

Dependabot 每週更新 pip 與 GitHub Actions 相依套件。

## 貢獻與安全

請見 [CONTRIBUTING.md](CONTRIBUTING.md)。安全問題請依 [SECURITY.md](SECURITY.md) 私下回報。

## License

MIT License. See [`LICENSE`](LICENSE).

[ci-badge]: https://github.com/MarkTaylorTsai/rod-skill/actions/workflows/ci.yml/badge.svg
[ci-runs]: https://github.com/MarkTaylorTsai/rod-skill/actions/workflows/ci.yml
