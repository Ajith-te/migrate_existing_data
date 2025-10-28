import os
import logging

from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

client = MongoClient( os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
source_collection_1 = db['tm_csp']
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

category_list = {
    '1' : 'General',
    '2'	: 'OBC',
    '3'	: 'SC',
    '4'	: 'ST',
    '5'	: 'Others',
}	

def get_finvesta_users(document):
    finvesta_users = source_collection_2.find_one({'csp_id': document.get('cspid')})
    if not finvesta_users:
        return None
    return finvesta_users

def format_data(document, finvesta_users):

    category = document.get('Category')
    if category:
        try:
            category = int(category)
            category = str(category)
            if category in category_list:
                category = category_list[category]
            else:
                category = '-'
    
        except ValueError:
            category = '-'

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
            "retail_address"     :  finvesta_users.get('retail_address'),
            "retail_district"    :  finvesta_users.get('retail_district'),
            "retail_state"       :  finvesta_users.get('retail_state'),
            "retail_district_id" :  finvesta_users.get('retail_district_id'),
            "retail_state_id"    :  finvesta_users.get('retail_state_id'),
            "retail_sub_district":  finvesta_users.get('retail_sub_district'),
            "retail_pincode"     :  finvesta_users.get('retail_pincode'),
            "retail_village"     :  finvesta_users.get('retail_village'),
            "census_village_code":  finvesta_users.get('census_village_code'),
            'user_code'          :  finvesta_users.get('user_code'),
            'csp_id'             :  finvesta_users.get('csp_id'),
            'user_id'            :  str(finvesta_users.get('_id')),
            'latitude'           : document.get('latitude'),
            'longitude'          : document.get('longitude'),
            'legal_guardian_name': document.get('LegalGuardian'),
            'mobile_number2'     : document.get('mobileno1'),
            'mobile_number3'     : document.get('mobileno2'),
            'pan_name'           : document.get('NameasPan'),
            'category'           : category,
            'nationality'        : document.get('Nationality'),
            'qualification'      : document.get('Qualification'),
            'region'             : document.get('Region'),
            'ssa_name'           : document.get('kioskssaname'),
            'saving_acc_number'  : document.get('cspbankaccountno'),
            'saving_ifsc_code'   : document.get('cspbankifsccode'),
            'saving_acc_holder_name': document.get('cspbankaccountname'),
            'saving_bank_name'   : document.get('cspbankname'),
            'marital_status'     : document.get('Maritalstatus'),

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
            'vendor' :  document.get('vendor'),
            'fipscanner' :  document.get('fipscanner'),
            'fiastate' :  document.get('fiastate'),
            'bankregionoffice' :  document.get('bankregionoffice'),
            'areacoveredbycsp' :  document.get('areacoveredbycsp'),
            'boardsize_width' :  document.get('boardsize_width'),
            'boardsize_height' :  document.get('boardsize_height'),
            'dateofcourier':  document.get('dateofcourier'),
            'docateno' :  document.get('docateno'),
            'verifiedby' :  document.get('verifiedby'),
            'verifiedOn'  :  document.get('verifiedOn'),
            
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
