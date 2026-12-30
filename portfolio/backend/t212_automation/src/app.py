
import logging
import os
from typing import List
from datetime import datetime, timezone, timedelta

import yaml
import json
from dotenv import load_dotenv

from .models import APISecret, Asset, Position, Settings, Account
from .dca import (
  get_secret,
  load_dca_asset_config,
  get_last_trade_date,
  get_latest_position,
  get_account_summary,
  execute_market_order,
  log_order,
  send_notification,
  dca_asset,
)

load_dotenv(".env")

ENVIRONMENT = os.getenv("ENVIRONMENT", "dev")
S3_BUCKET = os.getenv("S3_BUCKET")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
REGION_NAME = os.getenv("REGION_NAME")
GLUE_DATABASE = os.getenv("GLUE_DATABASE")
LOG_TABLE = os.getenv("LOG_TABLE")
NOTIFICATION_EMAIL = os.getenv("NOTIFICATION_EMAIL")
T212_SECRET_NAME = os.getenv("T212_SECRET_NAME")
T212_URL = os.getenv("T212_URL")


logger = logging.getLogger()
logger.setLevel(LOG_LEVEL)


 
def dca_asset(asset: Asset, api_secret: APISecret, api_domain: str, api_endpoint: str):
    
    now = datetime.now(timezone.utc)
    last_trade_date = get_last_trade_date(LOG_TABLE, asset.ticker)

    if last_trade_date:
        time_diff = now - last_trade_date

        if time_diff < timedelta(days=asset.interval_days):
            return {"statusCode": 200, "body": "Purchase interval has not elapsed."}

    # 2. Athena Position Data
    metrics = get_latest_position(
        asset.ticker, GLUE_DATABASE, s3_bucket=S3_BUCKET
    )
    if not metrics:
        return {
            "statusCode": 500,
            "body": "Failed to retrieve position metrics",
        }

    change_pct = metrics["change_pct"]
    current_value = metrics["current_value"]
    avg_value_7d = metrics["avg_value_7d"]
    current_price = metrics.get("current_price")

    # 3. DCA Rule Checks
    is_in_drawdown = (
        asset.min_drawdown_threshold <= change_pct <= asset.max_drawdown_threshold
    )

    is_below_moving_average = (
        # Todo: Update to use price
        current_value
        <= avg_value_7d
    )

    if is_in_drawdown and is_below_moving_average:
        logger.info(
            "Drawdown %.2f%% outside [%.2f%%, %.2f%%]. value (%.2f) >= 7d avg (%.2f)",
            change_pct,
            asset.min_drawdown_threshold,
            asset.max_drawdown_threshold,
            current_value,
            avg_value_7d,
        )  
    
    # 4. Prepare Order
    # Calculate expected quantity: Quantity = Equity Amount / Current Price
    equity = asset.equity + (asset.equity * asset.drawdown_multiple)

    calculated_quantity = (
        (equity / current_price) if (current_price and current_price > 0) else 0.0
    )

    calculated_quantity = round(equity / current_price, 1)
    
    get_account_summary_result = get_account_summary(database=GLUE_DATABASE, s3_bucket=S3_BUCKET)
    if not get_account_summary_result:
        return {
            "statusCode": 500,
            "body": "Failed to retrieve account summary",
        }
    
    if get_account_summary_result["cash_available_to_trade"] < equity:
        logger.warning(
            "Insufficient cash available to trade. Required: %.2f, Available: %.2f",
            equity,
            get_account_summary_result["cash_available_to_trade"],
        )
        return {
            "statusCode": 200,
            "body": "Insufficient cash available to trade.",
        }
        
    if current_price is None or current_price <= 0:
        logger.error("Invalid current price. Aborting execution.")
        return {"statusCode": 500, "body": "Invalid market price."}

    if calculated_quantity <= 0:
        raise ValueError("Calculated order quantity must be positive.")

    logger.info(
        "Calculated quantity: %s",
        calculated_quantity,
    )

    payload = {
        "ticker": asset.ticker,
        "quantity": round(calculated_quantity, 6),
        "extendedHours": False,
    }
    
    # Execute market order
    order_result = execute_market_order(
        api_domain,
        api_endpoint,
        api_token=api_secret.api_token,
        secret_token=api_secret.secret_token,
        payload=payload,
    )

    if not order_result:
        return {
            "statusCode": 500,
            "body": "Market order execution failed",
        }

    # 5. Log Trade
    trade = log_order(
        LOG_TABLE,
        asset.ticker,
        equity,
        calculated_quantity,
        order_result,
    )

    if not trade:
        logger.warning("Order was placed, but failed to log trade to DynamoDB.")
        
    return {
        "ticker": asset.ticker,
        "equity": equity,
        "quantity": round(calculated_quantity, 2),
        "change_pct": round(change_pct, 2),
    }
  

def main():
    """Core DCA logic execution."""

    logger.info("=" * 60)
    logger.info("Trading212 DCA Execution")
    logger.info("=" * 60)

    settings = Settings(
        api_domain=T212_URL,
        api_endpoint="equity/orders/market",
        api_secret_id=T212_SECRET_NAME,
        database=GLUE_DATABASE,
        log_database=GLUE_DATABASE,
        log_table=LOG_TABLE,
        notification_email=NOTIFICATION_EMAIL,
    )

    # 1. Credentials
    api_secret: APISecret = get_secret(settings.api_secret_id)

    if not api_secret.api_token or not api_secret.secret_token:
        return {
            "statusCode": 500,
            "body": "Failed to retrieve credentials",
        }
        
    assets: List[Asset] = load_dca_asset_config(bucket=S3_BUCKET, key="resources/dca_configuration.yaml")
    
    results = []
    for asset in assets:
        logger.info(
            "Starting DCA execution for asset: %s",
            asset.ticker,
        )

        dca_result = dca_asset(asset, api_secret, settings.api_domain, settings.api_endpoint)
        results.append(dca_result)
        
    dca_results = [ x for x in results if ('ticker' in list(x.keys())) ]
    
    # 6. Send notification
    notification = send_notification(
        recipient_email=settings.notification_email,
        dca_results=dca_results
    )

    if not notification:
        logger.warning("Trade was executed, but notification failed.")

    logger.info("")
    logger.info("-" * 60)
    logger.info("END Trading212 DCA Execution")
    logger.info("-" * 60)

    return {
        "statusCode": 200,
        "body": json.dumps(
            {
                "status": "DCA execution completed",
            }
        ),
    }
