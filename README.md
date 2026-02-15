# PDF电子书转博客文章

将PDF电子书自动转换为精美的博客文章，包含标题、摘要、封面配图和正文，并生成可直接预览的本地HTML网页。

## 功能特点

- 📖 自动提取PDF文本内容
- ✍️ AI生成吸引人的标题（15-25字）
- 📝 AI生成文章摘要（150-200字）
- 📚 AI生成深度解读正文（5000-8000字）
- 🎨 AI生成封面配图（16:9比例）
- 🌐 自动生成本地HTML网页预览
- 📱 响应式设计，支持移动端浏览

## 效果预览

生成的文章包含：
- 精炼的标题
- 概括性摘要
- AI生成的封面图
- 结构清晰的正文（引言、核心章节、金句集锦、总结）
- 精美的HTML网页展示

## 安装

### 1. 克隆项目

```bash
git clone https://github.com/tony888880lang/zlibrary_pdf_blog_skill.git
cd zlibrary_pdf_blog_skill
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置API Key

复制环境变量示例文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 Gemini API Key：

```
GEMINI_API_KEY=你的API_KEY
```

> 💡 Gemini API Key 获取地址：https://aistudio.google.com/apikey

## 使用方法

### 基本用法

```bash
python src/main.py 你的电子书.pdf
```

### 指定输出目录

```bash
python src/main.py 你的电子书.pdf -o ./my_output
```

### 使用快捷脚本

```bash
./convert 你的电子书.pdf
```

## 输出文件

运行后会在 `output/` 目录生成：

| 文件 | 说明 |
|------|------|
| `article_时间戳.md` | Markdown格式文章 |
| `article_时间戳.html` | HTML网页（可直接浏览器打开） |
| `cover_时间戳.png` | AI生成的封面图 |

生成完成后会自动在浏览器中打开HTML预览。

## 项目结构

```
zlibrary_pdf_blog_skill/
├── src/
│   ├── main.py              # 主程序入口
│   ├── pdf_extractor.py     # PDF文本提取
│   ├── gemini_generator.py  # Gemini文本生成
│   ├── image_generator.py   # AI图像生成
│   └── html_generator.py    # HTML网页生成
├── prompts/
│   ├── title_prompt.txt     # 标题生成提示词
│   ├── summary_prompt.txt   # 摘要生成提示词
│   ├── content_prompt.txt   # 正文生成提示词
│   └── image_prompt.txt     # 配图提示词生成
├── templates/
│   └── article.html         # HTML网页模板
├── output/                  # 输出目录
├── .env.example             # 环境变量示例
├── requirements.txt         # Python依赖
└── README.md
```

## 技术栈

- **PDF解析**: PyMuPDF (fitz)
- **文本生成**: Google Gemini 3 Flash Preview
- **图像生成**: Google Gemini 2.5 Flash Image
- **网页模板**: 原生HTML/CSS（响应式设计）

## 注意事项

1. PDF文件需要是文本版（非扫描版），扫描版PDF需要先进行OCR处理
2. 生成过程需要调用Gemini API，请确保网络通畅
3. 单次生成大约需要1-3分钟，取决于PDF长度和网络状况
4. API调用会产生费用，请关注Gemini API的计费说明

## 许可证

MIT License
