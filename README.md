# Idealo Scraper API

A fully asynchronous Python FastAPI application that serves as a programmatic interface for searching products, fetching product specifications, and extracting real-time shop pricing and shipping costs from `idealo.de`.

This project uses `undetected-chromedriver` to gracefully bypass Akamai Bot Manager and Idealo's CAPTCHA screens, enabling seamless end-to-end data extraction on-demand.

---

## 🚀 Features
- **Dynamic JavaScript Parsing**: Interacts with the Document Object Model (DOM) to bypass interactive constraints like cookie-popups and pagination dynamically.
- **RESTful Endpoints**: Clean JSON interface for all core shopping elements.
- **Bot Bypassing**: Headless fingerprinting masking allows you to fetch Idealo API data seamlessly over residential networks.

## 🗂️ Project Structure

```text
idealoAPI/
├── app/                  # Core application source code
│   ├── main.py           # FastAPI application definition and CORS setup
│   ├── api/routes.py     # Endpoint routing controllers
│   ├── models/schemas.py # Pydantic data validation and response models
│   └── scraper/          # Scraping engine modules
│       ├── client.py     # undetected-chromedriver fetch logic and JS evaluation
│       └── parser.py     # BeautifulSoup mapping engines
├── tests/                
│   └── e2e_test.py       # Full end-to-end integration testing suite
├── requirements.txt      # Python dependencies
└── run.py                # Single-command Uvicorn ASGI entrypoint
```

## 💻 Installation

Target OS: macOS / Linux

1. Activate your virtual environment and install the required dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

*(Note: Ensure you have Google Chrome installed on your device, as `undetected-chromedriver` binds to the native Chrome binary system-wide).*

2. Launch the application:
```bash
python3 run.py
```
*The server will boot on `http://0.0.0.0:8000`.*

---

## 📖 API Documentation & Examples

All API paths start with `/api/v1`. The base URL is `http://localhost:8000`.

### 1. `GET /api/v1/search`
Queries Idealo for a specific product term and returns a list of matching items across the site. Supports horizontal JavaScript pagination.

**Parameters:**
- `query` (string, required): The search term to input into Idealo.
- `page` (int, optional): The page number of the results to retrieve. Default is `1`.

**Example Request:**
```bash
curl -X GET "http://localhost:8000/api/v1/search?query=ipad%20air&page=2"
```

**Example Response:**
```json
{
  "query": "ipad air",
  "results": [
    {
      "id": "206023341",
      "name": "Apple iPad Air 11 2025",
      "price": "499,00 €",
      "link": "https://www.idealo.de/preisvergleich/OffersOfProduct/206023341_-ipad-air-11-2025-apple.html"
    }
  ]
}
```

### 2. `GET /api/v1/product/{product_id}`
Fetches the detailed metadata and property specifications for a targeted product ID.

**Parameters:**
- `product_id` (string, required): The Idealo ID matching a product (found via `/search`).

**Example Request:**
```bash
curl -X GET "http://localhost:8000/api/v1/product/206023341"
```

**Example Response:**
```json
{
  "id": "206023341",
  "name": "Apple iPad Air 11 2025",
  "description": "\n[DISPLAY]\nDisplaygröße: 11 Zoll\nBildschirmdiagonale: 27,94 cm\n...\n",
  "lowest_price": "499,00 € – 1.783,31 €",
  "image_url": "https://cdn.idealo.com/folder/Product/206023/206023341/s1_produktbild_mittelgross/apple-ipad-air-11-2025.jpg"
}
```

### 3. `GET /api/v1/product/{product_id}/shops`
Deserializes the underlying vendor lists to return every shop offering the selected product alongside their base price and combined shipping costs.

**Parameters:**
- `product_id` (string, required): The Idealo ID determining which product to find sellers for.

**Example Request:**
```bash
curl -X GET "http://localhost:8000/api/v1/product/206023341/shops"
```

**Example Response:**
```json
{
  "product_id": "206023341",
  "shops": [
    {
      "name": "Amazon",
      "price": "509,00 €",
      "shipping_cost": "Unknown",
      "total_price": "509,00 € inkl. Versand",
      "delivery_time": null,
      "link": "https://www.idealo.de/relocator/relocate?categoryId=..."
    },
    {
      "name": "euronics.de",
      "price": "509,00 €",
      "shipping_cost": "Unknown",
      "total_price": "514,99 € inkl. Versand",
      "delivery_time": null,
      "link": "https://www.idealo.de/relocator/relocate?categoryId=..."
    }
  ]
}
```

---

## 🧪 Testing
The project includes an End-to-End simulation script that automatically tests routing through the entire product catalog natively.

To execute the test:
```bash
# Add application to python path so test modules can resolve absolute imports
export PYTHONPATH=$(pwd)
python3 tests/e2e_test.py
```
