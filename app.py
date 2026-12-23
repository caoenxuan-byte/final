import gradio as gr
from PIL import Image


def process_imagination(input_img):
    """產生圖像聯想 Prompt、擴展畫布與 Mask。"""

    if input_img is None:
        return "請上傳圖片！", None, None

    # 階段一：Vision-LLM 聯想 Prompt
    # 目前先使用固定範例；之後可在此串接 Vision-LLM API。
    expanded_prompt = (
        "A majestic ancient tree standing in the center of a "
        "dense mist-covered ancient forest, "
        "glowing blue and purple magical mushrooms around roots, "
        "morning golden god rays, volumetric lighting, "
        "photorealistic, cinematic composition, 8k resolution"
    )

    # 階段二：製作 1024 x 1024 擴展畫布與遮罩（Mask）
    target_size = (1024, 1024)

    # 建立白色背景畫布
    canvas = Image.new("RGB", target_size, (255, 255, 255))

    # 建立全白遮罩：白色代表待生成區域
    mask = Image.new("L", target_size, 255)

    # 複製圖片，避免 thumbnail() 修改到原始輸入物件
    input_img = input_img.copy().convert("RGB")
    input_img.thumbnail((512, 512))

    # 計算圖片置中的位置
    offset = (
        (target_size[0] - input_img.width) // 2,
        (target_size[1] - input_img.height) // 2,
    )

    # 將原始圖片貼到畫布中央
    canvas.paste(input_img, offset)

    # 將原圖所在區域設為黑色：黑色代表保留區域
    black_box = Image.new("L", input_img.size, 0)
    mask.paste(black_box, offset)

    # 回傳 Prompt、Mask 與畫布預覽
    return expanded_prompt, mask, canvas


# 階段三：目前尚未串接 Outpainting API
# 目前介面會顯示 Prompt、Mask 與畫布預覽，尚不會產生最終擴圖。


# 建立 Gradio 網頁介面
demo = gr.Interface(
    fn=process_imagination,
    inputs=gr.Image(
        type="pil",
        label="1. 上傳小物件圖片（例如：一棵樹）",
    ),
    outputs=[
        gr.Textbox(label="2. AI 聯想出的英文 Prompt"),
        gr.Image(label="3. 自動產生的 Mask 遮罩（黑色保留，白色開補）"),
        gr.Image(label="4. 畫布置中預覽圖（Canvas Preview）"),
    ],
    title="🌲 AI 畫布圖像聯想與邊界擴展補全系統",
    description=(
        "上傳一張小圖片，系統會產生場景聯想 Prompt，"
        "並自動製作邊界擴展畫布與遮罩。"
    ),
)


if __name__ == "__main__":
    demo.launch()
