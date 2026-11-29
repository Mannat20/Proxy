import datetime
from database import tasks_collection,contacts_collection
from config import elevenlabs_client,ELEVENLABS_AGENT_ID,ELEVENLABS_PHONE_NUMBER_ID
MAX_CALL_ATTEMPTS = 3
RETRY_DELAY_MINUTES = 10

def _due_now_query():
    now = datetime.datetime.now()
    return {
        'status': 'pending',
        'action': 'call',
        '$and': [
            {'$or': [{'due_at': {'$exists': False}}, {'due_at': None}, {'due_at': {'$lte': now}}]},
            {'$or': [{'next_retry_at': {'$exists': False}}, {'next_retry_at': None}, {'next_retry_at': {'$lte': now}}]},
        ],
    }
# def execute_pending_calls():
#     result=[]
#     for task in tasks_collection.find(_due_now_query()):
#         contact=contacts_collection.find_one({'name':task['name'].lower()})
#         if not contact:
#             tasks_collection.update_one(
#                 {'_id':task['_id']},
#                 {'$set':{'status':'failed','error':'contact not found'}}
#             )
#             result.append(f"Call Failed for {task['title']}. Contact Not Found {task['name']}")
#             continue 
#         else:
#             try:
#                 response=elevenlabs_client.conversational_ai.twilio.outbound_call(
#                     agent_id=ELEVENLABS_AGENT_ID,
#                     agent_phone_number_id=ELEVENLABS_PHONE_NUMBER_ID,
#                     to_number=contact['phone'],
#                     conversation_initiation_client_data={
#                         'dynamic_variables':{
#                             'contact_name':task['name'],
#                             'task_summary':task['description']
#                         }
#                     }
#                 )
#             except Exception as exc:
#                 tasks_collection.update_one(
#                     {'_id': task['_id']},
#                     {'$set': {'status': 'failed', 'error': str(exc)}}
#                 )
#                 result.append(f"Call Failed for {task['title']}. Error placing call: {exc}")
#                 continue
#             tasks_collection.update_one(
#                     {'_id':task['_id']},
#                     {'$set':{'status':'calling',
#                              'called_at':datetime.datetime.now(),
#                              'conversation_id':response.conversation_id}}
#                 )
#             result.append(f"Call Placed for {task['title']} to {task['name']}")
#     return result if result else ["No Pending Calls"]
def _place_call(task):
    """Dial one task now. Updates the task in Mongo and returns a status line."""
    contact=contacts_collection.find_one({'name':task['name'].lower()})
    if not contact:
        tasks_collection.update_one(
            {'_id':task['_id']},
            {'$set':{'status':'failed','error':'contact not found'}}
        )
        return f"Call Failed for {task['title']}. Contact Not Found {task['name']}"
    try:
        response=elevenlabs_client.conversational_ai.twilio.outbound_call(
            agent_id=ELEVENLABS_AGENT_ID,
            agent_phone_number_id=ELEVENLABS_PHONE_NUMBER_ID,
            to_number=contact['phone'],
            conversation_initiation_client_data={
                'dynamic_variables':{
                    'contact_name':task['name'],
                    'task_summary':task['description']
                }
            }
        )
    except Exception as exc:
        tasks_collection.update_one(
            {'_id': task['_id']},
            {'$set': {'status': 'failed', 'error': str(exc)}}
        )
        return f"Call Failed for {task['title']}. Error placing call: {exc}"
        print("call response:", response)   # shows the real reason in the terminal
    if not response.success or not response.conversation_id:
        tasks_collection.update_one(
            {'_id': task['_id']},
            {'$set': {'status': 'failed', 'error': f'call not started: {response.message}'}}
        )
        return f"Call Failed for {task['title']}. {response.message}"
    tasks_collection.update_one(
        {'_id':task['_id']},
        {'$set':{'status':'calling',
                 'called_at':datetime.datetime.now(),
                 'conversation_id':response.conversation_id}}
    )
    return f"Call Placed for {task['title']} to {task['name']}"


def execute_pending_calls():
    result=[_place_call(task) for task in tasks_collection.find(_due_now_query())]
    return result if result else ["No Pending Calls"]


def call_contact_now(name, description=None, title=None):
    """Chat command 'call <name>': dial immediately, ignoring due_at and the auto-execute switch."""
    contact=contacts_collection.find_one({'name':name.strip().lower()})
    if not contact:
        return f"I can't call **{name}** - no contact with that name is saved. Add them first, e.g. 'save Ravi +919876512345'."

    task=tasks_collection.find_one({'action':'call','status':'pending',
                                    'name':{'$regex':f'^{name.strip()}$','$options':'i'}})
    if task is None:
        task={'title':title or f"Call {name.strip()}",
              'description':description or f"Call {name.strip()}",
              'name':name.strip(),'action':'call','status':'pending',
              'created_at':datetime.datetime.now()}
        task['_id']=tasks_collection.insert_one(task).inserted_id
    elif description:
        tasks_collection.update_one({'_id':task['_id']},{'$set':{'description':description}})
        task['description']=description

    line=_place_call(task)
    if line.startswith('Call Placed'):
        return f"📞 Calling **{name.strip()}** now ({contact['phone']}). {line}. Track it on the Execute Calls page."
    return f"❌ {line}"

def _extract_call_details(conversation):
    details = {}
    transcript = getattr(conversation, 'transcript', None) or []
    lines = []
    for turn in transcript:
        role = getattr(turn, 'role', None)
        message = getattr(turn, 'message', None)
        if message:
            lines.append(f"{'Proxy' if role == 'agent' else 'Contact'}: {message}")
    if lines:
        details['call_transcript'] = '\n'.join(lines)
    analysis = getattr(conversation, 'analysis', None)
    summary = getattr(analysis, 'transcript_summary', None) if analysis else None
    if summary:
        details['call_summary'] = summary
    metadata = getattr(conversation, 'metadata', None)
    duration = getattr(metadata, 'call_duration_secs', None) if metadata else None
    if duration is not None:
        details['call_duration_secs'] = duration
    details['completed_at'] = datetime.datetime.now()
    return details

def get_call_details(name=None):
    # Latest completed call for a contact (or the latest overall) - backs the 'what did X say' chat tool
    query = {'action': 'call', 'status': 'completed'}
    if name:
        query['name'] = {'$regex': f'^{name.strip()}$', '$options': 'i'}
    task = tasks_collection.find_one(query, sort=[('completed_at', -1)])
    if not task:
        return f"No completed calls found{' for ' + name if name else ''}."
    summary = task.get('call_summary') or 'No summary was returned for this call.'
    out = f"**{task['title']}** — call to {task['name']}\n\n**Summary:** {summary}"
    if task.get('call_duration_secs') is not None:
        out += f"\n\n**Duration:** {task['call_duration_secs']} sec"
    if task.get('call_transcript'):
        out += f"\n\n**Transcript:**\n\n{task['call_transcript']}"
    return out

def fetch_conversation_status():
    ongoing_statuses = {'initiated', 'in-progress', 'processing'}
    result = []
        
    for task in tasks_collection.find({'status':'calling', }):

        print('task:', task)


        # conversation = elevenlabs_client.conversational_ai.conversations.get(
        #     conversation_id=task['conversation_id']
        # )
        # result.append(conversation.status)
        conversation_id = task.get('conversation_id')
        if not conversation_id:
            tasks_collection.update_one(
                {'_id': task['_id']},
                {'$set': {'status': 'failed', 'error': 'call never started (no conversation id)'}}
            )
            continue
        try:
            conversation = elevenlabs_client.conversational_ai.conversations.get(
                conversation_id=conversation_id
            )
        except Exception as exc:
            print(f"fetch failed for {task['title']}: {exc}")
            continue
        result.append(conversation.status)

        if conversation.status == 'done':
            tasks_collection.update_one(
                {'_id': task['_id']},
                {'$set': {'status': 'completed', **_extract_call_details(conversation)}}
            )
        elif conversation.status in ongoing_statuses:
            continue
        elif conversation.status == 'failed':
            attempts = task.get('call_attempts', 0) + 1
            if attempts >= MAX_CALL_ATTEMPTS:
                tasks_collection.update_one(
                    {'_id': task['_id']},
                    {'$set': {
                        'status': 'failed',
                        'error': f'not completed after {attempts} attempts (last status: {conversation.status})',
                        'call_attempts': attempts
                    }}
                )
                result.append(f"Call permanently failed for {task['title']} after {attempts} attempts.")
            else:
                # tasks_collection.update_one(
                #     {'_id': task['_id']},
                #     {'$set': {'status': 'pending', 'call_attempts': attempts}}
                # )
                # result.append(f"Call not completed for {task['title']} (attempt {attempts}) - will retry.")
                
                retry_at = datetime.datetime.now() + datetime.timedelta(minutes=RETRY_DELAY_MINUTES)
                tasks_collection.update_one(
                    {'_id': task['_id']},
                    {'$set': {'status': 'pending', 'call_attempts': attempts, 'next_retry_at': retry_at}}
                )
                result.append(f"Call not completed for {task['title']} (attempt {attempts}) - will retry at {retry_at.strftime('%I:%M %p')}.")

        else:
            tasks_collection.update_one(
                {'_id': task['_id']},
                    {
                        '$set': {
                                'status': 'pending', 
                            }
                        }
                    )


    for task in tasks_collection.find({
                    'status':'completed' }):

       
        result.append(f"Task Completed: {task['title']} - {task['description']} - Called {task['name']} at {task.get('called_at', '-')}")

    return result if result else ["No completed calls yet."]

   
    