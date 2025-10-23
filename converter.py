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
        
        # 表格处理
        self.h2t.ignore_tables = False
        
        # 列表处理
        self.h2t.ul_item_mark = '-'  # 使用-作为无序列表标记
    
    def convert(self, html: str, source_url: str = "", title: str = "") -> Optional[str]:
        """
        将HTML转换为Markdown
        
        Args:
            html: HTML内容
            source_url: 源URL
            title: 页面标题
            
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
            metadata = self._create_metadata(source_url, title)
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
                cleaned_lines.append(line)
        
        # 移除开头和结尾的空行
        while cleaned_lines and cleaned_lines[0].strip() == '':
            cleaned_lines.pop(0)
        while cleaned_lines and cleaned_lines[-1].strip() == '':
            cleaned_lines.pop()
        
        return '\n'.join(cleaned_lines)
    
    def _create_metadata(self, source_url: str, title: str) -> str:
        """创建元信息头部"""
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        metadata_lines = ['---']
        
        if title:
            metadata_lines.append(f'title: "{title}"')
        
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