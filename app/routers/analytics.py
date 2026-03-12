from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.stock import Portfolio
from ..config import settings
import httpx

router = APIRouter(prefix="/portfolio", tags=["Analytics"])


def get_live_price(ticker: str) -> float:
    try:
        url = f"{settings.ALPHA_VANTAGE_BASE_URL}?function=GLOBAL_QUOTE&symbol={ticker}&apikey={settings.ALPHA_VANTAGE_API_KEY}"
        response = httpx.get(url, timeout=10)
        data = response.json()
        price = data["Global Quote"]["05. price"]
        return float(price)
    except:
        return 0.0


@router.get("/{portfolio_id}/analytics")
def get_portfolio_analytics(portfolio_id: int, db: Session = Depends(get_db)):

    portfolio = db.query(Portfolio).filter(Portfolio.id == portfolio_id).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    holdings = portfolio.holdings
    if not holdings:
        return {
            "portfolio_value": 0,
            "positions": [],
            "weights": {},
            "risk_metrics": {
                "portfolio_return": 0,
                "volatility": 0,
                "sharpe_ratio": 0,
                "value_at_risk": 0,
            },
        }

    # Fetch live price ONCE per unique ticker
    unique_tickers = list(set(h.ticker for h in holdings))
    live_prices = {ticker: get_live_price(ticker) for ticker in unique_tickers}

    positions = []
    total_value = 0.0
    total_cost = 0.0

    for h in holdings:
        current_price = live_prices.get(h.ticker, 0.0)
        if current_price == 0.0:
            current_price = h.bought_at  # fallback
        market_value = current_price * h.shares
        cost_basis = h.bought_at * h.shares
        return_pct = ((current_price - h.bought_at) / h.bought_at) * 100 if h.bought_at else 0

        total_value += market_value
        total_cost += cost_basis

        positions.append({
            "ticker": h.ticker,
            "quantity": h.shares,
            "buy_price": h.bought_at,
            "current_price": round(current_price, 2),
            "market_value": round(market_value, 2),
            "return_pct": round(return_pct, 2),
        })

    weights = {
        p["ticker"]: round(p["market_value"] / total_value, 4)
        for p in positions
    }

    portfolio_return = ((total_value - total_cost) / total_cost) * 100 if total_cost else 0

    return {
        "portfolio_value": round(total_value, 2),
        "positions": positions,
        "weights": weights,
        "risk_metrics": {
            "portfolio_return": round(portfolio_return, 2),
            "volatility": 0,
            "sharpe_ratio": 0,
            "value_at_risk": 0,
        },
    }