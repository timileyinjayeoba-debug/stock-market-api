from dotenv import load_dotenv
import os

load_dotenv()

class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "Stock Market API")
    DEBUG: str = os.getenv("DEBUG", "True")
    ALPHA_VANTAGE_API_KEY: str = os.getenv("ALPHA_VANTAGE_API_KEY", "")
    ALPHA_VANTAGE_BASE_URL: str = "https://www.alphavantage.co/query"
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")

settings = Settings()