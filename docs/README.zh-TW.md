# Smart A-Roll 5｜智能剪口播

![Smart A-Roll](assets/hero.svg)

5.0.0-beta.1 採 MAW 墨字作為主要口播處理工具，既有 v4 剪輯器保留為相容模式。這是獨立程序與剪輯交換檔的整合，不是 OFX 插件，也沒有把 MAW UI 嵌入 Resolve。

## 安裝與操作

Linux x86_64：下載 Release 的 bridge ZIP 並解壓，終端機進入解壓目錄：

```sh
python3 smart_aroll.py doctor
python3 smart_aroll.py maw download
python3 smart_aroll.py maw install --maw "$HOME/.smart-aroll-maw/upstream/MAW-Linux-x86_64-v1.13.0.AppImage"
```

Windows x64、macOS arm64 的上游資產是 ZIP，解壓後指定 MAW 執行檔；macOS GUI 可以指定 `.app`，命令列須使用真正執行檔。Resolve 內需有 Python 3.10+ 與 Tkinter；可用 `--utility-dir` 指定實際腳本目錄。下載與安裝不會覆蓋原本的剪輯專案。完成設定後可使用 Windows 的 `launch.bat` 或 Linux/macOS 的 `sh launch.sh`。`doctor` 只檢查本地先決條件，不代表實機驗收。

![口播剪輯工作流](assets/workflow.svg)

| 階段 | 操作 |
| --- | --- |
| 建立工作 | Resolve Media Pool 選單一原始 A-roll；Workspace → Scripts → Smart A-Roll MAW → Yes |
| 辨識 | 在 MAW Launcher 選取原檔，準備 FireRed CPU 或上游支援模型 |
| 語意整理 | 使用 MAW AI cleanup，檢查口癖、NG、重複、數字、否定詞；掃描停頓後回聽 |
| 保存 | MOSP、去空隙 OTIO、對應壓縮 SRT 存在同一 job；關閉 sticker/overlay |
| 接續 | 再次執行 Resolve 腳本 → No；選取 job 與交換檔，新建時間線，手動放入 SRT |
| 驗收 | 檢查來源連結、音軌、幀率、字幕與原始時間線；不直接覆蓋原剪輯 |

台灣科技評測參考預設放在 [profile-tw.json](../integrations/maw-bridge/skills/smart-aroll-maw/references/profile-tw.json)，需手動套用，非 MAW 原生匯入設定。LLM 提示放在同目錄 `cleanup-notes-zh-TW.txt`。優先本機；外部 ASR 必須明確授權，外部 LLM 在 MAW 內自行選擇。沒有內建 API key 或自動上傳功能。

## 實際使用的限制

目前橋接只接受單一有音訊的原檔、已確認去空隙版本 OTIO；字幕需手動放入時間線。MAW 採 60 Hz 交換時間座標，23.976/25/29.97/60 的實際精度待實機驗證。BRAW、代理重連、多素材與 Arc A770 推論尚未驗收。AI 語意判斷需要人工確認。首次模型準備及下載需網路。未提供影片重編碼；原檔保持不變。

[完整橋接操作](../integrations/maw-bridge/skills/smart-aroll-maw/references/README.md) · [實機驗收](../integrations/maw-bridge/skills/smart-aroll-maw/references/ACCEPTANCE.md) · [授權](../NOTICE.md)
