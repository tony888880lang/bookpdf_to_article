"""
Gemini文章生成模块
使用Gemini 3 Flash模型生成文章的标题、摘要、正文和配图提示词
"""

import os
import requests
from pathlib import Path


class GeminiGenerator:
    """Gemini文章生成器"""

    def __init__(self, api_key: str = None):
        """
        初始化Gemini生成器

        Args:
            api_key: Gemini API Key，如果不提供则从环境变量读取
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("未提供Gemini API Key")

        self.model = "gemini-3-flash-preview"
        self.api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"

        # 加载提示词模板
        self.prompts_dir = Path(__file__).parent.parent / "prompts"
        self.title_prompt = self._load_prompt("title_prompt.txt")
        self.summary_prompt = self._load_prompt("summary_prompt.txt")
        self.content_prompt = self._load_prompt("content_prompt.txt")
        self.image_prompt = self._load_prompt("image_prompt.txt")

    def _load_prompt(self, filename: str) -> str:
        """加载提示词模板"""
        prompt_file = self.prompts_dir / filename
        if not prompt_file.exists():
            raise FileNotFoundError(f"提示词文件不存在: {prompt_file}")
        return prompt_file.read_text(encoding="utf-8")

    def _call_gemini(self, prompt: str, max_tokens: int = 8192, use_thinking: bool = True) -> str:
        """
        调用Gemini模型

        Args:
            prompt: 完整的提示词
            max_tokens: 最大生成token数
            use_thinking: 是否启用思考模式（短输出建议关闭）

        Returns:
            模型生成的文本
        """
        headers = {
            "Content-Type": "application/json",
        }

        generation_config = {
            "maxOutputTokens": max_tokens,
            "temperature": 0.7,
        }

        # 只有长文本生成才启用思考模式
        if use_thinking:
            generation_config["thinkingConfig"] = {"thinkingLevel": "low"}

        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": generation_config
        }

        url = f"{self.api_url}?key={self.api_key}"

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=300)
            response.raise_for_status()

            result = response.json()

            # 解析响应
            if "candidates" in result and len(result["candidates"]) > 0:
                candidate = result["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    # 合并所有文本部分
                    text_parts = []
                    for part in candidate["content"]["parts"]:
                        if "text" in part:
                            text_parts.append(part["text"])
                    return "".join(text_parts).strip()

            raise ValueError(f"API响应中没有文本数据: {result}")

        except requests.exceptions.RequestException as e:
            print(f"API请求失败: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"响应内容: {e.response.text}")
            raise

    def generate_title(self, book_content: str) -> str:
        """
        生成文章标题

        Args:
            book_content: 电子书内容

        Returns:
            生成的标题
        """
        # 截取前部分内容用于生成标题
        content_for_title = book_content[:15000]
        prompt = self.title_prompt.replace("{book_content}", content_for_title)
        print("正在生成标题...")
        title = self._call_gemini(prompt, max_tokens=256, use_thinking=False)
        return title

    def generate_summary(self, book_content: str) -> str:
        """
        生成文章摘要

        Args:
            book_content: 电子书内容

        Returns:
            生成的摘要
        """
        # 截取前部分内容用于生成摘要
        content_for_summary = book_content[:20000]
        prompt = self.summary_prompt.replace("{book_content}", content_for_summary)
        print("正在生成摘要...")
        summary = self._call_gemini(prompt, max_tokens=1024, use_thinking=False)
        return summary

    def generate_content(self, book_content: str) -> str:
        """
        生成文章正文

        Args:
            book_content: 电子书内容

        Returns:
            生成的正文
        """
        prompt = self.content_prompt.replace("{book_content}", book_content)
        print("正在生成正文（这可能需要一些时间）...")
        content = self._call_gemini(prompt, max_tokens=16000)
        return content

    def generate_image_prompt(self, title: str, summary: str) -> str:
        """
        生成配图的英文提示词

        Args:
            title: 文章标题
            summary: 文章摘要

        Returns:
            用于AI绘图的英文提示词
        """
        prompt = self.image_prompt.replace("{title}", title).replace("{summary}", summary)
        print("正在生成配图提示词...")
        image_prompt = self._call_gemini(prompt, max_tokens=300, use_thinking=False)
        return image_prompt


if __name__ == "__main__":
    # 测试代码
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        generator = GeminiGenerator(api_key)
        test_content = "这是一本关于时间管理的书籍，主要讲述如何高效利用时间..."
        title = generator.generate_title(test_content)
        print(f"生成的标题: {title}")
