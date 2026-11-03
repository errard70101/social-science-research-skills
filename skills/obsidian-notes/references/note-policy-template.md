---
title: "Agent Note Policy"
type: system_prompt
tags:
  - agent-notes
date_created: YYYY-MM-DD
---

# Agent Note Policy

AI 每次要寫筆記前都會重新讀這份檔案。要增加或刪除可以記錄的筆記類型，就在「筆記類型」底下增減一段；改完下一次就生效。

資料夾和 frontmatter 的權威規則在 vault 根目錄的 `AGENTS.md`。這份檔案和 `AGENTS.md` 衝突時，以 `AGENTS.md` 為準。

## 全域設定

- 預設確認：ask
- 判斷不出來時用：想法與待整理
- 來源欄位：source_repo, agent, machine

「確認」可以填 `ask`（先給使用者看草稿，同意後才寫）或 `auto`（直接寫，寫完回報路徑）。使用者在對話裡直接說「直接寫」或「先給我看」時，以對話為準。

## 專案對照

repo 的資料夾名稱對應到 `05 Projects/` 底下的專案。沒有列在這裡的 repo，AI 會找 `05 Projects/` 底下名稱相近的資料夾；還是找不到，「需要專案：是」的筆記類型就整個改用「判斷不出來時用」指定的類型（資料夾、模板、確認方式都跟著換）。

| repo 資料夾名稱 | 專案 |
| --- | --- |
| example-repo | Example Project |

## 筆記類型

### 實驗與分析紀錄

- 什麼時候用：一次編號實驗或一次工作 session 的結果與結論；frontmatter 要有 `project`、`run_id`、`status`，填不出來就不是這一類
- 放哪裡：05 Projects/_logs/{project}/
- 模板：99 System/Templates/(TEMPLATE) Experiment Log.md
- 需要專案：是
- 寫入前確認：ask

### 除錯心得

- 什麼時候用：花了不少時間才解決的問題，以後可能再遇到
- 放哪裡：03 Permanent/
- 模板：99 System/Templates/(TEMPLATE) Permanent Note.md
- 寫入前確認：ask

### 讀書筆記

- 什麼時候用：讀論文、書、程式碼 repo 後的摘要和想法；frontmatter 要有 `source` 和 `author`
- 放哪裡：02 Literature/
- 模板：99 System/Templates/(TEMPLATE) Literature Note.md
- 寫入前確認：ask

### 會議紀錄

- 什麼時候用：與人開會、討論後的紀錄與決議（之後再把決議整理進專案 ledger）
- 放哪裡：01 Fleeting/
- 模板：99 System/Templates/(TEMPLATE) Fleeting Note.md
- 寫入前確認：ask

### 專案決策

- 什麼時候用：專案方向、方法、取捨的決定，以及為什麼這樣決定
- 放哪裡：附加到該專案 ledger（05 Projects/）的「決策紀錄」段落；修改既有檔案一律先確認
- 需要專案：是
- 寫入前確認：ask

### 想法與待整理

- 什麼時候用：還沒成形的想法、之後要整理的片段，或不屬於上面任何一類的筆記
- 放哪裡：01 Fleeting/
- 模板：99 System/Templates/(TEMPLATE) Fleeting Note.md
- 寫入前確認：auto

## 不寫進 vault（留在 repo）

- README、`docs/`、CHANGELOG、CONTRIBUTING 等 repo 本身的文件
- `PLAN.md`、`TODO.md` 等跟程式碼一起演進的工作文件
- 投稿用的檔案（回覆審稿人、cover letter）
- AI 對話原文
