import logging
import os
from bson import ObjectId
from flask import Flask
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta


app = Flask(__name__)


log_filename = 'migrate_existing_data_log/scheduler.log'
log_dir = os.path.dirname(log_filename)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(
    filename=log_filename,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)

@app.route('/')
def index():
    return "Migration scheduler is running v1.0"

def schedule_daily_email_check():
    logging.info(f"Initializing scheduler started job: {datetime.now()}")
    scheduler = BackgroundScheduler()
    scheduler.add_job(func = daily_migration_bill_pay_db, trigger="cron", hour=10, minute=37)
    scheduler.start()



# CSP code activation pending emaill send to weekly ( ops/tm/sh  )
def daily_migration_bill_pay_db():
    try:
        logging.info(f"inside the daily_migration_bill_pay_db: {datetime.now()}")

        # csp_pending_list = AGENT_PAYMENT_DATA.find({'csp_code_status' : "Code created", 'csp_code_creation' : True })

        # for data in csp_pending_list:
        #     map_data, status_code = test_user_mapping(data.get("user_id"))
        #     if status_code != 200:
        #         log_data(message="map_data is error", event_type='/scheduler/csp_activation_pending', log_level=logging.ERROR)

        #     recipients = [
        #         {'email': map_data['techperson_email'], 'name': map_data['techperson_name']},
        #         {'email': map_data['sh_email'], 'name': map_data['sh_name']},
        #         # {'email': map_data['rm_email'], 'name': map_data['rm_name']},
        #     ]

        #     for recipient in recipients: 
        #         agent_data = AGENT_PAYMENT_DATA.find({'_id' : ObjectId(data.get("user_id"))})
        #         bank_details = PRODUCTS.find({'_id' : ObjectId(data.get("product_id"))})
        #         html_body = csp_activation_pending_html_head(agent_data, recipient['name'], bank_details.get('display_name', ''))
                
        #         send_email(CSP_ACT_PEND_EMAIL_SUB_HEAD, recipient['email'], html_body)
        #         log_data(message=f"Reminder email sent to {recipient['name']} ({recipient['email']})", 
        #                     event_type='/scheduler_weekly/csp_activation_pending', log_level=logging.INFO)

    except Exception as e:
        logging.error(f"Error in daily_migration_bill_pay_db: {str(e)}", exc_info=True)
