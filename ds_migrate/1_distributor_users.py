import os
import logging
import base64

from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


load_dotenv()

client = MongoClient(os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
source_collection = db['tm_distributor_demo']
target_collection = db['distributor_users']
MASTER_PIN_CODDE = db['Master_Pincode']


log_filename = 'logs/distributor_users.log'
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
    pincode = document.get('pincode', "-")

    if not is_number(pincode) or pincode in ['-', '']:
        pincode = 0
    else:
        pincode = int(pincode)

    master_data = MASTER_PIN_CODDE.find_one({'Pincode': int(pincode)})
    return master_data


dsstatus_list = {
    'A' : 'Active',
    'C'	: 'Close',
    'D'	: 'Dormate',
    'P'	: 'Pending',
    'I'	: 'Inactive',
    'T'	: 'Terminate',
}	

def format_data(document, date_of_birth):
    master_data = get_master_pincode(document) or {}
    if not master_data:
        master_data = {}

    pincode = document.get('pincode', 0)  
    if pincode in ['-', '']:
        pincode = 0

    pancard = document.get('pancard')
    if pancard and pancard not in ['-', '']:
        pancard = encrypt_data(pancard)

    dsstatus = document.get('dsstatus')
    if dsstatus:
        try:
            if dsstatus in dsstatus_list:
                dsstatus = dsstatus_list[dsstatus]
            else:
                dsstatus = '-'
    
        except ValueError:
            dsstatus = '-'    

    usertype = int(document.get('usertype'))
    user_type = ''
    if usertype == 1:
        user_type = 'mds'
    if usertype == 2:
        user_type = 'ds'
    

    transformed_document = {
        "dsid":  document.get('dsid', "-"),
        "dsorgname"     : document.get('dsorgname', "-"),
        "user_code"     : document.get('dscode', "-"),
        "first_name"    : document.get('dsname', "-"),
        "aadhaar_name"  : document.get('dsname', "-"),
        "dob"           : date_of_birth,
        "father_name"   : document.get('fathername', "-"),
        "gender"        : document.get('gender', "-"),
        "prefix"        : document.get('prefix', "-"),
        "pan_number"    : pancard,
        "email_address" : document.get('email', "-"),
        "mobile_number" : document.get('mobileno', "-"),
        "distributor_type": document.get('DsType', "-"),
        "distributor_services_type": "null",
        "distributor_class"        : "null",
        "last_name"                : "null",
        "aadhar_number"            : "null",
        "retail_address"      : document.get('officeaddress', '-'),
        "retail_city_village" : master_data.get('AreaName') if master_data else '-',
        "retail_sub_district" : master_data.get('SubDistrict') if master_data else '-',
        "retail_district"     : master_data.get('District') if master_data else '-',
        "retail_state"        : master_data.get('State') if master_data else '-',
        "retail_pincode"      : document.get('pincode', "-"),
        "retail_district_id"  : document.get('districtid', "-"),
        "retail_state_id"     : master_data.get('StateID') if master_data else '-',

        "home_address"        : document.get('residenceaddress', "-"),
        "organization_name"   : document.get('dsorgname', "-"),
        "remarks"             : document.get('remarks', "-"),
        "ds_added_date_time"  : document.get('createddate', "-"),
        "distributor_added_user_details" : document.get('createdby', "-"),
        "cc_payment_status"   : "Successful",
        "distributor_status"  : dsstatus,
        "ops_vky_status"      : "Approved",
        "distributor_added_user": document.get('createdby', "-"),
        "dsstatus"   : document.get('dsstatus', "-"),
        "usertype"   : document.get('usertype', "-"),
        "status"     : document.get('status', "-"),
        "parentdsid" : document.get('parentdsid', "-"),
        "city"       : document.get('city', "-"),
        "dslocation" : document.get('dslocation', "-"),
        "districtid" : document.get('districtid', "-"),
        "stateids" : master_data.get('StateID') if master_data else '-',
        "pincode"    : document.get('pincode', "-"),
        "fiastatecovered" : document.get('fiastatecovered', "-"),
        "idtype"     : document.get('idtype', "-"),
        "idnumber"   : document.get('idnumber', "-"),
        "user_type"  : user_type,
        'user_migrated': True,
        "payment_details":{
            'ds_request_data':{
                'total_amount': document.get('amount', "-"),
                "paymentreceiptissuancedate": document.get('paymentreceiptissuancedate', "-"),
                "paymentmode"  : document.get('paymentmode', "-"),
                "dateofcashdeposit": document.get('dateofcashdeposit', "-"),
                "dateofcheque" : document.get('dateofcheque', "-"),
                "payableat"    : document.get('payableat', "-"),
                "dateofreceiptofcheque": document.get('dateofreceiptofcheque', "-"),
                "bankname"     : document.get('bankname', "-"),
                "chequeno"     : document.get('chequeno', "-"),
                "bankedtype"   : document.get('bankedtype', "-"),
                }
            }
        }

    return transformed_document


def transform_document(document):
    date_of_birth_raw = document.get('dateofbirth')
    date_of_birth = None

    if date_of_birth_raw:
        try:
            if date_of_birth_raw in ['-', '']:
                logging.info(f"Date of birth is '-' for csp_id: {document.get('dsid')}. Storing without conversion.")
                date_of_birth = date_of_birth_raw

            elif isinstance(date_of_birth_raw, datetime):
                date_of_birth = date_of_birth_raw.strftime('%Y-%m-%d')

            elif isinstance(date_of_birth_raw, str):
                try:
                    date_of_birth = datetime.strptime(date_of_birth_raw, '%Y-%m-%d %H:%M:%S').strftime('%Y-%m-%d')
                
                except ValueError as ve:
                    logging.error(f"Failed to parse date of birth {date_of_birth_raw} for dsid: {document.get('dsid')} - Error: {ve}. Storing as is.")
                    date_of_birth = date_of_birth_raw

        except Exception as e:
            logging.error(f"Failed to process date of birth for csp_id: {document.get('dsid')} - Error: {e}. Storing as is.")
            date_of_birth = date_of_birth_raw

    return format_data(document, date_of_birth)


def copy_distributor_users_data():
    try:

        documents_to_copy = source_collection.find()
        copied_count = 0
        skipped_count = 0
        required_fields = ['dsid', 'dscode']

        for doc in documents_to_copy:
            if not all(field in doc and doc[field] not in ["", "-", " "] for field in required_fields):
                logging.warning(f"No dsid, dscode data in Document with csp_id: {doc.get('dsid')}, skipping insertion.")
                skipped_count += 1
                continue

            transformed_doc = transform_document(doc)
            if not transformed_doc:
                skipped_count += 1
                continue

            user_code = transformed_doc.get('user_code')
            dsid = transformed_doc.get('dsid')
            if user_code and target_collection.find_one({'user_code': user_code , 'dsid': dsid}):
                logging.info(f"Document with ds code: {user_code}--  dsid: {dsid} already exists in {target_collection.name}, skipping insertion.")
                skipped_count += 1
                continue

            try:
                result = target_collection.insert_one(transformed_doc)
                logging.info(f"Inserted (id: {result.inserted_id}, dsid: {dsid}) into {target_collection.name}.")
                copied_count += 1
            except Exception as insert_error:
                logging.error(f"Failed to insert document with dsid {dsid}: {insert_error}")
                skipped_count += 1

        logging.info(f"Total of {copied_count} documents copied and {skipped_count} documents skipped due to duplication or missing dsid, dscode.")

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
    copy_distributor_users_data()



'''
  "dscode": "MD000001",
  "dsname": "FIA",
  "dsorgname": "FIA Technology Services Pvt LTd",
  "dsid": 1,
  "gender": "M",
  "fathername": "Null",
  "dateofbirth": "Null",
  "prefix": "Sh",
  "pancard": "AABCF9386L",
  "mobileno": "8588842091",
  "email": "ops@fiaglobal.com",
  "DsType": "Null",
  "officeaddress": "307, 3rd Floor",
  "residenceaddress": "Vipul Trade Centre",
  "amount"
  "paymentreceiptissuancedate": "Null",
  "paymentmode": "0",
  "dateofcashdeposit": "Null",
  "dateofcheque": "Null",
  "payableat": "Null",
  "dateofreceiptofcheque": "Null",
  "bankname": "Null",
  "chequeno": "Null",
  "bankedtype": "Null",
  "remarks": "Null",
  "createddate": "Null",
  "createdby": "Null",



------ expian the fields -----------------------------------
  "dsstatus": "A",
  "usertype": 1,
  "status": "A",
  "parentdsid": 1,
 
  "city": "Gurgaon",
  "dslocation": "Gurgaon",
  "districtid": 36,
  "pincode": "122018",
  "fiastatecovered": "Haryana",
  "idtype": 6,
  "idnumber": "AABCF9386L",

  
------------------ miss fields fields ---------------------------
  "distributor_services_type": "FI",
  "distributor_class": "individual",
  "last_name": "S",
  "aadhar_number":
  "retail_district": "Erode",
  "retail_sub_district": "Erode",
  "retail_city_village": "Chithode",
  "retail_pincode": "638102",
  "retail_state": "TAMIL NADU",

'''
