import os


import logging
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
finvesta_users = db['finvesta_users']
finvesta_users_product = db['finvesta_users_product']

log_filename = 'logs/duplicate_mobile_check.log'
log_dir = os.path.dirname(log_filename)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)

'''
we need to modify the migration script for duplicates data :
scenario1 :
mobilenumber duplicates and multiple products: need to create one profile in finvesta user  
(based on mobile number )and and store multiple documents in  finvesta product (other collections also ) based on product 


'''

documents = list(finvesta_users.find())

all_mobiles = {}
duplicate_mobile_numbers = []

for doc in documents:
    mobile = doc.get('mobile_number')
    if not mobile or mobile == '-' or mobile == '':
        continue
    
    current_user_id = str(doc.get('_id'))
    if mobile in all_mobiles:
        original_user_id = all_mobiles[mobile]
        data = {'mobile_number': mobile, 'duplicate_user_id': current_user_id, 'original_user_id': original_user_id}

        product_doc = finvesta_users_product.find_one({'user_id': current_user_id})
        if product_doc:
            finvesta_users_product.update_one(
                {'_id': product_doc['_id']},
                {'$set': {'user_id': original_user_id}}
            )
            logging.info(f"finvesta_users_product  -----  Updated user_id in finvesta_users_product from {current_user_id} to {original_user_id}")
        else:
            logging.info(f"finvesta_users_product  -----  No product entry found for duplicate user_id: {current_user_id} | mobile: {mobile}")

        finvesta_users.delete_one({'_id': doc.get('_id')})
        logging.info(f"finvesta_users  -----  Deleted duplicate user document with _id: {doc.get('_id')}")

        duplicate_mobile_numbers.append(data)

    else:
        all_mobiles[mobile] = current_user_id

logging.info(f"Last  ----- Duplicate mobile numbers found and processed: {duplicate_mobile_numbers} | Count: {len(duplicate_mobile_numbers)}")


