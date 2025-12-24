from pydantic import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    APP_NAME: str = "Intelligent Invoice Processing"
    INVOICES_DIR: Path = Path("./invoices/incoming")
    PROCESSED_DIR: Path = Path("./invoices/processed")
    FAILED_DIR: Path = Path("./invoices/failed")
    DATABASE_URL: str = "sqlite:///./data/app.db"
    OCR_ENGINE: str = "pytesseract"  # or paddle
    TESSERACT_CMD: str = "tesseract"
    SCHEDULER_INTERVAL_SECONDS: int = 30
    class Config:
        env_file = ".env"

settings = Settings()
