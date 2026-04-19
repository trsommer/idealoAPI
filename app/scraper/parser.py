# This module will handle parsing the HTML content fetched by the client 
# using BeautifulSoup4.

import re
import json
from bs4 import BeautifulSoup
from app.models.schemas import SearchResponse, ProductSearchItem, ProductDetail, ProductShopsResponse, ShopInfo

def parse_search_results(html_content: str, query: str) -> SearchResponse:
    """
    Parses the HTML content of the search results page.
    """
    soup = BeautifulSoup(html_content, "html.parser")
    results = []
    
    # Find all product containers using their CSS module class prefix
    items = soup.select('div[class*="sr-resultList__item"], div[class*="sr-resultItem_"]')
    
    for item in items:
        link_tag = item.select_one('a[href*="/OffersOfProduct/"]')
        if not link_tag:
            continue
            
        link = link_tag.get('href', '')
        if link.startswith('/'):
            link = "https://www.idealo.de" + link
            
        # Extract product ID from the link string
        id_match = re.search(r"OffersOfProduct/(\d+)_", link)
        product_id = id_match.group(1) if id_match else "unknown"
        
        # Extract title
        title_div = item.select_one('div[class*="productSummary__title"]')
        if not title_div:
            title_div = link_tag.select_one('div')
            
        title = title_div.text.strip() if title_div else link_tag.text.strip()
        
        # Extract starting price
        price_tag = item.select_one('div[class*="detailedPriceInfo__price"], div[class*="sr-resultItemPrice_"]')
        price = price_tag.text.strip().replace("ab", "").strip() if price_tag else None
        
        results.append(ProductSearchItem(
            id=product_id,
            name=title or "Unknown Product",
            price=price,
            link=link
        ))
        
    return SearchResponse(query=query, results=results)

import json
from app.models.schemas import SearchResponse, ProductSearchItem, ProductDetail, ProductShopsResponse, ShopInfo

def parse_product_details(html_content: str, product_id: str) -> ProductDetail:
    """
    Parses the HTML content of a product detail page.
    """
    soup = BeautifulSoup(html_content, "html.parser")
    
    # 1. Product Name
    h1 = soup.find('h1') or soup.find(class_=re.compile("productTitle"))
    title = h1.text.strip() if h1 else "Unknown Product"

    # 2. Lowest price
    price = soup.find(class_=re.compile("priceRangePrice")) or soup.find(class_=re.compile("price", re.I))
    price_str = price.text.strip() if price else "Unknown"
    if "€" not in price_str:
        price_tags = soup.find_all(string=re.compile(r'\d+,\d+\s*€'))
        price_str = price_tags[0].strip() if price_tags else "Unknown"

    # 3. Image URL
    img = soup.select_one('img[src*="//cdn.idealo.com/folder/Product/"]')
    img_url = img.get('src') if img else None
    if img_url and img_url.startswith('//'):
        img_url = 'https:' + img_url

    # 4. Description (Specifications)
    description = []
    for tr in soup.select('tr[class*="datasheet-listItem"]'):
        if "group" in tr.get('class', []):
            description.append(f"\n[{tr.text.strip().upper()}]")
        else:
            key = tr.select_one('td[class*="Key"]')
            val = tr.select_one('td[class*="Value"]')
            if key and val:
                description.append(f"{key.text.strip()}: {val.text.strip()}")
                
    final_desc = '\n'.join(description).strip()
    
    return ProductDetail(
        id=product_id,
        name=title,
        lowest_price=price_str,
        description=final_desc,
        image_url=img_url
    )

def parse_product_shops(html_content: str, product_id: str) -> ProductShopsResponse:
    """
    Parses the HTML content of a product shops/offers page.
    """
    soup = BeautifulSoup(html_content, "html.parser")
    shops = []

    offers = soup.select('li[class*="productOffers-listItem"]')
    for o in offers:
        classes = o.get('class', [])
        if any("Banner" in c or "Error" in c for c in classes):
            continue
            
        data_str = o.get('data-mtrx-click', '{}')
        try:
            data = json.loads(data_str)
            shop_name = data.get('shop_name')
            price_val = data.get('products', [{}])[0].get('price')
            
            price = f"{price_val:,.2f} €".replace(',', 'X').replace('.', ',').replace('X', '.') if price_val else "Unknown"
            
            shipping_tag = o.select_one('div[class*="productOffers-listItemOfferShippingDetails"]')
            shipping_text = shipping_tag.text.strip() if shipping_tag else "Unknown"
            
            if not shop_name:
                img = o.select_one('img[class*="shop"]') or o.select_one('img[alt]')
                shop_name = img.get('alt') if img else "Unknown Shop"
                
            link_tag = o.select_one('a[href*="/Lead/"]') or o.select_one('a[href*="relocator"]') or o.find('a')
            link = link_tag.get('href') if link_tag else None
            if link and link.startswith('/'):
                link = "https://www.idealo.de" + link
                
            shops.append(ShopInfo(
                name=shop_name,
                price=price,
                shipping_cost="Unknown", # Often included in the total text
                total_price=shipping_text, # Idealo shipping text usually format is "499,00 € inkl. Versand"
                delivery_time=None,
                link=link or "No link"
            ))
        except Exception as e:
            continue
            
    return ProductShopsResponse(product_id=product_id, shops=shops)
