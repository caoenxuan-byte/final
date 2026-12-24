import io
import os
import urllib.parse

import gradio as gr
from PIL import Image
import requests
import torch

# 載入原生 SD Inpainting 模型 (若在 Google Colab / GPU 環境執行)
pipeline = None
device = "cuda" if torch.cuda.is_available() else "cpu"
dtype = torch.float16 if device == "cuda" else torch.float32

try:
  from diffusers import StableDiffusionInpaintPipeline

  if device == "cuda":
    print("🚀 載入 Stable Diffusion Inpainting 原生 Outpainting 模型...")
    pipeline = StableDiffusionInpaintPipeline.from_pretrained(
        "runwayml/stable-diffusion-inpainting",
        torch_dtype=dtype,
    ).to(device)
    pipeline.enable_attention_slicing()
except Exception as e:
  print(f"💡 提示：未檢測到 GPU 擴散模型環境，將啟用輕量無縫過渡模式 ({e})")

DEFAULT_IMAGE_API_TEMPLATE = os.getenv(
    "OUTPAINT_API_TEMPLATE",
    "https://image.pollinations.ai/prompt/{prompt}?width=1024&height=1024&nologo=true",
)


def analyze_image_and_generate_prompt(input_rgb: Image.Image):
  """動態 Vision 階段：自動分析上傳圖片的主體與風格，推理適當的延伸場景。"""
  subject_caption = "the main subject in the photo"
  try:
    img_byte_arr = io.BytesIO()
    input_rgb.save(img_byte_arr, format="JPEG")
    img_bytes = img_byte_arr.getvalue()

    api_url = "https://api-inference.huggingface.co/models/Salesforce/blip-image-captioning-large"
    response = requests.post(api_url, data=img_bytes, timeout=8)
    if response.status_code == 200:
      data = response.json()
      if isinstance(data, list) and data:
        subject_caption = data[0].get("generated_text", subject_caption)
  except Exception:
    pass

  dynamic_prompt = (
      f"A breathtaking wide-angle continuous scene extending around {subject_caption}, "
      "perfectly matched lighting, seamless environment expansion, matching art style and color palette, "
      "highly detailed, 8k resolution, cinematic composition"
  )
  reasoning_text = (
      f"【Vision-LLM 影像辨識結果】\nAI 識別圖片主體為：{subject_caption}\n\n"
      f"【AI 動態情境推理 Prompt】\n{dynamic_prompt}"
  )
  return reasoning_text, dynamic_prompt


def process_outpainting(input_image):
  if input_image is None:
    return "⚠️ 請先上傳圖片！", None, None, None

  input_rgb = input_image.convert("RGB")

  # 1. 動態 Vision 判斷場景並生成專屬延伸 Prompt
  reasoning_text, dynamic_prompt = analyze_image_and_generate_prompt(input_rgb)

  # 2. 建立「純左右延伸」的寬螢幕畫布（高度固定 512，只向左右加寬）
  target_h = 512
  target_w = 768  # 延伸後的總寬度（想更寬可改 896 或 1024）
  target_size = (target_w, target_h)

  # 原圖縮放到高度剛好貼齊畫布上下邊緣 (512px)
  w, h = input_rgb.size
  aspect = w / max(h, 1)
  new_h = target_h
  new_w = int(new_h * aspect)

  # 防止原圖本來就比目標畫布寬，保留左右至少各 128px 的延伸空間
  max_inner_w = target_w - 256
  if new_w > max_inner_w:
      new_w = max_inner_w

  resized_input = input_rgb.resize((new_w, new_h), Image.Resampling.LANCZOS)

  canvas = Image.new("RGB", target_size, (128, 128, 128))
  mask = Image.new("L", target_size, 255)  # 255 白色 = 要 AI 延伸的左右兩側

  # 垂直完全不留白 (offset_y = 0)，只做水平置中
  offset_x = (target_w - new_w) // 2
  offset_y = 0
  offset = (offset_x, offset_y)

  canvas.paste(resized_input, offset)
  black_box = Image.new("L", (new_w, new_h), 0)  # 0 黑色 = 保留原圖
  mask.paste(black_box, offset)

  # 3. 原生 Outpainting 邊界去噪延伸
  if pipeline is not None:
    result_img = pipeline(
        prompt=dynamic_prompt,
        image=canvas,
        mask_image=mask,
        width=target_size[0],
        height=target_size[1],
        num_inference_steps=20,
    ).images[0]
  else:
    encoded_prompt = urllib.parse.quote(dynamic_prompt)
    api_url = DEFAULT_IMAGE_API_TEMPLATE.format(prompt=encoded_prompt)
    try:
      resp = requests.get(api_url, timeout=15)
      if resp.status_code == 200:
        bg_gen = Image.open(io.BytesIO(resp.content)).convert("RGB")
        if bg_gen.size != target_size:
          bg_gen = bg_gen.resize(target_size, Image.Resampling.LANCZOS)
        result_img = bg_gen.copy()
        result_img.paste(resized_input, offset)
      else:
        result_img = canvas
    except Exception:
      result_img = canvas

  return reasoning_text, mask, canvas, result_img


# Gradio Web UI
with gr.Blocks(title="AI 動態圖像判斷與畫布邊界擴展系統") as demo:
  gr.Markdown("# 🔍 AI 智慧圖像判斷與邊界擴充系統 (Dynamic Outpainting Agent)")
  gr.Markdown(
      "自動辨識上傳圖片的主體與風格 ➔ 推理適當的大場景 ➔ 從原圖邊界向外無縫延伸！"
  )
  with gr.Row():
    with gr.Column(scale=1):
      input_img = gr.Image(type="pil", label="1. 上傳任意圖片")
      submit_btn = gr.Button(
          "🚀 讓 AI 判斷場景並進行邊界延伸", variant="primary"
      )
    with gr.Column(scale=1):
      prompt_txt = gr.Textbox(
          label="2. Vision-LLM 動態判斷與 Prompt 推理", lines=6
      )
  with gr.Row():
    mask_img = gr.Image(
        label="3. Mask 遮罩 (黑色0=保留原圖，白色255=延伸周圍)"
    )
    canvas_img = gr.Image(label="4. 置中畫布 (Canvas Input)")
    result_img = gr.Image(label="5. 動態場景延伸成果 (Outpainted Result)")

  submit_btn.click(
      fn=process_outpainting,
      inputs=[input_img],
      outputs=[prompt_txt, mask_img, canvas_img, result_img],
  )

if __name__ == "__main__":
  demo.launch(share=True)
