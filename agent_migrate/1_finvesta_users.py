import os
import logging
import base64

from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime, timezone
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import pytz


load_dotenv()

client = MongoClient( os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
source_collection = db['tm_csp']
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

ist_timezone = pytz.timezone('Asia/Kolkata')

def current_time_ist_str():
    return datetime.now(ist_timezone).strftime('%Y-%m-%dT%H:%M:%S%z')


def is_number(value):
        return isinstance(value, (int, str)) and str(value).isdigit()



def get_master_pincode(document):
    pincode = document.get('pincode', 0)
    district_id = document.get('districtid', 0)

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

    kiosk_pincode_new = document.get('kioskpincode', 0)
    if not is_number(kiosk_pincode_new) or kiosk_pincode_new in ['-', '']:
        kiosk_pincode_new = 0
    else:
        kiosk_pincode_new = int(kiosk_pincode_new)

    master_data_retail_data = get_master_kiosk_pincode_new(kiosk_pincode_new)
    if not master_data_retail_data:
        master_data_retail_data = master_data

    pincode = document.get('pincode', 0)  
    if pincode in ['-', '']:
        pincode = 0

    aadhaarno = document.get('aadhaarno')
    if aadhaarno and aadhaarno not in ['-', '']:
        aadhaarno = 'XXXXXXXX' + aadhaarno[-4:]

    pancard = document.get('pancard')
    if pancard and pancard not in ['-', '']:
        pancard = encrypt_data(pancard)


    transformed_document = {
            'first_name'    :  document.get('cspname', "-"),
            'mobile_number' :  document.get('mobileno1', "-"),
            'aadhar_number' :  aadhaarno,
            'pan_number'    :  pancard,
            'dob' :  date_of_birth,
            'email_address':  document.get('email1', "-"),
            'father_name'  :  document.get('fathername'),
            'gender' :  document.get('gender'),
            'prefix' :  document.get('prefix'),
            'home_address': f"{document.get('address1', '')} {document.get('address2', '')}".strip(),
            "home_district": master_data.get('District') if master_data else '-',
            "home_sub_district": master_data.get('SubDistrict') if master_data else '-',
            "home_state": master_data.get('State') if master_data else '-',
            'home_pincode' : pincode,

            "retail_address": document.get('kiosklocation') +  document.get('kioskgrampanchayat'),
            "retail_village": document.get('kioskvillage'),
            "retail_sub_district": master_data_retail_data.get('SubDistrict') if master_data_retail_data else '-',
            "retail_district": master_data_retail_data.get('District') if master_data_retail_data else '-',
            "retail_state": master_data_retail_data.get('State') if master_data_retail_data else '-',
            "retail_pincode": kiosk_pincode_new,
            "retail_district_id": master_data_retail_data.get('DistrictID') if master_data_retail_data else '-',
            "retail_state_id": master_data_retail_data.get('StateID') if master_data_retail_data else '-',

            "census_village_code": document.get('kioskvillagecode'),
            'user_code' :  document.get('agcode', "-"),
            "user_type": "Agent",
            'csp_id' :  document.get('cspid'),
            'user_migrated': True,
            'created_at': current_time_ist_str(),
            'updated_at': current_time_ist_str(),
        }

    return transformed_document



def transform_document(document):
    date_of_birth_raw = document.get('dateofbirth')
    date_of_birth = None

    if date_of_birth_raw:
        try:
            if date_of_birth_raw in ['-', '']:
                logging.info(f"Date of birth is '-' for csp_id: {document.get('cspid')}. Storing without conversion.")
                date_of_birth = date_of_birth_raw

            elif isinstance(date_of_birth_raw, datetime):
                date_of_birth = date_of_birth_raw.strftime('%Y/%m/%d')

            elif isinstance(date_of_birth_raw, str):
                try:
                    date_of_birth = datetime.strptime(date_of_birth_raw, '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d')
                
                except ValueError as ve:
                    logging.error(f"Failed to parse date of birth {date_of_birth_raw} for csp_id: {document.get('cspid')} - Error: {ve}. Storing as is.")
                    date_of_birth = date_of_birth_raw

        except Exception as e:
            logging.error(f"Failed to process date of birth for csp_id: {document.get('cspid')} - Error: {e}. Storing as is.")
            date_of_birth = date_of_birth_raw

    return format_data(document, date_of_birth)




def copy_finvesta_users_data():
    try:
        documents_to_copy = source_collection.find()
        copied_count = 0
        skipped_count = 0
        required_fields = ['cspid']

        
        for doc in documents_to_copy:
            if not all(field in doc and doc[field] not in ["", "-", " "] for field in required_fields):
                logging.warning(f"No basic data in Document with csp_id: {doc.get('cspid')}, skipping insertion.")
                skipped_count += 1
                continue

            transformed_doc = transform_document(doc)
            if not transformed_doc:
                skipped_count += 1
                continue

            cspid = transformed_doc.get('csp_id')
            if cspid and target_collection.find_one({'csp_id': cspid}):
                logging.info(f"Document with csp_id {cspid} already exists in {target_collection.name}, skipping insertion.")
                skipped_count += 1
                continue

            try:
                result = target_collection.insert_one(transformed_doc)
                logging.info(f"Inserted (id: {result.inserted_id}, cspid: {cspid}) into {target_collection.name}.")
                copied_count += 1
            except Exception as insert_error:
                logging.error(f"Failed to insert document with csp_id {cspid}: {insert_error}")
                skipped_count += 1

        logging.info(f"Total of {copied_count} documents copied and {skipped_count} documents skipped due to duplication or missing/invalid date of birth.")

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



'''

retaildistrictid: map from districtid in tm_csp collection for all documents

based on retaildistrictid autofetch following fileds from master_pincode collection 
     retail_district: fetch from master_pincode collection where districtid ==retail_districtid
     retail_pincode:  fetch from master_pincode collection where districtid ==retail_districtid
     retailstateid: fetch from master_pincode collection where districtid ==retail_districtid

'''