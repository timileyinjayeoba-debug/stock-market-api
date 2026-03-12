from fastapi import APIRouter, HTTPException
import httpx
from app.config import settings

router = APIRouter(prefix="/market", tags=["Market Data"])

@router.get("/quote/{ticker}")
async def get_quote(ticker: str):
    params = {
        "function": "GLOBAL_QUOTE",
        "symbol": ticker.upper(),
        "apikey": settings.ALPHA_VANTAGE_API_KEY
    }
    async with httpx.AsyncClient() as client:
        response = await client.get(settings.ALPHA_VANTAGE_BASE_URL, params=params)
        data = response.json()

    if "Global Quote" not in data or not data["Global Quote"]:
        raise HTTPException(status_code=404, detail=f"Symbol '{ticker}' not found")

    quote = data["Global Quote"]
    return {
        "symbol": quote.get("01. symbol"),
        "price": quote.get("05. price"),
        "volume": quote.get("06. volume"),
        "open": quote.get("02. open"),
        "high": quote.get("03. high"),
        "low": quote.get("04. low"),
        "change_percent": quote.get("10. change percent")
    }