"""
PDF电子书转博客文章主程序
将PDF电子书转换为包含标题、摘要、配图、正文的长篇文章
"""

import os
import sys
import argparse
from pathlib import Path
from datetime import datetime

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from pdf_extractor import extract_text_from_pdf, get_pdf_info
from gemini_generator import GeminiGenerator
from image_generator import ImageGenerator
from html_generator import HTMLGenerator


def load_env():
    """加载环境变量"""
    env_file = Path(__file__).parent.parent / ".env"
    if env_file.exists():
        with open(env_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ[key.strip()] = value.strip()


def generate_article(pdf_path: str, output_dir: str = None) -> str:
    """
    从PDF生成完整的博客文章

    Args:
        pdf_path: PDF文件路径
        output_dir: 输出目录，默认为项目的output目录

    Returns:
        生成的Markdown文件路径
    """
    # 加载环境变量
    load_env()

    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF文件不存在: {pdf_path}")

    if output_dir is None:
        output_dir = Path(__file__).parent.parent / "output"
    else:
        output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)

    # 获取PDF信息
    print("=" * 60)
    print("PDF电子书转博客文章")
    print("=" * 60)

    pdf_info = get_pdf_info(str(pdf_path))
    print(f"PDF文件: {pdf_path.name}")
    print(f"页数: {pdf_info['page_count']}")
    if pdf_info['title']:
        print(f"标题: {pdf_info['title']}")
    print("-" * 60)

    # 步骤1: 提取PDF文本
    print("\n[1/5] 提取PDF文本...")
    book_content = extract_text_from_pdf(str(pdf_path))
    print(f"提取字符数: {len(book_content)}")

    # 步骤2: 初始化生成器
    # Gemini API Key 同时用于文章生成和图像生成
    gemini_api_key = os.getenv("GEMINI_API_KEY")

    if not gemini_api_key:
        raise ValueError("未配置GEMINI_API_KEY环境变量")

    text_gen = GeminiGenerator(gemini_api_key)
    image_gen = ImageGenerator(gemini_api_key)

    # 步骤3: 生成正文（先生成正文，从中提取标题和摘要）
    print("\n[2/5] 生成正文...")
    content = text_gen.generate_content(book_content)
    print(f"正文字数: {len(content)}")

    # 步骤4: 从正文中提取标题和摘要
    print("\n[3/5] 提取标题和摘要...")
    title = None
    summary = None
    lines = content.split('\n')

    for i, line in enumerate(lines):
        line_stripped = line.strip()
        # 提取标题
        if line_stripped.startswith('# ') and len(line_stripped) > 2 and not title:
            title = line_stripped[2:].strip()
            lines[i] = ''  # 移除标题行
        # 提取摘要（【摘要】格式）
        elif line_stripped.startswith('【摘要】') and not summary:
            summary = line_stripped[4:].strip()
            lines[i] = ''  # 移除摘要行

    # 重新组装正文（移除标题和摘要行）
    content = '\n'.join(lines).strip()
    # 清理开头的空行
    while content.startswith('\n'):
        content = content[1:]

    if not title:
        # 如果正文中没有标题，则单独生成
        title = text_gen.generate_title(book_content)
    print(f"标题: {title}")

    if not summary:
        # 如果正文中没有摘要，则单独生成
        summary = text_gen.generate_summary(book_content)
    print(f"摘要: {summary[:100]}...")

    # 步骤6: 生成配图
    print("\n[5/5] 生成封面配图...")
    image_prompt_text = text_gen.generate_image_prompt(title, summary)
    print(f"配图提示词: {image_prompt_text}")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    image_filename = f"cover_{timestamp}.png"

    try:
        image_path = image_gen.generate_image_with_retry(
            image_prompt_text,
            output_dir=str(output_dir),
            filename=image_filename
        )
        image_relative_path = Path(image_path).name
    except Exception as e:
        print(f"配图生成失败: {e}")
        image_relative_path = None

    # 组装Markdown文章
    print("\n" + "-" * 60)
    print("组装文章...")

    article_parts = [
        f"# {title}",
        "",
    ]

    # 添加封面图
    if image_relative_path:
        article_parts.extend([
            f"![封面]({image_relative_path})",
            "",
        ])

    # 添加摘要
    article_parts.extend([
        "## 摘要",
        "",
        summary,
        "",
    ])

    # 添加正文
    article_parts.extend([
        content,
        "",
        "---",
        "",
        f"*本文由AI根据电子书《{pdf_path.stem}》自动生成*",
    ])

    article_content = "\n".join(article_parts)

    # 保存文章
    article_filename = f"article_{timestamp}.md"
    article_path = output_dir / article_filename

    with open(article_path, "w", encoding="utf-8") as f:
        f.write(article_content)

    print(f"\nMarkdown文章已保存: {article_path}")
    print(f"文章字数: {len(article_content)}")

    # 步骤7: 生成HTML网页
    print("\n[6/6] 生成HTML网页...")
    html_gen = HTMLGenerator()
    html_filename = f"article_{timestamp}.html"
    html_path = output_dir / html_filename

    image_full_path = str(output_dir / image_relative_path) if image_relative_path else None

    html_gen.generate_html(
        title=title,
        summary=summary,
        content=content,
        cover_image_path=image_full_path,
        output_path=str(html_path)
    )

    print(f"HTML网页已保存: {html_path}")
    print("=" * 60)

    return str(article_path), str(html_path)


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(
        description="将PDF电子书转换为博客文章",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py input.pdf
  python main.py input.pdf -o ./my_output
        """
    )

    parser.add_argument("pdf", help="PDF电子书文件路径")
    parser.add_argument("-o", "--output", help="输出目录（默认为output/）")

    args = parser.parse_args()

    try:
        article_path, html_path = generate_article(args.pdf, args.output)
        print(f"\n✅ 完成！")
        print(f"   Markdown: {article_path}")
        print(f"   HTML网页: {html_path}")

        # 自动在浏览器中打开HTML
        import webbrowser
        webbrowser.open(f"file://{html_path}")
        print(f"\n🌐 已在浏览器中打开网页预览")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
