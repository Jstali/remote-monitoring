import sys
import json
import moni
import psycopg2
from datetime import date
import os
import datetime

LOG_DIR = os.path.join(os.path.dirname(__file__), '..', 'logs')
os.makedirs(LOG_DIR, exist_ok=True)
LOG_PATH = os.path.join(LOG_DIR, 'application.log')

def log_message(message):
    timestamp = datetime.datetime.now().isoformat()
    with open(LOG_PATH, 'a') as log_file:
        log_file.write(f'[{timestamp}] [destroyApp.py] {message}\n')
    print(message)

connectiondb = psycopg2.connect(
    host="localhost",
    user="postgres",
    password="stali",
    dbname="remote_monitoring",
    port=5432,
)
connectiondb.autocommit = True
cursordb = connectiondb.cursor()
log_message("destroyApp.py connected to PostgreSQL")

json_object = json.loads(sys.argv[1])

e_id = json_object["e_id"]
o_id = json_object["o_id"]

for w, t in moni.show_activity():
    today = date.today()
    sql = 'INSERT INTO "MonitoringDetails" (md_title, md_total_time_seconds, md_date, e_id_id, o_id_id) VALUES (%s, %s, %s, %s, %s)'
    val = (w, t, today, e_id, o_id)
    cursordb.execute(sql, val)
    connectiondb.commit()
    log_message(f"MonitoringDetails insert rows={cursordb.rowcount} title={w}")

