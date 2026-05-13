import asyncio
import os
import random
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def fetch_html_sync(url: str, page: int = 1) -> str:
    """
    Synchronous scraping with stealth anti-detection measures.
    """
    options = Options()
    options.add_argument('--headless=new')
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('--disable-extensions')
    options.add_argument('--disable-popup-blocking')
    options.add_argument('--disable-infobars')
    options.add_argument('--disable-automation')
    options.add_argument('--disable-browser-side-navigation')
    options.add_argument('--disable-features=IsolateOrigins,site-per-process')
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--ignore-ssl-errors')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--start-maximized')
    # Randomize user agent to avoid simple bot detection
    user_agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
    ]
    options.add_argument(f'--user-agent={random.choice(user_agents)}')
    
    # Exclude enable-automation switch to avoid navigator.webdriver detection
    options.add_experimental_option('excludeSwitches', ['enable-automation'])
    options.add_experimental_option('useAutomationExtension', False)
    options.add_experimental_option('prefs', {
        'profile.default_content_setting_values': {'images': 2},
        'profile.managed_default_content_settings': {'images': 2},
    })

    service = Service('/usr/bin/chromedriver')
    driver = webdriver.Chrome(service=service, options=options)
    
    try:
        # Override webdriver property after page load
        driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
            'source': '''
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                    configurable: true
                });
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                    configurable: true
                });
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['de-DE', 'de', 'en-US', 'en'],
                    configurable: true
                });
            '''
        })
        
        driver.get(url)
        time.sleep(random.uniform(2, 4))

        # Try to close cookie banner if present
        try:
            cookie_btn = driver.find_element(By.CSS_SELECTOR, 'button[id*="cookie"], button[data-testid*="cookie"], button[class*="cookie"]')
            if cookie_btn:
                cookie_btn.click()
                time.sleep(1)
        except:
            pass

        if page > 1:
            for _ in range(1, page):
                try:
                    next_btn = driver.find_element(By.CSS_SELECTOR, 'a[aria-label*="Nächste"], a[aria-label*="Next"], a[data-testid*="pagination-next"]')
                    if next_btn:
                        next_btn.click()
                        time.sleep(random.uniform(2, 4))
                    else:
                        break
                except:
                    break

        return driver.page_source
    finally:
        driver.quit()


async def fetch_html(url: str, page: int = 1) -> str:
    """
    Fetches the HTML content of the given URL.
    """
    return await asyncio.to_thread(fetch_html_sync, url, page)