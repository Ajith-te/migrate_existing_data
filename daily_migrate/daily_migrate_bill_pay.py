import os
import logging
import base64

from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import UTC, datetime
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import pytz

load_dotenv()

client = MongoClient( os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
TM_CSP        = db['tm_csp']
FINVESTA_USERS = db['finvesta_users']
FINVESTA_USERS_DETAILS = db['finvesta_users_details']
MASTER_PIN_CODDE = db['Master_Pincode']
NULL_AGENT      = db['null_agent']
BILLPAY_USER_ENTITY = db['Billpay_user_entity']

'''

Daily migration Script:

1.aadhaarno = encrypt_data(aadhaarno) keep aadhar as it is format xxxxxxxx1234
2.date_of_birth : convert to format same as mongodb collection
3.add updated date as current datetime in finvesta user
4.add iibf filed in finvesta user details yes/no as per mongo db format mapped with field in tm_csp
IIBFCertificate
{0:no,1:yes,2:2}

5.service_type will be updated in finvesta_user_product mapped with field FIcategory in tm_csp 

6. retail_district_id to be mapped with field "districtid"
    retail_state_id get stateid from master pincode based on above "districtid"

is_shg_member will be updated in finvesta_user_KIOSK mapped with  'SghMember' :  document.get('SghMember')


'''


ist_timezone = pytz.timezone('Asia/Kolkata')

def current_time_ist_str():
    return datetime.now(ist_timezone).strftime('%Y-%m-%dT%H:%M:%S%z')


log_filename = 'logs/daily_migrate_bill_pay.log'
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

    finvesta_users = {
            'first_name'    :  document.get('cspname', "-"),
            'mobile_number' :  document.get('mobileno1', "-"),
            'aadhar_number' :  aadhaarno,
            'pan_number'    :  pancard,
            'dob' :  date_of_birth,
            'email_address':  document.get('email1', "-"),
            'father_name'  :  document.get('fathername'),
            'gender' :  gender,
            'marital_status' :  maritialstatus,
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
            'csp_details': {
                    'region': document.get('Region', '-'),
                }
        }
    
    finvesta_users_details = {
            'first_name'    :  document.get('cspname', "-"),
            'mobile_number' :  document.get('mobileno1', "-"),
            'aadhar_number' :  aadhaarno,
            'pan_number'    :  pancard,
            'dob'           :  date_of_birth,
            'email_address' :  document.get('email1', "-"),
            'father_name'   :  document.get('fathername'),
            'gender'        :  gender,
            'marital_status':  maritialstatus,
            'prefix'        :  document.get('prefix'),
            'home_address'  : f"{document.get('address1', '')} {document.get('address2', '')}".strip(),
            "home_district" : master_data.get('District') if master_data else '-',
            "home_sub_district": master_data.get('SubDistrict') if master_data else '-',
            "home_state"    : master_data.get('State') if master_data else '-',
            'home_pincode'  : pincode,

            "retail_address"     : document.get('kiosklocation') +  document.get('kioskgrampanchayat'),
            "retail_village"     : document.get('kioskvillage'),
            "retail_sub_district": master_data_retail_data.get('SubDistrict') if master_data_retail_data else '-',
            "retail_district"    : master_data_retail_data.get('District') if master_data_retail_data else '-',
            "retail_state"       : master_data_retail_data.get('State') if master_data_retail_data else '-',
            "retail_pincode"     : kiosk_pincode_new,
            "retail_district_id" : master_data_retail_data.get('DistrictID') if master_data_retail_data else '-',
            "retail_state_id"    : master_data_retail_data.get('StateID') if master_data_retail_data else '-',

            "census_village_code": document.get('kioskvillagecode'),
            'user_code'          :  document.get('agcode', "-"),
            "user_type"          : "Agent",
            'csp_id'             :  document.get('cspid'),
            'user_migrated'      : True,

            'latitude'           : document.get('latitude'),
            'longitude'          : document.get('longitude'),
            'legal_guardian_name': document.get('LegalGuardian'),
            'mobile_number2'     :  document.get('mobileno2'),
            'pan_name'           : document.get('NameasPan'),
            'nationality'        : document.get('Nationality'),
            'qualification'      : document.get('Qualification'),
            'region'             : document.get('Region'),
            'ssa_name'           : document.get('kioskssaname'),
            'saving_acc_number'  : document.get('cspbankaccountno'),
            'saving_ifsc_code'   : document.get('cspbankifsccode'),
            'saving_acc_holder_name': document.get('cspbankaccountname'),
            'saving_bank_name'   : document.get('cspbankname'),

            'shg_member'         : document.get('SghMember'),
            'rejectreason_ops'   : document.get('rejectreason_ops'),
            'relation_csp'       : document.get('relationwithcsp'),
            'police_verification_recieve' : document.get('policeverification_yn'),
            'police_verification_date' : document.get('PoliceverificationDate'),
            'population_category'      : document.get('populationcategory'),
            'population_covered'       : document.get('populationcovered'),
            'iibf_certificate_number'  : document.get('CertificateNo'),
            'iibf_status'              : document.get('IIBFCertificate'),
            'iibf_date'                : document.get('IibfDate'),
            'iibf_training'            : document.get('IIBFTraining'),
            'iibf_type'                : document.get('IIBFType'),
            'handicap'                 : document.get('Handicap'),
            'savings_acc_bank_name'    : document.get('savingbankname'),
            'fi_Service'               : document.get('FIcategory'),
            'circle_name'              : document.get('bankcircle'),
            'zone_code'                : document.get('bankzone'),
            'bank_region_office'       : document.get('bankregionoffice'),
            'affidavit_file_bank_status': document.get('affidavit_yn'),
            'zone_name'                : document.get('circlezoname'),
            'cir_file_bank'            : document.get('CirReport'),
            'area_name'                : document.get('Areaname'),
            'uin_no'                   : document.get('uinno'),
            'bill_pay_mobile'          : document.get('billpaymobno'),
            'csp_home_address'          : document.get('csphomeaddress'),
            'ds_id'            : document.get('dsid'),
            'mds_id'           : document.get('mdsid'),
            'wealthmanager_id' : document.get('wealthmgrid'),
            'cspaccountno' : document.get('cspaccountno'),
            'retaillandmark'  : document.get('retaillandmark'),
            'retailregion'  : document.get('retailregion'),
            'retailstateid'  : document.get('retailstateid'),
            'retailIdentitytype' : document.get('retailIdentitytype'),
            'retailidentityNumber'  : document.get('retailidentityNumber'),
            'districtid' : document.get('districtid'),
            'retaildistrictid' : document.get('retaildistrictid'),
            'retailsubdistrict' : document.get('retailsubdistrict'),
            'sub_district' : document.get('subdistrict'),
            'retailpincode' : document.get('retailpincode'),
            'homesaddrees1' : document.get('homesaddrees1'),
            'homeaddress2' : document.get('homeaddress2'),
            'homelandmark' : document.get('homelandmark'),
            'homeregion' : document.get('homeregion'),
            'homestateid' : document.get('homestateid'),
            'homedistrictid' : document.get('homedistrictid'),
            'homepincode' : document.get('homepincode'),
            'homeaddressidtype' : document.get('homeaddressidtype'),
            'homeaddressidno' : document.get('homeaddressidno'),
            'homeidentitytype' : document.get('homeidentitytype'),
            'homeidentitynumber'  : document.get('homeidentitynumber'),
            'savingbankname' : document.get('savingbankname'),
            'SghMember' :  document.get('SghMember'),
            'kiosknonssaname' : document.get('kiosknonssaname'),
            'homesubdist'  : document.get('homesubdist'),
            'uinno'  : document.get('uinno'),
            'Network'  : document.get('Network'),
            'ModuleName'  : document.get('ModuleName'),
            'MobileNo3'  : document.get('MobileNo3'), 
            'CirScore'  : document.get('CirScore'), 
            'IIBFDRACertification' : document.get('IIBFDRACertification'),
            'DRACertificateNo'  : document.get('DRACertificateNo'),
            'homelatitude' : document.get('homelatitude'),
            'homelongitude'  : document.get('homelongitude'),
            'ConnectivityType' : document.get('ConnectivityType'),
            'NetworkProvider' : document.get('NetworkProvider'),
            'CompanyName'      : document.get('CompanyName'),
            'OtheractivityRemarks' : document.get('OtheractivityRemarks'),
            'Outlet'           : document.get('Outlet'),
            'Otheractivity'    : document.get('Otheractivity'),
            'Optionalactivity' : document.get('Optionalactivity'),
            'Areaname'       : document.get('Areaname'), 
            'HandicapRemark' : document.get('HandicapRemark'),
            'DeviceType'   : document.get('DeviceType'),
            'IibfDraDate'  : document.get('IibfDraDate'),
            'CompanyID'    : document.get('CompanyID'),
            'email_2'      : document.get('email2'),
            'id_type'      : document.get('idtype'),
            'id_number'    : document.get('idnumber'),
            'census_code'  : document.get('censuscode'),
            'import_id'                 : document.get('importid'),
            'channeldbupdatedate'       :  document.get('channeldbupdatedate'),
            'approveddate_wealthmgr'    :  document.get('approveddate_wealthmgr'),
            'approvedby_wealthmgr'      :  document.get('approvedby_wealthmgr'),
            'rejectreason_wealthmgr'    :  document.get('rejectreason_wealthmgr'),
            'approveddate_ops'          :  document.get('approveddate_ops'),
            'approvedby_ops'            :  document.get('approvedby_ops'),
            'rejectreason_ops'          :  document.get('rejectreason_ops'),
            'lastupdateddate'           :  document.get('lastupdateddate'),
            'lastupdatedby'             :  document.get('lastupdatedby'),
            'deleteremarks'             :  document.get('deleteremarks'),
            'currentcspstatus'          :  document.get('currentcspstatus'),
            'lastreviewdate'            :  document.get('lastreviewdate'),
            'deletecspwithremarks'      :  document.get('deletecspwithremarks'),
            'remarkforactiveinactive'   :  document.get('remarkforactiveinactive'),
            'remarkforactiveinactivechangedby':  document.get('remarkforactiveinactivechangedby'),
            'remarkforactiveinactivechangedate':  document.get('remarkforactiveinactivechangedate'),
            'btccode':  document.get('btccode'),
            'refno':  document.get('refno'),
            'RemarksforUIN':  document.get('RemarksforUIN'),
            'wmremarks'      : document.get('wmremarks'),
            'RmkbyWealthMgr' : document.get('RmkbyWealthMgr'),
            'RemarkbyOps'    : document.get('RemarkbyOps'),
            'Fip_yn'  :  document.get('Fip_yn'),
            'Brmgremail' :  document.get('Brmgremail'),
            'Brmgrmobile' :  document.get('Brmgrmobile'),
            'brmgrphone' :  document.get('brmgrphone'),
            'Nodalfimgremail' :  document.get('Nodalfimgremail'),
            'Nodalfimgrmobile' :  document.get('Nodalfimgrmobile'),
            'regionmgremail' :  document.get('regionmgremail'),
            'cmfiemail' :  document.get('cmfiemail'),
            'zonemgremail' :  document.get('zonemgremail'),
            'bankitsupportemail' :  document.get('bankitsupportemail'),
            'bankitsupportphone' :  document.get('bankitsupportphone'),
            'rbofimgrmobile' :  document.get('rbofimgrmobile'),
            'cpuid' :  document.get('cpuid'),
            'remarks' :  document.get('remarks'),
            'vendor'           :  document.get('vendor'),
            'fipscanner'       :  document.get('fipscanner'),
            'fiastate'         :  document.get('fiastate'),
            'bankregionoffice' :  document.get('bankregionoffice'),
            'areacoveredbycsp' :  document.get('areacoveredbycsp'),
            'boardsize_width'  :  document.get('boardsize_width'),
            'boardsize_height' :  document.get('boardsize_height'),
            'dateofcourier'    :  document.get('dateofcourier'),
            'docateno'         :  document.get('docateno'),
            'verifiedby'       :  document.get('verifiedby'),
            'verifiedOn'       :  document.get('verifiedOn'),
            
            'formsphysicallocation' :  document.get('formsphysicallocation'),
            'podno' :  document.get('podno'),
            'fidsr' :  document.get('fidsr'),
            'fiddispatchdate' :  document.get('fiddispatchdate'),
            'fiddispatchingdate' :  document.get('fiddispatchingdate'),
            'fidstatus' :  document.get('fidstatus'),
            'fidsrno' :  document.get('fidsrno'),
            'fidcourierservice' :  document.get('fidcourierservice'),
            'fiddocateno' :  document.get('fiddocateno'),
            'fidremarks' :  document.get('fidremarks'),
            'fid_courierservice' :  document.get('fid_courierservice'), 
            
            'vender_id' :  document.get('vendorid'),
            'vender' :  document.get('vendor'),
            'vender_mst_name' :  document.get('vendermstname'),
            'vender_mst_landlineno' :  document.get('vendermstlandlineno'),
            'venderemailid' :  document.get('venderemailid'),
            'vendermstmobno' :  document.get('vendermstmobno'),
            'vendermstaddress'  :  document.get('vendermstaddress'),
        }

    return finvesta_users, finvesta_users_details


def transform_document(document):
    date_of_birth_raw = document.get('dateofbirth')
    agent_code = document.get('agcode')

    if agent_code in ['-', '', 'null']:
        # .If agcode is null send alert mail to operation team with cspid (ask to create agcode)
        # Nullagent collection: Store cspid in db with created date, agcode, cspid
        null_agent_data ={
            "csp_id": document.get('cspid', ''),
            "agent_code": agent_code,
            "created_date" : document.get('currentdate', ''),
            }
        insert_id = NULL_AGENT.insert_one(null_agent_data)
        logging.error(f"Agent code was null insert to NULL_AGENT _id: {insert_id.inserted_id} --- csp_id: {document.get('cspid')}")
        return None, None
   
    # If agcode is not null
    # 5.Check ag code in Billpay_user_entity and insert in Finvesta user and Finvesta user details (billpay agent migration script)
    bill_agent_data = BILLPAY_USER_ENTITY.find_one({"usercode": agent_code})
    if not bill_agent_data:
        logging.error(f"Check the billpay_user_entity data was not there in agent_code: {agent_code} --- csp_id: {document.get('cspid')}")
        return None, None
    
    date_of_birth = None
    if date_of_birth_raw:
        try:
            if isinstance(date_of_birth_raw, (int, float)):
                timestamp_sec = date_of_birth_raw / 1000
                date = datetime.fromtimestamp(timestamp_sec, UTC)
                date_of_birth = date.strftime('%Y/%m/%d')

            elif date_of_birth_raw in ['-', '']:
                logging.info(f"Date of birth is {date_of_birth_raw} for usercode: {document.get('usercode')}. Storing without conversion.")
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
        documents_to_copy = TM_CSP.find().sort('currentdate', -1)
        copied_count = 0
        skipped_count = 0
        
        for doc in documents_to_copy:
            finvesta_users,  finvesta_users_details = transform_document(doc)
            if not finvesta_users:
                skipped_count += 1
                continue

            cspid = finvesta_users.get('cspid')
            if not cspid:
                logging.info(f"Document with no cspid. csp_code: {finvesta_users.get('mobile_number')}, agent_code: {finvesta_users.get('user_code')}")
                skipped_count += 1
                continue

            new_user = FINVESTA_USERS.insert_one(finvesta_users)
            finvesta_users_details['user_id'] = new_user.inserted_id

            new_user_details = FINVESTA_USERS_DETAILS.insert_one(finvesta_users_details)
            logging.info(f"Insert the new users. csp_id: {finvesta_users.get('csp_id')}, and user_id: {finvesta_users.get('user_id')}")
            copied_count += 1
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


