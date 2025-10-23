# 文档爬虫工具 (Document Crawler)

一个用于抓取文档网站并转换为 Markdown 格式的 Python 工具。支持单页面处理和批量网站爬取，特别适用于技术文档的离线保存和格式转换。

## 功能特性

- 🚀 **统一入口**: 通过 `doc_crawler.py` 支持单页和批量爬取模式
- 📄 **智能内容提取**: 使用多种CSS选择器策略提取网页主要内容
- 🔗 **链接发现**: 自动提取文档站点的导航链接进行批量处理
- 📝 **Markdown转换**: 生成格式规范的Markdown文件，包含元数据
- 🧵 **并发处理**: 支持多线程并发爬取，提高效率
- 📊 **进度追踪**: 详细的日志记录和爬取报告
- 🛡️ **错误处理**: 全面的异常处理和会话清理机制
- 📁 **统一输出**: 所有文件统一输出到 `output/` 目录

## 安装

### 环境要求

- Python 3.7+
- pip

### 依赖安装

```bash
pip install -r requirements.txt
```

依赖包：
- `requests>=2.31.0` - HTTP请求
- `beautifulsoup4>=4.12.0` - HTML解析
- `html2text>=2020.1.16` - HTML到Markdown转换
- `lxml>=4.9.0` - XML/HTML解析器

## 使用方法

### 统一入口工具 (推荐)

#### 单页面模式

```bash
# 基本用法 (输出到 output/single_page.md)
python doc_crawler.py https://docs.python.org/3/tutorial/introduction.html

# 指定输出文件
python doc_crawler.py https://docs.python.org/3/tutorial/introduction.html -o output/my_doc.md
```

#### 网站批量模式

```bash
# 批量爬取网站 (输出到 output/website/ 目录)
python doc_crawler.py https://docs.python.org/3/tutorial/ -m website

# 指定输出目录和页面限制
python doc_crawler.py https://docs.python.org/3/tutorial/ -m website -o output/my_docs --max-pages 20

# 使用详细日志和自定义并发数
python doc_crawler.py https://docs.python.org/3/tutorial/ -m website -v --workers 3
```

### 独立工具

#### 单页面处理器

```bash
# 基本用法 (输出到 output.md)
python single_page.py https://docs.python.org/3/tutorial/introduction.html

# 指定输出文件
python single_page.py https://docs.python.org/3/tutorial/introduction.html -o output/my_doc.md

# 详细日志
python single_page.py https://example.com/docs -v
```

#### 链接提取器

```bash
# 提取文档链接
python link_extractor.py https://docs.python.org/3/tutorial/ -o output/links.json

# 详细模式
python link_extractor.py https://example.com/docs -v
```

### 命令行参数

| 参数 | 描述 | 默认值 |
|------|------|--------|
| `url` | 目标网页URL | 必需 |
| `-m, --mode` | 处理模式: single/website | single |
| `-o, --output` | 输出文件/目录路径 | output/single_page.md 或 output/website |
| `--max-pages` | 最大页面数量 (website模式) | 50 |
| `--workers` | 并发线程数 | 5 |
| `-v, --verbose` | 详细日志输出 | False |

## 测试

```bash
# 运行统一爬虫测试
python test_doc_crawler.py

# 运行单独组件测试
python test_single.py
python test_link_extractor.py

# 显示使用示例
python test_doc_crawler.py demo
python test_single.py demo
python test_link_extractor.py demo
```

## 项目架构

```
doc_crawler.py (统一入口)
    ↓
┌─────────────────┬─────────────────┐
│  单页模式       │  网站模式       │
│                 │                 │
│ SinglePageProcessor  LinkExtractor │
│       ↓         │       ↓         │
│ HTMLDownloader  │ HTMLDownloader  │
│       ↓         │       ↓         │
│ ContentExtractor│ ContentExtractor│
│       ↓         │       ↓         │
│ MarkdownConverter│ 批量处理        │
└─────────────────┴─────────────────┘
```

### 核心组件

- **DocCrawler**: 统一编排器，支持单页和网站爬取模式
- **SinglePageProcessor**: 处理单个页面的完整流程
- **LinkExtractor**: 从文档页面提取导航链接用于批量爬取
- **HTMLDownloader**: 处理HTTP请求，包含用户代理和编码检测
- **ContentExtractor**: 使用BeautifulSoup和智能选择器提取主内容
- **MarkdownConverter**: 使用html2text生成清洁的Markdown输出

### 目录结构

```
doc_crawler/
├── doc_crawler.py          # 统一入口工具
├── single_page.py          # 单页面处理器
├── link_extractor.py       # 链接提取器
├── downloader.py          # HTML下载器
├── extractor.py           # 内容提取器
├── converter.py           # Markdown转换器
├── requirements.txt       # 依赖列表
├── utils/
│   ├── __init__.py
│   └── logger.py          # 日志工具
├── test_*.py             # 测试文件
└── output/               # 输出目录
    ├── single_page.md    # 单页输出
    └── website/          # 网站批量输出
```

## 输出格式

所有生成的Markdown文件都包含前置元数据：

```markdown
---
title: "页面标题"
source: https://example.com/page
downloaded: 2025-10-23 14:30:15
---

# 内容从这里开始...
```

## 内容提取策略

内容提取器使用优先级排序的CSS选择器来查找主要内容：

1. **语义化HTML5元素**: `main`, `article`
2. **常见内容类名**: `.content`, `.markdown-body`, `.docs-content`
3. **后备方案**: body内容，移除噪音元素

## 导航链接提取

网站模式下的链接提取策略：

1. 检测导航区域: `nav`, `.sidebar`, `.toc` 等选择器
2. 提取所有文档相关链接
3. 过滤同域链接，移除重复项（忽略URL片段）
4. 保持原始文档顺序（不进行字母排序）

## 批量处理特性

网站模式支持：

- ✅ 可配置的并发线程池
- ✅ 进度追踪和错误报告
- ✅ 基于页面标题的自动文件命名
- ✅ JSON格式的详细爬取报告
- ✅ 统一的 `output/` 目录组织

## 错误处理

- 每个模块都有全面的错误处理和详细日志
- 管道在遇到问题时会优雅地失败
- 在finally块中处理会话清理
- 批量处理即使单个页面失败也会继续进行

## 支持的网站类型

工具能够处理大多数常见的文档网站，包括：

- Python官方文档
- GitHub文档
- MDN文档
- 各种技术博客
- 基于常见框架的文档网站（Docusaurus、VuePress、GitBook等）


## 贡献

欢迎提交Issue和Pull Request来改进这个工具！

## 许可证

MIT License

--- 