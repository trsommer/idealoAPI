# Idealo Scraper - x86_64 Migration Guide

## Current Status

The Idealo scraper is **designed for x86_64 architecture**. It will NOT work on ARM64 (Apple Silicon M-series).

## What Works vs What Doesn't

| Component | Status | Notes |
|-----------|--------|-------|
| `undetected-chromedriver` | ❌ ARM64 | No pre-built patched drivers for ARM64 |
| `undetected-chromedriver` | ✅ x86_64 | Downloads correct patched driver automatically |
| Chrome/Chromium | ✅ Both | Works via `chromium-driver` apt package |
| Parser (CSS selectors) | ⚠️ Unknown | Need real HTML to verify |

## Changes Needed for x86_64

### 1. Revert `client.py` to use `undetected-chromedriver`

The current file uses regular Selenium with basic stealth. On x86, `undetected-chromedriver` works properly. Replace `client.py` with:

```python
import asyncio
import time
import undetected_chromedriver as uc


def fetch_html_sync(url: str, page: int = 1) -> str:
    options = uc.ChromeOptions()
    options.add_argument('--headless=new')
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')

    driver = uc.Chrome(options=options, version_main=None)
    try:
        driver.get(url)
        time.sleep(3)

        # Accept cookies if present
        driver.execute_script('''
            var btn = document.querySelector('button#accept.uc-accept-button') ||
                      document.querySelector('button[data-action-type="accept"]');
            if (btn) btn.click();
        ''')
        time.sleep(1)

        if page > 1:
            for _ in range(1, page):
                success = driver.execute_script('''
                    var nextBtn = document.querySelector('a[aria-label="Nächste Seite"]');
                    if (nextBtn) { nextBtn.click(); return true; }
                    return false;
                ''')
                if not success:
                    break
                time.sleep(3)

        return driver.page_source
    finally:
        driver.quit()


async def fetch_html(url: str, page: int = 1) -> str:
    return await asyncio.to_thread(fetch_html_sync, url, page)
```

### 2. Verify Docker Environment Variables (optional)

The Dockerfile sets:
```dockerfile
ENV CHROME_BIN=/usr/bin/chromium
ENV CHROMEDRIVER_PATH=/usr/bin/chromedriver
```

On x86_64, `undetected-chromedriver` downloads its own driver, so these aren't strictly required. Keep them anyway.

### 3. Parser will need CSS selector updates

Once you run on x86 and get real HTML, the parser's CSS selectors may not match idealo.de's current structure. The selectors to watch:

- `div[class*="sr-resultList__item"]` - product containers
- `div[class*="productSummary__title"]` - product titles
- `div[class*="detailedPriceInfo__price"]` - prices

To find correct selectors, run:
```python
from app.scraper.client import fetch_html
from bs4 import BeautifulSoup

html = fetch_html_sync("https://www.idealo.de/ergebnisse/macbook")
soup = BeautifulSoup(html, "html.parser")

# Find product containers
items = soup.select('div[class*="result"], div[class*="product"], article')
for item in items[:3]:
    print(item.get('class'))
    print(item.preview[:200])
    print("---")
```

## Deployment Steps on x86_64

```bash
# 1. Copy project to x86 machine

# 2. Build and start
cd dealhunter
docker compose build idealo-api
docker compose up -d idealo-api

# 3. Test
docker exec dealhunter-idealo-api-1 python -c "
import asyncio
from app.scraper.client import fetch_html
async def test():
    result = await fetch_html('https://www.idealo.de/ergebnisse/macbook')
    print('Length:', len(result))
    if 'product' in result.lower():
        print('SUCCESS - Real content')
    else:
        print('BOT DETECTED')
asyncio.run(test())
"

# 4. Debug selectors if needed
docker exec -it dealhunter-idealo-api-1 python -c "
from app.scraper.client import fetch_html_sync
from bs4 import BeautifulSoup
html = fetch_html_sync('https://www.idealo.de/ergebnisse/macbook')
print(html[:2000])
" > /tmp/idealo_raw.html
```

## Files to Update

| File | Change |
|------|--------|
| `idealo_api/app/scraper/client.py` | Revert to `undetected-chromedriver` version |
| `idealo_api/app/scraper/parser.py` | Update CSS selectors after seeing real HTML |

## Files That Need No Changes

- `idealo_api/Dockerfile` - works on both architectures
- `idealo_api/requirements.txt` - already has `undetected-chromedriver`