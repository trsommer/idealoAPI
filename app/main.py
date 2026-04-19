from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router as api_router

app = FastAPI(
    title="Idealo Scraper API",
    description="API to scrape product prices, shops, and shipping costs from idealo.",
    version="1.0.0"
)

# Set up CORS so agents or frontends can call it easily
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the API routes
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"message": "Welcome to the Idealo Scraper API. See /docs for the API documentation."}
