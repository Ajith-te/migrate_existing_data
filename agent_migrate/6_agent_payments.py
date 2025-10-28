import os
import logging

from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

client = MongoClient( os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
source_collection_1 = db['tm_csp']
source_collection_2 = db['finvesta_users']
target_collection = db['tm_onboard_agent']


log_filename = 'logs/tm_onboard_agent.log'
log_dir = os.path.dirname(log_filename)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)


def get_finvesta_users(document):
    finvesta_users = source_collection_2.find_one({'csp_id': document.get('cspid')})
    if not finvesta_users:
        return None
    return finvesta_users


def format_data(document, finvesta_users):

    payment_received = document.get('paymentreceived_yn')
    if payment_received:
        try:
            if payment_received == 'Y':
                payment_status = 'successful'
            else:
                payment_status = 'pending'
    
        except ValueError:
            payment_status = 'pending'

    transformed_document = {
        "address"   : finvesta_users.get("home_address"),
        "pincode"   : finvesta_users.get("home_pincode"),
        'user_code' : finvesta_users.get('user_code'), 
        'csp_id'    : finvesta_users.get('csp_id'),
        'user_id'   : str(finvesta_users.get('_id')),
        "customer_details": {
            "customer_name"  : finvesta_users.get("first_name"),
            "customer_email" : finvesta_users.get("email_address"),
            "customer_mobile": finvesta_users.get("mobile_number"), 
            "retail_address" : finvesta_users.get("retail_address"),
            "retail_district": finvesta_users.get("retail_district"),
            "retail_sub_district": finvesta_users.get("retail_sub_district"),
            "retail_pincode" : finvesta_users.get("retail_pincode"),
            "retail_village" : finvesta_users.get("retail_village")
        },
        "payment_details": {
            'total_amount'       :  document.get('totalamount'),
            'payment_status'     :  payment_status,
            'sign_on_amount'     :  document.get('signonamount'),
            'brandpayment_yn'    :  document.get('brandpayment_yn'),
            'paymentreceived_yn' :  document.get('paymentreceived_yn'),
            'fidamount'          :  document.get('fidamount'),
            'etopamount'         :  document.get('etopamount'),
            'etoppaiddate'       :  document.get('etoppaiddate'),
            'fidpaymentreceived' :  document.get('fidpaymentreceived'),
            'Transactionsnapurl' :  document.get('Transactionsnapurl'),
        }
    }
    return transformed_document


def transform_document(document):
    finvesta_users = get_finvesta_users(document)
    if not finvesta_users:
        logging.info(f"No user finvesta users, skipping insertion.cspid:{document.get('cspid')}")
        return None
    return format_data(document, finvesta_users)



def copy_finvesta_users_data():
    try:
        documents_to_copy = source_collection_1.find()
        copied_count = 0
        skipped_count = 0

        for doc in documents_to_copy:
            transformed_doc = transform_document(doc)
            if not transformed_doc:
                skipped_count += 1
                continue

            user_id = transformed_doc.get('user_id')
            if user_id and target_collection.find_one({'user_id': user_id}):
                logging.info(f"Document with user_id: {user_id} already exists in {target_collection.csp_id}, skipping insertion.")
                skipped_count += 1
                continue

            result = target_collection.insert_one(transformed_doc)
            logging.info(f"Inserted (id: {result.inserted_id}, user_id : {user_id}) data into the {target_collection.csp_id}")
            copied_count += 1

        logging.info(f"Total of {copied_count} documents copied and {skipped_count} documents skipped due to duplication or missing/invalid date of birth.")

    except Exception as e:
        logging.error(f"An error occurred while copying data: {e}")


    finally:
        try:
            client.close()
            logging.info("MongoDB connection closed.")
        except Exception as e:
            logging.error(f"An error occurred while closing MongoDB connection: {e}")


if __name__ == "__main__":
    copy_finvesta_users_data()
