"""
Nano Banana图像生成模块
使用Gemini 2.5 Flash Image模型生成文章封面配图
"""

import os
import requests
import base64
from pathlib import Path
from datetime import datetime


class ImageGenerator:
    """Nano Banana图像生成器"""

    def __init__(self, api_key: str = None):
        """
        初始化图像生成器

        Args:
            api_key: Gemini API Key，如果不提供则从环境变量读取
        """
        self.api_key = api_key or os.getenv("NANO_BANANA_API_KEY")
        if not self.api_key:
            raise ValueError("未提供Nano Banana API Key")

        # Gemini 2.5 Flash Image (Nano Banana) API endpoint
        self.model = "gemini-2.5-flash-image"
        self.api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"

    def generate_image(self, prompt: str, output_dir: str = None, filename: str = None,
                       aspect_ratio: str = "16:9") -> str:
        """
        根据提示词生成图像

        Args:
            prompt: 英文图像生成提示词
            output_dir: 输出目录，默认为项目的output目录
            filename: 输出文件名，默认使用时间戳
            aspect_ratio: 图像宽高比，支持 1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9

        Returns:
            生成的图像文件路径
        """
        if output_dir is None:
            output_dir = Path(__file__).parent.parent / "output"
        else:
            output_dir = Path(output_dir)

        output_dir.mkdir(parents=True, exist_ok=True)

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"cover_{timestamp}.png"

        output_path = output_dir / filename

        print(f"正在生成封面图...")
        print(f"提示词: {prompt[:100]}...")

        # 构建请求 - 使用 Gemini generateContent API
        headers = {
            "Content-Type": "application/json",
        }

        payload = {
            "contents": [{
                "parts": [
                    {"text": prompt}
                ]
            }],
            "generationConfig": {
                "responseModalities": ["IMAGE"],
                "imageConfig": {
                    "aspectRatio": aspect_ratio
                }
            }
        }

        url = f"{self.api_url}?key={self.api_key}"

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=120)
            response.raise_for_status()

            result = response.json()

            # 解析响应，提取图像数据
            # 响应格式: candidates[0].content.parts[0].inlineData.data
            if "candidates" in result and len(result["candidates"]) > 0:
                candidate = result["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    for part in candidate["content"]["parts"]:
                        if "inlineData" in part:
                            image_data = part["inlineData"].get("data")
                            if image_data:
                                # 解码base64并保存图像
                                image_bytes = base64.b64decode(image_data)
                                with open(output_path, "wb") as f:
                                    f.write(image_bytes)
                                print(f"封面图已保存: {output_path}")
                                return str(output_path)

            # 如果没有找到图像数据，打印完整响应用于调试
            raise ValueError(f"API响应中没有图像数据: {result}")

        except requests.exceptions.RequestException as e:
            print(f"API请求失败: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"响应内容: {e.response.text}")
            raise
        except Exception as e:
            print(f"图像生成失败: {e}")
            raise

    def generate_image_with_retry(self, prompt: str, output_dir: str = None,
                                   filename: str = None, max_retries: int = 3,
                                   aspect_ratio: str = "16:9") -> str:
        """
        带重试机制的图像生成

        Args:
            prompt: 英文图像生成提示词
            output_dir: 输出目录
            filename: 输出文件名
            max_retries: 最大重试次数
            aspect_ratio: 图像宽高比

        Returns:
            生成的图像文件路径
        """
        last_error = None
        for attempt in range(max_retries):
            try:
                return self.generate_image(prompt, output_dir, filename, aspect_ratio)
            except Exception as e:
                last_error = e
                print(f"第{attempt + 1}次尝试失败: {e}")
                if attempt < max_retries - 1:
                    print("正在重试...")

        raise last_error


if __name__ == "__main__":
    # 测试代码
    api_key = os.getenv("NANO_BANANA_API_KEY")
    if api_key:
        generator = ImageGenerator(api_key)
        test_prompt = "A minimalist illustration of an open book with golden light rays emanating from its pages, warm colors, modern style, no text, no faces"
        try:
            image_path = generator.generate_image(test_prompt)
            print(f"测试图像已生成: {image_path}")
        except Exception as e:
            print(f"测试失败: {e}")
