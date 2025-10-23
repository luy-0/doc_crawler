# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Chinese documentation crawler tool that downloads web pages, extracts main content, and converts them to Markdown format. The project consists of a working single-page processor and plans for a full website crawler.

**Current Status**: Both single-page processor and full website crawler are implemented and functional. All output files are organized in the `output/` directory.

## Architecture

The codebase follows a modular pipeline architecture with clear separation of concerns:

```
doc_crawler.py (unified entry point)
    ↓
┌─────────────────┬─────────────────┐
│  Single Mode    │  Website Mode   │
│                 │                 │
│ SinglePageProcessor  LinkExtractor │
│       ↓         │       ↓         │
│ HTMLDownloader  │ HTMLDownloader  │
│       ↓         │       ↓         │
│ ContentExtractor│ ContentExtractor│
│       ↓         │       ↓         │
│ MarkdownConverter│ Batch Processing│
└─────────────────┴─────────────────┘
```

### Core Components

- **DocCrawler**: Unified orchestrator that supports both single page and website crawling modes
- **SinglePageProcessor**: Handles individual page processing (legacy, now integrated)
- **LinkExtractor**: Extracts navigation links from documentation pages for batch crawling
- **HTMLDownloader**: Handles HTTP requests with proper user agents and encoding detection
- **ContentExtractor**: Uses BeautifulSoup with smart selectors to find main content areas and extract navigation links
- **MarkdownConverter**: Uses html2text with custom configuration for clean Markdown output

## Development Commands

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run Unified Doc Crawler (Recommended)
```bash
# Single page mode (output to output/single_page.md by default)
python doc_crawler.py https://docs.python.org/3/tutorial/introduction.html
python doc_crawler.py https://docs.python.org/3/tutorial/introduction.html -o output/my_doc.md

# Website mode (output to output/website/ by default)
python doc_crawler.py https://docs.python.org/3/tutorial/ -m website
python doc_crawler.py https://docs.python.org/3/tutorial/ -m website -o output/my_docs --max-pages 20

# Advanced options
python doc_crawler.py https://docs.python.org/3/tutorial/ -m website -v --workers 3
```

### Run Individual Tools
```bash
# Single page processor (output to output.md by default)
python single_page.py https://docs.python.org/3/tutorial/introduction.html
python single_page.py https://docs.python.org/3/tutorial/introduction.html -o output/my_doc.md

# Link extractor
python link_extractor.py https://docs.python.org/3/tutorial/ -o output/links.json

# With verbose logging
python single_page.py https://example.com/docs -v
python link_extractor.py https://example.com/docs -v
```

### Run Tests
```bash
# Run unified crawler tests
python test_doc_crawler.py

# Run individual component tests
python test_single.py
python test_link_extractor.py

# Show usage examples
python test_doc_crawler.py demo
python test_single.py demo
python test_link_extractor.py demo
```

## Key Implementation Details

### Content Extraction Strategy
The extractor uses a priority-ordered list of CSS selectors to find main content:
1. Semantic HTML5 elements (`main`, `article`)
2. Common content class names (`.content`, `.markdown-body`, `.docs-content`)
3. Fallback to body content with noise removal

### Navigation Link Extraction
For website mode, the system:
1. Detects navigation areas using selectors (`nav`, `.sidebar`, `.toc`, etc.)
2. Extracts all documentation links from these areas
3. Filters same-domain links and removes duplicates (ignoring URL fragments)
4. Maintains original document order (no alphabetical sorting)

### Batch Processing
Website mode supports:
- Concurrent processing with configurable worker threads
- Progress tracking and error reporting
- Automatic filename generation from page titles
- Comprehensive crawl reports in JSON format
- All output files are organized in the `output/` directory

### Markdown Output Format
All generated files include frontmatter with metadata:
```markdown
---
title: "Page Title"
source: https://example.com/page
downloaded: 2025-10-23 14:30:15
---

# Content starts here...
```

### Error Handling
- Each module has comprehensive error handling with detailed logging
- The pipeline gracefully fails if any step encounters issues
- Session cleanup is handled in finally blocks
- Batch processing continues even if individual pages fail

## Future Development

The PRD (doc/prd.md) outlines plans for a full website crawler with:
- Sitemap discovery and link crawling
- Batch processing with concurrency
- Image downloading and path rewriting
- Support for JavaScript-rendered sites

When implementing the full crawler, maintain the same modular architecture and extend the existing components rather than rewriting them.