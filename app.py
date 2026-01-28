#!/usr/bin/env python3
"""
Z-Image-Turbo - Gradio Web Interface
基于魔搭社区 ModelScope API 的文生图 Web 界面
使用 Tongyi-MAI/Z-Image-Turbo 模型
"""

import gradio as gr
import requests
import os
from datetime import datetime
from pathlib import Path
import logging
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 基础日志配置
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger('ZImageTurbo')


class ZImageTurboApp:
    def __init__(self):
        # ModelScope API 配置
        self.api_base_url = os.getenv('MODELSCOPE_API_URL', 'https://api-inference.modelscope.cn')
        self.api_token = os.getenv('MODELSCOPE_API_TOKEN', 'dddd')
        self.model_id = "Tongyi-MAI/Z-Image-Turbo"

        logger.info(f"API 配置已加载: {self.api_base_url}")
        logger.info(f"API Token: {'*' * (len(self.api_token) - 4) + self.api_token[-4:]}")  # 隐藏部分 token

    def save_image_from_url(self, image_url):
        """从 URL 下载并保存图片"""
        try:
            # 创建输出目录
            output_dir = Path("generated_images")
            output_dir.mkdir(exist_ok=True)

            # 生成文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            import random
            random_num = random.randint(1000, 9999)
            filename = f"generated_{timestamp}_{random_num}.jpg"
            filepath = output_dir / filename

            # 下载图片
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()

            # 保存图片
            with open(filepath, 'wb') as f:
                f.write(response.content)

            logger.info(f"图片已保存: {filepath}")
            return str(filepath)

        except Exception as e:
            logger.error(f"保存图片失败: {e}")
            return None

    def text_to_image(
        self,
        prompt,
        negative_prompt,
        num_images,
        temperature,
        aspect_ratio,
        style,
        progress=gr.Progress()
    ):
        """文生图功能 - 使用 ModelScope API (异步任务模式)"""
        if not prompt.strip():
            gr.Warning("❌ 请输入提示词")
            return []

        logger.info(f"开始文生图: {prompt[:50]}...")

        try:
            import time
            import json

            progress(0.1, desc="正在准备请求...")

            # 构建完整提示词
            full_prompt = prompt

            # 添加风格
            if style and style != "不限制":
                style_map = {
                    "no-style": "no specific style",
                    "3d-cute": "3D cute style",
                    "ghibli": "Studio Ghibli anime style",
                    "anime": "anime style",
                    "pixel-art": "pixel art style",
                    "disney": "Disney animation style",
                    "pixar": "Pixar 3D animation style",
                    "realistic": "photorealistic style",
                    "chibi-emoji": "chibi emoji sticker style",
                    "instax": "Instax polaroid photo style"
                }
                # 从界面选择的值中提取风格代码（去掉中文说明）
                style_code = style.split(' ')[0] if ' ' in style else style
                style_text = style_map.get(style_code, style_code)
                full_prompt = f"{full_prompt}, {style_text}"

            # 添加负向提示词
            if negative_prompt:
                full_prompt = f"{full_prompt}. Avoid: {negative_prompt}"

            logger.info(f"完整提示词: {full_prompt}")

            # ModelScope API 请求头
            common_headers = {
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json"
            }

            saved_images = []

            # 生成多张图片（每次调用生成一张）
            for i in range(min(num_images, 4)):
                try:
                    progress(0.2 + (0.6 * i / num_images), desc=f"正在提交第 {i+1}/{num_images} 张图片生成任务...")

                    # 发送异步生成请求
                    payload = {
                        "model": self.model_id,
                        "prompt": full_prompt
                    }

                    logger.info(f"发送请求 {i+1}: {payload}")

                    response = requests.post(
                        f"{self.api_base_url}/v1/images/generations",
                        headers={**common_headers, "X-ModelScope-Async-Mode": "true"},
                        data=json.dumps(payload, ensure_ascii=False).encode('utf-8'),
                        timeout=30
                    )

                    response.raise_for_status()
                    task_id = response.json().get("task_id")

                    if not task_id:
                        logger.error(f"图片 {i+1} 未返回 task_id")
                        continue

                    logger.info(f"任务 {i+1} 已提交，task_id: {task_id}")

                    # 轮询任务状态
                    max_attempts = 60  # 最多轮询 60 次（5 分钟）
                    attempt = 0

                    while attempt < max_attempts:
                        progress(
                            0.2 + (0.6 * i / num_images) + (0.6 / num_images * attempt / max_attempts),
                            desc=f"正在生成第 {i+1}/{num_images} 张图片... ({attempt + 1}/{max_attempts})"
                        )

                        result = requests.get(
                            f"{self.api_base_url}/v1/tasks/{task_id}",
                            headers={**common_headers, "X-ModelScope-Task-Type": "image_generation"},
                            timeout=30
                        )
                        result.raise_for_status()
                        data = result.json()

                        task_status = data.get("task_status")
                        logger.info(f"任务 {i+1} 状态: {task_status}")

                        if task_status == "SUCCEED":
                            output_images = data.get("output_images", [])
                            if output_images:
                                image_url = output_images[0]
                                logger.info(f"图片 {i+1} 生成成功: {image_url}")

                                # 下载并保存图片
                                filepath = self.save_image_from_url(image_url)
                                if filepath:
                                    saved_images.append(filepath)
                                    logger.info(f"图片 {i+1} 已保存: {filepath}")
                            else:
                                logger.warning(f"图片 {i+1} 未返回 output_images")
                            break

                        elif task_status == "FAILED":
                            logger.error(f"图片 {i+1} 生成失败")
                            break

                        # 等待 5 秒后继续轮询
                        time.sleep(5)
                        attempt += 1

                    if attempt >= max_attempts:
                        logger.warning(f"图片 {i+1} 生成超时")

                except Exception as e:
                    logger.error(f"图片 {i+1} 生成异常: {e}")
                    continue

            progress(1.0, desc="完成！")

            if saved_images:
                gr.Info(f"✅ 成功生成 {len(saved_images)} 张图片")
            else:
                gr.Warning("⚠️  未能生成图片")

            return saved_images

        except Exception as e:
            logger.exception(f"文生图异常: {e}")
            gr.Error(f"❌ 异常: {str(e)}")
            return []


def create_gradio_interface():
    """创建 Gradio 界面"""
    app = ZImageTurboApp()

    # 显示当前配置（调试用）
    logger.info(f"Gradio 界面初始化，使用 API: {app.api_base_url}")

    with gr.Blocks(title="Z-Image-Turbo") as demo:
        gr.Markdown("# 🎨 Z-Image-Turbo")
        gr.Markdown("基于 Z-Image-Turbo API 的高性能文生图工具")

        with gr.Tabs():
            # Tab 1: 文生图
            with gr.TabItem("✨ 文生图"):
                with gr.Row():
                    with gr.Column():
                        text2img_prompt = gr.Textbox(
                            label="提示词 (Prompt)",
                            placeholder="描述你想要生成的图片，例如：一只可爱的小猫在花园里玩耍",
                            lines=3
                        )
                        text2img_negative = gr.Textbox(
                            label="负向提示词 (Negative Prompt)",
                            placeholder="描述你不想要的内容，例如：模糊、低质量",
                            lines=2
                        )

                        with gr.Row():
                            text2img_num = gr.Slider(
                                label="生成数量",
                                minimum=1,
                                maximum=4,
                                value=1,
                                step=1
                            )
                            text2img_temp = gr.Slider(
                                label="创造性",
                                minimum=0.0,
                                maximum=1.0,
                                value=0.7,
                                step=0.1
                            )

                        with gr.Row():
                            text2img_ratio = gr.Dropdown(
                                label="宽高比",
                                choices=["不限制", "1:1", "16:9", "9:16", "4:3", "3:4"],
                                value="不限制"
                            )
                            text2img_style = gr.Dropdown(
                                label="风格",
                                choices=[
                                    "不限制",
                                    "no-style (原图)",
                                    "3d-cute (3D可爱)",
                                    "ghibli (吉卜力)",
                                    "anime (动漫)",
                                    "pixel-art (像素风)",
                                    "disney (迪士尼)",
                                    "pixar (皮克斯)",
                                    "realistic (写实)",
                                    "chibi-emoji (表情包)",
                                    "instax (拍立得)"
                                ],
                                value="不限制"
                            )

                        text2img_btn = gr.Button("✨ 生成图片", variant="primary", size="lg")

                        gr.Examples(
                            examples=[
                                ["一只可爱的橘猫在阳光下睡觉"],
                                ["未来科技城市，霓虹灯，赛博朋克风格"],
                                ["日本动漫风格的少女，樱花背景"],
                                ["油画风格的海边日落"],
                                ["A cute robot playing with a cat"],
                            ],
                            inputs=text2img_prompt
                        )

                    with gr.Column():
                        text2img_output = gr.Gallery(
                            label="生成的图片",
                            show_label=True,
                            columns=2,
                            rows=2,
                            object_fit="contain"
                        )

                text2img_btn.click(
                    fn=app.text_to_image,
                    inputs=[
                        text2img_prompt,
                        text2img_negative,
                        text2img_num,
                        text2img_temp,
                        text2img_ratio,
                        text2img_style
                    ],
                    outputs=[text2img_output],
                    show_progress=True
                )

            # Tab 2: 关于
            with gr.TabItem("ℹ️  关于"):
                gr.Markdown("""
                ### 🎨 Z-Image-Turbo

                基于魔搭社区 ModelScope API 的高性能图片生成工具

                **功能：**
                - ✨ 文生图：输入提示词生成图片

                **特性：**
                - 🚀 高性能生成，响应快速
                - 🎨 支持多种艺术风格
                - 💾 自动保存到本地

                **技术架构：**
                - 前端：Gradio
                - 模型：Tongyi-MAI/Z-Image-Turbo
                - API：ModelScope Inference API (https://api-inference.modelscope.cn/)
                - 模式：异步任务轮询

                **图片保存位置：** `generated_images/`

                """)

    return demo


if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("🎨 Z-Image-Turbo")
    logger.info("=" * 60)
    logger.info("🚀 启动 Gradio Web 界面...")
    logger.info("📍 访问地址: http://localhost:7860")
    logger.info("📁 图片保存目录: generated_images/")
    logger.info("=" * 60)

    demo = create_gradio_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )
