#!/usr/bin/env python3
"""
统一文档爬虫工具测试脚本
"""

import os
import json
import shutil
from doc_crawler import DocCrawler
from utils.logger import setup_logger

def test_single_mode():
    """测试单页模式"""
    print("\n" + "="*60)
    print("🧪 测试单页模式")
    print("="*60)
    
    # 创建测试输出目录
    test_dir = "output/test_single_mode"
    os.makedirs(test_dir, exist_ok=True)
    
    crawler = DocCrawler()
    
    test_cases = [
        {
            "name": "Python官方文档单页",
            "url": "https://docs.python.org/3/tutorial/introduction.html",
            "output": f"{test_dir}/python_intro.md"
        },
        {
            "name": "GitHub文档单页",
            "url": "https://docs.github.com/en/get-started/quickstart/hello-world",
            "output": f"{test_dir}/github_hello.md"
        }
    ]
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n{i}. 测试: {case['name']}")
        print(f"   URL: {case['url']}")
        
        try:
            success = crawler.crawl_single_page(case['url'], case['output'])
            
            if success and os.path.exists(case['output']):
                size = os.path.getsize(case['output'])
                print(f"   ✅ 成功: 文件大小 {size} 字节")
            else:
                print(f"   ❌ 失败")
                
        except Exception as e:
            print(f"   ❌ 异常: {e}")

def test_website_mode():
    """测试网站模式"""
    print("\n" + "="*60)
    print("🧪 测试网站模式")
    print("="*60)
    
    # 创建测试输出目录
    test_dir = "output/test_website_mode"
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    os.makedirs(test_dir, exist_ok=True)
    
    crawler = DocCrawler(max_workers=3)  # 减少并发数以免给服务器太大压力
    
    test_cases = [
        {
            "name": "Python教程首页",
            "url": "https://docs.python.org/3/tutorial/",
            "max_pages": 5,
            "output_dir": f"{test_dir}/python_tutorial"
        },
        {
            "name": "GitHub快速开始",
            "url": "https://docs.github.com/en/get-started",
            "max_pages": 3,
            "output_dir": f"{test_dir}/github_started"
        }
    ]
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n{i}. 测试: {case['name']}")
        print(f"   URL: {case['url']}")
        print(f"   最大页面数: {case['max_pages']}")
        
        try:
            stats = crawler.crawl_website(
                case['url'], 
                case['output_dir'],
                max_pages=case['max_pages']
            )
            
            print(f"   📊 结果:")
            print(f"   - 总页面: {stats['total']}")
            print(f"   - 成功: {stats['successful']}")
            print(f"   - 失败: {stats['failed']}")
            print(f"   - 成功率: {stats['success_rate']:.1f}%")
            print(f"   - 总大小: {stats['total_size_mb']:.2f} MB")
            
            if stats['successful'] > 0:
                print(f"   ✅ 网站爬取成功")
            else:
                print(f"   ❌ 网站爬取失败")
                
        except Exception as e:
            print(f"   ❌ 异常: {e}")

def test_link_extraction():
    """测试链接提取功能"""
    print("\n" + "="*60)
    print("🧪 测试链接提取功能")
    print("="*60)
    
    crawler = DocCrawler()
    
    test_urls = [
        "https://docs.python.org/3/tutorial/",
        "https://docs.github.com/en/get-started"
    ]
    
    for i, url in enumerate(test_urls, 1):
        print(f"\n{i}. 测试URL: {url}")
        
        try:
            links = crawler.link_extractor.extract_links(url)
            print(f"   📋 找到 {len(links)} 个链接")
            
            if links:
                print(f"   📄 前3个链接:")
                for j, link in enumerate(links[:3], 1):
                    title = link['title'][:40] + "..." if len(link['title']) > 40 else link['title']
                    print(f"      {j}. {title}")
                    print(f"         {link['url']}")
                print("   ✅ 链接提取成功")
            else:
                print("   ⚠️  未找到链接")
                
        except Exception as e:
            print(f"   ❌ 异常: {e}")

def test_error_handling():
    """测试错误处理"""
    print("\n" + "="*60)
    print("🧪 测试错误处理")
    print("="*60)
    
    crawler = DocCrawler()
    
    error_cases = [
        {
            "name": "无效URL",
            "url": "not-a-valid-url",
            "mode": "single"
        },
        {
            "name": "不存在的网站",
            "url": "https://this-site-does-not-exist-12345.com",
            "mode": "single"
        }
    ]
    
    for i, case in enumerate(error_cases, 1):
        print(f"\n{i}. 测试: {case['name']}")
        print(f"   URL: {case['url']}")
        
        try:
            if case['mode'] == 'single':
                success = crawler.crawl_single_page(case['url'], f"output/test_error_{i}.md")
                if not success:
                    print(f"   ✅ 正确处理错误: 返回失败状态")
                else:
                    print(f"   ⚠️  意外成功")
            
        except Exception as e:
            print(f"   ✅ 正确捕获异常: {type(e).__name__}")

def demo_usage():
    """演示使用方法"""
    print("统一文档爬虫工具使用示例:")
    print("\n📄 单页模式:")
    print("   python doc_crawler.py https://docs.python.org/3/tutorial/introduction.html")
    print("   python doc_crawler.py https://docs.python.org/3/tutorial/introduction.html -o my_doc.md")
    
    print("\n🌐 网站模式:")
    print("   python doc_crawler.py https://docs.python.org/3/tutorial/ -m website")
    print("   python doc_crawler.py https://docs.python.org/3/tutorial/ -m website -o my_docs")
    print("   python doc_crawler.py https://docs.python.org/3/tutorial/ -m website --max-pages 10")
    print("   python doc_crawler.py https://docs.python.org/3/tutorial/ -m website --workers 3")
    
    print("\n🔧 高级选项:")
    print("   python doc_crawler.py https://example.com -m website -v --no-extract-links")
    
    print("\n📊 查看爬取报告:")
    print("   # 爬取完成后查看 docs/crawl_report.json")

def run_all_tests():
    """运行所有测试"""
    print("🧪 开始运行统一文档爬虫工具测试套件")
    print("="*80)
    
    # 设置日志
    setup_logger(level="INFO")
    
    # 创建主测试目录
    os.makedirs("output", exist_ok=True)
    
    try:
        # 运行各项测试
        test_single_mode()
        test_website_mode()
        test_link_extraction()
        test_error_handling()
        
        print("\n" + "="*80)
        print("🎉 所有测试完成!")
        print("📁 测试输出文件在: output/ 目录")
        print("💡 运行 'python test_doc_crawler.py demo' 查看使用示例")
        
    except KeyboardInterrupt:
        print("\n⚠️ 用户中断测试")
    except Exception as e:
        print(f"\n❌ 测试过程异常: {e}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "demo":
            demo_usage()
        elif sys.argv[1] == "single":
            test_single_mode()
        elif sys.argv[1] == "website":
            test_website_mode()
        elif sys.argv[1] == "links":
            test_link_extraction()
        elif sys.argv[1] == "error":
            test_error_handling()
        else:
            print("用法: python test_doc_crawler.py [demo|single|website|links|error]")
            print("  无参数: 运行完整测试套件")
    else:
        run_all_tests()