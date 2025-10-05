from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import logging
from datetime import datetime
import pandas as pd
from config.settings import *

class BaseCrawler:
    def __init__(self, platform_name):
        self.platform_name = platform_name
        self.driver = None
        self.data = []
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging untuk tracking proses crawling"""
        log_filename = f"{LOGS_PATH}{self.platform_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_filename),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(self.platform_name)
        
    def setup_driver(self):
        """Setup Selenium WebDriver"""
        chrome_options = Options()
        

        # --- KODE UNTUK MENGGUNAKAN PROFIL CHROME ---
        # 1. Tentukan path ke User Data dan nama Profil
        #    Menggunakan raw string (r"...") sangat penting untuk path di Windows
        # user_data_dir = r"C:\Users\hilmy\AppData\Local\Google\Chrome\User Data"
        # profile_dir = "Profile 4"

        # # 2. Tambahkan argumen ke Options
        # chrome_options.add_argument(f"--user-data-dir={user_data_dir}")
        # chrome_options.add_argument(f"--profile-directory={profile_dir}")
        # ---------------------------------------------
        
        if HEADLESS_MODE:
            chrome_options.add_argument('--headless')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        # Suppress Chrome error messages
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--log-level=3')
        chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.implicitly_wait(IMPLICIT_WAIT)
        self.driver.set_page_load_timeout(PAGE_LOAD_TIMEOUT)
        
        self.logger.info(f"{self.platform_name} driver initialized successfully")
        
    def scroll_page(self, pause_time=SCROLL_PAUSE_TIME):
        """Scroll halaman untuk load konten dinamis"""
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        
        for i in range(MAX_SCROLL_ATTEMPTS):
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(pause_time)
            
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
            
        self.logger.info(f"Scrolled {i+1} times")
        
    def save_to_csv(self, filename=None):
        """Save data ke CSV"""
        if not self.data:
            self.logger.warning("No data to save")
            return
            
        if filename is None:
            filename = f"{DATA_RAW_PATH}{self.platform_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
        df = pd.DataFrame(self.data)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        self.logger.info(f"Data saved to {filename}")
        return filename
        
    def close(self):
        """Tutup browser dengan graceful shutdown"""
        if self.driver:
            try:
                self.driver.quit()
                self.logger.info(f"{self.platform_name} driver closed")
            except Exception as e:
                self.logger.warning(f"Error closing driver: {str(e)}")
                try:
                    # Force kill jika quit() gagal
                    self.driver.close()
                except:
                    pass
            
    def __enter__(self):
        self.setup_driver()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()