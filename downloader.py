import requests
from typing import Optional, Dict, Any
from utils.logger import setup_logger

logger = setup_logger(__name__)

class HTMLDownloader:
    """HTML页面下载器"""
    
    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def download(self, url: str) -> Optional[str]:
        """
        下载指定URL的HTML内容
        
        Args:
            url: 要下载的URL
            
        Returns:
            HTML内容字符串，失败时返回None
        """
        try:
            logger.info(f"下载页面: {url}")
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            # 尝试获取编码
            if response.encoding == 'ISO-8859-1' and 'charset' not in response.headers.get('content-type', ''):
                response.encoding = response.apparent_encoding
            
            logger.info(f"下载成功，内容长度: {len(response.text)} 字符")
            return response.text
            
        except requests.exceptions.RequestException as e:
            logger.error(f"下载失败 {url}: {e}")
            return None
        except Exception as e:
            logger.error(f"未知错误 {url}: {e}")
            return None
    
    def close(self):
        """关闭会话"""
        self.session.close()