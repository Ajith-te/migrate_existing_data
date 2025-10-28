import os
import logging

from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

client = MongoClient( os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
source_collection_1 = db['Billpay_user_entity']
source_collection_2 = db['finvesta_users']
target_collection = db['finvesta_users_details']


log_filename = 'logs/finvesta_users_details.log'
log_dir = os.path.dirname(log_filename)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)


def get_finvesta_users(document):
    finvesta_users = source_collection_2.find_one({'user_code': document.get('usercode')})
    if not finvesta_users:
        return None
    return finvesta_users

def format_data(document, finvesta_users):


    transformed_document = {
            'first_name'         :  finvesta_users.get('first_name'),
            'mobile_number'      :  finvesta_users.get('mobile_number'),
            'aadhar_number'      :  finvesta_users.get('aadhar_number'),
            'pan_number'         :  finvesta_users.get('pan_number'),
            'dob'                :  finvesta_users.get('dob'),
            'email_address'      :  finvesta_users.get('email_address'),
            'father_name'        :  finvesta_users.get('father_name'),
            'gender'             :  finvesta_users.get('gender'),
            
            'home_address'       :  finvesta_users.get('home_address'),
            "home_district"      :  finvesta_users.get('home_district'),
            "home_sub_district"  :  finvesta_users.get('home_sub_district'),
            "home_state"         :  finvesta_users.get('home_state'),
            'home_pincode'       :  finvesta_users.get('home_pincode'),
            'home_village'       :  finvesta_users.get('home_village'),
            'home_district_id'   :  finvesta_users.get('home_district_id'),
            'home_state_id'      :  finvesta_users.get('home_state_id'),
        
            "retail_address"     :  finvesta_users.get('retail_address'),
            "retail_district"    :  finvesta_users.get('retail_district'),
            "retail_state"       :  finvesta_users.get('retail_state'),
            "retail_district_id" :  finvesta_users.get('retail_district_id'),
            "retail_state_id"    :  finvesta_users.get('retail_state_id'),
            "retail_sub_district":  finvesta_users.get('retail_sub_district'),
            "retail_pincode"     :  finvesta_users.get('retail_pincode'),
            "retail_village"     :  finvesta_users.get('retail_village'),
            'user_code'          :  finvesta_users.get('user_code'),
            'userid_billpay'     :  finvesta_users.get('userid_billpay'),
            'user_id'            :  str(finvesta_users.get('_id')),
            'marital_status'     :  finvesta_users.get('marital_status'),

            'latitude'           : document.get('Latitude_x', '-'),
            'longitude'          : document.get('Longitude_x', '-'),
            'legal_guardian_name': document.get('LegalGuardian', '-'),

            'aadharcard_billpay' : finvesta_users.get('aadhar_number'),
            'pancard_billpay'    : finvesta_users.get('pan_number'),
            'dateofbirth_billpay': finvesta_users.get('dob'),
            'password_billpay'   : finvesta_users.get('password', '-'),
            'txnpassword_billpay': finvesta_users.get('txnpassword', '-'),

            'userid_billpay'     : document.get('userid', '-'),
            'usercode_billpay'   : document.get('usercode', '-'),
            'username_billpay'   : document.get('username', '-'),
            'usertype_billpay'   : document.get('usertype', '-'),
            'parentid_billpay'   : document.get('parentid', '-'),
            'mgrtype_billpay'    : document.get('mgrtype', '-'),
            'emailid_billpay'    : document.get('emailid', '-'),
            'mobile_billpay'     : document.get('mobile', '-'),
            'lastlogindatetime_billpay': document.get('lastlogindatetime', '-'),
            'lastloginipaddress_billpay': document.get('lastloginipaddress', '-'),
            'forcechgpwd_billpay': document.get('forcechgpwd', '-'),
            'status_billpay'     : document.get('status', '-'),
            'createddate_billpay': document.get('createddate', '-'),
            'createdby_billpay'  : document.get('createdby', '-'),
            'approveddate_billpay': document.get('approveddate', '-'),
            'approvedby_billpay'  : document.get('approvedby', '-'),
            'lastupdateddate_billpay': document.get('lastupdateddate', '-'),
            'lastupdatedby_billpay': document.get('lastupdatedby', '-'),
            'reason_billpay'      : document.get('reason', '-'),
            'login_attempts_billpay': document.get('login_attempts', '-'),
            'agreeaccept_billpay': document.get('agreeaccept', '-'),
            'mobotp_billpay'     : document.get('mobotp', '-'),
            'otpstatus_billpay'  : document.get('otpstatus', '-'),
            'mobpwd_billpay'     : document.get('mobpwd', '-'),
            'FirstOTP_billpay'   : document.get('FirstOTP', '-'),
            'ismobproc_billpay'  : document.get('ismobproc', '-'),
            'imino_billpay'      : document.get('imino', '-'),
            'istermcon_billpay'   : document.get('istermcon', '-'),
            'userTypeCode_billpay': document.get('userTypeCode', '-'),
            'CustGrpCode_billpay' : document.get('CustGrpCode', '-'),
            'CustomerAccGrp_billpay': document.get('CustomerAccGrp', '-'),
            'UINNO_billpay'      : document.get('UINNO', '-'),
            'referalCode_billpay': document.get('referalCode', '-'),
            'MacRequired_billpay': document.get('MacRequired', '-'),
            'Reactive_billpay'   : document.get('Reactive', '-'),
            'Longitude_x_billpay': document.get('Longitude_x', '-'),
            'Latitude_x_billpay' : document.get('Latitude_x', '-'),
            'entityid_billpay'   : document.get('entityid', '-'),
            'prefix_billpay'     : document.get('prefix', '-'),
            'firstname_billpay'  : document.get('firstname', '-'),
            'middlename_billpay' : document.get('middlename', '-'),
            'lastname_billpay'   : document.get('lastname', '-'),
            'fathername_billpay' : document.get('fathername', '-'),
            'mothername_billpay' : document.get('mothername', '-'),
            'gender_billpay'     : document.get('gender', '-'),
            'maritialstatus_billpay': document.get('maritialstatus', '-'),
            'companyname_billpay': document.get('companyname', '-'),
            'companyaddress1_billpay': document.get('companyaddress1', '-'),
            'companyaddress2_billpay': document.get('companyaddress2', '-'),
            'companyaddress3_billpay': document.get('companyaddress3', '-'),
            'companycity_billpay': document.get('companycity', '-'),
            'companydistrictid_billpay': document.get('companydistrictid', '-'),
            'companypincode_billpay': document.get('companypincode', '-'),
            'companytelephone_billpay': document.get('companytelephone', '-'),
            'residenceaddress1_billpay': document.get('residenceaddress1', '-'),
            'residenceaddress2_billpay': document.get('residenceaddress2', '-'),
            'residenceaddress3_billpay': document.get('residenceaddress3', '-'),
            'residencecity_billpay': document.get('residencecity', '-'),
            'residencedistrictid_billpay': document.get('residencedistrictid', '-'),
            'residencepincode_billpay': document.get('residencepincode', '-'),
            'residencetelephone_billpay': document.get('residencetelephone', '-'),
            'addmargintolimit_billpay': document.get('addmargintolimit', '-'),
            'availablelimit_billpay': document.get('availablelimit', '-'),
            'margintypeid_billpay': document.get('margintypeid', '-'),
            'accorddate_billpay': document.get('accorddate', '-'),
            'accountnumber_billpay': document.get('accountnumber', '-'),
            'ifsccode_billpay': document.get('ifsccode', '-'),
            'branchname_billpay': document.get('branchname', '-'),
            'bankname_billpay': document.get('bankname', '-'),
            'wealthmgrid_billpay': document.get('wealthmgrid', '-'),
            'addressproveid_billpay': document.get('addressproveid', '-'),
            'addressproveimage_billpay': document.get('addressproveimage', '-'),
            'identityproveid_billpay': document.get('identityproveid', '-'),
            'identityproveimage_billpay': document.get('identityproveimage', '-'),
            'competitionid_billpay': document.get('competitionid', '-'),
            'competitionname_billpay': document.get('competitionname', '-'),
            'boundlimit_billpay': document.get('boundlimit', '-'),
            'applicationform_billpay': document.get('applicationform', '-'),
            'enrolltype_billpay': document.get('enrolltype', '-'),
            'spouse_billpay': document.get('spouse', '-'),
            'idproofurl_billpay': document.get('idproofurl', '-'),
            'addressproofurl_billpay': document.get('addressproofurl', '-'),
            'applicationurl_billpay': document.get('applicationurl', '-'),
            'boondreseon_billpay': document.get('boondreseon', '-'),
            'bondby_billpay': document.get('bondby', '-'),
            'bonddate_billpay': document.get('bonddate', '-'),
            'ValidPanName_billpay': document.get('ValidPanName', '-'),
            'LegalGuardian_billpay': document.get('LegalGuardian', '-'),
            'Longitude_y_billpay': document.get('Longitude_y', '-'),
            'Latitude_y_billpay': document.get('Latitude_y', '-'),
            'AccountType_billpay': document.get('AccountType', '-')
        }
    return transformed_document


def transform_document(document):
    finvesta_users = get_finvesta_users(document)
    if not finvesta_users:
        logging.info(f"No user finvesta users, skipping insertion.usercode:{document.get('usercode')}")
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

            user_code = transformed_doc.get('user_code')
            exsing_user = source_collection_2.find_one({'user_code': user_code})
            if not exsing_user:
                logging.info(f"Document with user_code {user_code} not exists in {target_collection.name}, skipping insertion.")
                skipped_count += 1
                continue
            
            result = target_collection.update_one({'user_id': str(exsing_user.get('_id'))}, {"$set": transformed_doc})
            if result.modified_count > 0:
                logging.info(f"Updated document with user_code: {user_code} in {target_collection.name}.")
                copied_count += 1
            
            else:
                skipped_count += 1
                logging.info(f"No changes made for user_code {user_code}, possibly identical data.")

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
