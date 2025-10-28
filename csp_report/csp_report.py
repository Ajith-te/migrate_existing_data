import os
import logging

from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from bson import ObjectId

load_dotenv()

client = MongoClient(os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]

finvesta_users = db['finvesta_users']
finvesta_users_product = db['finvesta_users_product']
finvesta_users_kiosk = db['finvesta_users_kiosk']


os.makedirs('logs', exist_ok=True)
log_filename = 'logs/csp_report.log'
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)

product_docs = list(finvesta_users_product.find({'csp_code_creation': True}))

for doc in product_docs:
    try:
        user_id = doc.get('user_id')
        if not user_id:
            logging.warning(f"Skipping document {doc.get('_id')} due to missing user_id")
            continue

        kiosk_doc = finvesta_users_kiosk.find_one({'user_id': user_id})
        csp_code_details = doc.get('csp_code_details', {})

        update_result = finvesta_users.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {
                'csp_details': {
                    'csp_code': doc.get('csp_code', '-'),
                    'csp_code_status': doc.get('csp_code_status', '-'),
                    'backend_status': doc.get('backend_status', '-'),
                    'csp_code_creation_at': csp_code_details.get('csp_code_creation_date', '-'),
                    'csp_code_activation_date': csp_code_details.get('csp_code_activation_date', '-'),
                    'bank_name': doc.get('product_name', '-'),
                    'region': kiosk_doc.get('region', '-') if kiosk_doc else '-',
                }
            }}
        )

        if update_result.modified_count > 0:
            logging.info(f"Updated csp_details for user_id: {user_id}")
        else:
            logging.warning(f"No update performed for user_id: {user_id}")

    except Exception as e:
        logging.error(f"Error processing finvesta_users_product._id: {doc.get('_id')} - {str(e)}")


