from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from datetime import datetime
from crawlers.base_crawler import BaseCrawler
from config.settings import TWITTER_USERNAME, TWITTER_PASSWORD, MAX_POSTS_PER_SESSION


class TwitterCrawler(BaseCrawler):
    def __init__(self):
        super().__init__("Twitter")
        self.base_url = "https://twitter.com"

    def login(self):
        """Login ke Twitter"""
        try:
            self.driver.get(f"{self.base_url}/login")
            time.sleep(3)

            # Input username
            username_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'input[autocomplete="username"]'))
            )
            username_input.send_keys(TWITTER_USERNAME)
            username_input.send_keys(Keys.RETURN)
            time.sleep(2)

            # Input password
            password_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'input[name="password"]'))
            )
            password_input.send_keys(TWITTER_PASSWORD)
            password_input.send_keys(Keys.RETURN)
            time.sleep(3)

            self.logger.info("Successfully logged in to Twitter")
            return True

        except Exception as e:
            self.logger.error(f"Login failed: {str(e)}")
            return False

    def search_keyword(self, keyword):
        """Search keyword di Twitter"""
        try:
            search_url = f"{self.base_url}/search?q={keyword}&src=typed_query&f=live"
            self.driver.get(search_url)
            time.sleep(3)
            self.logger.info(f"Searching for keyword: {keyword}")

        except Exception as e:
            self.logger.error(f"Search failed: {str(e)}")

    def crawl_tweets(self, keyword, max_tweets=MAX_POSTS_PER_SESSION):
        """Crawl tweets berdasarkan keyword"""
        self.search_keyword(keyword)

        tweets_collected = 0
        scroll_attempts = 0
        max_scroll = 50   # perbesar agar lebih banyak hasil
        seen_tweets = set()

        while tweets_collected < max_tweets and scroll_attempts < max_scroll:
            try:
                # Ambil semua tweets di halaman
                tweets = self.driver.find_elements(By.CSS_SELECTOR, 'article[data-testid="tweet"]')

                for tweet in tweets:
                    try:
                        # Buat ID unik biar ga duplikat
                        try:
                            link_elem = tweet.find_element(By.CSS_SELECTOR, 'a time')
                            tweet_id = link_elem.find_element(By.XPATH, "..").get_attribute("href")
                        except:
                            tweet_id = str(hash(tweet.text))

                        if tweet_id in seen_tweets:
                            continue
                        seen_tweets.add(tweet_id)

                        # Extract tweet text
                        try:
                            tweet_text = tweet.find_element(By.CSS_SELECTOR, 'div[data-testid="tweetText"]').text
                        except:
                            tweet_text = ""

                        # Extract username
                        try:
                            username = tweet.find_element(By.CSS_SELECTOR, 'div[data-testid="User-Name"]').text
                        except:
                            username = "Unknown"

                        # Extract timestamp
                        try:
                            timestamp_element = tweet.find_element(By.TAG_NAME, 'time')
                            timestamp = timestamp_element.get_attribute('datetime')
                        except:
                            timestamp = datetime.now().isoformat()

                        # Engagement metrics
                        def safe_metric(selector):
                            try:
                                elem = tweet.find_element(By.CSS_SELECTOR, selector)
                                label = elem.get_attribute("aria-label")
                                return label if label else "0"
                            except:
                                return "0"

                        likes = safe_metric('button[data-testid="like"]')
                        retweets = safe_metric('button[data-testid="retweet"]')
                        replies = safe_metric('button[data-testid="reply"]')

                        # Simpan data
                        tweet_data = {
                            'platform': 'Twitter',
                            'keyword': keyword,
                            'tweet_id': tweet_id,
                            'username': username,
                            'text': tweet_text,
                            'timestamp': timestamp,
                            'likes': likes,
                            'retweets': retweets,
                            'replies': replies,
                            'crawled_at': datetime.now().isoformat()
                        }

                        self.data.append(tweet_data)
                        tweets_collected += 1

                        if tweets_collected >= max_tweets:
                            break

                    except Exception as e:
                        self.logger.warning(f"Error extracting tweet: {str(e)}")
                        continue

                # Scroll ke bawah untuk load tweet baru
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)

                scroll_attempts += 1
                self.logger.info(f"Collected {tweets_collected} tweets so far...")

            except Exception as e:
                self.logger.error(f"Error during crawling: {str(e)}")
                break

        self.logger.info(f"Total tweets collected: {tweets_collected}")
        return self.data
