#!/usr/bin/env python3
"""
文档爬虫工具 - 统一入口
支持单页处理和批量网站爬取
"""

import argparse
import os
import sys
from pathlib import Path
from typing import List, Dict, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

from single_page import SinglePageProcessor
from link_extractor import LinkExtractor
from utils.logger import setup_logger
from urllib.parse import urlparse

logger = setup_logger(__name__)

def extract_domain_name(url: str) -> str:
    """
    从URL中提取域名（不包括顶级域名）
    例如: https://docs.polymarket.com -> polymarket
    """
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    
    # 移除 www. 前缀
    if domain.startswith('www.'):
        domain = domain[4:]
    
    # 分割域名部分
    parts = domain.split('.')
    
    # 如果有多个部分，返回倒数第二个（主域名）
    if len(parts) >= 2:
        return parts[-2]
    elif len(parts) == 1:
        return parts[0]
    else:
        return 'unknown'

class DocCrawler:
    """统一的文档爬虫工具"""
    
    def __init__(self, max_workers: int = 5):
        self.single_processor = SinglePageProcessor()
        self.link_extractor = LinkExtractor()
        self.max_workers = max_workers
    
    def crawl_single_page(self, url: str, output_path: Optional[str] = None) -> bool:
        """
        爬取单个页面
        
        Args:
            url: 页面URL
            output_path: 输出文件路径
            
        Returns:
            是否成功
        """
        logger.info(f"单页模式: 处理 {url}")
        
        # 如果没有指定输出路径，使用默认的output目录
        if not output_path:
            os.makedirs("output", exist_ok=True)
            output_path = "output/single_page.md"
        
        return self.single_processor.process(url, output_path)
    
    def crawl_website(self, base_url: str, output_dir: str = "output/website", 
                     extract_links: bool = True, max_pages: int = 50) -> Dict[str, any]:
        """
        爬取整个网站
        
        Args:
            base_url: 网站基础URL
            output_dir: 输出目录
            extract_links: 是否先提取链接
            max_pages: 最大爬取页面数
            
        Returns:
            爬取结果统计
        """
        logger.info(f"网站模式: 开始爬取 {base_url}")
        
        # 创建输出目录
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # 获取要爬取的页面列表
        if extract_links:
            logger.info("正在提取网站链接...")
            links = self.link_extractor.extract_links(base_url)
            if not links:
                logger.warning("未找到任何链接，尝试爬取基础页面")
                pages_to_crawl = [{'title': 'index', 'url': base_url}]
            else:
                # 限制页面数量
                pages_to_crawl = links[:max_pages]
                logger.info(f"找到 {len(links)} 个链接，将爬取前 {len(pages_to_crawl)} 个")
        else:
            pages_to_crawl = [{'title': 'index', 'url': base_url}]
        
        # 批量处理页面
        results = self._process_pages_batch(pages_to_crawl, output_dir)
        
        # 生成统计报告
        stats = self._generate_stats(results, output_dir)
        
        logger.info(f"爬取完成: 成功 {stats['successful']}/{stats['total']} 页")
        return stats
    
    def _process_pages_batch(self, pages: List[Dict[str, str]], output_dir: str) -> List[Dict[str, any]]:
        """批量处理页面"""
        results = []
        
        # 显示进度
        total = len(pages)
        logger.info(f"开始批量处理 {total} 个页面...")
        
        if self.max_workers == 1:
            # 单线程模式
            for i, page in enumerate(pages, 1):
                result = self._process_single_page(page, output_dir, i, total)
                results.append(result)
        else:
            # 多线程模式
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                # 提交所有任务
                future_to_page = {
                    executor.submit(self._process_single_page, page, output_dir, i, total): (page, i)
                    for i, page in enumerate(pages, 1)
                }
                
                # 收集结果
                for future in as_completed(future_to_page):
                    page, index = future_to_page[future]
                    try:
                        result = future.result()
                        results.append(result)
                    except Exception as e:
                        logger.error(f"处理页面失败 {page['url']}: {e}")
                        results.append({
                            'url': page['url'],
                            'title': page['title'],
                            'success': False,
                            'error': str(e),
                            'output_file': None
                        })
        
        return results
    
    def _process_single_page(self, page: Dict[str, str], output_dir: str, 
                           index: int, total: int) -> Dict[str, any]:
        """处理单个页面"""
        url = page['url']
        title = page['title']
        
        # 生成输出文件名（带编号）
        output_file = self._generate_filename(title, url, output_dir, index)
        
        logger.info(f"[{index}/{total}] 处理: {title}")
        
        try:
            # 处理页面（传递页面编号）
            success = self.single_processor.process(url, output_file, index)
            
            result = {
                'url': url,
                'title': title,
                'success': success,
                'output_file': output_file if success else None,
                'index': index
            }
            
            if success:
                logger.info(f"[{index}/{total}] ✅ 成功: {title}")
            else:
                logger.error(f"[{index}/{total}] ❌ 失败: {title}")
                
            return result
            
        except Exception as e:
            logger.error(f"[{index}/{total}] ❌ 异常: {title} - {e}")
            return {
                'url': url,
                'title': title,
                'success': False,
                'error': str(e),
                'output_file': None,
                'index': index
            }
    
    def _generate_filename(self, title: str, url: str, output_dir: str, index: int = None) -> str:
        """生成输出文件名"""
        # 清理标题作为文件名
        filename = title.strip()
        
        # 移除或替换不适合文件名的字符
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        
        # 如果标题为空，从URL生成
        if not filename:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            filename = parsed.path.strip('/').replace('/', '_') or 'index'
        
        # 添加编号前缀（如果提供了index）
        if index is not None:
            filename = f"{index:02d}_{filename}"
        
        # 限制长度（考虑编号前缀）
        max_length = 50 if index is None else 47  # 为编号预留空间
        if len(filename) > max_length:
            if index is not None:
                # 保留编号前缀，截断标题部分
                prefix = f"{index:02d}_"
                title_part = filename[len(prefix):]
                if len(title_part) > max_length - len(prefix):
                    title_part = title_part[:max_length - len(prefix) - 3] + "..."
                filename = prefix + title_part
            else:
                filename = filename[:47] + "..."
        
        # 确保有.md扩展名
        if not filename.endswith('.md'):
            filename += '.md'
        
        return os.path.join(output_dir, filename)
    
    def _generate_stats(self, results: List[Dict[str, any]], output_dir: str) -> Dict[str, any]:
        """生成统计报告"""
        total = len(results)
        successful = sum(1 for r in results if r['success'])
        failed = total - successful
        
        # 计算文件大小
        total_size = 0
        for result in results:
            if result['success'] and result['output_file']:
                try:
                    size = os.path.getsize(result['output_file'])
                    total_size += size
                except:
                    pass
        
        stats = {
            'total': total,
            'successful': successful,
            'failed': failed,
            'success_rate': (successful / total * 100) if total > 0 else 0,
            'total_size_bytes': total_size,
            'total_size_mb': total_size / (1024 * 1024),
            'output_directory': output_dir,
            'results': results
        }
        
        # 保存详细报告
        self._save_report(stats, output_dir)
        
        return stats
    
    def _save_report(self, stats: Dict[str, any], output_dir: str):
        """保存爬取报告"""
        try:
            import json
            # 保存到项目根目录，不放在output目录内
            report_file = 'crawl_report.json'
            
            # 创建报告数据（移除results避免文件过大）
            report_data = stats.copy()
            
            # 只保存基本结果信息
            report_data['results'] = [
                {
                    'url': r['url'],
                    'title': r['title'],
                    'success': r['success'],
                    'output_file': r.get('output_file'),
                    'error': r.get('error')
                }
                for r in stats['results']
            ]
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"爬取报告已保存: {report_file}")
            
        except Exception as e:
            logger.error(f"保存报告失败: {e}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="文档爬虫工具 - 统一入口")
    parser.add_argument("url", help="要处理的URL")
    
    # 模式选择
    parser.add_argument("-m", "--mode", choices=['single', 'website'], 
                       default='website', help="处理模式 (默认: website)")
    
    # 输出选项
    parser.add_argument("-o", "--output", help="输出路径 (单页模式: 文件路径, 网站模式: 目录路径)")
    
    # 网站模式选项
    parser.add_argument("--max-pages", type=int, default=50, 
                       help="网站模式最大爬取页面数 (默认: 50)")
    parser.add_argument("--workers", type=int, default=5,
                       help="并发线程数 (默认: 5)")
    parser.add_argument("--no-extract-links", action="store_true",
                       help="不提取链接，只处理基础页面")
    
    # 通用选项
    parser.add_argument("-v", "--verbose", action="store_true", help="详细日志输出")
    
    args = parser.parse_args()
    
    # 设置日志级别
    if args.verbose:
        setup_logger(level="DEBUG")
    
    # 创建爬虫实例
    crawler = DocCrawler(max_workers=args.workers)
    
    try:
        if args.mode == 'single':
            # 单页模式
            if args.output:
                output_path = args.output
            else:
                # 使用域名创建默认路径
                domain_name = extract_domain_name(args.url)
                os.makedirs(f"output/{domain_name}", exist_ok=True)
                output_path = f"output/{domain_name}/single_page.md"
            success = crawler.crawl_single_page(args.url, output_path)
            
            if success:
                print(f"✅ 单页处理成功! 文件已保存到: {output_path}")
                return 0
            else:
                print("❌ 单页处理失败")
                return 1
                
        elif args.mode == 'website':
            # 网站模式
            if args.output:
                output_dir = args.output
            else:
                # 使用域名创建默认路径
                domain_name = extract_domain_name(args.url)
                output_dir = f"output/{domain_name}"
            
            print(f"🌐 开始爬取网站: {args.url}")
            print(f"📁 输出目录: {output_dir}")
            print(f"📄 最大页面数: {args.max_pages}")
            print(f"🔗 提取链接: {'否' if args.no_extract_links else '是'}")
            print(f"🧵 并发数: {args.workers}")
            print("-" * 50)
            
            stats = crawler.crawl_website(
                args.url, 
                output_dir,
                extract_links=not args.no_extract_links,
                max_pages=args.max_pages
            )
            
            # 显示结果
            print("\n" + "="*50)
            print("🎉 爬取完成!")
            print("="*50)
            print(f"📊 总页面数: {stats['total']}")
            print(f"✅ 成功: {stats['successful']}")
            print(f"❌ 失败: {stats['failed']}")
            print(f"📈 成功率: {stats['success_rate']:.1f}%")
            print(f"💾 总大小: {stats['total_size_mb']:.2f} MB")
            print(f"📁 输出目录: {stats['output_directory']}")
            print(f"📋 详细报告: crawl_report.json")
            
            return 0 if stats['successful'] > 0 else 1
            
    except KeyboardInterrupt:
        print("\n⚠️ 用户中断操作")
        return 1
    except Exception as e:
        print(f"❌ 程序异常: {e}")
        logger.error(f"程序异常: {e}")
        return 1

if __name__ == "__main__":
    exit(main())