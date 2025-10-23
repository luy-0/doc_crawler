#!/usr/bin/env python3
"""
链接提取工具测试脚本
"""

import os
import json
from link_extractor import LinkExtractor
from utils.logger import setup_logger

def test_documentation_sites():
    """测试不同类型的文档网站"""
    test_cases = [
        {
            "name": "Python官方文档教程",
            "url": "https://docs.python.org/3/tutorial/",
            "expected_min_links": 5,
            "description": "Python官方教程主页，应该包含多个章节链接"
        },
        {
            "name": "Python官方文档单页",
            "url": "https://docs.python.org/3/tutorial/introduction.html",
            "expected_min_links": 3,
            "description": "Python教程单页，应该包含导航链接"
        },
        {
            "name": "GitHub文档",
            "url": "https://docs.github.com/en/get-started",
            "expected_min_links": 5,
            "description": "GitHub文档起始页面"
        },
        {
            "name": "MDN JavaScript指南",
            "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide",
            "expected_min_links": 10,
            "description": "MDN JavaScript指南主页"
        },
        {
            "name": "Vue.js文档",
            "url": "https://vuejs.org/guide/",
            "expected_min_links": 5,
            "description": "Vue.js官方文档指南"
        }
    ]
    
    # 设置日志
    logger = setup_logger(level="INFO")
    
    # 创建输出目录
    os.makedirs("output/test_links", exist_ok=True)
    
    extractor = LinkExtractor()
    results = []
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"测试 {i}/{len(test_cases)}: {case['name']}")
        print(f"URL: {case['url']}")
        print(f"描述: {case['description']}")
        print('='*60)
        
        try:
            # 提取链接
            links = extractor.extract_links(case['url'])
            
            # 生成测试结果
            result = {
                'test_case': case['name'],
                'url': case['url'],
                'total_links': len(links),
                'expected_min': case['expected_min_links'],
                'success': len(links) >= case['expected_min_links'],
                'links': links[:10]  # 只保存前10个链接作为样本
            }
            results.append(result)
            
            # 显示结果
            if result['success']:
                print(f"✅ 测试成功: 找到 {len(links)} 个链接 (期望至少 {case['expected_min_links']} 个)")
            else:
                print(f"⚠️  测试警告: 只找到 {len(links)} 个链接 (期望至少 {case['expected_min_links']} 个)")
            
            # 显示部分链接样本
            if links:
                print(f"\n📋 链接样本 (前5个):")
                for j, link in enumerate(links[:5], 1):
                    title = link['title'][:50] + "..." if len(link['title']) > 50 else link['title']
                    print(f"  {j}. {title}")
                
                # 保存详细结果到文件
                output_file = f"output/test_links/{case['name'].replace(' ', '_').lower()}_links.json"
                extractor.save_links(links, output_file, 'json')
                print(f"📄 详细结果已保存到: {output_file}")
            else:
                print("❌ 未找到任何链接")
                
        except Exception as e:
            print(f"❌ 测试异常: {e}")
            result = {
                'test_case': case['name'],
                'url': case['url'],
                'total_links': 0,
                'expected_min': case['expected_min_links'],
                'success': False,
                'error': str(e),
                'links': []
            }
            results.append(result)
    
    # 生成测试总结
    print(f"\n{'='*60}")
    print("测试总结")
    print('='*60)
    
    successful_tests = sum(1 for r in results if r['success'])
    total_tests = len(results)
    total_links = sum(r['total_links'] for r in results)
    
    print(f"总测试数: {total_tests}")
    print(f"成功测试: {successful_tests}")
    print(f"成功率: {successful_tests/total_tests*100:.1f}%")
    print(f"总链接数: {total_links}")
    print(f"平均每个网站链接数: {total_links/total_tests:.1f}")
    
    # 保存测试总结
    summary_file = "output/test_links/test_summary.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump({
            'summary': {
                'total_tests': total_tests,
                'successful_tests': successful_tests,
                'success_rate': successful_tests/total_tests*100,
                'total_links': total_links,
                'average_links_per_site': total_links/total_tests
            },
            'results': results
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n📊 完整测试报告已保存到: {summary_file}")
    print(f"📁 测试输出文件在: output/test_links/ 目录")

def test_error_handling():
    """测试错误处理"""
    print(f"\n{'='*60}")
    print("错误处理测试")
    print('='*60)
    
    extractor = LinkExtractor()
    
    error_test_cases = [
        {
            "name": "无效URL",
            "url": "not-a-valid-url",
            "expected": "应该返回空列表"
        },
        {
            "name": "不存在的域名",
            "url": "https://this-domain-does-not-exist-12345.com",
            "expected": "应该返回空列表"
        },
        {
            "name": "404页面",
            "url": "https://httpbin.org/status/404",
            "expected": "应该返回空列表"
        }
    ]
    
    for i, case in enumerate(error_test_cases, 1):
        print(f"\n{i}. {case['name']}: {case['url']}")
        try:
            links = extractor.extract_links(case['url'])
            if len(links) == 0:
                print(f"   ✅ 正确处理: {case['expected']}")
            else:
                print(f"   ⚠️  意外结果: 找到 {len(links)} 个链接")
        except Exception as e:
            print(f"   ⚠️  异常: {e}")

def demo_usage():
    """演示基本用法"""
    print("文档链接提取工具使用示例:")
    print("\n1. 基本用法:")
    print("   python link_extractor.py https://docs.python.org/3/tutorial/")
    
    print("\n2. 保存为JSON文件:")
    print("   python link_extractor.py https://docs.python.org/3/tutorial/ -o links.json")
    
    print("\n3. 保存为文本文件:")
    print("   python link_extractor.py https://docs.python.org/3/tutorial/ -o links.txt -f txt")
    
    print("\n4. 详细日志模式:")
    print("   python link_extractor.py https://docs.python.org/3/tutorial/ -v")
    
    print("\n5. 编程方式使用:")
    print("""
from link_extractor import LinkExtractor

extractor = LinkExtractor()
links = extractor.extract_links("https://docs.python.org/3/tutorial/")
extractor.print_links(links)
""")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "demo":
            demo_usage()
        elif sys.argv[1] == "error":
            test_error_handling()
        else:
            print("用法: python test_link_extractor.py [demo|error]")
            print("  无参数: 运行完整测试")
            print("  demo: 显示用法示例")
            print("  error: 运行错误处理测试")
    else:
        test_documentation_sites()
        test_error_handling()