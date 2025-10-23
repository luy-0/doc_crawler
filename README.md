# 单页面文档处理工具

一个用于下载网页、提取正文并转换为Markdown格式的Python工具。

## 功能特性

- ✅ 下载单个网页HTML内容
- ✅ 智能提取正文内容（自动识别main、article等区域）
- ✅ 转换为格式良好的Markdown
- ✅ 添加源URL和下载时间等元信息
- ✅ 支持命令行和编程接口

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 命令行使用

```bash
# 基本用法
python single_page.py https://docs.python.org/3/tutorial/introduction.html

# 指定输出文件
python single_page.py https://example.com/docs -o my_doc.md

# 详细日志输出
python single_page.py https://example.com/docs -v
```

### 编程接口

```python
from single_page import SinglePageProcessor

processor = SinglePageProcessor()
success = processor.process(
    "https://example.com/docs/page", 
    "output.md"
)
```

## 测试

运行测试脚本：

```bash
# 运行测试用例
python test_single.py

# 查看使用示例
python test_single.py demo
```

## 项目结构

```
doc_crawler/
├── single_page.py        # 主入口文件
├── downloader.py         # HTML下载模块
├── extractor.py          # 正文提取模块
├── converter.py          # Markdown转换模块
├── utils/
│   ├── __init__.py
│   └── logger.py         # 日志工具
├── test_single.py        # 测试脚本
├── requirements.txt      # 依赖包
└── README.md            # 说明文档
```

## 支持的网站类型

工具能够处理大多数常见的文档网站，包括：

- Python官方文档
- GitHub文档
- MDN文档
- 各种技术博客
- 基于常见框架的文档网站（Docusaurus、VuePress、GitBook等）

## 输出格式

生成的Markdown文件包含：

```markdown
---
title: "页面标题"
source: https://example.com/docs/page
downloaded: 2025-10-23 14:30:15
---

# 页面内容

正文内容...
```