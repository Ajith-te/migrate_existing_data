import logging
import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

log_filename = 'helper_function/logs/check_file_s3_to_db.log'
log_dir = os.path.dirname(log_filename)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)

MONGO_URI = os.getenv('MONGO_URI')
DB_NAME = os.getenv('MANGO_DB_NAME')
COLLECTION_NAME = 'tm_cspdoc'

def load_links_from_text_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return [line.strip() for line in file.readlines()]

def convert_link_to_db_format(s3_link):
    if s3_link.startswith('E/CSPDB Files'):
        db_link = s3_link.replace('E/CSPDB Files', '').replace('/', '\\')
        db_link = '~' + db_link
    return db_link

def check_links_in_db(links, collection):
    found_links = []
    not_found_links = []

    for s3_link in links:
        db_link = convert_link_to_db_format(s3_link)
        

        data_link = collection.find_one({'docpath': db_link})
        if data_link:
            logging.info(f"Found link: {db_link}, csp_id: {data_link.get('cspid')}")
            found_links.append(db_link)
        
        else:
            logging.info(f"Not Found link: {db_link}")
            not_found_links.append(db_link)

    return found_links, not_found_links

def main():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    text_file_path = 's3_file_links.txt'
    file_links = load_links_from_text_file(text_file_path)

    found_links, not_found_links = check_links_in_db(file_links, collection)

    logging.info(f"Found links: {len(found_links)}")
    for link in found_links:
        logging.info(link)

    logging.info(f"Not found links: {len(not_found_links)}")
    for link in not_found_links:
        logging.info(link)

    client.close()
    logging.info("MongoDB connection closed.")

if __name__ == "__main__":
    main()
