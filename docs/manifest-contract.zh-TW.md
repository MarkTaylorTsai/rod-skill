# Manifest Contract

本文說明本 repo 使用的可攜式 `skill.json` contract。這份 contract 刻意保持 platform-neutral；
特定 skill registry 或 agent platform 可能要求額外欄位或更嚴格的驗證。

## 必填欄位

- `manifest_version`：本 package 使用的 manifest contract 版本。
- `id`：穩定、machine-readable 的 skill identifier，只能使用小寫字母、數字與 dash，且以字母或數字開頭。
- `name`：人類可讀的 skill 名稱。
- `version`：skill package 版本。
- `description`：清楚說明何時、為何使用此 skill。
- `entrypoint`：描述 instruction entrypoint 的物件。
- `entrypoint.type`：必須是 `markdown`。
- `entrypoint.path`：Markdown instruction file 的相對路徑，檔名必須是 `SKILL.md`。
- `security`：描述 secrets 與 data handling 預期的物件。
- `security.secret_handling_policy`：說明 secrets 應如何處理的必填文字。

## 建議欄位

- `display_name`：方便 review 的顯示名稱。
- `license`：授權識別。
- `language`：主要 instruction 語言。
- `tags`：搜尋與分類標籤。
- `runtime`：runtime 需求，包含 shell、network、filesystem write。
- `configuration`：非敏感預設值與環境變數 placeholders。
- `capabilities`：skill 提供的 machine-readable behaviors。
- `files`：屬於 skill package 的檔案，包含必要 entrypoints。
- `compatibility`：已知 agent runtime 假設。
- `source`：repository、homepage 與 issue tracker 連結。

## 檔案要求

`entrypoint.path` 必須指向存在的 Markdown 檔案。`files` 中任何標示 `required: true`
的檔案，也必須存在於 repository。每個 `files` 項目都需要 `path`、`role` 與布林值 `required`。

路徑以 skill package 根目錄為基準，不可為絕對路徑，也不可包含 `..`。`rod-skill validate` 會先從
manifest 所在目錄解析，再依序往上層目錄尋找，因此像 `skills/rod-goal-loop/skill.json` 這樣的子技能
manifest 可以使用 `skills/rod-goal-loop/SKILL.md` 這類以 repository 為基準的路徑。Python 呼叫端可以
傳入 `root=` 給 `load_manifest`，明確指定 package 根目錄。

## 安全要求

Manifests 與 examples 不應包含真實 secrets、tokens、private keys、production credentials、
private endpoints 或 sensitive payloads。請改用 `${ENV_VAR}` 或 `${ENV_VAR:-default}`
這類環境變數 placeholders。

## Schema

本 repo 提供 `schemas/skill.schema.json` 作為此 contract 的可攜式 JSON Schema。它記錄本
package 使用的預期形狀，但特定平台或 registry 仍可能要求自己的官方 schema。
