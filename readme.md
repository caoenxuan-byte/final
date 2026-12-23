# 🌲 AI 畫布圖像聯想與邊界擴展開補系統 (AI Canvas Outpainting Agent)

> **《生成式 AI 原理與實務》期末專案**  
> **核心概念**：給予 AI 一張單一小物件圖片，讓 AI 發揮情境聯想力，自動推演並繪製出畫布之外的宏大全景世界！

---

## 💡 1. 專案簡介與創意亮點

在傳統圖像生成中，使用者通常需要手動撰寫繁複的提示詞（Prompt Engineering）。本專案打造了一個**多模態二階段 AI Agent 工作流**：

1. **小圖輸入**：使用者只需上傳一張簡易的小物件圖片（例如：單一棵樹、一把古老鑰匙）。
2. **視覺情境聯想**：透過 Vision-LLM 觀察圖片的主體質感與光影，發揮想像力推導周圍潛在的世界觀與背景細節，自動生成結構化的英文 Prompt。
3. **畫布邊界擴展 (Outpainting)**：系統自動構建二值化 Alpha 遮罩（Mask），並透過擴散模型（Diffusion Model）將畫布外圍的空白區域補全為與主體和諧一致的全景圖。

---

## 🧠 2. 生成式 AI 課程原理連結

本專案實作嚴格對應課程中所學的核心技術理論：

* **多模態視覺理解與 Token 推理（第 4、5 講）**：利用 Vision-LLM 將圖片切分為視覺 Token，結合系統提示詞（System Prompt）進行下一個 Token 的情境預測，自動將「小樹」聯想為「晨光霧氣繚繞的奇幻遠古森林」。
* **VAE 潛在空間與 Diffusion 去噪補全（第 11、12 講）**：利用 Latent Diffusion Model (LDM) 的特性，將中央原始圖像作為條件（Conditioning），並在潛在空間（Latent Space）中對遮罩（Mask）白色區域進行去噪，實現無縫銜接的 Outpainting 邊界補全。
* **Agent 工作流與指令手冊（第 8、10 講）**：定義嚴謹的 `agent.md` 工作手冊，將任務拆解為「聯想推理 -> 遮罩處理 -> 雲端 API 補全」標準三階段。

---

## 📂 3. 專案資料夾結構

```text
my-ai-imagination-project/
├── agent.md          # AI 工作手冊 (給 AI 閱讀的專案開發規範)
├── README.md         # 專案介紹說明書 (給評審與使用者閱讀)
├── app.py            # Gradio Web UI 介面與二階段生成邏輯
├── requirements.txt  # 專案套件依賴清單
├── input/            # 使用者上傳的原始小圖片
├── temp/             # 系統自動生成的 canvas 畫布與 mask 遮罩
└── output/           # 最終生成的全景圖成果
```
