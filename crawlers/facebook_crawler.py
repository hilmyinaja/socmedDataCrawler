from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from datetime import datetime
from crawlers.base_crawler import BaseCrawler
from config.settings import FACEBOOK_EMAIL, FACEBOOK_PASSWORD, MAX_POSTS_PER_SESSION

class FacebookCrawler(BaseCrawler):
    def __init__(self):
        super().__init__("Facebook")
        self.base_url = "https://www.facebook.com"
        
    def login(self):
        """Login ke Facebook"""
        try:
            self.driver.get(f"{self.base_url}/login")
            time.sleep(2)
            
            # Input email
            email_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "email"))
            )
            email_input.send_keys(FACEBOOK_EMAIL)
            
            # Input password
            password_input = self.driver.find_element(By.ID, "pass")
            password_input.send_keys(FACEBOOK_PASSWORD)
            password_input.send_keys(Keys.RETURN)
            time.sleep(90)
            
            self.logger.info("Successfully logged in to Facebook")
            return True
            
        except Exception as e:
            self.logger.error(f"Login failed: {str(e)}")
            return False
            
    def search_keyword(self, keyword):
        """Search keyword di Facebook"""
        try:
            search_url = f"{self.base_url}/search/posts?q={keyword}"
            self.driver.get(search_url)
            time.sleep(5)
            self.logger.info(f"Searching for keyword: {keyword}")
            
        except Exception as e:
            self.logger.error(f"Search failed: {str(e)}")
            
    def crawl_posts(self, keyword, max_posts=MAX_POSTS_PER_SESSION):
        """Crawl Facebook posts berdasarkan keyword"""
        self.search_keyword(keyword)
        
        posts_collected = 0
        scroll_attempts = 0
        max_scroll = 15
        
        while posts_collected < max_posts and scroll_attempts < max_scroll:
            try:
                # Scroll untuk load konten
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(3)
                
                # Temukan semua posts
                posts = self.driver.find_elements(By.CSS_SELECTOR, 'div[role="article"]')
                
                for post in posts[posts_collected:]:
                    try:
                        # Extract post text
                        try:
                            post_text_elements = post.find_elements(By.CSS_SELECTOR, 'div[dir="auto"]')
                            post_text = " ".join([elem.text for elem in post_text_elements if elem.text])
                        except:
                            post_text = ""
                        
                        if not post_text or len(post_text) < 10:
                            continue
                        
                        # Extract author name
                        try:
                            author = post.find_element(By.CSS_SELECTOR, 'a[role="link"]').text
                        except:
                            author = "Unknown"
                        
                        # Extract timestamp (approximate)
                        try:
                            timestamp_element = post.find_element(By.CSS_SELECTOR, 'abbr')
                            timestamp = timestamp_element.get_attribute('title')
                            if not timestamp:
                                timestamp = datetime.now().isoformat()
                        except:
                            timestamp = datetime.now().isoformat()
                        
                        # Simpan data
                        post_data = {
                            'platform': 'Facebook',
                            'keyword': keyword,
                            'author': author,
                            'text': post_text,
                            'timestamp': timestamp,
                            'crawled_at': datetime.now().isoformat()
                        }
                        
                        # Cek duplikasi
                        if not any(d['text'] == post_text for d in self.data):
                            self.data.append(post_data)
                            posts_collected += 1
                            
                        if posts_collected >= max_posts:
                            break
                            
                    except Exception as e:
                        self.logger.warning(f"Error extracting post: {str(e)}")
                        continue
                
                scroll_attempts += 1
                self.logger.info(f"Collected {posts_collected} posts so far...")
                
            except Exception as e:
                self.logger.error(f"Error during crawling: {str(e)}")
                break
        
        self.logger.info(f"Total posts collected: {posts_collected}")
        return self.data