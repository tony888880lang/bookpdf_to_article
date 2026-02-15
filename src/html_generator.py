"""
HTML网页生成模块
将Markdown文章转换为本地HTML网页
"""

import re
import base64
from pathlib import Path
from datetime import datetime


class HTMLGenerator:
    """HTML网页生成器"""

    def __init__(self):
        """初始化HTML生成器"""
        self.template_path = Path(__file__).parent.parent / "templates" / "article.html"
        if not self.template_path.exists():
            raise FileNotFoundError(f"HTML模板文件不存在: {self.template_path}")
        self.template = self.template_path.read_text(encoding="utf-8")

    def markdown_to_html(self, markdown_text: str) -> str:
        """
        将Markdown文本转换为HTML

        Args:
            markdown_text: Markdown格式的文本

        Returns:
            HTML格式的文本
        """
        html = markdown_text

        # 处理标题 (h3 先处理，避免被 h2 匹配)
        html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)

        # 处理粗体和斜体
        html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
        html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)

        # 处理引用块
        lines = html.split('\n')
        in_blockquote = False
        result_lines = []

        for line in lines:
            if line.strip().startswith('>'):
                quote_content = line.strip()[1:].strip()
                if not in_blockquote:
                    result_lines.append('<blockquote>')
                    in_blockquote = True
                result_lines.append(f'<p>{quote_content}</p>')
            else:
                if in_blockquote:
                    result_lines.append('</blockquote>')
                    in_blockquote = False
                result_lines.append(line)

        if in_blockquote:
            result_lines.append('</blockquote>')

        html = '\n'.join(result_lines)

        # 处理无序列表
        html = self._process_lists(html)

        # 处理分隔线
        html = re.sub(r'^---+$', r'<hr>', html, flags=re.MULTILINE)

        # 处理段落 (非空行且不是HTML标签的行)
        lines = html.split('\n')
        result_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith('<') and not stripped.startswith('#'):
                result_lines.append(f'<p>{stripped}</p>')
            else:
                result_lines.append(line)

        html = '\n'.join(result_lines)

        # 清理多余的空段落
        html = re.sub(r'<p>\s*</p>', '', html)

        return html

    def _process_lists(self, html: str) -> str:
        """处理Markdown列表"""
        lines = html.split('\n')
        result_lines = []
        in_ul = False
        in_ol = False

        for line in lines:
            stripped = line.strip()

            # 无序列表
            if re.match(r'^[\*\-]\s+', stripped):
                if not in_ul:
                    result_lines.append('<ul>')
                    in_ul = True
                content = re.sub(r'^[\*\-]\s+', '', stripped)
                result_lines.append(f'<li>{content}</li>')
            # 有序列表
            elif re.match(r'^\d+\.\s+', stripped):
                if not in_ol:
                    result_lines.append('<ol>')
                    in_ol = True
                content = re.sub(r'^\d+\.\s+', '', stripped)
                result_lines.append(f'<li>{content}</li>')
            else:
                if in_ul:
                    result_lines.append('</ul>')
                    in_ul = False
                if in_ol:
                    result_lines.append('</ol>')
                    in_ol = False
                result_lines.append(line)

        if in_ul:
            result_lines.append('</ul>')
        if in_ol:
            result_lines.append('</ol>')

        return '\n'.join(result_lines)

    def generate_html(
        self,
        title: str,
        summary: str,
        content: str,
        cover_image_path: str = None,
        output_path: str = None
    ) -> str:
        """
        生成HTML网页

        Args:
            title: 文章标题
            summary: 文章摘要
            content: 文章正文 (Markdown格式)
            cover_image_path: 封面图片路径
            output_path: 输出HTML文件路径

        Returns:
            生成的HTML文件路径
        """
        # 转换正文为HTML
        content_html = self.markdown_to_html(content)

        # 处理封面图
        cover_html = ""
        if cover_image_path and Path(cover_image_path).exists():
            # 将图片转为base64嵌入HTML，确保离线可用
            image_path = Path(cover_image_path)
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode("utf-8")
            suffix = image_path.suffix.lower()
            mime_type = {
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".gif": "image/gif",
                ".webp": "image/webp"
            }.get(suffix, "image/png")
            cover_html = f'<img class="cover" src="data:{mime_type};base64,{image_data}" alt="封面">'

        # 生成时间戳
        timestamp = datetime.now().strftime("%Y年%m月%d日 %H:%M")

        # 填充模板
        html = self.template
        html = html.replace("{{title}}", title)
        html = html.replace("{{summary}}", summary)
        html = html.replace("{{content}}", content_html)
        html = html.replace("{{cover_html}}", cover_html)
        html = html.replace("{{timestamp}}", timestamp)

        # 保存HTML文件
        if output_path:
            output_file = Path(output_path)
        else:
            output_file = Path(cover_image_path).parent / f"article_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"

        output_file.write_text(html, encoding="utf-8")

        return str(output_file)


if __name__ == "__main__":
    # 测试代码
    generator = HTMLGenerator()

    test_content = """
## 第一章：测试标题

这是一段测试文本，包含**粗体**和*斜体*。

> 这是一段引用文字，用于测试引用块的样式。

### 小标题

- 列表项1
- 列表项2
- 列表项3

1. 有序列表1
2. 有序列表2

---

## 第二章：另一个章节

更多内容...
"""

    html = generator.markdown_to_html(test_content)
    print(html)
