# 動態場景左右延伸專題（Colab + Gradio）

一個在 **Google Colab（T4 GPU）** 上執行的互動式影像延伸 Demo：先由 **Gemini 3.5 Flash-Lite** 分析輸入圖片的場景與光影，再透過 **Stable Diffusion Inpainting** 針對**左右兩側**進行自然延伸（Outpainting）。

## 特色
- **純左右延伸（Horizontal Outpainting）**：固定高度 `512px`、上下不留白，專注延伸海岸、天空與地平線，減少上下對稱重複與偽影。
- **Vision-LLM 動態 Prompt**：以 `gemini-3.5-flash-lite` 產出英文延伸描述，取代失效或空泛的預設句。
- **遮罩羽化與負面提示詞**：搭配 `GaussianBlur` 邊緣過渡與 `negative_prompt`，改善接縫。
- **Gradio 互動介面**：支援上傳圖片、檢視推理結果與開啟 `debug=True` 查看 Traceback。

## 環境需求
- Google Colab（建議切換至 **T4 GPU**）
- Google AI Studio API Key（存入 Colab 左側 **Secrets**，並開啟筆記本存取權）
- Python 套件：`google-genai`、`diffusers`、`transformers`、`accelerate`、`torch`、`pillow`、`gradio`

## 快速開始
1. 在 Colab 開啟 **執行階段 → 變更執行階段類型 → T4 GPU**。
2. 在左側 **Secrets** 新增你的 API Key（例如命名為 `c8`），並勾選筆記本存取權。
3. 依序執行安裝、模型載入與 Gradio 啟動儲存格。
4. 開啟輸出的 Gradio 連結（或內嵌介面），上傳圖片後點擊延伸按鈕。
5. 若遇到錯誤，將啟動列的 `demo.launch(share=True, debug=True)` 重新執行以檢視完整堆疊。

## 專案結構（建議）
```text
.
├── AGENT.md        # Agent 規格、模型契約與除錯守則
├── README.md       # 專案說明與操作步驟
└── app_colab.ipynb # Colab 主程式（Secrets 讀取、Gemini 推理、左右 Outpainting、Gradio UI）
