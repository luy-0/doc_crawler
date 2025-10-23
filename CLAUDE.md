# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Chinese documentation crawler tool that downloads web pages, extracts main content, and converts them to Markdown format. The project consists of a working single-page processor and plans for a full website crawler.

**Current Status**: Single-page processor is implemented and functional. Full website crawler is planned (see doc/prd.md for specifications).

## Architecture

The codebase follows a modular pipeline architecture with clear separation of concerns:

```
single_page.py (main entry)
    ↓
HTMLDownloader (downloader.py) → downloads raw HTML
    ↓  
ContentExtractor (extractor.py) → extracts main content from HTML
    ↓
MarkdownConverter (converter.py) → converts to Markdown with metadata
```

### Core Components

- **SinglePageProcessor**: Main orchestrator class that coordinates the pipeline
- **HTMLDownloader**: Handles HTTP requests with proper user agents and encoding detection
- **ContentExtractor**: Uses BeautifulSoup with smart selectors to find main content areas (main, article, .content, etc.) and remove navigation/ads
- **MarkdownConverter**: Uses html2text with custom configuration for clean Markdown output

## Development Commands

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run Single Page Processor
```bash
# Basic usage
python single_page.py https://docs.python.org/3/tutorial/introduction.html

# With custom output file
python single_page.py https://example.com/docs -o my_doc.md

# With verbose logging
python single_page.py https://example.com/docs -v
```

### Run Tests
```bash
# Run all test cases
python test_single.py

# Show usage examples
python test_single.py demo
```

## Key Implementation Details

### Content Extraction Strategy
The extractor uses a priority-ordered list of CSS selectors to find main content:
1. Semantic HTML5 elements (`main`, `article`)
2. Common content class names (`.content`, `.markdown-body`, `.docs-content`)
3. Fallback to body content with noise removal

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

## Future Development

The PRD (doc/prd.md) outlines plans for a full website crawler with:
- Sitemap discovery and link crawling
- Batch processing with concurrency
- Image downloading and path rewriting
- Support for JavaScript-rendered sites

When implementing the full crawler, maintain the same modular architecture and extend the existing components rather than rewriting them.