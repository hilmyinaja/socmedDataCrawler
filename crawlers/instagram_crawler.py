from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from datetime import datetime
from crawlers.base_crawler import BaseCrawler
from config.settings import INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD, MAX_POSTS_PER_SESSION

class InstagramCrawler(BaseCrawler):
    def __init__(self):
        super().__init__("Instagram")
        self.base_url = "https://www.instagram.com"
        
    def login(self):
        """Login ke Instagram"""
        try:
            self.driver.get(f"{self.base_url}/accounts/login/")
            time.sleep(3)
            
            # Input username
            username_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.NAME, "username"))
            )
            username_input.send_keys(INSTAGRAM_USERNAME)
            
            # Input password
            password_input = self.driver.find_element(By.NAME, "password")
            password_input.send_keys(INSTAGRAM_PASSWORD)
            password_input.send_keys(Keys.RETURN)
            time.sleep(5)
            
            # Handle "Save Login Info" popup
            try:
                not_now = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Not Now')]"))
                )
                not_now.click()
            except:
                pass
            
            # Handle "Turn on Notifications" popup
            try:
                not_now = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Not Now')]"))
                )
                not_now.click()
            except:
                pass
            
            self.logger.info("Successfully logged in to Instagram")
            return True
            
        except Exception as e:
            self.logger.error(f"Login failed: {str(e)}")
            return False
            
    def search_hashtag(self, hashtag):
        """Search hashtag di Instagram"""
        try:
            if not hashtag.startswith('#'):
                hashtag = f"#{hashtag}"
            
            hashtag_clean = hashtag.replace('#', '')
            search_url = f"{self.base_url}/explore/tags/{hashtag_clean}/"
            self.driver.get(search_url)
            time.sleep(3)
            self.logger.info(f"Searching for hashtag: {hashtag}")
            
        except Exception as e:
            self.logger.error(f"Search failed: {str(e)}")
            
    def crawl_posts(self, hashtag, max_posts=MAX_POSTS_PER_SESSION):
        """Crawl Instagram posts berdasarkan hashtag"""
        self.search_hashtag(hashtag)
        
        posts_collected = 0
        scroll_attempts = 0
        max_scroll = 10
        
        # Scroll untuk load posts
        for _ in range(max_scroll):
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
        
        # Klik post pertama
        try:
            first_post = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "article div div div div a"))
            )
            first_post.click()
            time.sleep(2)
        except Exception as e:
            self.logger.error(f"Could not open first post: {str(e)}")
            return self.data
        
        while posts_collected < max_posts:
            try:
                # Extract caption/text
                try:
                    caption_elements = self.driver.find_elements(By.CSS_SELECTOR, 'h1._aacl._aacs._aacu._aacx._aad7._aade')
                    if not caption_elements:
                        caption_elements = self.driver.find_elements(By.CSS_SELECTOR, 'span._ap3a._aaco._aacu._aacx._aad7._aade')
                    caption = caption_elements[0].text if caption_elements else ""
                except:
                    caption = ""
                
                # Extract username
                try:
                    username = self.driver.find_element(By.CSS_SELECTOR, 'a._aaqy._aaqz').text
                except:
                    username = "Unknown"
                
                # Extract timestamp
                try:
                    timestamp_element = self.driver.find_element(By.CSS_SELECTOR, 'time')
                    timestamp = timestamp_element.get_attribute('datetime')
                except:
                    timestamp = datetime.now().isoformat()
                
                # Extract likes
                try:
                    likes = self.driver.find_element(By.CSS_SELECTOR, 'span._aacl._aaco._aacw._aacx._aad7._aade').text
                except:
                    likes = "0"
                
                # Simpan data
                post_data = {
                    'platform': 'Instagram',
                    'hashtag': hashtag,
                    'username': username,
                    'caption': caption,
                    'timestamp': timestamp,
                    'likes': likes,
                    'crawled_at': datetime.now().isoformat()
                }
                
                self.data.append(post_data)
                posts_collected += 1
                
                self.logger.info(f"Collected {posts_collected} posts")
                
                # Pindah ke post berikutnya
                try:
                    next_button = self.driver.find_element(By.CSS_SELECTOR, 'button._abl-')
                    next_button.click()
                    time.sleep(2)
                except:
                    self.logger.info("No more posts available")
                    break
                    
            except Exception as e:
                self.logger.error(f"Error extracting post: {str(e)}")
                break
        
        self.logger.info(f"Total posts collected: {posts_collected}")
        return self.data