import json
import time
import base64
from datetime import datetime, timezone
from urllib.parse import urljoin
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
# Source - https://stackoverflow.com/a/77834685
# Posted by ghareeb fathy
# Retrieved 2026-12-15, License - CC BY-SA 4.0
import ssl
from httpx import request

ssl._create_default_https_context = ssl._create_stdlib_context

url = "https://live.trading212.com/api/v0/equity/history/dividends"

def fetch_endpoint(
    url: str,
    api_token: str,
    secret_token: str,
    response_shape: str = "list",
) -> tuple[list[dict], float]:
    """
    Retrieve data from a Trading212 endpoint.

    response_shape tells us how to interpret the payload, since different
    endpoints return genuinely different shapes:
      - "list":   payload is already a JSON array (e.g. positions)
      - "object": payload is a single flat JSON object (e.g. account
                  summary) — wrap it in a list so downstream code always
                  works with list[dict], regardless of endpoint.
      - "items":  payload is a paginated envelope: {"items": [...], ...}
    """

    start = time.perf_counter()

    credentials = f"{api_token}:{secret_token}"
    token = base64.b64encode(credentials.encode("utf-8")).decode("utf-8")
    header = {"Authorization": f"Basic {token}"}

    try:
        request = Request(url, headers=header, method="GET")

        with urlopen(request, timeout=10) as response:
            payload = response.read().decode("utf-8")
            result = json.loads(payload)

        duration = time.perf_counter() - start
        
        return result

    except Exception as e:
        duration = time.perf_counter() - start
   
        raise

def ingestion_historical_data(
  url, 
  api_token: str,
  secret_token: str,
  backfill_flag: bool = True,
  page_count = 1,
):
  results = []
  next_page_path = ""
  count = 0

  now = datetime.now(timezone.utc)


  while True:
    api_url = urljoin(url, next_page_path)
    result = fetch_endpoint(api_url, api_token, secret_token)
    results.append(result.get("items"))
    
    next_page_path = result.get("nextPagePath")
    
    count += 1
    
    # Get max date
    max_time = datetime.fromisoformat(result.get("items")[0].get("paidOn"))

    if count >= page_count:
      return results
    
    # breakpoint()
    
    # # Assumption - historical data is ingested daily
    if (max_time.month < (now.month - 1)) and (backfill_flag is False):
      return results
    
    if next_page_path is not None:
      time.sleep(5)
      continue
    
    return results

results = ingestion_historical_data(url
                                    , '21641310ZKhWeXUaqrPunArEmEoRgVrRlWfUZ'
                                    , 'DcpsT2BEGTmv_qKlq9Nm8WobwnGcnFpCJeBUEE1sO3Q'
                                    , backfills_flag=False
                                    , page_count=4)

with open(f"response.json", "w") as f:
      json.dump(results, f, indent=4)
