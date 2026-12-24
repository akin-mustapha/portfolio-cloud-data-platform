import base64
import json
import logging
import ssl
from datetime import datetime, timezone, timedelta
from urllib.parse import urljoin
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from uuid import uuid4
from typing import List
import yaml

import awswrangler as wr
import boto3
from boto3.dynamodb.conditions import Attr
from botocore.exceptions import ClientError
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)
from pydantic import BaseModel, Field
import pandas as pd

import os
from dotenv import load_dotenv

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

# Attempt to load certifi for local SSL certificate verification (Mac fix)
try:
    import certifi

    ssl_context = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    ssl_context = ssl._create_unverified_context()

# Logging Configuration
logger = logging.getLogger()
logger.setLevel(LOG_LEVEL)

class Settings(BaseSettings):
    api_domain: str
    api_endpoint: str
    api_secret_id: str
    database: str
    log_database: str
    log_table: str
    notification_email: str


session = boto3.session.Session()

# ==========================================
# HELPER FUNCTIONS
# ==========================================

class APISecret(BaseModel):
    secret_id: str
    api_token: str
    secret_token: str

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

    
def get_secret(secret_id: str):
    """Fetch API tokens from AWS Secrets Manager."""
    logger.info(
        "[get_secret] Retrieving API secret_id: %s",
        secret_id,
        extra={
            "event": "secrets_retrieval",
            "secret_id": secret_id,
            "function": get_secret.__name__,
        },
    )

    try:

        client = session.client(
            service_name="secretsmanager",
            region_name=REGION_NAME,
        )

        response = client.get_secret_value(SecretId=secret_id)

        logger.info("[get_secret] Secrets retrieved successfully")

    except ClientError as e:
        logger.error(
            "[get_secret] AWS Secrets Manager error: %s",
            e,
        )
        raise

    except Exception as e:
        logger.error(
            "[get_secret] Failed to retrieve credentials: %s",
            e,
        )
        raise

    secret = json.loads(response["SecretString"])

    return APISecret(
        secret_id=secret_id,
        api_token=secret.get("T212_API_TOKEN"),
        secret_token=secret.get("T212_SECRET_TOKEN"),
    )


def get_latest_position(ticker: str, database: str, s3_bucket):
    """Fetch latest position metrics and current price from Athena."""

    logger.info(
        "[get_latest_position] Fetching position data for ticker: %s",
        ticker,
    )

    sql = f"""
    SELECT ticker, daily_value_change_pct, current_value, avg_value_7d, current_price
    FROM fact_t212_positions
    WHERE ticker = '{ticker}'
    ORDER BY ingested_timestamp DESC
    LIMIT 1;
    """

    try:
        df = wr.athena.read_sql_query(
            sql=sql,
            database=database,
            s3_output=f"s3://{s3_bucket}/query-results/",
            ctas_approach=False,
        )
        
        if df.empty:
            logger.warning(
                "Athena query returned 0 rows for ticker: %s",
                ticker,
            )
            return None

        # Extract current_price column if available in fact table
        current_price = (
            float(df["current_price"].iloc[0])
            if "current_price" in df.columns
            else None
        )

        logger.info(
            "[get_latest_position] Fetched position data for ticker: %s",
            ticker,
        )

        return {
            "change_pct": float(df["daily_value_change_pct"].iloc[0]),
            "current_value": float(df["current_value"].iloc[0]),
            "avg_value_7d": float(df["avg_value_7d"].iloc[0]),
            "current_price": current_price,
        }
    except Exception as e:
        logger.error(
            "[get_latest_position] Athena query failed: %s",
            e,
        )
        return None


def get_account_summary(database: str, s3_bucket):
    ...
    # 1 Read last account summary value from Athena
    logger.info(
        "[get_account_summary] Fetching account summary"
    )

    sql = f"""
    SELECT total_value, cash_available_to_trade, ingested_timestamp
    FROM silver_t212_account_summary
    ORDER BY ingested_timestamp DESC
    LIMIT 1;
    """

    try:
        df = wr.athena.read_sql_query(
            sql=sql,
            database=database,
            s3_output=f"s3://{s3_bucket}/query-results/",
            ctas_approach=False,
        )
        if df.empty:
            logger.warning(
                "Athena query returned 0 rows "
            )
            return None
        return df.to_dict(orient="records")[0]
    
    except Exception as e:
        logger.error(
            "[get_account_summary] Athena query failed: %s",
            e,
        )
        return None


def get_last_trade_date(
    table_name: str,
    ticker: str,
):
    """Record executed trade entry with calculated quantity into DynamoDB."""

    logger.info(
        "[get_last_trade_date] Retrieving trade, table: %s",
        table_name,
    )

    now = datetime.now(timezone.utc)
    trades = None

    try:
        dynamodb = boto3.resource("dynamodb")
        table = dynamodb.Table(table_name)
        response = table.scan(FilterExpression=Attr("asset").eq(ticker))

        trades = response.get("Items")
    except Exception as e:
        logger.error(
            "[get_last_trade_date] DynamoDB read failed: %s",
            e,
        )
        trades = None
    
    if not trades:
        return None

    dates = [
        datetime.fromisoformat(trade["created_datetime"].replace("Z", "+00:00"))
        for trade in trades
    ]

    return max(dates)


def execute_market_order(
    domain: str,
    endpoint: str,
    api_token: str,
    secret_token: str,
    payload: dict,
):
    """Trigger market order via Trading 212 API using urllib."""

    logger.info(
        "[execute_market_order] Executing market order: %s",
        endpoint,
        extra={
            "domain": domain,
            "endpoint": endpoint,
        },
    )

    credentials = f"{api_token}:{secret_token}"
    token = base64.b64encode(credentials.encode("utf-8")).decode("utf-8")

    headers = {
        "Authorization": f"Basic {token}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    url = urljoin(domain, endpoint)
    json_data = json.dumps(payload).encode("utf-8")

    try:

        request = Request(
            url=url,
            data=json_data,
            headers=headers,
            method="POST",
        )

        with urlopen(
            request,
            timeout=10,
            context=ssl_context,
        ) as response:

            res_body = response.read().decode("utf-8")

            logger.info(
                "[execute_market_order] SUCCESS",
                extra={
                    "domain": domain,
                    "endpoint": endpoint,
                },
            )

            return json.loads(res_body) if res_body else {"status": "success"}

    except HTTPError as e:
        error_body = e.read().decode("utf-8", errors="replace")

        logger.error(
            "[execute_market_order] Trading 212 HTTP %s: %s",
            e.code,
            error_body,
        )

        return None

    except URLError as e:
        logger.error(
            "[execute_market_order] Network error: %s",
            e,
        )

        return None

    except Exception:
        logger.exception("[execute_market_order] Unexpected error placing market order")

        return None


def log_order(
    table_name: str,
    ticker: str,
    value: float,
    quantity: float,
    order_result,
):
    """Record executed trade entry with calculated quantity into DynamoDB."""

    logger.info(
        "[log_order] Loggin Trade, table: %s",
        table_name,
    )

    trade = {
        "id": str(uuid4()),
        "vendor": "trading-212",
        "source": "T212 DCA Automation",
        "asset": ticker,
        "value": (str(round(value, 6)) if value else ""),
        "quantity": (str(round(quantity, 6)) if quantity else ""),
        "additional_info": json.dumps(order_result),
        "created_datetime": datetime.now(timezone.utc).isoformat(),
    }
    try:
        dynamodb = boto3.resource("dynamodb")
        table = dynamodb.Table(table_name)
        table.put_item(Item=trade)
        return trade
    except Exception as e:
        logger.error(
            "[log_order] DynamoDB write failed: %s",
            e,
        )
        return None


def send_notification(
    recipient_email: str,
    dca_results: list[dict],
):
    """Send an email notification after a successful market order."""
    logger.info(
        f"[{send_notification.__name__}] Sending trade notification to: %s",
        recipient_email,
    )

    source_email = recipient_email  # Using the same email as source and destination

    ses_client = boto3.client(
        "ses",
        region_name=REGION_NAME,
    )

    # TODO: Better Notification summary, display successul and skipped trades(invalid tikcer, insufficient funds, etc)
    
    if len(dca_results) == 0:
        logger.warning(
            f"[{send_notification.__name__}] No successful trades to notify."
        )
        return None
    
    asset_count = len(dca_results)
    total_equity = sum(result.get("equity", 0) for result in dca_results)
    min_equity = min(result.get("equity", float("inf")) for result in dca_results)
    max_equity = max(result.get("equity", 0) for result in dca_results)
    total_quantity = sum(result.get("quantity", 0) for result in dca_results)
    min_quantity = min(result.get("quantity", float("inf")) for result in dca_results)
    max_quantity = max(result.get("quantity", 0) for result in dca_results)
    min_change_pct = min(result.get("change_pct", float("inf")) for result in dca_results)
    max_change_pct = max(result.get("change_pct", float("-inf")) for result in dca_results)

    subject = f"T212 DCA Execution Notification "

    body = f"""
Trading 212 DCA order executed successfully.

Number of assets processed: {asset_count}
Total equity allocated: {total_equity:.2f}
Equity range: {min_equity:.2f} - {max_equity:.2f}
Total quantity purchased: {total_quantity:.2f}
Quantity range: {min_quantity:.2f} - {max_quantity:.2f}
Change percentage range: {min_change_pct:.2f}% - {max_change_pct:.2f}%

"""
    try:

        response = ses_client.send_email(
            Source=source_email,
            Destination={
                "ToAddresses": [recipient_email],
            },
            Message={
                "Subject": {
                    "Data": subject,
                    "Charset": "UTF-8",
                },
                "Body": {
                    "Text": {
                        "Data": body,
                        "Charset": "UTF-8",
                    }
                },
            },
        )

        logger.info(
            f"[{send_notification.__name__}] Notification sent successfully. SES MessageId: %s",
            response.get("MessageId"),
        )

        return response

    except ClientError as e:
        logger.error(
            f"[{send_notification.__name__}] SES notification failed: %s",
            e,
        )
        return None

    except Exception:
        logger.exception(
            f"[{send_notification.__name__}] Unexpected error sending notification"
        )
        return None


def load_dca_asset_config(bucket, key) -> List[Asset]:
    """
      Load dca configuration file
    """
    s3_client = boto3.client('s3')
    
    response = s3_client.get_object(Bucket=bucket, Key=key)
    
    dca_config = yaml.load(response["Body"].read(), Loader=yaml.Loader)
    
    return [Asset(**asset) for asset in dca_config.get("assets", {})]
    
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
  

# assets = [
#     Asset(ticker="VWRPl_EQ", equity=15, max_drawdown_threshold=-1.0, min_drawdown_threshold=-2.5),
#     Asset(ticker="IUSNd_EQ", equity=10, max_drawdown_threshold=-1.0, min_drawdown_threshold=-2.5),
#     Asset(ticker="IWSZl_EQ", equity=10, max_drawdown_threshold=-1.0, min_drawdown_threshold=-2.5),
#     Asset(ticker="EXH1_EQ", equity=10, interval_days=20,max_drawdown_threshold=-1.0, min_drawdown_threshold=-2.5),
#     Asset(ticker="XLEP_EQ", equity=10, interval_days=20,max_drawdown_threshold=-1.0, min_drawdown_threshold=-2.5),
#     Asset(ticker="VAGSl_EQ", equity=10, interval_days=20,max_drawdown_threshold=-1.0, min_drawdown_threshold=-2.5)
# ]
  
# ==========================================
# # MAIN ORCHESTRATOR
# ==========================================

def dca():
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


if __name__ == "__main__":
    print("Starting local execution...")

    result = dca()
    print("Execution Result:", result)
