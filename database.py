from pymongo import MongoClient
from pymongo.server_api import ServerApi
from config import MONGODB_URI,DB_Name
import json
import re
import datetime

mongodb_client=MongoClient(MONGODB_URI, server_api=ServerApi('1'))
db=mongodb_client[DB_Name]
tasks_collection=db['tasks']
contacts_collection=db['contacts']
class DBHelper:

    def __init__(self, db_name='delegate_ai'):
        self.client = MongoClient(MONGODB_URI, server_api=ServerApi('1'))
        self.db = self.client[db_name]
        print('[DBHelper] Connection Created')

    def select_collection(self, collection_name='users'):
        self.collection = self.db[collection_name]
        print('[DBHelper] Collection Selected:', collection_name)

    # save can be anyname of your choice
    def save(self, document):
       inserted_id = self.collection.insert_one(document)
       print('[DBHelper] Document Saved. Id is:', inserted_id)
       return inserted_id
    def save_many(self, documents):
        inserted_id = self.collection.insert_many(documents)
        print('[DBHelper] Documents Saved.')
        return inserted_id
    
    # retrieve can be anyname of your choice eg: fetch, query
    def retrieve(self, condition=None):
        # result = self.collection.find()
        result = self.collection.find(condition)
        print('[DBHelper] Documents Retrieved. result is:', result)

        # for document in result:
        #     print(document)

        return result

    def update(self, condition=None, document_to_update=None):
        result = self.collection.update_one(
            condition,
            {
                '$set': document_to_update
            }
        )
        print('[DBHelper] Document Updated', result)
        return result


    def delete(self, condition):
        result = self.collection.delete_one(condition)
        print('[DBHelper] Document Deleted', result)
        return result

# Function to save contacts
def save_contacts():
    file=open('contacts.json','r')
    contacts=file.read()
    contacts_dictionary=json.loads(contacts)
    print(contacts_dictionary,type(contacts_dictionary))
    # Capture list of contacts from Json
    contacts_to_save=contacts_dictionary['contacts']
    db_helper=DBHelper()
    db_helper.select_collection('contacts')
    db_helper.save_many(contacts_to_save)
    print('contacts saved successfully.')



# Contact CRUD — backs "CRUD operations for contacts"
# ---------------------------------------------------------------------------

def upsert_contact(name, phone):
    """Create a contact, or update its phone number if the name already exists."""
    name = name.strip().lower()
    existing = contacts_collection.find_one({'name': name})
    if existing:
        contacts_collection.update_one({'name': name}, {'$set': {'phone': phone}})
        return 'updated'
    contacts_collection.insert_one({'name': name, 'phone': phone})
    return 'created'


def get_contact(name):
    return contacts_collection.find_one({'name': name.strip().lower()})


def delete_contact(name):
    result = contacts_collection.delete_one({'name': name.strip().lower()})
    return result.deleted_count > 0


def list_contacts():
    return list(contacts_collection.find())


def count_contacts():
    return contacts_collection.count_documents({})



# Task queries — backs natural-language date & status filters
# ---------------------------------------------------------------------------

VALID_STATUSES = {'pending', 'calling', 'completed', 'failed'}
VALID_ACTIONS = {'call', 'email', 'message', 'others'}
VALID_DATE_FILTERS = {'today', 'yesterday', 'this_week', 'last_week', 'this_month', 'all'}


def _date_range_for(date_filter):
    """Return (start, end) datetimes for a named relative period. None means no filter."""
    if not date_filter or date_filter == 'all':
        return None

    now = datetime.datetime.now()
    today_start = datetime.datetime(now.year, now.month, now.day)

    if date_filter == 'today':
        return today_start, today_start + datetime.timedelta(days=1)

    if date_filter == 'yesterday':
        start = today_start - datetime.timedelta(days=1)
        return start, today_start

    if date_filter == 'this_week':
        start = today_start - datetime.timedelta(days=today_start.weekday())
        return start, start + datetime.timedelta(days=7)

    if date_filter == 'last_week':
        this_week_start = today_start - datetime.timedelta(days=today_start.weekday())
        start = this_week_start - datetime.timedelta(days=7)
        return start, this_week_start

    if date_filter == 'this_month':
        start = datetime.datetime(now.year, now.month, 1)
        if now.month == 12:
            end = datetime.datetime(now.year + 1, 1, 1)
        else:
            end = datetime.datetime(now.year, now.month + 1, 1)
        return start, end

    return None


# def get_tasks(status=None, action=None, date_filter=None, name=None, date_field='created_at'):
#     """Fetch tasks matching optional status / action / relative-date / contact-name filters."""
#     query = {}

#     if status and status != 'all':
#         query['status'] = status

#     if action and action != 'all':
#         query['action'] = action

#     if name:
#         query['name'] = {'$regex': f'^{name.strip()}$', '$options': 'i'}

#     date_range = _date_range_for(date_filter)
#     if date_range:
#         start, end = date_range
#         query[date_field] = {'$gte': start, '$lt': end}

#     return list(tasks_collection.find(query).sort('created_at', -1))


# def count_tasks(status=None, action=None, date_filter=None, name=None, date_field='created_at'):
#     query = {}

#     if status and status != 'all':
#         query['status'] = status
#     if action and action != 'all':
#         query['action'] = action
#     if name:
#         query['name'] = {'$regex': f'^{name.strip()}$', '$options': 'i'}

#     date_range = _date_range_for(date_filter)
#     if date_range:
#         start, end = date_range
#         query[date_field] = {'$gte': start, '$lt': end}

#     return tasks_collection.count_documents(query)

PRIORITY_RANK = {'high': 0, 'medium': 1, 'low': 2}
VALID_PRIORITIES = set(PRIORITY_RANK)


def normalize_priority(value, default='medium'):
    value = (value or '').strip().lower()
    return value if value in VALID_PRIORITIES else default


def _build_task_query(status=None, action=None, date_filter=None, name=None,
                      date_field='created_at', priority=None):
    query = {}
    if status and status != 'all':
        query['status'] = status
    if action and action != 'all':
        query['action'] = action
    if name:
        query['name'] = {'$regex': f'^{re.escape(name.strip())}$', '$options': 'i'}
    if priority and priority != 'all':
        if priority == 'medium':
            query['$or'] = [{'priority': 'medium'}, {'priority': {'$exists': False}}]
        else:
            query['priority'] = priority
    date_range = _date_range_for(date_filter)
    if date_range:
        start, end = date_range
        query[date_field] = {'$gte': start, '$lt': end}
    return query


def get_tasks(status=None, action=None, date_filter=None, name=None, date_field='created_at',
              priority=None, sort_by='newest'):
    query = _build_task_query(status, action, date_filter, name, date_field, priority)
    tasks = list(tasks_collection.find(query).sort('created_at', -1))
    if sort_by == 'priority':
        tasks.sort(key=lambda t: PRIORITY_RANK.get(t.get('priority', 'medium'), 1))
    return tasks


def count_tasks(status=None, action=None, date_filter=None, name=None, date_field='created_at',
                priority=None):
    query = _build_task_query(status, action, date_filter, name, date_field, priority)
    return tasks_collection.count_documents(query)


def find_tasks_by_ref(title=None, name=None):
    query = {}
    if title:
        query['title'] = {'$regex': re.escape(title.strip()), '$options': 'i'}
    if name:
        query['name'] = {'$regex': f'^{re.escape(name.strip())}$', '$options': 'i'}
    if not query:
        return []
    return list(tasks_collection.find(query).sort('created_at', -1))


def update_task_fields(task_id, set_fields, unset_fields=None):
    update = {}
    if set_fields:
        update['$set'] = set_fields
    if unset_fields:
        update['$unset'] = {key: '' for key in unset_fields}
    if update:
        tasks_collection.update_one({'_id': task_id}, update)


def delete_task_by_id(task_id):
    return tasks_collection.delete_one({'_id': task_id}).deleted_count

def get_dashboard_metrics():
    """Live counters shown on the dashboard (Task 4). Extend this dict to add new tiles."""
    return {
        'TOTAL CALLS': count_tasks(action='call'),
        'TOTAL TASKS': count_tasks(),
        'CALLS FAILED': count_tasks(action='call', status='failed'),
        'TOTAL CONTACTS': count_contacts(),
        'CALLS IN PROGRESS': count_tasks(action='call', status='calling'),
        'CALLS COMPLETED': count_tasks(action='call', status='completed'),
    }


def get_call_volume_by_day(days=14):
    """Calls created per day for the last `days` days (days with no calls count as 0), split by outcome."""
    today = datetime.date.today()
    first_day = today - datetime.timedelta(days=days - 1)
    start = datetime.datetime.combine(first_day, datetime.time.min)
    rows = {first_day + datetime.timedelta(days=i): {'Total': 0, 'Completed': 0, 'Failed': 0}
            for i in range(days)}
    for t in tasks_collection.find({'action': 'call', 'created_at': {'$gte': start}},
                                   {'created_at': 1, 'status': 1}):
        day = t['created_at'].date()
        if day in rows:
            rows[day]['Total'] += 1
            if t.get('status') == 'completed':
                rows[day]['Completed'] += 1
            elif t.get('status') == 'failed':
                rows[day]['Failed'] += 1
    return [{'date': day, **counts} for day, counts in rows.items()]


def get_status_breakdown(action=None):
    """{'pending': n, 'calling': n, 'completed': n, 'failed': n} - feeds the status bar chart."""
    return {s: count_tasks(action=action, status=s) for s in ('pending', 'calling', 'completed', 'failed')}