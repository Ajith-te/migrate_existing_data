import os
from bson import ObjectId
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

client = MongoClient(os.getenv('MONGO_URI'))
db = client[os.getenv('MANGO_DB_NAME')]
collection = db['finvesta_users']
MASTER_PIN_CODDE = db['Master_Pincode']


def get_master_kiosk_pincode_new(kiosk_pincode_new):
    return MASTER_PIN_CODDE.find_one({'Pincode': kiosk_pincode_new})

def update_pincode_fields():
    try:
        documents = collection.find()
        updated_count = 0

        for doc in documents:
            kiosk_pincode_new = doc.get('retail_pincode')
            if not kiosk_pincode_new:
                continue
            master_data_retail_data = get_master_kiosk_pincode_new(kiosk_pincode_new)
            if not master_data_retail_data:
                continue
            update_data = {
                "retail_sub_district": master_data_retail_data.get('SubDistrict') if master_data_retail_data else None,
                "retail_district": master_data_retail_data.get('District') if master_data_retail_data else None,
                "retail_state": master_data_retail_data.get('State') if master_data_retail_data else None,
                "retail_district_id": master_data_retail_data.get('DistrictID') if master_data_retail_data else None,
                "retail_state_id": master_data_retail_data.get('StateID') if master_data_retail_data else None,
                "user_migrated": True,
            }

            result = collection.update_one({"_id": ObjectId(doc["_id"])}, {"$set": update_data})

            if result.modified_count > 0:
                updated_count += 1

    except Exception as e:
        print(f"An error occurred: {e}")
    
    finally:
        client.close()

if __name__ == "__main__":
    update_pincode_fields()

