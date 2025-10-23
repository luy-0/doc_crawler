from bs4 import BeautifulSoup, Tag
from typing import Optional, List, Dict, Tuple
from urllib.parse import urljoin, urlparse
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
        
        # 导航区域选择器，按优先级排序
        self.navigation_selectors = [
            'nav',
            '.sidebar',
            '.navigation',
            '.nav',
            '.toc',
            '.table-of-contents',
            '.docs-nav',
            '.menu',
            '.site-nav',
            '[role="navigation"]',
            '.docs-sidebar',
            '.page-nav',
            '#navigation',
            '#sidebar',
            '#toc'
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

    def extract_navigation_links(self, html: str, base_url: str) -> List[Dict[str, str]]:
        """
        从HTML中提取导航链接
        
        Args:
            html: HTML字符串
            base_url: 基础URL，用于解析相对链接
            
        Returns:
            链接列表，每个链接包含title和url字段
        """
        try:
            soup = BeautifulSoup(html, 'lxml')
            links = []
            
            # 查找导航区域
            nav_elements = self._find_navigation_areas(soup)
            
            if not nav_elements:
                logger.warning("未找到导航区域，尝试从整个页面提取链接")
                nav_elements = [soup]
            
            for nav_element in nav_elements:
                nav_links = self._extract_links_from_element(nav_element, base_url)
                links.extend(nav_links)
            
            # 去重并过滤
            unique_links = self._deduplicate_and_filter_links(links, base_url)
            
            logger.info(f"成功提取到 {len(unique_links)} 个导航链接")
            return unique_links
            
        except Exception as e:
            logger.error(f"导航链接提取失败: {e}")
            return []
    
    def _find_navigation_areas(self, soup: BeautifulSoup) -> List[Tag]:
        """查找导航区域"""
        nav_elements = []
        
        for selector in self.navigation_selectors:
            elements = soup.select(selector)
            for element in elements:
                if element not in nav_elements:
                    nav_elements.append(element)
                    logger.debug(f"找到导航区域: {selector}")
        
        return nav_elements
    
    def _extract_links_from_element(self, element: Tag, base_url: str) -> List[Dict[str, str]]:
        """从单个元素中提取链接"""
        links = []
        
        # 查找所有链接
        for link in element.find_all('a', href=True):
            href = link.get('href', '').strip()
            text = link.get_text(strip=True)
            
            if not href or not text:
                continue
            
            # 解析为绝对URL
            absolute_url = urljoin(base_url, href)
            
            # 基本过滤
            if self._is_valid_doc_link(absolute_url, base_url):
                links.append({
                    'title': text,
                    'url': absolute_url,
                    'original_href': href
                })
        
        return links
    
    def _is_valid_doc_link(self, url: str, base_url: str) -> bool:
        """判断是否为有效的文档链接"""
        try:
            parsed_url = urlparse(url)
            parsed_base = urlparse(base_url)
            
            # 必须是同域名
            if parsed_url.netloc != parsed_base.netloc:
                return False
            
            # 排除锚点链接
            if url.startswith('#'):
                return False
            
            # 排除邮件和其他协议
            if parsed_url.scheme not in ['http', 'https']:
                return False
            
            # 排除文件下载链接
            exclude_extensions = ['.pdf', '.zip', '.tar.gz', '.exe', '.dmg', '.jpg', '.png', '.gif', '.svg']
            if any(url.lower().endswith(ext) for ext in exclude_extensions):
                return False
            
            # 排除常见的非文档路径
            exclude_paths = ['/search', '/login', '/logout', '/api/', '/admin/', '/_']
            path = parsed_url.path.lower()
            if any(exclude_path in path for exclude_path in exclude_paths):
                return False
            
            return True
            
        except Exception as e:
            logger.debug(f"URL验证异常: {url} - {e}")
            return False
    
    def _deduplicate_and_filter_links(self, links: List[Dict[str, str]], base_url: str) -> List[Dict[str, str]]:
        """去重并过滤链接"""
        seen_urls = set()
        unique_links = []
        
        for link in links:
            url = link['url']
            
            # 移除URL中的锚点部分进行去重比较
            url_without_fragment = url.split('#')[0]
            
            # 去重（基于去除锚点后的URL）
            if url_without_fragment in seen_urls:
                continue
            
            # 过滤掉自身页面
            if url_without_fragment.rstrip('/') == base_url.rstrip('/'):
                continue
            
            seen_urls.add(url_without_fragment)
            
            # 保存时使用去除锚点后的URL
            link_copy = link.copy()
            link_copy['url'] = url_without_fragment
            unique_links.append(link_copy)
        
        # 保持原有顺序，不进行排序
        return unique_links