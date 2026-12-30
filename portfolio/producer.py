import boto3
import json

eventbridge = boto3.client("events")


eventbridge.put_events(
  Entries=[
        {
            "Source": "portfolio.pipeline",
            "DetailType": "AccountSummaryProcessed",
            "EventBusName": "portfolio-event-bus",
            "Detail": json.dumps({
                "status": "success",
                "account_id": "test-1000"
            })
        }
  ]
)
