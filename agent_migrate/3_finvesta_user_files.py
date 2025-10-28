import logging
import os
import uuid
import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv
from pymongo import MongoClient
from datetime import datetime


load_dotenv()

client = MongoClient( os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
source_collection_1 = db['tm_cspdoc']
source_collection_2 = db['finvesta_users']
source_collection_3 = db['tm_csp']
doc_type_check_collection = db['tp_doctype']
target_collection = db['finvesta_users_files']

ACCESS_KEY = os.getenv('ACCESS_KEY')
SECRET_KEY = os.getenv('SECRET_KEY')
BUCKET_NAME =  os.getenv('BUCKET_NAME')
FINVESTA_BUCKET_NAME =  os.getenv('FINVESTA_BUCKET_NAME')


log_filename = 'logs/finvesta_users_file.log'
log_dir = os.path.dirname(log_filename)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)


def get_finvesta_users(document):
    finvesta_users = source_collection_2.find_one({'csp_id': document.get('cspid')})
    if not finvesta_users:
        logging.warning(f"Agent not found in fivesta users, (csp_id: {document.get('cspid')})")
        return False
    
    tm_csp_true = source_collection_3.find_one({'cspid': document.get('cspid')})
    doc_type = doc_type_check_collection.find_one({'doctypeid': document.get('doctypeid')})
    return process_document(document, finvesta_users, doc_type, tm_csp_true)


def check_link_s3(file_key):
    try:

        s3 = boto3.client(
            's3',
            region_name='ap-south-1',
            aws_access_key_id=ACCESS_KEY,
            aws_secret_access_key=SECRET_KEY
        )

        s3.head_object(Bucket=BUCKET_NAME, Key=file_key)
        return True
    
    except ClientError as e:
        logging.error(f"link not found s3: {e})")
        if e.response['Error']['Code'] == '404':
            return False
        else:
            return False


def check_and_copy_s3_file(source_bucket, source_key, dest_bucket, dest_key):
    try:
        s3 = boto3.client(
            's3',
            region_name='ap-south-1',
            aws_access_key_id=ACCESS_KEY,
            aws_secret_access_key=SECRET_KEY
        )

        s3.head_object(Bucket=source_bucket, Key=source_key)
        logging.info(f"File exists in {source_bucket}/{source_key}")

        copy_source = {'Bucket': source_bucket, 'Key': source_key}
        s3.copy(copy_source, dest_bucket, dest_key)
        logging.info(f"File copied to {dest_bucket}/{dest_key}")

        return True

    except ClientError as e:
        if e.response['Error']['Code'] == '404':
            logging.warning(f"File does not exist in {source_bucket}/{source_key}")
            return False
        
        else:
            logging.error(f"Error occurred: {e}")
            return False
        
    except Exception as ex:
        logging.error(f"An unexpected error occurred: {ex}")
        return False



def process_document(document, finvesta_users, doc_type, tm_csp_true):
    old_link = document.get('docpath')

    if old_link.startswith('~'):
        old_link = old_link[1:]

    old_link = old_link.replace("\\", "/")
    convert_link = f'E/CSPDB Files{old_link}'

    source_bucket_name = BUCKET_NAME
    source_file_key = convert_link

    extracted_filename = os.path.basename(convert_link)
    current_datetime = datetime.now().strftime('%Y%m%d%H%M%S')

    new_filename = f"{uuid.uuid4()}-{current_datetime}-{extracted_filename}"

    dest_bucket_name = FINVESTA_BUCKET_NAME
    dest_file_key = f"https://{FINVESTA_BUCKET_NAME}.s3.amazonaws.com/{new_filename}"
    check_link = check_and_copy_s3_file(source_bucket_name, source_file_key, dest_bucket_name, dest_file_key)

    if check_link:
        new_link = dest_file_key

        doc_type_name = doc_type.get('doctypename')
        file_status = {
            'appformreceived_yn'    : tm_csp_true.get('appformreceived_yn'),
            'formcomplete_yn'       : tm_csp_true.get('formcomplete_yn'),
            'policeverification_yn' : tm_csp_true.get('policeverification_yn'),
            'affidavit_yn'          : tm_csp_true.get('affidavit_yn'),
            'csponlineagreement_yn' : tm_csp_true.get('csponlineagreement_yn'),
            'fiddeliever_yn'        : tm_csp_true.get('fiddeliever_yn'),
            'fidmode'               : tm_csp_true.get('fidmode'),
            'incompleteformremarks' : tm_csp_true.get('incompleteformremarks'),
            'activationcomplete_yn' : tm_csp_true.get('activationcomplete_yn'),
            'DocumentStatussales'   : tm_csp_true.get('DocumentStatussales'),
            'DocumentStatusOps'     : tm_csp_true.get('DocumentStatusOps'),
        }
        
        if doc_type_name == '10th DMC':
            transformed_document = {
                'marksheet_file' : new_link,
                'refer_key'     : 'marksheet_file',
                'csp_id'        : finvesta_users.get('csp_id'),
                'user_id'       : str(finvesta_users.get('_id')),
                'file_status'   : file_status
            }
            return transformed_document
        
        elif doc_type_name == 'Affidavitaffidavit_file':
            transformed_document = {
                'affidavit_file' : new_link,
                'refer_key'      : 'affidavit_file',

                'csp_id'        : finvesta_users.get('csp_id'),
                'user_id'       : str(finvesta_users.get('_id')),
                'file_status'   : file_status
            }
            return transformed_document
        
        elif doc_type_name == 'Police Verification':
            transformed_document = {
                'police_verification_file' : new_link,
                'refer_key'       : 'police_verification_file',
                'csp_id'        : finvesta_users.get('csp_id'),
                'user_id'       : str(finvesta_users.get('_id')),
                'file_status'   : file_status
            }
            return transformed_document
        
        else:
            key_name = doc_type_name.lower().replace(" ", "_")

            transformed_document = {
                key_name : new_link,
                'refer_key': key_name,
                'csp_id' : finvesta_users.get('csp_id'),
                'user_id': str(finvesta_users.get('_id')),
                'file_status'   : file_status
            }
            return transformed_document

    logging.warning(f"Agent file not found in AWS S3. (csp_id: {document.get('cspid')}, 's3_link:  {old_link})")
    return False


def copy_finvesta_users_data():
    try:
        documents_to_copy = source_collection_1.find()
        copied_count = 0
        skipped_count = 0

        for doc in documents_to_copy:
            transformed_doc = get_finvesta_users(doc)
            if not transformed_doc:
                skipped_count += 1
                continue

            user_id = transformed_doc.get('user_id')
            new_link = list(transformed_doc.values())[0]
            csp_id = transformed_doc.get('csp_id')   
            refer_key = transformed_doc.get('refer_key')

            old_data = target_collection.find_one({'user_id': user_id, 'csp_id': csp_id})

            if old_data:
                if new_link in old_data.values():
                    logging.warning(f"File with user_id: {user_id} already exists in {target_collection.name}, skipping insertion... (csp_id: {csp_id})")
                    skipped_count += 1
                    continue

                refer_key = transformed_doc.get('refer_key')
                existing_keys = [key for key in old_data.keys() if key.startswith(refer_key)]
                update_data = {}

                if existing_keys:
                    existing_value = old_data.get(existing_keys[0])
                    if isinstance(existing_value, list):
                        update_data[refer_key] = existing_value + [new_link]
                    else:
                        update_data[refer_key] = [existing_value, new_link]
                else:
                    update_data[refer_key] = [new_link]
                
                result = target_collection.update_one({'user_id': user_id, 'csp_id': csp_id}, {'$set': update_data})
                logging.info(f"Added {refer_key} with value {new_link} for user_id: {user_id}, csp_id: {csp_id}. Update count: {result.modified_count}")
                copied_count += 1
                continue
            
            del transformed_doc['refer_key']
            transformed_doc[refer_key] = [new_link]
            result = target_collection.insert_one(transformed_doc)
            logging.info(f"Inserted (id: {result.inserted_id}, user_id: {user_id}, csp_id: {csp_id}) data into {target_collection.name}")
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
    copy_finvesta_users_data()
