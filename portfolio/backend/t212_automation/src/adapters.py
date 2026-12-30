import logging
from logging import LOG_LEVEL
# Logging Configuration
logger = logging.getLogger()
logger.setLevel(LOG_LEVEL)


def athen_exec_sql(sql):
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
    return df
  except Exception as e:
    logger.error(
        "[get_latest_position] Athena query failed: %s",
        e,
    )
    return None

