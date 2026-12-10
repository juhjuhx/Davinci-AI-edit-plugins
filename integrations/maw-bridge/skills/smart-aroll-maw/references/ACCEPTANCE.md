# 實機 gate
狀態：BRIDGE_SANDBOX_TESTED / REAL_RESOLVE_BLOCKED。雲端 Python 單元測試使用合成 OTIO/SRT 及 mock Resolve。沒有使用原始客戶影片或實際 ASR 模型，沒有測量 RTF/CER 或完整 DaVinci 互通。不得將 mock 回傳 Timeline 視為實機成功。

| Gate | 測試 | 成功證據 |
|---|---|---|
| P0 | 下載固定版本、啟動 Launcher、安裝腳本 | 實際資產 SHA256、啟動截圖、平台與 Resolve 版本 |
| P0 | 1–2 分鐘真實口播，含 NG、否定、重錄與長短停頓 | 原始 MOSP、cut OTIO/SRT、人工標註真值；無關鍵語義錯刪 |
| P1 | 23.976/25/29.97/60 各素材 | 實際匯入 timeline、clip frame count、原始路徑、源起點、音畫偏移；目標 ≤1 幀 |
| P1 | 音軌、H.264/H.265、10-bit Log | Resolve 真實重連、色彩設定、聲道對應；不重新編碼 |
| P1 | SRT 手動置於新 timeline 起點 | 片頭/中段/尾端字幕與聲音同步 |
| P1 | 重複匯入、損壞文件、錯誤來源、回滾 | fail closed、原 timeline/媒體不變、可回退 v4 |
| P2 | BRAW、VFR、proxy relink、多素材、多聲道 | 尚未支援或未驗證；不要使用在生產素材上 |
| P3 | Agent API、B-roll、Remotion、Fusion | 未實作；以確實需求及上游穩定 API 為前置 |

測試記錄欄位：host/os, Resolve version/edition, MAW version, input SHA256, codec, duration, FPS rational, source TC, model/device, RTF, 字詞時間碼覆蓋率, 人工真值, 誤刪/漏刪, output SHA256, timeline actual duration, screenshot, PASS/FAIL/BLOCKED。沒有實際證據不得補填。
