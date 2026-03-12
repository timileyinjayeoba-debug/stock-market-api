from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from ..database import get_db
from ..models.stock import Portfolio, Holding

router = APIRouter(prefix="/portfolio", tags=["Portfolio"])

class PortfolioCreate(BaseModel):
    user_id: int
    name: str

class HoldingCreate(BaseModel):
    ticker: str
    shares: float
    bought_at: float

@router.post("/")
def create_portfolio(payload: PortfolioCreate, db: Session = Depends(get_db)):
    portfolio = Portfolio(user_id=payload.user_id, name=payload.name)
    db.add(portfolio)
    db.commit()
    db.refresh(portfolio)
    return portfolio

@router.get("/{portfolio_id}")
def get_portfolio(portfolio_id: int, db: Session = Depends(get_db)):
    portfolio = db.query(Portfolio).filter(Portfolio.id == portfolio_id).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    return portfolio

@router.post("/{portfolio_id}/holding")
def add_holding(portfolio_id: int, payload: HoldingCreate, db: Session = Depends(get_db)):
    holding = Holding(
        portfolio_id=portfolio_id,
        ticker=payload.ticker.upper(),
        shares=payload.shares,
        bought_at=payload.bought_at,
    )
    db.add(holding)
    db.commit()
    db.refresh(holding)
    return holding