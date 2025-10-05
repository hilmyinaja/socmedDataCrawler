from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from datetime import datetime
from crawlers.base_crawler import BaseCrawler
from config.settings import MAX_POSTS_PER_SESSION

class TikTokCrawler(BaseCrawler):
    def __init__(self):
        super().__init__("TikTok")
        self.base_url = "https://www.tiktok.com"
        
    def search_keyword(self, keyword):
        """Search keyword di TikTok"""
        try:
            search_url = f"{self.base_url}/search?q={keyword}"
            self.driver.get(search_url)
            time.sleep(5)  # Wait untuk page load
            self.logger.info(f"Searching for keyword: {keyword}")
            
        except Exception as e:
            self.logger.error(f"Search failed: {str(e)}")
            
    def crawl_videos(self, keyword, max_videos=MAX_POSTS_PER_SESSION):
        """Crawl TikTok videos berdasarkan keyword - IMPROVED VERSION"""
        self.search_keyword(keyword)
        
        videos_collected = 0
        scroll_attempts = 0
        max_scroll = 10
        
        # Scroll dulu untuk load konten
        self.logger.info("Scrolling to load content...")
        for i in range(5):
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            self.logger.info(f"Scroll {i+1}/5")
        
        # List semua selector yang mungkin berhasil
        selectors_to_try = [
            'div[data-e2e="search_video-item"]',
            'div[data-e2e="search-card-item"]',
            'div.tiktok-x6y88p-DivItemContainerV2',
            'div[class*="DivItemContainer"]',
            'div[class*="video-feed-item"]',
            'div[class*="Card"]',
        ]
        
        # Coba setiap selector
        video_containers = []
        successful_selector = None
        
        self.logger.info("Looking for video elements...")
        for selector in selectors_to_try:
            try:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if elements and len(elements) > 0:
                    video_containers = elements
                    successful_selector = selector
                    self.logger.info(f"✓ Found {len(elements)} elements with selector: {selector}")
                    break
            except Exception as e:
                self.logger.debug(f"Selector {selector} failed: {str(e)}")
                continue
        
        # Jika tidak ada container ditemukan, gunakan metode alternatif
        if not video_containers:
            self.logger.warning("No video containers found with standard selectors")
            self.logger.info("Trying alternative extraction method...")
            
            try:
                # Ambil semua text dari body
                body = self.driver.find_element(By.TAG_NAME, 'body')
                page_text = body.text
                
                # Split by lines dan filter
                lines = [line.strip() for line in page_text.split('\n') if line.strip()]
                
                processed_lines = set()
                for line in lines:
                    # Filter: panjang reasonable, belum diproses, ada keyword
                    if (20 < len(line) < 500 and 
                        line not in processed_lines and
                        videos_collected < max_videos):
                        
                        video_data = {
                            'platform': 'TikTok',
                            'keyword': keyword,
                            'author': 'Unknown',
                            'caption': line,
                            'video_url': '',
                            'views': '0',
                            'likes': '0',
                            'crawled_at': datetime.now().isoformat()
                        }
                        
                        self.data.append(video_data)
                        processed_lines.add(line)
                        videos_collected += 1
                        
                        self.logger.info(f"Collected item {videos_collected}: {line[:60]}...")
                
                self.logger.info(f"Total collected with alternative method: {videos_collected}")
                return self.data
                
            except Exception as e:
                self.logger.error(f"Alternative extraction failed: {str(e)}")
                return self.data
        
        # Ekstraksi data dari containers yang ditemukan
        self.logger.info(f"Extracting data from {len(video_containers)} containers...")
        
        for idx, container in enumerate(video_containers):
            if videos_collected >= max_videos:
                break
                
            try:
                # Ambil text dari container
                text = container.text
                
                if not text or len(text) < 10:
                    continue
                
                # Extract video URL jika ada
                try:
                    video_link = container.find_element(By.CSS_SELECTOR, 'a').get_attribute('href')
                except:
                    video_link = ''
                
                # Extract author
                try:
                    # Coba beberapa selector untuk author
                    author_selectors = [
                        'p[data-e2e="search-card-user-unique-id"]',
                        'a[href*="/@"]',
                        'span[class*="author"]'
                    ]
                    author = 'Unknown'
                    for auth_sel in author_selectors:
                        try:
                            author_elem = container.find_element(By.CSS_SELECTOR, auth_sel)
                            if author_elem.text:
                                author = author_elem.text
                                break
                        except:
                            continue
                except:
                    author = 'Unknown'
                
                # Extract caption/description
                try:
                    caption_selectors = [
                        'div[data-e2e="search-card-desc"]',
                        'div[class*="video-meta"]',
                        'h1',
                        'div[class*="desc"]'
                    ]
                    caption = text  # Default ke semua text
                    for cap_sel in caption_selectors:
                        try:
                            caption_elem = container.find_element(By.CSS_SELECTOR, cap_sel)
                            if caption_elem.text:
                                caption = caption_elem.text
                                break
                        except:
                            continue
                except:
                    caption = text[:200]  # Ambil 200 karakter pertama
                
                # Extract stats
                try:
                    stats = container.find_elements(By.CSS_SELECTOR, 'strong')
                    views = stats[0].text if len(stats) > 0 else '0'
                    likes = stats[1].text if len(stats) > 1 else '0'
                except:
                    views = '0'
                    likes = '0'
                
                # Simpan data
                video_data = {
                    'platform': 'TikTok',
                    'keyword': keyword,
                    'author': author,
                    'caption': caption,
                    'video_url': video_link,
                    'views': views,
                    'likes': likes,
                    'crawled_at': datetime.now().isoformat()
                }
                
                self.data.append(video_data)
                videos_collected += 1
                
                self.logger.info(f"✓ Video {videos_collected}: {author} - {caption[:50]}...")
                
            except Exception as e:
                self.logger.warning(f"Error extracting video {idx}: {str(e)}")
                continue
        
        self.logger.info(f"Total videos collected: {videos_collected}")
        return self.data