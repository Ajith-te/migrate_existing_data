import os
import logging

from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

client = MongoClient( os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
source_collection_1 = db['tm_csp']
source_collection_2 = db['finvesta_users']
target_collection = db['branding']


log_filename = 'logs/branding.log'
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


    transformed_document = {
            'user_code'          :  finvesta_users.get('user_code'),
            'csp_id'             :  finvesta_users.get('csp_id'),
            'user_id'            :  str(finvesta_users.get('_id')),
            'brandcourierdate' :  document.get('brandcourierdate'),
            'brandcouriername' :  document.get('brandcouriername'),
            'brandpodno' :  document.get('brandpodno'),
            'brandaddress' :  document.get('brandaddress'),
            'brandreceiveddate' :  document.get('brandreceiveddate'),
            'brandstatus' :  document.get('brandstatus'),
            'brandregion' :  document.get('brandregion'),
            'brandcouriermode' :  document.get('brandcouriermode'),
            'brandingvendorid' :  document.get('brandingvendorid'),
            'brandingvendoraddress1' :  document.get('brandingvendoraddress1'),
            'brandingvendoraddress2' :  document.get('brandingvendoraddress2'),
            'brandingstate' :  document.get('brandingstate'),
            'brandingdistrict' :  document.get('brandingdistrict'),
            'brandingsubdistrict' :  document.get('brandingsubdistrict'),
            'brandingpincode' :  document.get('brandingpincode'),
            'brandingvendormobno' :  document.get('brandingvendormobno'),
            'branddispatchdate' :  document.get('branddispatchdate'),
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
                logging.info(f"Document with user_id: {user_id} already exists in {target_collection.name}, skipping insertion.")
                skipped_count += 1
                continue

            result = target_collection.insert_one(transformed_doc)
            logging.info(f"Inserted (id: {result.inserted_id}, user_id : {user_id}) data into the {target_collection.name}")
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
