import logging
import os
import boto3
from botocore.exceptions import NoCredentialsError, PartialCredentialsError
from dotenv import load_dotenv


load_dotenv()

ACCESS_KEY = os.getenv('ACCESS_KEY')
SECRET_KEY = os.getenv('SECRET_KEY')
BUCKET_NAME = os.getenv('BUCKET_NAME')


log_filename = 'logs/s3_link.log'
log_dir = os.path.dirname(log_filename)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)


def get_all_link():
    s3 = boto3.client(
        's3',
        region_name='ap-south-1',
        aws_access_key_id=ACCESS_KEY,
        aws_secret_access_key=SECRET_KEY
    )

    folder_name = 'E/CSPDB Files/CSPDocFiles/'
    output_file = 's3_file_links.txt'

    logging.info(f"Fetching files from '{folder_name}' within bucket '{BUCKET_NAME}'...")

    with open(output_file, 'w', encoding='utf-8') as file:
        continuation_token = None
        file_count = 0

        while True:
            if continuation_token:
                response = s3.list_objects_v2(Bucket=BUCKET_NAME, Prefix=folder_name, ContinuationToken=continuation_token)
            else:
                response = s3.list_objects_v2(Bucket=BUCKET_NAME, Prefix=folder_name)

            if 'Contents' in response:
                for obj in response['Contents']:
                    file_url = f"{obj['Key']}"
                    file.write(file_url + '\n')
                    file_count += 1

            if response.get('IsTruncated'):
                continuation_token = response.get('NextContinuationToken')
            
            else:
                break

    logging.info(f"Total number of files found: {file_count}")
    logging.info(f"File links have been successfully written to '{output_file}'.")


if __name__ == "__main__":
    get_all_link()