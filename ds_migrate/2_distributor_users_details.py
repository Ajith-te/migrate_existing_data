import os
import logging

from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
source_collection_1 = db['tm_distributor_demo']
source_collection_2 = db['distributor_users']
target_collection = db['distributor_users_details']


log_filename = 'logs/distributor_users_details.log'
log_dir = os.path.dirname(log_filename)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)


def get_distributor_users(document):
    distributor_users = source_collection_2.find_one({'user_code': str(document.get('dscode')), 'dsid': int(document.get('dsid'))})
    if not distributor_users:
        return None
    return distributor_users

def format_data(document, distributor_users):

    transformed_document = {
            'user_id'            : str(distributor_users.get('_id')),
            'first_name'         : distributor_users.get('first_name'),
            'pan_number'         : distributor_users.get('pan_number'),
            'dob'                : distributor_users.get('dob'),
            'father_name'        : distributor_users.get('father_name'),
            'gender'             : distributor_users.get('gender'),
            'user_code'          : distributor_users.get('user_code'),
            'aadhaar_name'       : distributor_users.get('aadhaar_name'),
            'email_address'      : distributor_users.get('email_address'),
            'mobile_number_1'    : distributor_users.get('mobile_number'),
            'mobile_number_2'    : document.get('mobileno2'),
            'email_address_2'    : document.get('email2'),
            "dsid"     : distributor_users.get('dsid', "-"),
            "dsorgname"          : distributor_users.get('dsorgname', "-"),
            "prefix"             : distributor_users.get('prefix', "-"),

            "retail_address"     : distributor_users.get('retail_address', "-"),
            'retail_pincode'     : distributor_users.get('retail_pincode', "-"),
            'retail_state'       : distributor_users.get('retail_state', "-"),
            "retail_district"    : distributor_users.get('retail_district', "-"),
            "retail_sub_district": distributor_users.get('retail_sub_district', "-"),
            "retail_city_village": distributor_users.get('retail_city_village', "-"),
            "retail_district_id" : distributor_users.get('retail_district_id', "-"),
            "retail_state_id"    : distributor_users.get('retail_state_id', "-"),

            'home_address'           : distributor_users.get('home_address', "-"),
            'home_landmark'          : 'null',
            'home_pincode'           : distributor_users.get('retail_pincode', "-"),
            'home_region'            : 'null',
            'home_state'             : distributor_users.get('retail_state', "-"),
            'home_district'          : distributor_users.get('retail_district', "-"),
            'home_sub_district'      : distributor_users.get('retail_sub_district', "-"),
            'home_city_village'      : distributor_users.get('retail_city_village', "-"),
            'landlineno'             : document.get('landlineno'),
            'backendcoordinatorname' : document.get('backendcoordinatorname'),
            'backendcoordinatorphone': document.get('backendcoordinatorphone'),
            'backendcoordinatoremail': document.get('backendcoordinatoremail'),
            'addressproof'           : document.get('addressproof'),
            'agreementstatus'        : document.get('agreementstatus'),
            'dateofagreement'        : document.get('dateofagreement'),
            'receivedatbackend_yn'   : document.get('receivedatbackend_yn'),
            'banked_yn'              : document.get('banked_yn'),
            'date'                   : document.get('date'),
            'finalstatus'            : document.get('finalstatus'),
            'accountno'              : document.get('accountno'),
            'dateofcredit'           : document.get('dateofcredit'),
            'savings_account_holder_name'  : document.get('mfbankaccountholdername'),
            'savings_account_number'       : document.get('mfbankaccountno'),
            'savings_account_ifsc_code'    : document.get('mfbankaccountifsccode'),
            'mfapplicationreceived_yn'     : document.get('mfapplicationreceived_yn'),
            'affidavit_yn'          : document.get('affidavit_yn'),
            'approvedby'            : document.get('approvedby'),
            'lastupdatedby'         : document.get('lastupdatedby'),
            'docpath'               : document.get('docpath'),
            'codeactiveatatus'      : document.get('codeactiveatatus'),
            'accounttype'           : document.get('accounttype'),
            'approveddate'          : document.get('approveddate'),
            'channeldbupdatedate'   : document.get('channeldbupdatedate'),
            'lastupdateddate'       : document.get('lastupdateddate'),
    }
    return transformed_document


def transform_document(document):
    distributor_users = get_distributor_users(document)
    if not distributor_users:
        logging.info(f"No user distributor users, skipping insertion.cspid:{document.get('dsid')}")
        return None
    return format_data(document, distributor_users)


def copy_distributor_users_details_data():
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
    copy_distributor_users_details_data()




'''
  "mobileno2": "Null",
  "email2": "Null",
  "landlineno": "Null",
  "backendcoordinatorname": "Null",
  "backendcoordinatorphone": "Null",
  "backendcoordinatoremail": "Null",
  "addressproof": "Null",
  "dateofagreement": "Null",
  "agreementstatus": "P",
  "receivedatbackend_yn": "N",
  "banked_yn": "N",
  "date": "Null",
  "finalstatus": "Null",
  "accountno": "Null",
  "dateofcredit": "Null",
  "txnid": "Null",
  "mfbankaccountholdername": "FIA Technology Pvt. Ltd",
  "mfbankaccountno": "32541170333",
  "mfbankaccountifsccode": "SBIN0002300",
  "mfapplicationreceived_yn": "N",
  "affidavit_yn": "N",
  "channeldbupdatedate": "Null",
  
  "approvedby": "SHAHINA.PARVEEN",
  "lastupdatedby": "SHAHINA.PARVEEN",
  "docpath": "Null",
  "codeactiveatatus": "Null",
  "accounttype": "Null"
  "approveddate": {
    "$date": "2016-03-11T17:42:55.410Z"
  },
  "lastupdateddate": {
    "$date": "2016-03-11T17:42:55.410Z"
  },
}
'''
