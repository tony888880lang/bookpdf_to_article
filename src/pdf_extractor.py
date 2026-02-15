"""
PDF文本提取模块
使用PyMuPDF提取PDF文档中的文本内容
"""

import fitz  # PyMuPDF
import re
from pathlib import Path


def extract_text_from_pdf(pdf_path: str, max_chars: int = 100000) -> str:
    """
    从PDF文件中提取文本内容

    Args:
        pdf_path: PDF文件路径
        max_chars: 最大提取字符数，防止内容过长

    Returns:
        提取的文本内容
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF文件不存在: {pdf_path}")

    if not pdf_path.suffix.lower() == '.pdf':
        raise ValueError(f"不是PDF文件: {pdf_path}")

    doc = fitz.open(str(pdf_path))
    text_parts = []
    total_chars = 0

    for page_num in range(len(doc)):
        page = doc[page_num]
        page_text = page.get_text()

        # 清理文本
        page_text = clean_text(page_text)

        if total_chars + len(page_text) > max_chars:
            # 截取剩余可用字符
            remaining = max_chars - total_chars
            if remaining > 0:
                text_parts.append(page_text[:remaining])
            break

        text_parts.append(page_text)
        total_chars += len(page_text)

    doc.close()

    full_text = "\n".join(text_parts)
    return full_text


def clean_text(text: str) -> str:
    """
    清理提取的文本

    Args:
        text: 原始文本

    Returns:
        清理后的文本
    """
    # 移除多余的空白字符
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)

    # 移除页码格式（如 "- 1 -", "第1页" 等）
    text = re.sub(r'-\s*\d+\s*-', '', text)
    text = re.sub(r'第\s*\d+\s*页', '', text)
    text = re.sub(r'Page\s*\d+', '', text, flags=re.IGNORECASE)

    # 移除首尾空白
    text = text.strip()

    return text


def get_pdf_info(pdf_path: str) -> dict:
    """
    获取PDF文件的基本信息

    Args:
        pdf_path: PDF文件路径

    Returns:
        包含页数、标题等信息的字典
    """
    doc = fitz.open(pdf_path)
    info = {
        "page_count": len(doc),
        "title": doc.metadata.get("title", ""),
        "author": doc.metadata.get("author", ""),
        "subject": doc.metadata.get("subject", ""),
    }
    doc.close()
    return info


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        pdf_file = sys.argv[1]
        print(f"提取PDF: {pdf_file}")
        info = get_pdf_info(pdf_file)
        print(f"页数: {info['page_count']}")
        print(f"标题: {info['title']}")
        print("-" * 50)
        text = extract_text_from_pdf(pdf_file)
        print(f"提取字符数: {len(text)}")
        print("-" * 50)
        print(text[:2000])
