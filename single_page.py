#!/usr/bin/env python3
"""
单页面文档处理工具
用于下载单个网页，提取正文并转换为Markdown格式
"""

import argparse
import os
from pathlib import Path
from typing import Optional

from downloader import HTMLDownloader
from extractor import ContentExtractor
from converter import MarkdownConverter
from utils.logger import setup_logger

logger = setup_logger(__name__)

class SinglePageProcessor:
    """单页面处理器"""
    
    def __init__(self):
        self.downloader = HTMLDownloader()
        self.extractor = ContentExtractor()
        self.converter = MarkdownConverter()
    
    def process(self, url: str, output_path: Optional[str] = None, page_index: int = None) -> bool:
        """
        处理单个页面
        
        Args:
            url: 页面URL
            output_path: 输出文件路径，默认为当前目录下的output.md
            page_index: 页面编号（用于添加到文档标题前）
            
        Returns:
            处理是否成功
        """
        try:
            # 1. 下载HTML
            logger.info(f"开始处理页面: {url}")
            html_content = self.downloader.download(url)
            if not html_content:
                logger.error("HTML下载失败")
                return False
            
            # 2. 提取正文内容
            main_content = self.extractor.extract(html_content)
            if not main_content:
                logger.error("正文提取失败")
                return False
            
            # 3. 提取标题
            title = self.extractor.extract_title(html_content)
            
            # 4. 转换为Markdown
            markdown_content = self.converter.convert(main_content, url, title, page_index)
            if not markdown_content:
                logger.error("Markdown转换失败")
                return False
            
            # 5. 保存文件
            if not output_path:
                output_path = "output.md"
            
            # 确保输出目录存在
            output_dir = os.path.dirname(output_path)
            if output_dir:
                Path(output_dir).mkdir(parents=True, exist_ok=True)
            
            success = self.converter.save_to_file(markdown_content, output_path)
            if success:
                logger.info(f"处理完成！文件已保存: {output_path}")
                return True
            else:
                return False
                
        except Exception as e:
            logger.error(f"处理过程中发生错误: {e}")
            return False
        finally:
            self.downloader.close()

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="单页面文档处理工具")
    parser.add_argument("url", help="要处理的页面URL")
    parser.add_argument("-o", "--output", help="输出文件路径", default="output.md")
    parser.add_argument("-v", "--verbose", action="store_true", help="详细日志输出")
    
    args = parser.parse_args()
    
    # 设置日志级别
    if args.verbose:
        setup_logger(level="DEBUG")
    
    # 处理页面
    processor = SinglePageProcessor()
    success = processor.process(args.url, args.output)
    
    if success:
        print(f"✅ 成功! 文件已保存到: {args.output}")
        return 0
    else:
        print("❌ 处理失败，请查看日志信息")
        return 1

if __name__ == "__main__":
    exit(main())