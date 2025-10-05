import time
import logging
from functools import wraps

def retry_on_error(max_retries=3, delay=2, exceptions=(Exception,)):
    """
    Decorator untuk retry function jika terjadi error
    
    Args:
        max_retries: Jumlah maksimal retry
        delay: Delay antar retry (seconds)
        exceptions: Tuple of exception types untuk di-retry
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(func.__name__)
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt < max_retries - 1:
                        logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                        logger.info(f"Retrying in {delay} seconds...")
                        time.sleep(delay)
                    else:
                        logger.error(f"All {max_retries} attempts failed")
                        raise
            
        return wrapper
    return decorator

def safe_find_element(driver, by, value, timeout=10, default=None):
    """
    Safely find element dengan timeout dan default value
    """
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    
    try:
        element = WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )
        return element
    except:
        return default

def safe_find_elements(driver, by, value, timeout=10):
    """
    Safely find elements dengan timeout
    """
    try:
        time.sleep(1)  # Small delay untuk load
        elements = driver.find_elements(by, value)
        return elements
    except:
        return []