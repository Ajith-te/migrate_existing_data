import os
import logging

from pymongo import MongoClient
from dotenv import load_dotenv


load_dotenv()

client = MongoClient( os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
source_collection_1 = db['tm_csp']
source_collection_2 = db['finvesta_users']
target_collection = db['finvesta_users_kiosk']


log_filename = 'logs/finvesta_users_kiosk.log'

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
            'first_name'         :  finvesta_users.get('first_name'),
            'mobile_number'      :  finvesta_users.get('mobile_number'),
            'email_address'      :  finvesta_users.get('email_address'),
            "retail_address"     :  finvesta_users.get('retail_address'),
            "retail_district"    :  finvesta_users.get('retail_district'),
            "retail_sub_district":  finvesta_users.get('retail_sub_district'),
            "retail_pincode"     :  finvesta_users.get('retail_pincode'),
            "retail_village"     :  finvesta_users.get('retail_village'),
            "census_village_code":  finvesta_users.get('census_village_code'),
            "retail_state"       :  finvesta_users.get('retail_state'),
            "retail_district_id" :  finvesta_users.get('retail_district_id'),
            "retail_state_id"    :  finvesta_users.get('retail_state_id'),
            'user_id'            :  str(finvesta_users.get('_id')),
            'latitude'           : document.get('latitude'),
            'longitude'          : document.get('longitude'),
            'ssa_name'           : document.get('kioskssaname'),
            'csp_code'           : document.get('cspcode'),
            'csp_type'           : document.get('CspType'),
            'branch_code'        : document.get('linkbrcode'),
            'branch_name'        : document.get('linkbrname'),
            'upload_brcode'      : document.get('uploadbrcode'),
            'upload_brname'      : document.get('uploadbrname'),
            'kiosk_district'     : document.get('kioskdistrict'),
            'kiosk_grampanchayat': document.get('kioskgrampanchayat'),
            'kiosk_village'      : document.get('kioskvillage'),
            'kiosk_villagecode'  : document.get('kioskvillagecode'),
            'kiosk_subdist'      : document.get('kiosksubdist'),
            'kiosk_city'         : document.get('kioskcity'),
            'kiosk_citycode'     : document.get('kioskcitycode'),
            'kiosk_pincode'      : document.get('kioskpincode'),
            'created_at'         : document.get('createddate'),
            'created_by'         : document.get('createdby'),
        }
    return transformed_document

def transform_document(document):
    finvesta_users = get_finvesta_users(document)
    if not finvesta_users:
        logging.info(f"No user finvesta users, skipping insertion.cspid:{document.get('cspid')}")
        return None
    return format_data(document, finvesta_users)


def copy_finvesta_users_kiosk_data():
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
    copy_finvesta_users_kiosk_data()
