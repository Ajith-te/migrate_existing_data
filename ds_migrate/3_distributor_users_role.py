import binascii
import os
import logging
import base64
import random
import string

from pymongo import MongoClient
from dotenv import load_dotenv
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


load_dotenv()

client = MongoClient(os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
source_collection_1 = db['tm_distributor_demo']
source_collection_2 = db['distributor_users']
source_collection_3 = db['distributor_users_details']

target_collection_1 = db['tm_user']
target_collection_2 = db['user_roles']


log_filename = 'logs/distributor_users_role.log'
log_dir = os.path.dirname(log_filename)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)

log_filename = 'logs/distributor_users_role.log'
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)


KEY = os.getenv("CIPHER_KEY")
IV = os.getenv("CIPHER_IV")
KEY = KEY.encode('utf-8')
IV = IV.encode('utf-8')


def random_generate_password():
    """
    Generate a random password with at least 10 characters, ensuring it contains
    at least two lowercase letters, two uppercase letters, two digits, and two special characters.
   
    Returns:
        str: A randomly generated password.
    """
    length = 12
    special_characters = "!@#$%^-_&*"

    password = [
        random.choice(string.ascii_lowercase) for _ in range(2)
    ] + [
        random.choice(string.ascii_uppercase) for _ in range(2)
    ] + [
        random.choice(string.digits) for _ in range(2)
    ] + [
        random.choice(special_characters) for _ in range(2)
    ]

    all_characters = string.ascii_letters + string.digits + special_characters
    password += random.choices(all_characters, k=length - len(password))

    random.shuffle(password)

    return ''.join(password)


def encrypt_data(data):
    cipher = Cipher(algorithms.AES(KEY), modes.CBC(IV), backend=default_backend())
    encryptor = cipher.encryptor()
    padder = padding.PKCS7(algorithms.AES.block_size).padder()
    padded_data = padder.update(data.encode()) + padder.finalize()
    encrypted = encryptor.update(padded_data) + encryptor.finalize()
    return base64.b64encode(encrypted).decode()


def get_distributor_users(document):
    distributor_users = source_collection_2.find_one({'user_code': str(document.get('dscode')), 'dsid': int(document.get('dsid'))})
    if not distributor_users:
        return None
    distributor_users_details = source_collection_3.find_one({'user_code': str(document.get('dscode')), 'dsid': int(document.get('dsid'))})
    if not distributor_users_details:
        return None
    
    return distributor_users, distributor_users_details


def distributor_users_role(document, distributor_users, distributor_users_details):
    insert_id = distributor_users_tm_users(document, distributor_users)
    if not insert_id:
        logging.info(f"Skipping insertion for ds code: {distributor_users.get('user_code')} due to missing user data.")
        return None

    transformed_document = {
            'userid'            :  str(insert_id),
            'username'          : distributor_users.get('aadhaar_name'),
            'emailid'           : distributor_users.get('email_address'),
            'mobile_number'     : distributor_users.get('mobile_number'),
            "dsid"               :  distributor_users.get('dsid'),
            "usercode"           :  distributor_users.get('user_code'),
            "usertype"           :  distributor_users.get('user_type'),
            "parentid"           :  distributor_users.get('parentdsid'),
            "status"             :  distributor_users.get('distributor_status', '')[:1].upper(),
            "createddate"        :  distributor_users.get('ds_added_date_time'),
            "createdby"          :  distributor_users.get('distributor_added_user'),
            "stateids"           : [distributor_users.get('stateids')],
            "districtids"        : [distributor_users.get('districtid')],
            "approveddate"       :  distributor_users_details.get('approveddate'),
            "approvedby"         :  distributor_users_details.get('approvedby'),
            "lastupdatedby"      :  distributor_users_details.get('lastupdatedby'),
            "lastupdateddate"    :  distributor_users_details.get('lastupdateddate'),
            "parentid_billpay"   :  'null',
            "lastlogindatetime"  :  'null',
            "lastloginipaddress" :  'null',
            "reason"             :  'null',
            "UINNO"              :  'null',
            "referalCode"        :  'null',
            "MacRequired"        :  'null',
            "agreeaccept"        :  'null',
            "login_attempts"     :  'null',
            "Designation"        :  'null',
            "reporting_manager"  :  'null',
            "functional_manager" :  'null',
    }

    if insert_id and target_collection_2.find_one({'userid': str(insert_id)}):
        logging.info(f"Document with ds code: {distributor_users.get('user_code')} already exists in {target_collection_2.name}, skipping insertion.")
        return None
    
    result = target_collection_2.insert_one(transformed_document)
    logging.info(f"Inserted (id: {result.inserted_id}, ds code : {distributor_users.get('user_code')}) data into the {target_collection_2.name}")
    return transformed_document


def distributor_users_tm_users(document, distributor_users):
    if target_collection_1.find_one({
        'username': distributor_users.get('aadhaar_name'),
        'emailid': distributor_users.get('email_address'),
        'mobile_number': distributor_users.get('mobile_number')
    }):
        logging.error(f"Document with ds user_code, email, phone: ({distributor_users.get('user_code'), distributor_users.get('email_address')}, {distributor_users.get('mobile_number')}) "f"already exists in {target_collection_1.name}, skipping insertion.")
        return None
    password = random_generate_password()
    transformed_document = {
        'username': distributor_users.get('aadhaar_name'),
        'password': encrypt_data(password),
        'emailid': distributor_users.get('email_address'),
        'mobile_number': distributor_users.get('mobile_number'),
    }

    result = target_collection_1.insert_one(transformed_document)
    logging.info(f"Inserted (id: {result.inserted_id}, ds_code: {distributor_users.get('user_code')}) data into {target_collection_1.name}")
    return result.inserted_id


def transform_document(document):
    distributor_users, distributor_users_details = get_distributor_users(document)
    if not distributor_users and distributor_users:
        logging.info(f"No user finvesta users, skipping insertion.cspid:{document.get('cspid')}")
        return None
            
    return distributor_users_role(document, distributor_users, distributor_users_details)

def copy_distributor_users_role_data():
    try:
        documents_to_copy = source_collection_1.find()
        copied_count = 0
        skipped_count = 0

        for doc in documents_to_copy:
            transformed_doc = transform_document(doc)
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
    copy_distributor_users_role_data()


'''
dsstatus will be mapped as follows:
distributor_users:
distributor_status: "dsstatus"

user_role: 
status: "dsstatus"


--------------------------------------------------
username
password
emailid
mobile_number
aadhar
pan
'''

