
import json
import boto3
import logging
from botocore.exceptions import ClientError
from ports import APISecret, Secret, Loader
from datetime import datetime, timezone


logger = logging.getLogger(__name__)
logger.setLevel('INFO')


session = boto3.session.Session()


class S3Loader(Loader):
    def __init__(self, bucket_name: str, region_name: str):
        self.bucket_name = bucket_name
        self.client = session.client(
            service_name="s3",
            region_name=region_name,
        )

    def load(self, data: list[dict], key: str) -> None:
        """Save data to S3."""
        logger.info(
            "[save_to_s3] Uploading data, destination=s3://%s/%s",
            self.bucket_name,
            key,
        )
        count_records = len(data)

        try:

            now = datetime.now(timezone.utc)

            data = [
                {
                    **pos,
                    "ingested_timestamp": str(now),
                    "ingested_date": now.date().isoformat(),
                }
                for pos in data
            ]

            body = "\n".join(json.dumps(record) for record in data)

            logger.info(
                "[save_to_s3] Uploading data | " "records=%d | destination=s3://%s/%s",
                count_records,
                self.bucket_name,
                key,
            )

            self.client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=body,
                ContentType="application/json",
            )

            # duration = time.perf_counter() - start

            logger.info(
                "[save_to_s3] Data written successfully | " "records=%d",
                count_records
            )
            return None

        except ClientError as e:
            # duration = time.perf_counter() - start

            logger.error(
                "[save_to_s3] Upload failed | " "records=%d | error=%s",
                count_records
                e,
            )

            # Dead Letter
            self.client.put_object(
                Bucket=self.bucket_name,
                Key=f"dead-letters/{key}",
                Body=body,
                ContentType="application/json",
            )

            logger.error(
                "[save_to_s3] Data written to dead-letter location | "
                "destination=s3://%s/dead-letters/%s",
                self.bucket_name,
                key,
            )
            raise


class AWSSecret(Secret):
    def __init__(self, secret_name: str, region_name: str):
        self.secret_name = secret_name
        self.region_name = region_name

    def get(self) -> APISecret:
        try:
            logger.info(
                "[get_secret_from_aws] Retrieving API secret_id: %s",
                self.secret_name,
                extra={
                    "event": "secrets_retrieval",
                    "secret_id": self.secret_name,
                    "function": self.__name__,
                },
            )

            client = session.client(
                service_name="secretsmanager",
                region_name=self.region_name,
            )

            response = client.get_secret_value(SecretId=self.secret_name)

            logger.info("[get_secret_from_aws] Secrets retrieved successfully")

        except ClientError as e:
            logger.error(
                "[get_secret_from_aws] AWS Secrets Manager error: %s",
                e,
            )
            raise

        except Exception as e:
            logger.error(
                "[get_secret_from_aws] Failed to retrieve credentials: %s",
                e,
            )
            raise

        secret = json.loads(response["SecretString"])

        return APISecret(
            secret_id=self.secret_name,
            api_token=secret.get("T212_API_TOKEN"),
            secret_token=secret.get("T212_SECRET_TOKEN"),
        )
