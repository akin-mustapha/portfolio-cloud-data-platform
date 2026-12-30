
    
def ingest(get_secret, fetch_endpoint, save):
    """
    Ingests data from the Trading212 API and saves it to S3.
    """
    # Get secrets from AWS Secrets Manager
    API_TOKEN, SECRET_TOKEN = get_secret(T212_SECRET_NAME)

    # Fetch data from Trading212 API
    data = fetch_endpoint(API_TOKEN, SECRET_TOKEN)

    # Save data to S3
    save(data, S3_BUCKET_NAME, S3_KEY)