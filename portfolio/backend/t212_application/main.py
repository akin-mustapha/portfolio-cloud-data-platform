import json
import logging
import boto3
from decimal import Decimal
import time

logger = logging.getLogger()
logger.setLevel(logging.INFO)

CORS_HEADERS = {
    "Access-Control-Allow-Origin": 
    "http://localhost:5173", ##"https://main.d3u76tupvxelzs.amplifyapp.com",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
}


class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return int(obj) if obj % 1 == 0 else float(obj)
        return super().default(obj)


def json_response(status_code, body, extra_headers=None):
    return {
        "statusCode": status_code,
        "headers": {**CORS_HEADERS, **(extra_headers or {})},
        # "headers": {**(extra_headers or {})},
        
        "body": json.dumps(body, cls=DecimalEncoder),
    }



ROUTES = {
    # ("GET", "/plants/{id}"): get_plant_by_id,
    # ("POST", "/plants/{id}"): create_plant_by_id,
    # ("PUT", "/plants/{id}"): update_plant_by_id,
    # ("DELETE", "/plants/{id}"): delete_plant_by_id,
}


# Decorator - Register handlers into Dispatch Table (Route)
def route(method: str, path: str):
    def decorator (func):
        logger.info(f"Registering {method} {path}")
        ROUTES [(method, path)] = func
        logger.info(f"Registered {len(ROUTES)} routes")
        return func
    return decorator

def format_athena_results(rows):

    # Extract column names
    columns = [
        col["VarCharValue"]
        for col in rows[0]["Data"]
    ]

    results = []

    # Skip first row (headers)
    for row in rows[1:]:

        values = [
            col.get("VarCharValue")
            for col in row["Data"]
        ]

        results.append(dict(zip(columns, values)))

    return results


@route("GET", "/")
def get_home_page(event):

    logger.info(f'Get /')
    result = 'hello world'

    return json_response(200, result)


@route("GET", "/assets")
def get_assets(event):
    logger.info(f'Get assets')
    
    athena_client = boto3.client("athena")
    
    result = athena_client.start_query_execution(
        QueryString=f"""
        SELECT * 
        FROM dim_t212_asset
        LIMIT 10""",
        QueryExecutionContext={
            "Database": "portfolio-dev"
        },
        ResultConfiguration={
            "OutputLocation": "s3://portfolio-dev-data-lake/query-results/"
        }
    )

    query_id = result["QueryExecutionId"]

    while True:
        response = athena_client.get_query_execution(QueryExecutionId=query_id)
        status = response["QueryExecution"]["Status"]["State"]
        if status  == "SUCCEEDED":
            break
        elif status in ["FAILED", "CANCELLED"]:

            raise Exception(f"Athena query failed: {response['QueryExecution']['Status']['StateChangeReason']}")
        # time.sleep(1)

    response = athena_client.get_query_results(
        QueryExecutionId=query_id
    )

    rows = format_athena_results(response["ResultSet"]["Rows"])

    return json_response(200, rows)

@route("GET", "/asset/{id}")
def get_asset(event):
    body = json.loads(event["body"])

    logger.info(f'Get asset - {body.get("ticker")}')
    
    athen_client = boto3.client("athena")
    
    result = athen_client.start_query_execution(
        QueryString=f"""
        SELECT * 
        FROM fact_t212_positions
        WHERE ticker = '{body.get("ticker")}'
        ORDER BY timestamp DESC
        LIMIT 10""",
        QueryExecutionContext={
            "Database": "your_database"
        },
        ResultConfiguration={
            "OutputLocation": "s3://portfolio-dev-data-lake/query-results/"
        }
    )

    return json_response(200, result)
    

@route("GET", "/portfolio/summary")
def get_portfolio_summary(event):
    logger.info(f'Get portfolio account value')

    start_date = '2026-12-10'
    end_date = '2026-12-27'
    
    athena_client = boto3.client("athena")
    
    result = athena_client.start_query_execution(
        QueryString=f"""
        SELECT
            total_value,
            total_value_investmented,
            total_investment_cost,
            CAST (ingested_timestamp AS DATE) as date
        FROM "portfolio-dev"."silver_t212_account_summary"
        WHERE ingested_timestamp BETWEEN DATE '{start_date}' AND DATE '{end_date}'
        ORDER BY ingested_timestamp ASC;""",

        QueryExecutionContext={
            "Database": "your_database"
        },
        ResultConfiguration={
            "OutputLocation": "s3://portfolio-dev-data-lake/query-results/"
        }
    )


    # total_investment_cost,
    # realized_profit_loss,
    # unrealized_profit_loss,
    # cash_available_to_trade,
    
    query_id = result["QueryExecutionId"]

    while True:
        response = athena_client.get_query_execution(QueryExecutionId=query_id)
        status = response["QueryExecution"]["Status"]["State"]
        if status  == "SUCCEEDED":
            break
        elif status in ["FAILED", "CANCELLED"]:

            raise Exception(f"Athena query failed: {response['QueryExecution']['Status']['StateChangeReason']}")
        # time.sleep(1)

    response = athena_client.get_query_results(
        QueryExecutionId=query_id
    )

    rows = format_athena_results(response["ResultSet"]["Rows"])

    return json_response(200, rows)

# ========================
# Entry Point
# ========================

def lambda_handler(event, context):
    logger.info("logging")
    logger.info(event)

    route_key = (
        event["requestContext"]["http"]["method"],
        event["routeKey"].split(" ", 1)[1]
    )

    logger.info(f"Route Key: {route_key}")
    handler = ROUTES.get(route_key)
    
    if handler is None:
        return {
            'statusCode': 404,
            'body': json.dumps('Route not found')
        }

    try:
        return handler(event)
    except Exception as e:
        logger.error(e)
        return json_response(500, {"message": "Internal server error"})
