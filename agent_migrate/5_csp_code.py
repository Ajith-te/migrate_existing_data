import os
import logging
from bson import ObjectId
from pymongo import MongoClient
from dotenv import load_dotenv


load_dotenv()

client = MongoClient( os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]

source_collection_1 = db['tm_csp']
source_collection_2 = db['finvesta_users']
target_collection_1 = db['finvesta_users_product']
target_collection_2 = db['csp_code']

products_collection = db['products']
bank_collection = db['tp_cspbank']

admin_data = {
    'user_name': "migrated",
    'user_id' : "migrated",
    'user_type' : "migrated",
    }


log_filename = 'logs/csp_code.log'
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)

# status_csp_db_list = {
#     '1' : 'Draft',               
#     '2' : 'Approval Pending from Wealth Mgr', 
#     '3' : 'Rejected from Wealth Mgr',
#     '4' : 'Approved By TM/WH/SH',
#     '5' : 'Application/KYC-Rejected By Ops',
#     '6' : 'Pending for Activation',
#     '7' : 'Approved/Activated',
#     '99': 'Deleted',
#     '8' : 'Approved and Activated by BDOPS',
#     '9' : 'Rejected by BDOPS',
#     '10': 'Awaited/Pending for Code creation',
#     '11': 'Pending/Incomplete KYC-Received'
# }

csp_type_list = {
    '1'	: 'New',
    '2'	: 'Migrated',
    '3'	: 'Replacement'
} 	

# csp_status_list = {
#     'A': 'Active',
#     'B': 'Backend Config Done',
#     'C': 'Closed',
#     'F': 'Frontend Config Done',
#     'I': 'InActive',
#     'K': 'Blocked',
#     'L': 'Replaced',
#     'P': 'Code created',
#     'R': 'Deactivated & Replaced',
#     'T': 'To Be Replaced',
#     'U': 'Under Config',
#     'V': 'To be Replaced & Deactivated'
# }
    

def get_finvesta_users(document):
    finvesta_users = source_collection_2.find_one({'csp_id': document.get('cspid')})
    if not finvesta_users:
        return None
    return finvesta_users

def finvesta_product_data(document, finvesta_users,  csp_code_creation, csp_type, csp_code_status=None, ):
    cspbankid = document.get('cspbankid')
    bank_check = bank_collection.find_one({'bankid': cspbankid})

    bank_name = bank_check.get('billpaybankcode') if bank_check else "-"
    product = products_collection.find_one({'display_name': bank_name})
    
    product_id = str(product.get('_id')) if product else "-"
    kiosk_status = "approved" if csp_code_creation else "pending"

    status = document.get('status')
    if status:
        try:
            status = int(csp_type)
            if status:
                status_csp_db = status
            else:
                status_csp_db = '-'
    
        except ValueError:
            status_csp_db = '-'

    transformed_document = {
            'user_id'            :  str(finvesta_users.get('_id')),
            'product_id'         :  product_id,
            'bank_name'          :  bank_name,
            "kiosk_tm_approved"  :  True,
            "status"             :  kiosk_status,
            'backend_status'     :  int(csp_type),
            'ops_kyc_approve'    :  document.get('DocumentStatusOps'),
            'tm_kyc_approve_status' :  document.get('DocumentStatussales'),
            'ops_kyc_approved'  :  document.get('approvedby_ops'),
            'ops_kyc_approve_date'  :  document.get('approveddate_ops'),
            'tm_kyc_upload_status'    :  document.get('approvedby_wealthmgr'),
            'tm_kyc_upload_status_date': document.get('approveddate_wealthmgr'),
            'reject_reason_ops'       :  document.get('rejectreason_ops'),
            'reject_reason_tm'        :  document.get('rejectreason_wealthmgr'),
            'csp_code'                :  document.get('cspcode'),
            'csp_type'                :  csp_type,
            'csp_code_creation'       : csp_code_creation,
            'csp_code_details'    : {
                    'csp_code_add_by'     : document.get('createdby'),
                    'csp_code'            :  document.get('cspcode'),
                    'csp_code_status'     : csp_code_status,
                    'csp_code_added_time' : document.get('createddate'),
            },
            'csp_code_status'     : csp_code_status,
            'created_at' :document.get('createddate'),
            'created_by' : document.get('createdby'),
            'status_cspdb': status_csp_db,
            'kiosk_tm_approved_details': admin_data,
            'ops_approved_details' : admin_data,
            "updated_by": admin_data,
    }

    user_id = finvesta_users.get('_id')
    if user_id and target_collection_1.find_one({'user_id': str(user_id)}):
        logging.info(f"Document with user_id: {user_id} already exists in {target_collection_1.name}, skipping insertion.")

        return None

    result = target_collection_1.insert_one(transformed_document)

    source_collection_2.update_one({'_id': ObjectId(finvesta_users.get('_id'))}, {'$set': {
                'csp_details': {
                    'csp_code': document.get('cspcode'),
                    'csp_code_status': csp_code_status,
                    'backend_status': int(csp_type),
                    'csp_code_creation_at': document.get('createddate', '-'),
                    'bank_name': bank_name,
                    'region': document.get('Region', '-'),
                }
            }})

    logging.info(f"Inserted (id: {result.inserted_id}, user_id : {user_id}) data into the {target_collection_1.name}")
    return transformed_document


def csp_code_data(document, finvesta_users, csp_code_creation, terminal_mapping, csp_type,csp_code_status=None):
    product_data = finvesta_product_data(document, finvesta_users, csp_code_creation, csp_type, csp_code_status)
    if not product_data:
        return None
    status = document.get('status')
    if status:
        try:
            status = int(csp_type)
            if status:
                status_csp_db = status
            else:
                status_csp_db = '-'
    
        except ValueError:
            status_csp_db = '-'
    

    transformed_document = {
            'agent_name'         :  finvesta_users.get('first_name'),
            'agent_code'         :  finvesta_users.get('user_code'),
            'user_id'            :  str(finvesta_users.get('_id')),
            'csp_code'           :  document.get('cspcode'),
            'csp_type'           :  csp_type,
            'csp_code_status'           :  csp_code_status,
            'csp_code_activation_date'  :  document.get('CodeActivationDate'),
            'activation_remarks'        :  document.get('ActivationRemark'),
            'od_account_number'         :  document.get('odaccountno'),
            'csp_code_creation'         : csp_code_creation,
            'od_ifsc_code'              :  document.get('odifsccode'),
            'finvesta_users_product_id' :  str(product_data.get('_id')),
            'csp_code_creation_date'    :  document.get('createdby'),
            'csp_agreement_details'     :  {
                'csp_onlinea_greement_y/n' : document.get('csponlineagreement_yn'),
                'csp_agreement_completed_date'   : document.get('CspAgrmtcompletedDate'),
                'csp_agreement_date'    : document.get('CspagreementDate'),
            },
            'terminal_mapping'          :  terminal_mapping,
            'status_cspdb': status_csp_db,
            'backend_status'     :  int(csp_type),
            "csp_code_add_by": admin_data,
            'created_at' :document.get('createddate'),
            'created_by' : document.get('createdby'),
            'code_activation_add_by': admin_data,
            'terminal_mappind_date'     :  document.get('termmappingdate'),
 
            'code_received_date'          :  document.get('codereceiveddate'),
            'code_activatedate_backend'  :  document.get('codeactivatedate_backend'),
            'code_activatedate_frontend' :  document.get('codeactivatedate_frontend'),
            'termapping_req_date'         :  document.get('termappingreqdate'),
        }
    
    
    user_id = finvesta_users.get('_id')
    if user_id and target_collection_2.find_one({'user_id': str(user_id)}):
        logging.info(f"Document with user_id: {user_id} already exists in {target_collection_2.name}, skipping insertion.")
        return None
    source_collection_2.update_one({'_id': ObjectId(finvesta_users.get('_id'))}, {'$set': {
            'csp_details.csp_code_status': csp_code_status,
            'csp_details.backend_status': int(csp_type),
            'csp_details.csp_code_activation_date': document.get('CodeActivationDate'),
            }})
    
    result = target_collection_2.insert_one(transformed_document)
    logging.info(f"Inserted (id: {result.inserted_id}, user_id : {user_id}) data into the {target_collection_2.name}")
    return transformed_document


def transform_document(document):
    """Transform the document by processing the date of birth and retrieving master pincode data."""
    finvesta_users = get_finvesta_users(document)
    if not finvesta_users:
        logging.info(f"No user finvesta users, skipping insertion.cspid:{document.get('cspid')}")
        return None
    
    csp_type = document.get('CspType', '-')
    try:
        csp_type = str(int(csp_type)) if csp_type else '-'
        csp_type = csp_type_list.get(csp_type, '-')
    except ValueError:
        csp_type = '-'


    cspcode = document.get('cspcode')
    if not cspcode or cspcode in ["", "-"]:
        csp_code_creation = False
        csp_code_status = '-'
        return finvesta_product_data(document, finvesta_users, csp_code_creation, csp_type, csp_code_status)

    csp_status = document.get('cspstatus', '').upper()
    if csp_status:
        csp_code_status = csp_status
        csp_code_creation = True

        if csp_status:
            if not document.get('termmappingdate'):
                terminal_mapping = False
                return csp_code_data(document, finvesta_users, csp_code_creation, terminal_mapping, csp_type, csp_code_status)
                    
            terminal_mapping = True
            return csp_code_data(document, finvesta_users, csp_code_creation, terminal_mapping, csp_type, csp_code_status)
        return finvesta_product_data(document, finvesta_users, csp_code_creation, csp_type, csp_code_status)
    
    return None



def no_csp_code_data(document):
    logging.info(f"No data for CSP code, user_code: {document.get('agcode')} csp_id: {document.get('cspid')}")
    return None


def copy_finvesta_product_csp_data():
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
    copy_finvesta_product_csp_data()
