import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(os.getenv('MONGO_URI'))
# db = client[os.getenv('MANGO_DB_NAME')]
db = client['FINVESTA_STG']

products_collection = db['products']
bank_collection = db['tp_cspbank']

all_data = list(bank_collection.find())
added_banks = []
existing_banks = []

for bank in all_data:
    try:
        existing_bank = products_collection.find_one({'display_name': bank.get('billpaybankcode')})
        
        if not existing_bank:
            bank_type = 'FI' if bank.get('FiNonFi') == 1 else 'NON_FI' if bank.get('FiNonFi') == 0 else 'UNKNOWN'
            
            new_data = {
                'type': bank_type,
                'name': bank.get('cspbankname'),
                'display_name': bank.get('billpaybankcode'),
            }
            
            result = products_collection.insert_one(new_data)
            added_banks.append(new_data)
        else:
            existing_banks.append(existing_bank)
    except Exception as e:
        print(f"Error processing bank {bank.get('cspbankname')}: {e}")

print(f"Added {len(added_banks)} new banks.")
print(f"Skipped {len(existing_banks)} existing banks.")

