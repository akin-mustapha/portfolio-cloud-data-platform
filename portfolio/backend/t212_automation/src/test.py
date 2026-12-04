from dca import get_account_summary


if __name__ == "__main__":
  print(get_account_summary(database="portfolio-dev", s3_bucket="portfolio-dev-data-lake"))