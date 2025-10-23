from bs4 import BeautifulSoup, Tag
from typing import Optional, List
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ContentExtractor:
    """HTML正文内容提取器"""
    
    def __init__(self):
        # 常见的主要内容选择器，按优先级排序
        self.main_content_selectors = [
            'main',
            'article', 
            '[role="main"]',
            '.main-content',
            '.content',
            '.markdown-body',
            '.post-content',
            '.entry-content',
            '.page-content',
            '.documentation',
            '.docs-content',
            '#main-content',
            '#content'
        ]
        
        # 需要移除的元素选择器
        self.remove_selectors = [
            'nav',
            'header',
            'footer',
            'aside',
            '.sidebar',
            '.navigation',
            '.nav',
            '.breadcrumb',
            '.toc',
            '.table-of-contents',
            '.edit-page',
            '.feedback',
            '.social-share',
            '.advertisement',
            '.ads',
            '[class*="ad-"]',
            '[id*="ad-"]'
        ]
    
    def extract(self, html: str) -> Optional[str]:
        """
        从HTML中提取主要正文内容
        
        Args:
            html: HTML字符串
            
        Returns:
            提取的HTML正文，失败时返回None
        """
        try:
            soup = BeautifulSoup(html, 'lxml')
            
            # 移除不需要的元素
            self._remove_unwanted_elements(soup)
            
            # 尝试找到主要内容区域
            main_content = self._find_main_content(soup)
            
            if main_content:
                logger.info(f"成功提取主要内容，长度: {len(str(main_content))} 字符")
                return str(main_content)
            else:
                # 如果找不到特定的主要内容，返回body内容
                body = soup.find('body')
                if body:
                    logger.warning("未找到特定主要内容区域，返回body内容")
                    return str(body)
                else:
                    logger.error("未找到body标签")
                    return None
                    
        except Exception as e:
            logger.error(f"内容提取失败: {e}")
            return None
    
    def _remove_unwanted_elements(self, soup: BeautifulSoup):
        """移除不需要的元素"""
        for selector in self.remove_selectors:
            elements = soup.select(selector)
            for element in elements:
                element.decompose()
        
        # 移除script和style标签
        for tag in soup(['script', 'style', 'noscript']):
            tag.decompose()
    
    def _find_main_content(self, soup: BeautifulSoup) -> Optional[Tag]:
        """查找主要内容区域"""
        for selector in self.main_content_selectors:
            elements = soup.select(selector)
            if elements:
                # 选择第一个匹配的元素
                main_element = elements[0]
                logger.info(f"找到主要内容区域: {selector}")
                return main_element
        
        logger.warning("未找到特定的主要内容区域")
        return None
    
    def extract_title(self, html: str) -> Optional[str]:
        """
        提取页面标题
        
        Args:
            html: HTML字符串
            
        Returns:
            页面标题
        """
        try:
            soup = BeautifulSoup(html, 'lxml')
            
            # 尝试从不同地方获取标题
            title_selectors = [
                'h1',
                'title',
                '.page-title',
                '.main-title',
                '[class*="title"]'
            ]
            
            for selector in title_selectors:
                element = soup.select_one(selector)
                if element and element.get_text(strip=True):
                    title = element.get_text(strip=True)
                    logger.info(f"提取到标题: {title}")
                    return title
            
            logger.warning("未能提取到页面标题")
            return None
            
        except Exception as e:
            logger.error(f"标题提取失败: {e}")
            return None