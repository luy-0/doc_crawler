import html2text
from datetime import datetime
from typing import Optional
from utils.logger import setup_logger

logger = setup_logger(__name__)

class MarkdownConverter:
    """HTML到Markdown转换器"""
    
    def __init__(self):
        self.h2t = html2text.HTML2Text()
        self._configure_html2text()
    
    def _configure_html2text(self):
        """配置html2text转换器"""
        # 基本设置
        self.h2t.ignore_links = False
        self.h2t.ignore_images = False
        self.h2t.ignore_emphasis = False
        self.h2t.body_width = 0  # 不自动换行
        self.h2t.unicode_snob = True  # 使用Unicode字符
        
        # 代码块处理
        self.h2t.protect_links = True
        self.h2t.wrap_links = False
        self.h2t.wrap_list_items = False
        
        # 表格处理
        self.h2t.ignore_tables = False
        self.h2t.pad_tables = True  # 表格填充
        self.h2t.default_image_alt = ''  # 默认图片alt文本
        
        # 列表处理
        self.h2t.ul_item_mark = '-'  # 使用-作为无序列表标记
        
        # 跳过某些元素
        self.h2t.skip_internal_links = False
        self.h2t.inline_links = False  # 使用引用样式链接
        
        # 代码相关设置
        self.h2t.decode_errors = 'ignore'
    
    def convert(self, html: str, source_url: str = "", title: str = "", page_index: int = None) -> Optional[str]:
        """
        将HTML转换为Markdown
        
        Args:
            html: HTML内容
            source_url: 源URL
            title: 页面标题
            page_index: 页面编号（用于添加到标题前）
            
        Returns:
            Markdown内容，失败时返回None
        """
        try:
            logger.info("开始转换HTML到Markdown")
            
            # 转换HTML到Markdown
            markdown_content = self.h2t.handle(html)
            
            # 清理内容
            markdown_content = self._clean_markdown(markdown_content)
            
            # 添加元信息头部
            metadata = self._create_metadata(source_url, title, page_index)
            final_content = metadata + markdown_content
            
            logger.info(f"转换完成，Markdown长度: {len(final_content)} 字符")
            return final_content
            
        except Exception as e:
            logger.error(f"Markdown转换失败: {e}")
            return None
    
    def _clean_markdown(self, content: str) -> str:
        """清理Markdown内容"""
        lines = content.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # 移除过多的空行
            if line.strip() == '':
                if not cleaned_lines or cleaned_lines[-1].strip() != '':
                    cleaned_lines.append('')
            else:
                # 清理标题行
                line = self._clean_heading_line(line)
                cleaned_lines.append(line)
        
        # 移除开头和结尾的空行
        while cleaned_lines and cleaned_lines[0].strip() == '':
            cleaned_lines.pop(0)
        while cleaned_lines and cleaned_lines[-1].strip() == '':
            cleaned_lines.pop()
        
        # 转换为字符串进行处理
        content = '\n'.join(cleaned_lines)
        
        # 修复表格格式
        content = self._fix_tables(content)
        
        # 修复代码块
        content = self._fix_code_blocks(content)
        
        # 修复数学公式中的反斜杠
        content = self._fix_math_formulas(content)
        
        return content
    
    def _clean_heading_line(self, line: str) -> str:
        """清理标题行格式"""
        # 检查是否为标题行
        stripped = line.strip()
        if stripped.startswith('#'):
            # 移除标题末尾的 ¶ 符号
            if stripped.endswith('¶'):
                stripped = stripped[:-1].strip()
            
            # 修复被转义的点号
            stripped = stripped.replace('\\.', '.')
            
            # 确保 # 和标题之间有且仅有一个空格
            parts = stripped.split(' ', 1)
            if len(parts) == 2:
                hash_part = parts[0]  # #, ##, ###, etc.
                title_part = parts[1].strip()
                if title_part:
                    return f"{hash_part} {title_part}"
            
            return stripped
        
        return line
    
    def _fix_math_formulas(self, content: str) -> str:
        """修复数学公式中的反斜杠问题"""
        import re
        
        # 修复行内公式中的反斜杠
        def fix_inline_math(match):
            formula = match.group(1)
            # 恢复常见的LaTeX命令
            formula = re.sub(r'\\([a-zA-Z]+)', r'\\\\\1', formula)
            return f"${formula}$"
        
        # 修复块级公式中的反斜杠
        def fix_block_math(match):
            formula = match.group(1)
            # 恢复常见的LaTeX命令
            formula = re.sub(r'\\([a-zA-Z]+)', r'\\\\\1', formula)
            return f"$${formula}$$"
        
        # 处理行内公式 $...$
        content = re.sub(r'\$([^$]+)\$', fix_inline_math, content)
        
        # 处理块级公式 $$...$$
        content = re.sub(r'\$\$([^$]+?)\$\$', fix_block_math, content, flags=re.DOTALL)
        
        return content
    
    def _fix_tables(self, content: str) -> str:
        """修复表格格式问题"""
        import re
        
        lines = content.split('\n')
        fixed_lines = []
        in_table = False
        
        i = 0
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            
            # 跳过代码块中的表格
            if stripped.startswith('```'):
                fixed_lines.append(line)
                i += 1
                # 跳过整个代码块
                while i < len(lines) and not lines[i].strip().startswith('```'):
                    fixed_lines.append(lines[i])
                    i += 1
                if i < len(lines):
                    fixed_lines.append(lines[i])  # 结束的```
                i += 1
                in_table = False
                continue
            
            # 检测表格行（包含多个|分隔的内容）
            if '|' in stripped and len(stripped.split('|')) >= 3:
                # 检查是否是错误格式的行（比如`| xxx | xxx |`这种）
                if stripped.startswith('`') and stripped.endswith('`'):
                    # 移除反引号
                    stripped = stripped[1:-1].strip()
                
                # 清理表格行
                parts = [part.strip() for part in stripped.split('|')]
                # 移除首尾的空元素
                while parts and not parts[0]:
                    parts.pop(0)
                while parts and not parts[-1]:
                    parts.pop()
                
                if parts and len(parts) >= 2:
                    # 检查是否是分隔符行
                    is_separator = all('-' in part for part in parts if part.strip())
                    
                    if is_separator:
                        # 格式化分隔符行
                        separator = '| ' + ' | '.join(['---'] * len(parts)) + ' |'
                        fixed_lines.append(separator)
                        in_table = True
                    else:
                        # 重新构建表格行
                        table_line = '| ' + ' | '.join(parts) + ' |'
                        fixed_lines.append(table_line)
                        
                        # 如果这是表格的第一行，添加分隔符
                        if not in_table:
                            # 检查下一行是否已经是分隔符
                            next_line = lines[i + 1] if i + 1 < len(lines) else ""
                            next_stripped = next_line.strip()
                            
                            # 移除下一行可能的反引号
                            if next_stripped.startswith('`') and next_stripped.endswith('`'):
                                next_stripped = next_stripped[1:-1].strip()
                            
                            has_separator = ('|' in next_stripped and 
                                           len(next_stripped.split('|')) >= 3 and
                                           '-' in next_stripped)
                            
                            if not has_separator:
                                # 生成分隔符行
                                separator = '| ' + ' | '.join(['---'] * len(parts)) + ' |'
                                fixed_lines.append(separator)
                            in_table = True
                else:
                    fixed_lines.append(line)
                    in_table = False
            else:
                # 非表格行
                if stripped and not stripped.startswith('|'):
                    in_table = False
                fixed_lines.append(line)
            
            i += 1
        
        return '\n'.join(fixed_lines)
    
    def _fix_code_blocks(self, content: str) -> str:
        """修复代码块格式问题"""
        import re
        
        lines = content.split('\n')
        fixed_lines = []
        i = 0
        
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            
            # 跳过已经在代码块中的内容
            if stripped.startswith('```'):
                fixed_lines.append(line)
                i += 1
                # 找到代码块结束
                while i < len(lines):
                    fixed_lines.append(lines[i])
                    if lines[i].strip().startswith('```'):
                        break
                    i += 1
                i += 1
                continue
            
            # 检测明显的Python代码行
            if self._is_python_code_line(stripped):
                # 查找连续的Python代码行
                code_block = []
                j = i
                while j < len(lines):
                    line_content = lines[j].strip()
                    if (self._is_python_code_line(line_content) or 
                        line_content == '' or 
                        line_content.startswith(' ') and line_content.strip()):
                        code_block.append(lines[j])
                        j += 1
                    else:
                        break
                
                # 如果有代码行，用代码块包装
                if code_block:
                    # 移除尾部的空行
                    while code_block and code_block[-1].strip() == '':
                        code_block.pop()
                    
                    if code_block:
                        fixed_lines.append('```python')
                        fixed_lines.extend(code_block)
                        fixed_lines.append('```')
                    i = j
                else:
                    fixed_lines.append(line)
                    i += 1
            else:
                fixed_lines.append(line)
                i += 1
        
        return '\n'.join(fixed_lines)
    
    def _is_python_code_line(self, line: str) -> bool:
        """判断是否是Python代码行"""
        import re
        
        if not line:
            return False
        
        # 明显的Python代码特征
        python_patterns = [
            r'^\s*resp\s*=',  # 赋值语句
            r'^\s*print\s*\(',  # print函数
            r'^\s*client\.',  # 客户端调用
            r'^\s*\w+\s*\(',  # 函数调用
            r'^\s*import\s+',  # import语句
            r'^\s*from\s+',   # from语句
            r'^\s*def\s+',    # 函数定义
            r'^\s*class\s+',  # 类定义
            r'^\s*if\s+',     # if语句
            r'^\s*for\s+',    # for循环
            r'^\s*while\s+',  # while循环
            r'^\s*return\s+', # return语句
            r'^\s*try\s*:',   # try语句
            r'^\s*except\s+', # except语句
        ]
        
        for pattern in python_patterns:
            if re.match(pattern, line):
                return True
        
        return False
    
    def _looks_like_code(self, line: str) -> bool:
        """判断一行是否看起来像代码"""
        if not line:
            return False
            
        # 典型的代码特征
        code_indicators = [
            '(',  # 函数调用
            '{',  # 代码块
            '}',
            '=',  # 赋值
            ';',  # 语句结束
            'def ',  # Python函数
            'function',  # JavaScript函数
            'class ',  # 类定义
            'import ',  # 导入语句
            'from ',
            'return ',
            'if ',
            'for ',
            'while ',
            'const ',
            'let ',
            'var ',
            '::',  # C++/Rust
            '->',  # 箭头函数
            '=>',
        ]
        
        # 检查是否包含代码特征
        line_lower = line.lower()
        for indicator in code_indicators:
            if indicator in line_lower:
                return True
        
        # 检查是否主要由字母数字和编程符号组成
        programming_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789(){}[]<>=+-*/.,:;_"\'`|&!@#$%^')
        if len(line) > 3:
            programming_ratio = sum(1 for c in line if c in programming_chars) / len(line)
            if programming_ratio > 0.8:
                return True
        
        return False
    
    def _detect_code_language(self, code_block: str) -> str:
        """检测代码块的编程语言"""
        code_lower = code_block.lower()
        
        # Python特征
        if any(keyword in code_lower for keyword in ['def ', 'import ', 'from ', 'print(', 'class ', '__init__']):
            return 'python'
        
        # JavaScript/TypeScript特征
        if any(keyword in code_lower for keyword in ['function', 'const ', 'let ', 'var ', '=>', 'console.log']):
            return 'javascript'
        
        # JSON特征
        if code_block.strip().startswith('{') and code_block.strip().endswith('}'):
            try:
                import json
                json.loads(code_block)
                return 'json'
            except:
                pass
        
        # HTML特征
        if '<' in code_block and '>' in code_block:
            return 'html'
        
        # CSS特征
        if '{' in code_block and '}' in code_block and ':' in code_block:
            return 'css'
        
        # Shell/Bash特征
        if any(keyword in code_lower for keyword in ['#!/bin/', 'curl ', 'wget ', 'echo ', 'export ']):
            return 'bash'
        
        return ''  # 未知语言
    
    def _create_metadata(self, source_url: str, title: str, page_index: int = None) -> str:
        """创建元信息头部"""
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        metadata_lines = ['---']
        
        if title:
            # 如果有页面编号，添加到标题前
            if page_index is not None:
                title_with_number = f"{page_index:02d}. {title}"
            else:
                title_with_number = title
            metadata_lines.append(f'title: "{title_with_number}"')
        
        if source_url:
            metadata_lines.append(f'source: {source_url}')
        
        metadata_lines.append(f'downloaded: {current_time}')
        metadata_lines.append('---')
        metadata_lines.append('')  # 空行分隔
        
        return '\n'.join(metadata_lines)
    
    def save_to_file(self, markdown_content: str, file_path: str) -> bool:
        """
        保存Markdown内容到文件
        
        Args:
            markdown_content: Markdown内容
            file_path: 保存路径
            
        Returns:
            保存是否成功
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            logger.info(f"Markdown文件已保存: {file_path}")
            return True
        except Exception as e:
            logger.error(f"文件保存失败 {file_path}: {e}")
            return False