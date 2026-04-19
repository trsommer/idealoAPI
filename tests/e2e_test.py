from fastapi.testclient import TestClient
from app.main import app
import urllib3
import time

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
client = TestClient(app)

search_query = "Nintendo Switch OLED"

print(f"=== STEP 1: Search for '{search_query}' ===")
response = client.get("/api/v1/search", params={"query": search_query})

if response.status_code != 200:
    print(f"Search failed: {response.text}")
    exit(1)

data = response.json()
results = data.get("results", [])

if not results:
    print("No products found for the search query!")
    exit(1)

print(f"Found {len(results)} results.")
first_product = results[0]
product_id = first_product["id"]
product_name = first_product["name"]
print(f"-> Selected first product: [{product_id}] {product_name} (starts at {first_product['price']})")

print(f"\n=== STEP 2: Fetch Details for Product {product_id} ===")
# Wait a brief moment to simulate natural API usage
time.sleep(2)

details_resp = client.get(f"/api/v1/product/{product_id}")

if details_resp.status_code != 200:
    print(f"Failed to fetch details: {details_resp.text}")
    exit(1)

details_data = details_resp.json()
print(f"Product Name: {details_data.get('name')}")
print(f"Lowest Price: {details_data.get('lowest_price')}")
print(f"Image URL: {details_data.get('image_url')}")
print("Description Snippet:")
print(f"{details_data.get('description', '')[:300]}...")

print(f"\n=== STEP 3: Fetch Shops for Product {product_id} ===")
# Wait a brief moment
time.sleep(2)

shops_resp = client.get(f"/api/v1/product/{product_id}/shops")

if shops_resp.status_code != 200:
    print(f"Failed to fetch shops: {shops_resp.text}")
    exit(1)

shops_data = shops_resp.json()
shops = shops_data.get("shops", [])

print(f"Found {len(shops)} valid shops offering this product.")
print("-" * 50)
for i, shop in enumerate(shops[:10], 1):
    print(f"{i}. {shop['name']} - Price: {shop['price']} (Shipping: {shop['total_price']})")
    
if len(shops) > 10:
    print(f"... and {len(shops) - 10} more.")

print("\nE2E Test completed successfully!")
