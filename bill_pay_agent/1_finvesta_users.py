import os
import logging
import base64


from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import UTC, datetime
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


load_dotenv()

client = MongoClient( os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
source_collection = db['Billpay_user_entity']
target_collection = db['finvesta_users']
MASTER_PIN_CODDE = db['Master_Pincode']


log_filename = 'logs/finvesta_users.log'
log_dir = os.path.dirname(log_filename)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)


def is_number(value):
        return isinstance(value, (int, str)) and str(value).isdigit()

def get_master_pincode(document):
    pincode = document.get('residencepincode', 0)
    district_id = document.get('residencedistrictid', 0)

    if not is_number(pincode) or pincode in ['-', '']:
        pincode = 0
    else:
        pincode = int(pincode)

    if not is_number(district_id) or district_id in ['-', '']:
        district_id = 0
    else:
        district_id = int(district_id)

    master_data = MASTER_PIN_CODDE.find_one({'Pincode': int(pincode), 'DistrictID': int(district_id)})
    return master_data


def get_master_kiosk_pincode_new(kiosk_pincode_new):
    master_data_retail_data = MASTER_PIN_CODDE.find_one({'Pincode': kiosk_pincode_new})
    return master_data_retail_data


def format_data(document, date_of_birth):
    master_data = get_master_pincode(document) or {}
    if not master_data:
        master_data = {}

    kiosk_pincode_new = document.get('companypincode', 0)
    if not is_number(kiosk_pincode_new) or kiosk_pincode_new in ['-', '']:
        kiosk_pincode_new = 0
    else:
        kiosk_pincode_new = int(kiosk_pincode_new)

    master_data_retail_data = get_master_kiosk_pincode_new(kiosk_pincode_new)
    if not master_data_retail_data:
        master_data_retail_data = master_data

    pincode = document.get('residencepincode', 0)  
    if pincode in ['-', '']:
        pincode = 0

    aadhaarno = document.get('aadharcard')
    if aadhaarno and aadhaarno not in ['-', '']:
        aadhaarno = encrypt_data(aadhaarno)

    pancard = document.get('pancard')
    if pancard and pancard not in ['-', '']:
        pancard = encrypt_data(pancard)
    
    txnpassword = document.get('txnpassword')
    if txnpassword and txnpassword not in ['-', '']:
        txnpassword = encrypt_data(txnpassword)

    password = document.get('password')
    if password and password not in ['-', '']:
        password = encrypt_data(password)

    maritialstatus = document.get('maritialstatus')
    if maritialstatus and maritialstatus not in ['-', '']:
        if maritialstatus in ['M', 'm']:
            maritialstatus = 'Married'
        elif maritialstatus in ['S', 's']:
            maritialstatus = 'Unmarried'

    gender = document.get('gender')
    if gender and gender not in ['-', '']:
        if gender in ['M', 'm']:
            gender = 'Male'
        elif gender in ['F', 'f']:
            gender = 'Female'


    transformed_document = {
            'userid_billpay' :  document.get('userid', "-"),
            'user_code'      :  document.get('usercode', "-"),
            'aadhaar_name'   :  document.get('username', "-"),
            'first_name'     :  document.get('firstname', "-"),
            'middle_name'    :  document.get('middlename', "-"),
            'last_name'      :  document.get('lastname', "-"),
            "user_type"      : "Agent",
            'password'       :  password,
            'email_address'  :  document.get('emailid', "-"),
            'mobile_number'  :  document.get('mobile', "-"),
            'code_created_at':  document.get('code_created_at', "-"),
            'txnpassword'    :  txnpassword,
            'father_name'    :  document.get('fathername'),
            'aadhar_number'  :  aadhaarno,
            'pan_number'     :  pancard,
            'dob'            :  date_of_birth,
            'gender'         :  gender,
            'prefix'         :  document.get('prefix'),
            'marital_status' :  maritialstatus,

            'home_address'   : document.get('residenceaddress1', '-'),
            "home_district"  : master_data.get('District') if master_data else '-',
            "home_sub_district": master_data.get('SubDistrict') if master_data else '-',
            "home_state"     : master_data.get('State') if master_data else '-',
            'home_pincode'   : int(pincode),
            'home_village'   : master_data.get('AreaName') if master_data else '-',
            "home_district_id": document.get('residencedistrictid') if document else '-',
            "home_state_id": master_data_retail_data.get('StateID') if master_data_retail_data else '-',

            "retail_address" : document.get('companyaddress1'),
            "retail_village" : master_data_retail_data.get('AreaName') if master_data_retail_data else '-',
            "retail_sub_district": master_data_retail_data.get('SubDistrict') if master_data_retail_data else '-',
            "retail_district": master_data_retail_data.get('District') if master_data_retail_data else '-',
            "retail_state"   : master_data_retail_data.get('State') if master_data_retail_data else '-',
            "retail_pincode" : int(kiosk_pincode_new),
            "retail_district_id": document.get('companydistrictid') if document else '-',
            "retail_state_id" : master_data_retail_data.get('StateID') if master_data_retail_data else '-',
            'user_migrated' : True,
        }

    return transformed_document


def transform_document(document):
    date_of_birth_raw = document.get('dateofbirth')
    date_of_birth = None

    if date_of_birth_raw:
        try:
            if isinstance(date_of_birth_raw, (int, float)):
                timestamp_sec = date_of_birth_raw / 1000
                date = datetime.fromtimestamp(timestamp_sec, UTC)
                date_of_birth = date.strftime('%Y-%m-%d')

            elif date_of_birth_raw in ['-', '']:
                logging.info(f"Date of birth is '{date_of_birth_raw}' for usercode: {document.get('usercode')}. Storing without conversion.")
                date_of_birth = date_of_birth_raw
            
            else:
                logging.warning(f"Unexpected date format for usercode: {document.get('usercode')}. Storing as is.")
                date_of_birth = date_of_birth_raw

        except Exception as e:
            logging.error(f"Failed to process date of birth for usercode: {document.get('usercode')} - Error: {e}. Storing as is.")
            date_of_birth = date_of_birth_raw

    return format_data(document, date_of_birth)


def copy_finvesta_users_data():
    try:
        documents_to_copy = source_collection.find()
        copied_count = 0
        skipped_count = 0
        required_fields = ['usercode']

        
        for doc in documents_to_copy:
            if not all(field in doc and doc[field] not in ["", "-", " "] for field in required_fields):
                logging.warning(f"No basic data in Document with user_code: {doc.get('usercode')}, skipping insertion.")
                skipped_count += 1
                continue

            transformed_doc = transform_document(doc)
            if not transformed_doc:
                skipped_count += 1
                continue

            user_code = transformed_doc.get('user_code')
            if not user_code:
                logging.info(f"Document with no user_code full data: {transformed_doc}")
                skipped_count += 1
                continue

            exsing_user = target_collection.find_one({'user_code': user_code})
            if not exsing_user:
                logging.info(f"Document with user_code {user_code} not exists in {target_collection.name}, skipping insertion.")
                skipped_count += 1
                continue

            try:
                result = target_collection.update_one({'user_code': user_code}, {"$set": transformed_doc})
                if result.modified_count > 0:
                    logging.info(f"Updated document with user_code: {user_code} in {target_collection.name}.")
                    copied_count += 1
                
                else:
                    logging.info(f"No changes made for user_code {user_code}, possibly identical data.")
           
            except Exception as insert_error:
                logging.error(f"Failed to update document with user_code {user_code}: {insert_error}")
                skipped_count += 1

            logging.info(f"Total of {copied_count} documents updated and {skipped_count} documents skipped due to duplication or missing/invalid data.")
                
    except Exception as e:
        logging.error(f"An error occurred while copying data: {e}")


    finally:
        try:
            client.close()
            logging.info("MongoDB connection closed.")
        except Exception as e:
            logging.error(f"An error occurred while closing MongoDB connection: {e}")


KEY = os.getenv("CIPHER_KEY")
IV = os.getenv("CIPHER_IV")
KEY = KEY.encode('utf-8')
IV = IV.encode('utf-8')

def validate_key_size(key):
    if len(key) not in {16, 24, 32}:
        raise ValueError("Invalid key size for AES. Must be 16, 24, or 32 bytes.")

validate_key_size(KEY)

def encrypt_data(data):
    
    cipher = Cipher(algorithms.AES(KEY), modes.CBC(IV), backend=default_backend())
    encryptor = cipher.encryptor()
    padder = padding.PKCS7(algorithms.AES.block_size).padder()
    padded_data = padder.update(data.encode()) + padder.finalize()
    encrypted = encryptor.update(padded_data) + encryptor.finalize()
    return base64.b64encode(encrypted).decode()


if __name__ == "__main__":
    copy_finvesta_users_data()


