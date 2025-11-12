from __future__ import print_function
import time
import json
import datetime
import sys
import psycopg2
from dateutil import parser
import os
import subprocess

if sys.platform in ['Windows', 'win32', 'cygwin']:
    import win32gui
    import uiautomation as auto

LOG_DIR = os.path.join(os.path.dirname(__file__), '..', 'logs')
os.makedirs(LOG_DIR, exist_ok=True)
LOG_PATH = os.path.join(LOG_DIR, 'application.log')

def log_message(message):
    timestamp = datetime.datetime.now().isoformat()
    with open(LOG_PATH, 'a') as log_file:
        log_file.write(f'[{timestamp}] [moni.py] {message}\n')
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

b = list()
log_message("moni.py connected to PostgreSQL")

class AcitivyList:
    def __init__(self, activities):
        self.activities = activities

    def initialize_me(self):
        activity_list = AcitivyList([])
        with open('activities.json', 'r') as f:
            data = json.load(f)
            activity_list = AcitivyList(
                activities=self.get_activities_from_json(data)
            )

        return activity_list

    def get_activities_from_json(self, data):
        return_list = []
        for activity in data['activities']:

            return_list.append(
                Activity(
                    name=activity['name'],
                    time_entries=self.get_time_entires_from_json(activity),
                )
            )
        self.activities = return_list
        return return_list

    def get_time_entires_from_json(self, data):
        return_list = []
        for entry in data['time_entries']:
            return_list.append(
                TimeEntry(
                    start_time=parser.parse(entry['start_time']),
                    end_time=parser.parse(entry['end_time']),
                    days=entry['days'],
                    hours=entry['hours'],
                    minutes=entry['minutes'],
                    seconds=entry['seconds'],
                )
            )
        self.time_entries = return_list
        return return_list

    def serialize(self):
        return {
            'activities': self.activities_to_json()
        }

    def activities_to_json(self):
        activities_ = []
        for activity in self.activities:
            activities_.append(activity.serialize())

        return activities_


class Activity:
    def __init__(self, name, time_entries):
        self.name = name
        self.time_entries = time_entries

    def serialize(self):
        return {
            'name': self.name,
            'time_entries': self.make_time_entires_to_json()
        }

    def make_time_entires_to_json(self):
        time_list = []
        for time in self.time_entries:
            time_list.append(time.serialize())

        return time_list


class TimeEntry:
    def __init__(self, start_time, end_time, days, hours, minutes, seconds):
        self.start_time = start_time
        self.end_time = end_time
        self.total_time = end_time - start_time
        self.days = days
        self.hours = hours
        self.minutes = minutes
        self.seconds = seconds

    def _get_specific_times(self):
        self.days, self.seconds = self.total_time.days, self.total_time.seconds
        self.hours = self.days * 24 + self.seconds // 3600
        self.minutes = (self.seconds % 3600) // 60
        self.seconds = self.seconds % 60

    def serialize(self):
        return {
            'start_time': self.start_time.strftime("%Y-%m-%d %H:%M:%S"),
            'end_time': self.end_time.strftime("%Y-%m-%d %H:%M:%S"),
            'days': self.days,
            'hours': self.hours,
            'minutes': self.minutes,
            'seconds': self.seconds
        }


def url_to_name(url):
    if not url or '//' not in url:
        return "Unknown"
    string_list = url.split('/')
    return string_list[2] if len(string_list) > 2 and string_list[2] else "Unknown"


def get_active_window():
    _active_window_name = None
    if sys.platform in ['Windows', 'win32', 'cygwin']:
        window = win32gui.GetForegroundWindow()
        _active_window_name = win32gui.GetWindowText(window)
    elif sys.platform == 'darwin':
        try:
            script = '''
                tell application "System Events"
                    set frontApp to first application process whose frontmost is true
                    set appName to name of frontApp
                    if (count of windows of frontApp) is greater than 0 then
                        set windowTitle to name of front window of frontApp
                        if windowTitle is missing value then
                            return appName
                        else
                            return appName & " - " & windowTitle
                        end if
                    else
                        return appName
                    end if
                end tell
            '''
            _active_window_name = subprocess.check_output(
                ['osascript', '-e', script],
                stderr=subprocess.STDOUT
            ).decode('utf-8').strip()
        except subprocess.CalledProcessError as e:
            message = e.output.decode('utf-8').strip() if e.output else str(e)
            log_message(f"macOS active window capture failed: {message}")
            _active_window_name = None
        except Exception as e:
            log_message(f"macOS active window capture error: {e}")
            _active_window_name = None
    else:
        log_message("Active window capture not supported on platform {platform}".format(platform=sys.platform))
        log_message(sys.version)
    return _active_window_name


def get_chrome_url():
    if sys.platform in ['Windows', 'win32', 'cygwin']:
        window = win32gui.GetForegroundWindow()
        chromeControl = auto.ControlFromHandle(window)
        edit = chromeControl.EditControl()
        return 'https://' + edit.GetValuePattern().Value
    elif sys.platform == 'darwin':
        try:
            script = '''
                tell application "Google Chrome"
                    if not (exists (window 1)) then return ""
                    return URL of active tab of window 1
                end tell
            '''
            url = subprocess.check_output(['osascript', '-e', script]).decode('utf-8').strip()
            return url
        except subprocess.CalledProcessError as e:
            log_message(f"macOS Chrome URL capture failed: {e.output.decode('utf-8').strip() if e.output else e}")
        except Exception as e:
            log_message(f"macOS Chrome URL capture error: {e}")
    else:
        log_message("Chrome URL capture not supported on platform {platform}".format(platform=sys.platform))
        log_message(sys.version)
    return None


def show_activity():

    b = list()
    d = list()
    try:
        with open('activities.json', 'r') as jsonfile:
            a = json.load(jsonfile)
            e = a['activities']
    except Exception:
        log_message("No existing activities.json data")
        exit(0)

    for i in e:
        b.append(i['name'])

    tot = 0

    for i in e:
        sed = 0
        for j in i["time_entries"]:
            sed = sed + int(j["minutes"])*60 + \
                int(j["seconds"]) + int(j["hours"])*3600
            tot = tot+sed
        d.append(sed)

    kek = time.strftime("%H:%M:%S", time.gmtime(tot))
    kek = "Time used : "+kek
    log_message(f"Activity summary buckets={b} durations={d}")
    combineBD = zip(b, d)
    zipped_list = list(combineBD)

    return zipped_list


def erase():
    open("activities.json", "w").close()


def record(active_window_name, activity_name, start_time, activeList, first_time, e_id, o_id):
    try:
        al = activeList.initialize_me()
    except Exception:
        log_message('No JSON data available when initializing activity list')

    try:
        while True:
            previous_site = ""
            if sys.platform not in ['linux', 'linux2']:
                new_window_name = get_active_window()
                if new_window_name and 'Google Chrome' in new_window_name:
                    new_window_name = url_to_name(get_chrome_url())
            if sys.platform in ['linux', 'linux2']:
                new_window_name = l.get_active_window_x()
                if 'Google Chrome' in new_window_name:
                    new_window_name = l.get_chrome_url_x()

            if not new_window_name:
                new_window_name = "Unknown"

            if first_time:
                active_window_name = new_window_name
                start_time = datetime.datetime.now()
                first_time = False
                continue

            if active_window_name != new_window_name:
                activity_name = active_window_name or "Unknown"
                al = activity_name
                log_message(f"Active window changed from {active_window_name} to {new_window_name}")
                ct = datetime.datetime.now()
                sql = "INSERT INTO monitoring (m_title, m_log_ts, e_id_id, o_id_id) VALUES (%s, %s, %s, %s)"
                val = (al, ct, e_id, o_id)
                cursordb.execute(sql, val)
                connectiondb.commit()
                log_message(f"monitoring row inserted count={cursordb.rowcount}")

                end_time = datetime.datetime.now()
                time_entry = TimeEntry(start_time, end_time, 0, 0, 0, 0)
                time_entry._get_specific_times()

                exists = False
                for activity in activeList.activities:
                    if activity.name == activity_name:
                        exists = True
                        activity.time_entries.append(time_entry)

                if not exists:
                    activity = Activity(activity_name, [time_entry])
                    activeList.activities.append(activity)
                with open('activities.json', 'w') as json_file:
                    json.dump(activeList.serialize(), json_file,
                              indent=4, sort_keys=True)
                start_time = datetime.datetime.now()
                active_window_name = new_window_name

            time.sleep(1)

    except KeyboardInterrupt:
        with open('activities.json', 'w') as json_file:
            json.dump(activeList.serialize(), json_file,
                      indent=4, sort_keys=True)


def mainRecord(e_id, o_id):
    active_window_name = ""
    activity_name = ""
    start_time = datetime.datetime.now()
    activeList = AcitivyList([])
    first_time = True
    record(active_window_name, activity_name,start_time, activeList, first_time, e_id, o_id)
