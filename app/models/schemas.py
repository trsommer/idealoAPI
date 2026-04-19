from pydantic import BaseModel
from typing import List, Optional

class ProductBase(BaseModel):
    id: str
    name: str

class ProductSearchItem(ProductBase):
    price: Optional[str] = None
    link: str

class SearchResponse(BaseModel):
    query: str
    results: List[ProductSearchItem]

class ProductDetail(ProductBase):
    description: Optional[str] = None
    lowest_price: str
    image_url: Optional[str] = None

class ShopInfo(BaseModel):
    name: str
    price: str
    shipping_cost: str
    total_price: str
    delivery_time: Optional[str] = None
    link: str

class ProductShopsResponse(BaseModel):
    product_id: str
    shops: List[ShopInfo]
