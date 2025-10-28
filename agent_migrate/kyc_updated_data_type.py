import os
import logging

from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()


log_filename = 'logs/kyc_updated_data_type.log'
log_dir = os.path.dirname(log_filename)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)

client = MongoClient( os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
target_collection = db['finvesta_users_files']

updated_count = 0

exclude_keys = {'_id', 'csp_id', 'user_id', 'updated_at'}

for doc in target_collection.find():
    updates = {}

    for key, value in doc.items():
        if key not in exclude_keys and isinstance(value, str):
            updates[key] = [value]

    if updates:
        logging.info(f"Updated the agent: {doc.get('user_id', 'N/A')}")
        updated_count += 1
        target_collection.update_one({"_id": doc["_id"]}, {"$set": updates})

logging.info(f"All string values (except csp_id, user_id) updated to arrays. Total updated documents: {updated_count}")