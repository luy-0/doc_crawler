#!/usr/bin/env python3
"""
文档链接提取工具
用于从文档页面中提取目录和相关文章链接
"""

import argparse
import json
import os
from pathlib import Path
from typing import List, Dict, Optional

from downloader import HTMLDownloader
from extractor import ContentExtractor
from utils.logger import setup_logger

logger = setup_logger(__name__)

class LinkExtractor:
    """文档链接提取器"""
    
    def __init__(self):
        self.downloader = HTMLDownloader()
        self.extractor = ContentExtractor()
    
    def extract_links(self, url: str) -> List[Dict[str, str]]:
        """
        从指定URL提取文档链接
        
        Args:
            url: 文档页面URL
            
        Returns:
            链接列表，每个链接包含title和url字段
        """
        try:
            logger.info(f"开始提取页面链接: {url}")
            
            # 1. 下载HTML
            html_content = self.downloader.download(url)
            if not html_content:
                logger.error("HTML下载失败")
                return []
            
            # 2. 提取导航链接
            links = self.extractor.extract_navigation_links(html_content, url)
            
            logger.info(f"链接提取完成，共找到 {len(links)} 个链接")
            return links
            
        except Exception as e:
            logger.error(f"链接提取过程中发生错误: {e}")
            return []
        finally:
            self.downloader.close()
    
    def print_links(self, links: List[Dict[str, str]], show_stats: bool = True):
        """
        打印链接列表到控制台
        
        Args:
            links: 链接列表
            show_stats: 是否显示统计信息
        """
        if not links:
            print("❌ 未找到任何链接")
            return
        
        if show_stats:
            print(f"\n📋 找到 {len(links)} 个文档链接:")
            print("=" * 80)
        
        for i, link in enumerate(links, 1):
            title = link['title']
            url = link['url']
            
            # 限制标题长度以保持格式整齐
            if len(title) > 60:
                title = title[:57] + "..."
            
            print(f"{i:3d}. {title:<60} -> {url}")
        
        if show_stats:
            print("=" * 80)
            print(f"✅ 链接提取完成")
    
    def save_links(self, links: List[Dict[str, str]], output_path: str, format: str = 'json'):
        """
        保存链接到文件
        
        Args:
            links: 链接列表
            output_path: 输出文件路径
            format: 输出格式 ('json', 'txt', 'csv')
        """
        try:
            # 确保输出目录存在
            output_dir = os.path.dirname(output_path)
            if output_dir:
                Path(output_dir).mkdir(parents=True, exist_ok=True)
            
            if format == 'json':
                self._save_as_json(links, output_path)
            elif format == 'txt':
                self._save_as_txt(links, output_path)
            elif format == 'csv':
                self._save_as_csv(links, output_path)
            else:
                raise ValueError(f"不支持的输出格式: {format}")
            
            logger.info(f"链接已保存到: {output_path}")
            print(f"📄 链接已保存到: {output_path}")
            
        except Exception as e:
            logger.error(f"保存文件失败: {e}")
            print(f"❌ 保存文件失败: {e}")
    
    def _save_as_json(self, links: List[Dict[str, str]], output_path: str):
        """保存为JSON格式"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump({
                'total_links': len(links),
                'links': links
            }, f, ensure_ascii=False, indent=2)
    
    def _save_as_txt(self, links: List[Dict[str, str]], output_path: str):
        """保存为文本格式"""
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f"文档链接列表 (共 {len(links)} 个)\n")
            f.write("=" * 80 + "\n\n")
            
            for i, link in enumerate(links, 1):
                f.write(f"{i:3d}. {link['title']}\n")
                f.write(f"     URL: {link['url']}\n\n")
    
    def _save_as_csv(self, links: List[Dict[str, str]], output_path: str):
        """保存为CSV格式"""
        try:
            import csv
            with open(output_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=['title', 'url'])
                writer.writeheader()
                for link in links:
                    writer.writerow({'title': link['title'], 'url': link['url']})
        except ImportError:
            logger.error("CSV模块不可用")
            raise
        except Exception as e:
            logger.error(f"CSV保存失败: {e}")
            raise

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="文档链接提取工具")
    parser.add_argument("url", help="要分析的文档页面URL")
    parser.add_argument("-o", "--output", help="输出文件路径")
    parser.add_argument("-f", "--format", choices=['json', 'txt', 'csv'], 
                       default='json', help="输出文件格式 (默认: json)")
    parser.add_argument("-v", "--verbose", action="store_true", help="详细日志输出")
    parser.add_argument("--no-stats", action="store_true", help="不显示统计信息")
    
    args = parser.parse_args()
    
    # 设置日志级别
    if args.verbose:
        setup_logger(level="DEBUG")
    
    # 创建提取器并提取链接
    extractor = LinkExtractor()
    links = extractor.extract_links(args.url)
    
    # 显示结果
    if not args.no_stats or not args.output:
        extractor.print_links(links, show_stats=not args.no_stats)
    
    # 保存到文件
    if args.output:
        extractor.save_links(links, args.output, args.format)
    
    return 0 if links else 1

if __name__ == "__main__":
    exit(main())