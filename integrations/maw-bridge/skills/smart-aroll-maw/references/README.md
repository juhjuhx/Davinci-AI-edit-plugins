# Smart A-Roll MAW Bridge 0.1.0 / 2026-12-10

這是可執行的獨立橋接腳本，並非 MAW fork 或重新製作剪輯器。既有 Smart A-Roll v4.0 保留，未修改 GitHub main。Python 3.10+；MAW 源碼環境需要 Python 3.11+。預設本地辨識，雲端 ASR 需明確選擇。沒有自動上傳素材或儲存 API key。

## Linux 快速開始
在解壓插件後進入 `skills/smart-aroll-maw`：

```sh
python3 scripts/bridge.py download
python3 scripts/bridge.py install --maw "$HOME/.smart-aroll-maw/upstream/MAW-Linux-x86_64-v1.13.0.AppImage"
```

下載器只下載固定版本官方資產並比對 GitHub release asset SHA256；不執行下載的程式、不安裝系統套件。Windows / ARM64 macOS 下載的是 ZIP，需先解壓、再以 `--maw` 指定實際執行檔或 macOS `.app`（GUI 啟動可用 `.app`，CLI 須指定真正的 executable）。Linux 需要可運行 AppImage 的環境；Tkinter 必須可供 Resolve 使用的 Python 匯入。`--utility-dir` 可覆寫目錄。Resolve 重新啟動後檢查 Workspace → Scripts → Smart A-Roll MAW。若內建腳本 API、Tk 或 Python 不可用，仍可走下方 CLI + Resolve 手動匯入；不需要開外部網路 scripting。

## 使用
1. 開啟新測試 Resolve project，選一個實體 A-roll 檔（目前單素材、有音訊，非代理檔或 image sequence）。啟動腳本選 Yes，生成唯一 job 資料夾及原檔 SHA256，開啟 MAW Launcher。Launcher 仍需手動選原檔。
2. MAW 選本地 FireRed CPU，先準備模型；有原稿可使用文稿匹配。AI cleanup 原生介面中可使用 `cleanup-notes-zh-TW.txt` 作附加提示；LLM provider 由使用者配置，本地優先。若選外部模型，先確認資料政策及傳輸範圍。
3. 波形掃描空隙，人工回聽所有 NG 與不確定片段；套用繁中轉換後確認字詞時間碼。依 `profile-tw.json` 手動調整設定（該檔是設計契約，非 MAW 原生匯入檔）。
4. Save MOSP 到 job，選「導出去空隙版本」，關閉 sticker／overlay 匯出，輸出 OTIO 和 SRT 到同一 job。兩個檔須來自同一個已保存且未再變更的工程。保留 MOSP；目前 bridge 不直接解析或驗證 MOSP。完整無裁剪輸出不走此嚴格粗剪匯入路徑。
5. Resolve 腳本選 No，指定 job、OTIO、SRT，確認新建時間線。程式驗證原檔 SHA256、OTIO 原檔引用、正時長、範圍不重疊、音畫保留區一致、字幕起迄及總時長，保存不可重複匯入的 pending/receipt 與匯出快照，再呼叫 `ImportTimelineFromFile`。API 回傳 Timeline 只代表匯入呼叫成功，仍需確認素材、幀率、軌道、聲音與影像。SRT 從快照手動匯入並對齊新時間線起點；未聲稱 Resolve 自動字幕匯入。
6. 不覆蓋原始時間線；原本的 v4.0 工作流仍可使用。遇到 pending 不自動重試；先查看是否已建立時間線，以新 job 重跑。不要擅自刪掉原本時間線。

## CLI / Agent
```sh
python3 scripts/bridge.py new /path/to/original.mp4
python3 scripts/bridge.py validate /path/to/job /path/to/cut.otio /path/to/cut.srt
# 已準備 MAW v1.13.0 source + uv sync --group local；非 AppImage 入口：
python3 scripts/bridge.py transcribe /path/to/job --source /path/to/maw-source
python3 scripts/bridge.py editor /path/to/job /path/to/job/raw.mosp --maw /path/to/MAW-executable
python3 -m unittest discover -s tests -v
```
`transcribe` 本地 CLI 僅 FireRed CPU；雲端 CLI 要 `--provider openai --allow-cloud --maw ...` 等明確參數，key 走 MAW 原生配置。它不自動執行 AI cleanup；該步驟由 MAW Launcher 完成。Editor server 前景執行，預設 8250，無自動 kill 或背景 daemon。腳本不重編碼媒體、不寫原始檔、不修改 Resolve 設定、不自動提交 repo。

## QA
見 `ACCEPTANCE.md`。上游 OTIO 用 60 Hz 時間座標，保持不重寫；Resolve 的 23.976/25/29.97/60 實際取樣需驗收。當前對「一幀以內」不作保證。SRT 檢查只證明時間範圍，不能證明同一份逐字稿或口語語義正確；人工核對不可省略。BRAW、代理重連、多素材、VFR、額外音軌、字幕自動 placement、Fusion/B-roll 是未驗收或未實作的後續項目。

## Upstream
- https://github.com/Moyf/moys-asr-workflow/releases/tag/v1.13.0 （AGPL-3.0-only）
- https://github.com/Moyf/moys-asr-workflow/blob/v1.13.0/docs/user/CLI.md
- https://github.com/Moyf/moys-asr-workflow/blob/v1.13.0/docs/user/EDITOR_GUIDE.md
- https://github.com/Moyf/moys-asr-workflow/blob/v1.13.0/docs/user/LOCAL_ASR.md
- https://github.com/Moyf/moys-asr-workflow/blob/v1.13.0/web/editor/io/editor-export-timeline.js
- https://github.com/juhjuhx/Davinci-AI-edit-plugins （main base 55e47fd2950df69190e2d9ced133342453a25446，原 GPLv3 專案）
- https://github.com/Moyf/moys-asr-workflow/pull/511 （未作核心依賴）

此獨立橋接腳本未複製上游程式碼，透過外部程式和交換檔操作；未重新分發 MAW 二進位或模型。將來若整合或發布組合衍生作品，需核對 AGPL/GPL 與模型條款。升級先驗證新 release，更新資產 digest 與測試 fixture；原本 AppImage / 程式保留供回滾。
