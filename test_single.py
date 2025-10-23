#!/usr/bin/env python3
"""
单页面处理工具测试脚本
"""

import os
from single_page import SinglePageProcessor
from utils.logger import setup_logger

def test_urls():
    """测试不同类型的文档页面"""
    test_cases = [
        {
            "name": "Python官方文档",
            "url": "https://docs.python.org/3/tutorial/introduction.html",
            "output": "output/test_single/python_intro.md"
        },
        {
            "name": "GitHub文档",
            "url": "https://docs.github.com/en/get-started/quickstart/hello-world",
            "output": "output/test_single/github_hello.md"
        },
        {
            "name": "MDN文档",
            "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Introduction",
            "output": "output/test_single/mdn_js_intro.md"
        }
    ]
    
    # 设置日志
    logger = setup_logger(level="INFO")
    
    # 创建输出目录
    os.makedirs("output/test_single", exist_ok=True)
    
    processor = SinglePageProcessor()
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n{'='*50}")
        print(f"测试 {i}/{len(test_cases)}: {case['name']}")
        print(f"URL: {case['url']}")
        print(f"输出: {case['output']}")
        print('='*50)
        
        try:
            success = processor.process(case['url'], case['output'])
            if success:
                print(f"✅ {case['name']} - 测试成功")
                
                # 显示文件信息
                if os.path.exists(case['output']):
                    size = os.path.getsize(case['output'])
                    print(f"📄 文件大小: {size} 字节")
                    
                    # 显示文件前几行
                    with open(case['output'], 'r', encoding='utf-8') as f:
                        lines = f.readlines()[:10]
                        print("📄 文件内容预览:")
                        for line in lines:
                            print(f"   {line.rstrip()}")
                        if len(lines) == 10:
                            print("   ...")
            else:
                print(f"❌ {case['name']} - 测试失败")
                
        except Exception as e:
            print(f"❌ {case['name']} - 测试异常: {e}")
    
    print(f"\n{'='*50}")
    print("所有测试完成!")
    print("请查看 output/test_single/ 目录中的生成文件")

def demo_usage():
    """演示基本用法"""
    print("单页面文档处理工具使用示例:")
    print("\n1. 基本用法:")
    print("   python single_page.py https://example.com/docs/page")
    
    print("\n2. 指定输出文件:")
    print("   python single_page.py https://example.com/docs/page -o my_doc.md")
    
    print("\n3. 详细日志:")
    print("   python single_page.py https://example.com/docs/page -v")
    
    print("\n4. 编程方式使用:")
    print("""
from single_page import SinglePageProcessor

processor = SinglePageProcessor()
success = processor.process(
    "https://example.com/docs/page", 
    "output.md"
)
""")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        demo_usage()
    else:
        test_urls()