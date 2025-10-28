import os
import logging

from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
source_collection_1 = db['tm_user_cspdb']
target_collection_1 = db['tm_user']
target_collection_2 = db['user_roles']


'''
1. if mobile number or email already exist in tm_user then check user type in user role collection :
if user type is same skip insertion
else insert in user role collection with new user type 
 
2. if mobile number or email does not exist in tm_user, insert new entry in tm_user and user role
'''


log_filename = 'logs/admin.log'
log_dir = os.path.dirname(log_filename)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)

user_type_list = {
    4: 'tm',
    5: 'bdops',
    7: 'ch',
    8: 'sh',
    0: 'ops',
}	


def admin_users_role(document):
    
    user_type = document.get('usertype_cspdb')

    if user_type is None:
        logging.info(f"Skipped insertion for mobile: {document.get('mobile_cspdb')} - usertype is None- {user_type}")
        return None
    
    insert_id = admin_tm_users(document, user_type)

    if insert_id is False:
        logging.info(f"Skipped insertion for mobile: {document.get('mobile_cspdb')} - usertype {user_type} already exists.")
        return None

    
    transformed_document = {
            'user_id'            : str(insert_id),
            "usertype"           : user_type,
            "usercode_cspdb"     : document.get('usercode_cspdb'),
            'username_cspdb'     :  document.get('username_cspdb'),
            "stateids"           : document.get('stateids_cspdb'),
            "districtids"        : document.get('districtids_cspdb'),
            "emailid_cspdb"      : document.get('emailid_cspdb'),
            "mobile_cspdb"       : document.get('mobile_cspdb'),
            "usertype_cspdb"     : document.get('usertype_cspdb'),
            "mdsid_cspdb"        : document.get('mdsid_cspdb'),
            "dsid_cspdb"         : document.get('dsid_cspdb'),
            "cspid_cspdb"        : document.get('cspid_cspdb'),
            "wealthmgrid_cspdb"  : document.get('wealthmgrid_cspdb'),
            "bdopsmgrid_cspdb"   : document.get('bdopsmgrid_cspdb'),
            "vendorid_cspdb"     : document.get('vendorid_cspdb'),
            "regionid_cspdb"     : document.get('regionid_cspdb'),
            "lastlogindatetime_cspdb": document.get('lastlogindatetime_cspdb'),
            "lastloginipaddress_cspdb": document.get('lastloginipaddress_cspdb'),
            "status_cspdb"         :document.get('status_cspdb'),
            "createddate_cspdb"    :document.get('createddate_cspdb'),
            "createdby_cspdb"      :document.get('createdby_cspdb'),
            "approveddate_cspdb"   :document.get('approveddate_cspdb'),
            "approvedby_cspdb"     :document.get('approvedby_cspdb'),
            "lastupdateddate_cspdb":document.get('lastupdateddate_cspdb'),
            "lastupdatedby_cspdb"  :document.get('lastupdatedby_cspdb'),
            "login_attempts_cspdb" :document.get('login_attempts_cspdb'),
            "macaddress_cspdb"  : document.get('macaddress_cspdb'),
            "seckey_cspdb"      : document.get('seckey_cspdb'),
            "statehead_cspdb"   : document.get('statehead_cspdb'),
            "circlehead_cspdb"  : document.get('circlehead_cspdb'),
            "userkey_cspdb"     : document.get('userkey_cspdb'),
            "forcechgpwd_cspdb" : document.get('forcechgpwd_cspdb'),
            "RemarkReason_cspdb": document.get('RemarkReason_cspdb'),
            "servicetype_cspdb" : document.get('servicetype_cspdb'),
            "stateids_cspdb"    :document.get('stateids_cspdb'),
            "districtids_cspdb" :document.get('districtids_cspdb'),
            "usercode_cspdb"    : document.get('usercode_cspdb'),
            "username_cspdb"    : document.get('username_cspdb'),
            "password_cspdb"    : document.get('password_cspdb'),
    }

    result = target_collection_2.insert_one(transformed_document)
    logging.info(f"Inserted (id: {result.inserted_id}, admin mobile number : {document.get('mobile_cspdb')}) data into the {target_collection_2.name}")
    return transformed_document


def admin_tm_users(document, user_type):
    """Checks if user exists in tm_user and returns insert_id or skips"""
    existing_user = target_collection_1.find_one({
        '$or': [
            {'mobile_number': document.get('mobile_cspdb')},
            {'emailid': document.get('emailid_cspdb')}
        ]
    })

    if existing_user:
        existing_user_id = existing_user['_id']

        # Check if user_type already assigned
        user_role_exists = target_collection_2.find_one({
            'user_id': str(existing_user_id),
            'usertype': user_type
        })

        if user_role_exists:
            logging.info(f"User with same mobile/email and usertype already exists (mobile: {document.get('mobile_cspdb')}, usertype: {user_type})")
            return False

        return existing_user_id


    transformed_document = {
            'username'      :  document.get('username_cspdb'),
            'password'      :  document.get('password_cspdb'),
            'emailid'       :  document.get('emailid_cspdb'),
            'mobile_number' :  document.get('mobile_cspdb'),
            'aadhar'        :  'null',
            "pan"           :  'null',
            "forcechgpwd"   :  "",
        }
    
    result = target_collection_1.insert_one(transformed_document)
    logging.info(f"Inserted (id: {result.inserted_id}, admin mobile number : {document.get('mobile_cspdb')}) data into the {target_collection_1.name}")
    return result.inserted_id


def copy_admin_users_role_data():
    try:
        documents_to_copy = source_collection_1.find()
        copied_count = 0
        skipped_count = 0

        for doc in documents_to_copy:
            transformed_doc = admin_users_role(doc)
            if not transformed_doc:
                skipped_count += 1
            else:
                copied_count += 1

        logging.info(f"Total of {copied_count} documents copied and {skipped_count} documents skipped due to duplication or missing/invalid data.")

    except Exception as e:
        logging.error(f"An error occurred while copying data: {e}")

    finally:
        try:
            client.close()
            logging.info("MongoDB connection closed.")
        except Exception as e:
            logging.error(f"An error occurred while closing MongoDB connection: {e}")



if __name__ == "__main__":
    copy_admin_users_role_data()


