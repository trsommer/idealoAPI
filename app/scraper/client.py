import asyncio
import undetected_chromedriver as uc

def fetch_html_sync(url: str, page: int = 1) -> str:
    """
    Synchronous scraping logic using undetected-chromedriver.
    """
    options = uc.ChromeOptions()
    # options.add_argument('--headless=new')  # Commented out to show window
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')

    driver = uc.Chrome(options=options)
    try:
        driver.get(url)
        
        import time
        # Give JS a moment to evaluate the initial page
        time.sleep(3) 
        
        # Accept cookies if the popup is present
        driver.execute_script('''
            var acceptBtn = document.querySelector('button#accept.uc-accept-button') || document.querySelector('button[data-action-type="accept"]');
            if (acceptBtn) {
                acceptBtn.click();
            }
        ''')
        time.sleep(1)
        
        # Navigate through pagination if requested
        if page > 1:
            for current in range(1, page):
                # Using Javascript to click the button labeled 'Nächste Seite' (Next Page)
                success = driver.execute_script('''
                    var nextBtn = document.querySelector('a[aria-label="Nächste Seite"]');
                    if (nextBtn) {
                        nextBtn.click();
                        return true;
                    }
                    return false;
                ''')
                if not success:
                    break # Stop trying if there's no next button
                    
                # Wait for the next page DOM state to update
                time.sleep(3)
        
        return driver.page_source
    finally:
        driver.quit()

async def fetch_html(url: str, page: int = 1) -> str:
    """
    Fetches the HTML content of the given URL.
    """
    return await asyncio.to_thread(fetch_html_sync, url, page)
