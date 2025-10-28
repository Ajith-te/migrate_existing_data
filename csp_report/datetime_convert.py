import os
import logging

from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone

load_dotenv()

client = MongoClient(os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]

os.makedirs('logs', exist_ok=True)
log_filename = 'logs/datetime_convert_formating.log'
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)

ist_timezone = timezone(timedelta(hours=5, minutes=30))

collections_keys = {
    'finvesta_users': ['submitted_at', 'created_at', 'code_created_at', 'updated_at'],
    'finvesta_users_details': ['updated_at', 'created_at'],
    'finvesta_users_kiosk': ['created_at', 'updated_at'],
    'finvesta_users_product': ['updated_at', 'created_at', 'product_application_submission', 'kiosk_submission', 'ops_kyc_approve_date'],
    'csp_code': ['terminal_mappind_date', 'code_received_date', 'code_activatedate_backend', 'code_activatedate_frontend', 'termapping_req_date'],
}

for collection_name, keys in collections_keys.items():
    collection = db[collection_name]
    for key in keys:
        try:
            docs = collection.find({key: {"$type": "date"}})
            count = 0
            for doc in docs:
                dt = doc.get(key)
                if isinstance(dt, datetime):
                    ist_str = dt.astimezone(ist_timezone).strftime('%Y-%m-%dT%H:%M:%S%z')
                    collection.update_one(
                        {'_id': doc['_id']},
                        {'$set': {key: ist_str}}
                    )
                    count += 1
                    logging.info(f"Updated collection name: {collection_name}. _id: {doc['_id']} | Field: {key} | Value: {ist_str}")
            logging.info(f"collection name -- {collection_name}.{key} — Total updated: {count}")
        
        except Exception as e:
            logging.error(f"Error processing {collection_name}.{key}: {str(e)}")

logging.info(f"Datetime conversion completed ------------------— Total updated")

