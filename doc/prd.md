
# 📘 PRD 文档：文档网站抓取与 Markdown 转换工具

## 一、项目背景

很多开源项目的官方文档都托管在静态网站（如 Docusaurus、MkDocs、VuePress、Sphinx）中。
这些文档对于 AI 理解项目极为重要，但分散在网页中，无法被统一索引或离线保存。

本项目目标是开发一个**可自动抓取整个文档网站、提取正文并转换为 Markdown 的工具**，
用于存放到项目的 `docs/` 文件夹中，以供 AI 或本地知识系统使用。

---

## 二、总体目标

实现一个命令行工具，输入一个文档网站首页 URL，例如：

```bash
python fetch_docs.py https://docs.hummingbot.org
```

输出：

```
docs/
├── index.md
├── installation.md
├── strategy/
│   ├── grid-strategy.md
│   ├── arb-strategy.md
│   └── ...
└── images/
    ├── figure1.png
    └── ...
```

并附加元信息：

```markdown
---
source: https://docs.hummingbot.org/strategy/grid-strategy/
downloaded: 2025-10-20
---
```

---

## 三、主要功能模块设计

### 主控制函数：`main()`

**职责**：

* 负责统筹流程
* 接收命令行参数（base_url、是否下载图片等）
* 调用子模块依次执行
* 输出运行日志与错误提示

**流程逻辑：**

```
1. parse CLI args
2. crawl_links(base_url)
3. download_html_pages(links)
4. convert_to_markdown(html_files)
5. (optional) download_images()
6. write_metadata()
7. done
```

---

### 模块 1️⃣：目录爬取模块 `crawl_links(base_url)`

**功能：**

* 从首页提取整个文档目录结构
* 自动识别侧栏（nav / aside）中的链接
* 支持递归爬取（限定在同一域名内）

**输入：** base_url
**输出：** 链接列表（List[str]）

**技术方案：**

* 使用 `requests + BeautifulSoup`
* 过滤非文档链接（外部域名、锚点）
* 去重并排序

---

### 模块 2️⃣：HTML 下载模块 `download_html_pages(links, output_dir)`

**功能：**

* 下载所有链接对应的 HTML 页面并保存到 `raw_html/` 目录
* 保持与网站路径一致的目录结构

**输入：** 链接列表
**输出：** 本地 HTML 文件路径列表

**关键点：**

* 使用 `requests` 下载；
* 对每个页面设置 `User-Agent`；
* 保存文件名规则：

  * `/docs/intro/` → `raw_html/docs/intro/index.html`
  * `/strategy/grid/` → `raw_html/strategy/grid.html`

---

### 模块 3️⃣：正文提取模块 `extract_main_content(html_path)`

**功能：**

* 提取网页的主要正文部分，去掉导航、页脚、侧栏等无关元素

**实现思路：**

* 常见标签选择：`<main>`、`<article>`、`<div class="markdown">`；
* 若不存在，默认提取 `<body>`；
* 使用 `BeautifulSoup` 提取 HTML 子树

**输出：** HTML 字符串（正文部分）

---

### 模块 4️⃣：Markdown 转换模块 `convert_to_markdown(html_fragment, output_path)`

**功能：**

* 将 HTML 正文片段转换为 Markdown 文件
* 保留格式：标题、表格、代码块、列表
* 在头部插入元信息（source + date）

**方案选择：**

* 默认使用 `html2text`；
* 若系统安装了 `pandoc`，可优先调用以获得更高质量输出；

**输入：** HTML 字符串
**输出：** Markdown 文件（保存至 `docs/`）

---

### 模块 5️⃣：图片处理模块（可选） `download_images(html_fragment, images_dir)`

**功能：**

* 扫描 HTML 中的 `<img src="">`
* 下载图片并改写 Markdown 引用路径

**选项：**

* `--with-images`：是否启用下载
* 路径映射规则：将绝对 URL 转为 `images/` 目录下的相对路径

---

### 模块 6️⃣：日志与错误处理 `logger`

**功能：**

* 统一输出运行日志、错误信息、进度条
* 支持 verbose 模式

**方案：**

* 使用 Python 原生 `logging` 模块
* 或者使用 `tqdm` 显示进度

---

## 四、配置项与命令行参数

支持命令行参数或 `config.yaml` 配置文件。

| 参数名             | 类型   | 默认值         | 说明              |
| --------------- | ---- | ----------- | --------------- |
| `base_url`      | str  | 必填          | 文档首页 URL        |
| `--output`      | str  | `docs/`     | 输出 Markdown 根目录 |
| `--raw`         | str  | `raw_html/` | 原始 HTML 存放目录    |
| `--with-images` | bool | False       | 是否下载图片          |
| `--depth`       | int  | 2           | 爬取深度            |
| `--workers`     | int  | 5           | 并发线程数           |
| `--clean`       | bool | False       | 是否清空旧文件后再运行     |

---

## 五、运行示例

```bash
# 基本用法
python fetch_docs.py https://docs.hummingbot.org

# 启用图片下载
python fetch_docs.py https://docs.hummingbot.org --with-images

# 自定义输出目录
python fetch_docs.py https://docs.hummingbot.org --output ./my_docs
```

输出日志：

```
[INFO] Crawling links from https://docs.hummingbot.org ...
[INFO] Found 26 pages.
[INFO] Downloading HTML pages ...
[INFO] Converting 26 pages to Markdown ...
[INFO] All done! Saved to ./docs
```

---

## 六、潜在问题与改进方向

| 问题                           | 对策                                     |
| ---------------------------- | -------------------------------------- |
| 某些网站需 JS 渲染（如 Docusaurus v2） | 可用 `Playwright` 模式                     |
| Markdown 格式不理想               | 提供 `--converter` 参数选择 pandoc/html2text |
| 图片过大或外链不可访问                  | 加重试与尺寸限制                               |
| 链接间相对路径失效                    | 在转换阶段修正 `.html → .md` 链接               |

---

## 七、代码结构建议

```
fetch_docs/
├── fetch_docs.py         # 主入口
├── crawler.py            # 爬取链接
├── downloader.py         # 下载 HTML
├── extractor.py          # 提取正文
├── converter.py          # HTML -> Markdown
├── assets.py             # 图片处理
├── utils/
│   ├── logger.py
│   └── helpers.py
└── config.yaml           # 默认配置
```

---

## 八、非功能性要求

* 兼容 macOS / Linux
* 纯 Python 3.9+
* 不依赖浏览器（除非 JS 渲染模式）
* 清晰日志与错误提示
* 支持断点续爬与缓存

---

## 九、开发分工建议（AI 协作）

| 模块                                         | 负责人         |
| ------------------------------------------ | ----------- |
| CLI 解析与主控逻辑                                | 你（设计指挥）     |
| crawl_links / download_html                | Claude Code |
| extract_main_content / convert_to_markdown | Claude Code |
| download_images / logger                   | Claude Code |
| config + utils 整合                          | 你复审与整合      |

--- 