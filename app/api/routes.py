from fastapi import APIRouter, Query, Path, HTTPException
from typing import List
from app.models.schemas import SearchResponse, ProductDetail, ProductShopsResponse, ProductSearchItem
from app.scraper.client import fetch_html
from app.scraper.parser import parse_search_results
import urllib.parse

router = APIRouter()

@router.get("/search", response_model=SearchResponse)
async def search_products(
    query: str = Query(..., description="The search term for products"),
    page: int = Query(1, description="The page number to retrieve", ge=1)
):
    """
    Search for products on idealo.de based on a query.
    """
    url = f"https://www.idealo.de/preisvergleich/MainSearchProductCategory.html?q={urllib.parse.quote(query)}"
    
    try:
        # Fetch the HTML using our bot-bypassing client, supporting pagination
        html_content = await fetch_html(url, page=page)
        
        # Parse the results
        results = parse_search_results(html_content, query=query)
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to scrape idealo: {str(e)}")

@router.get("/product/{product_id}", response_model=ProductDetail)
async def get_product_details(product_id: str = Path(..., description="The ID of the product")):
    """
    Get detailed information about a specific product, including the lowest price available.
    """
    url = f"https://www.idealo.de/preisvergleich/OffersOfProduct/{product_id}.html"
    try:
        from app.scraper.parser import parse_product_details
        html_content = await fetch_html(url)
        return parse_product_details(html_content, product_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to scrape idealo product details: {str(e)}")

@router.get("/product/{product_id}/shops", response_model=ProductShopsResponse)
async def get_product_shops(product_id: str = Path(..., description="The ID of the product")):
    """
    Get a list of shops offering the product, including their individual prices and shipping costs.
    """
    url = f"https://www.idealo.de/preisvergleich/OffersOfProduct/{product_id}.html"
    try:
        from app.scraper.parser import parse_product_shops # make sure it's imported
        html_content = await fetch_html(url)
        return parse_product_shops(html_content, product_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to scrape idealo product shops: {str(e)}")
