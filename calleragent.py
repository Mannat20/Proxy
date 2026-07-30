import datetime
from database import tasks_collection,contacts_collection
from config import elevenlabs_client,ELEVENLABS_AGENT_ID,ELEVENLABS_PHONE_NUMBER_ID
MAX_CALL_ATTEMPTS = 3
def execute_pending_calls():
    result=[]
    for task in tasks_collection.find({
        'status':'pending',
        'action':'call'
    }):
        contact=contacts_collection.find_one({'name':task['name'].lower()})
        if not contact:
            tasks_collection.update_one(
                {'_id':task['_id']},
                {'$set':{'status':'failed','error':'contact not found'}}
            )
            result.append(f"Call Failed for {task['title']}. Contact Not Found {task['name']}")
            continue 
        else:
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
                result.append(f"Call Failed for {task['title']}. Error placing call: {exc}")
                continue
            tasks_collection.update_one(
                    {'_id':task['_id']},
                    {'$set':{'status':'calling',
                             'called_at':datetime.datetime.now(),
                             'conversation_id':response.conversation_id}}
                )
            result.append(f"Call Placed for {task['title']} to {task['name']}")
    return result if result else ["No Pending Calls"]

def fetch_conversation_status():
    ongoing_statuses = {'initiated', 'in-progress', 'processing'}
    result = []
        
    for task in tasks_collection.find({'status':'calling', }):

        print('task:', task)


        conversation = elevenlabs_client.conversational_ai.conversations.get(
            conversation_id=task['conversation_id']
        )
        result.append(conversation.status)

        if conversation.status == 'done':
            tasks_collection.update_one(
                {'_id': task['_id']},
                {
                    '$set': {
                                'status': 'completed', 
                            }
                }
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
                tasks_collection.update_one(
                    {'_id': task['_id']},
                    {'$set': {'status': 'pending', 'call_attempts': attempts}}
                )
                result.append(f"Call not completed for {task['title']} (attempt {attempts}) - will retry.")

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

       
        result.append(f"Task Completed: {task['title']} - {task['description']} - Called {task['name']} at {task['called_at']}")

    return result if result else ["No completed calls yet."]

   
    