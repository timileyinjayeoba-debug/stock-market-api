from fastapi import FastAPI
from app.config import settings
from app.routers import market, portfolio, analytics
from app.database import engine, Base

from app.models.user import User
from app.models.stock import Portfolio, Holding

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="Stock Market Data API powered by Alpha Vantage",
    version="1.0.0"
)

app.include_router(market.router)
app.include_router(portfolio.router)
app.include_router(analytics.router)


@app.get("/")
async def root():
    return {"message": "Welcome to Stock Market API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}