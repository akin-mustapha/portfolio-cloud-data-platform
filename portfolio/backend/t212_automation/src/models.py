from pydantic import BaseModel, Field
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)
## Model

class APISecret(BaseModel):
    secret_id: str
    api_token: str
    secret_token: str

class Settings(BaseSettings):
    api_domain: str
    api_endpoint: str
    api_secret_id: str
    database: str
    log_database: str
    log_table: str
    notification_email: str


## Domain

class Asset(BaseModel):
    ticker: str
    equity: float
    interval_days: int = 4
    drawdown_multiple: float = 0.5
    max_drawdown_threshold: float
    min_drawdown_threshold: float
    
class Position(BaseModel):
    ticker: str
    change_pct: float
    current_value: float
    avg_value_7d: float
    current_price: float

class Account(BaseModel):
  total_value: float
  cash_available_to_trade: float
  ingested_timestamp: str
  
  
