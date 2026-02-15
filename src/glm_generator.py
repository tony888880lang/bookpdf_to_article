"""
GLM文章生成模块
使用智谱AI GLM-4-Flash模型生成文章的标题、摘要、正文和配图提示词
"""

import os
import time
from pathlib import Path
from zhipuai import ZhipuAI


class GLMGenerator:
    """GLM文章生成器"""

    def __init__(self, api_key: str = None):
        """
        初始化GLM生成器

        Args:
            api_key: 智谱AI API Key，如果不提供则从环境变量读取
        """
        self.api_key = api_key or os.getenv("GLM_API_KEY")
        if not self.api_key:
            raise ValueError("未提供GLM API Key")

        self.client = ZhipuAI(api_key=self.api_key)
        self.model = "glm-4-flash"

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

    def _call_glm(self, prompt: str, max_tokens: int = 4096, retry_delay: int = 30) -> str:
        """
        调用GLM模型（带重试机制）

        Args:
            prompt: 完整的提示词
            max_tokens: 最大生成token数
            retry_delay: 重试延迟秒数

        Returns:
            模型生成的文本
        """
        max_retries = 5
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=max_tokens,
                    temperature=0.7,
                )
                # 调用成功后等待一下，避免触发速率限制
                time.sleep(5)
                return response.choices[0].message.content.strip()
            except Exception as e:
                if "429" in str(e) or "速率限制" in str(e):
                    if attempt < max_retries - 1:
                        wait_time = retry_delay * (attempt + 1)
                        print(f"触发速率限制，等待 {wait_time} 秒后重试...")
                        time.sleep(wait_time)
                    else:
                        raise
                else:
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
        title = self._call_glm(prompt, max_tokens=100)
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
        summary = self._call_glm(prompt, max_tokens=500)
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
        content = self._call_glm(prompt, max_tokens=16000)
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
        image_prompt = self._call_glm(prompt, max_tokens=300)
        return image_prompt


if __name__ == "__main__":
    # 测试代码
    api_key = os.getenv("GLM_API_KEY")
    if api_key:
        generator = GLMGenerator(api_key)
        test_content = "这是一本关于时间管理的书籍，主要讲述如何高效利用时间..."
        title = generator.generate_title(test_content)
        print(f"生成的标题: {title}")
