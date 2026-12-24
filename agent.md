# AGENT.md — 動態場景左右延伸 Agent 規格

## 1. 角色與目標
本專案的 Agent 是一個部署於 Google Colab（T4 GPU）的互動式影像延伸管線，透過 Gradio 提供操作介面：
1. **感知與推理（Vision-LLM）**：讀取使用者上傳的圖片，呼叫 Gemini API 產生精簡、可銜接原圖光影與地景的英文延伸提示詞（Prompt）。
2. **空間擴展（Horizontal Outpainting）**：以**固定高度（512px）、僅向左右擴展**的畫布與羽化遮罩（Mask）保留原圖主體與上下邊界，避免上下重複生成奇怪結構。
3. **容錯與除錯**：在免費配額或模型受限時提供明確降級與除錯路徑，不讓整支 App 無聲崩潰。

## 2. 技術堆疊與模型契約
- **執行環境**：Google Colab + `T4 GPU`（CUDA）。
- **推理模型**：`gemini-3.5-flash-lite`（透過 `google-genai` SDK 與 Colab Secrets 讀取金鑰）。
- **延伸生圖模型**：`runwayml/stable-diffusion-inpainting`（`diffusers`）。
- **介面層**：`Gradio`（支援 `share=True` 與除錯模式 `debug=True`）。

## 3. 核心行為規範（Agent Rules）
- **禁止使用已淘汰文字模型**：不得寫死 `gemini-2.5-flash`；統一使用 `gemini-3.5-flash-lite`。
- **左右延伸優先**：建立畫布時 `offset_y = 0`、上下貼齊原圖高度（`512px`），僅在左右兩側配置 `mask == 255` 區域，禁止預設全周或上下大幅留白。
- **遮罩邊界羽化**：送入 Inpainting 前對 `mask` 套用輕微高斯模糊（如 `radius=4`），降低接縫與重複紋理。
- **效能底線**：T4 GPU 下預設 `num_inference_steps` 落在 `20~25` 之間，避免未設步數導致預設 50 步過慢。
- **例外處理**：
  - 呼叫 Gemini 失敗時，退回安全預設英文景觀 Prompt，並於文字輸出標註原因。
  - 呼叫 Inpainting 失敗或 `429` 配額耗盡時，保留畫布預覽圖並附帶錯誤摘要，不得直接吞掉例外。
- **資安紅線**：API Key 僅從 `google.colab.userdata.get(...)` 讀取，嚴禁硬編碼或截圖外露。

## 4. 已知地雷與排查清單
| 現象 | 根因 | 修正方向 |
| :--- | :--- | :--- |
| `404 NOT_FOUND` | 舊版文字模型已停止開放 | 改用 `gemini-3.5-flash-lite` |
| `429 RESOURCE_EXHAUSTED` (`limit: 0`) | 免費層未開通該生圖模型 | 改用本地 `diffusers` Inpainting 或綁定帳單 |
| `AttributeError: FLIP_TRANSPOSE` | PIL 無此常數 | 移除無效轉置行 |
| 上下長出奇怪拱門/重複物體 | BLIP 退回假 Prompt + 無遮罩羽化 + 上下留白 | 改用 Gemini 推理 + `negative_prompt` + 左右延伸 |
| 執行很久無回饋 | 未開 `debug=True` 或解析度/步數過高 | 加上 `debug=True`、控制畫布寬高與步數 |

## 5. 修改驗收標準
- 上傳橫向或直向圖片後，能輸出推理 Prompt、畫布/遮罩預覽與左右延伸結果圖。
- 關閉外部生圖或觸發例外時，介面仍能回傳可讀錯誤訊息而非空白卡死。
- 程式碼中無全形標點語法錯誤（如 `demo.launch` 參數逗號）。
