import datetime 
from database import DBHelper,get_tasks,get_dashboard_metrics,upsert_contact,get_contact,delete_contact,list_contacts
from config import openai_client
import json
from nlu_utils import is_valid_phone,parse_due_at
# DB Initialization
db_helper = DBHelper()
db_helper.select_collection(collection_name='tasks')
def save_task(task):
    due_at_text = task.pop('due_at', None)
    parsed_due_at = parse_due_at(due_at_text) if due_at_text else None
    # Adding 2 more keys in task
    task['status'] = 'pending'
    task['created_at'] = datetime.datetime.now()
    if parsed_due_at:
            task['due_at'] = parsed_due_at
    db_helper.save(task)
    due_line = f"**Due** {parsed_due_at.strftime('%d %b %Y, %I:%M %p')}  \n" if parsed_due_at else ""

    result = (
        f"✅ Task saved successfully as **pending** \n\n",
        f"**Action** {task['action']} \n\n",
        f"**Title** {task['title']} \n\n",
        f"**Contact Name** {task['name']} \n\n",
        f"**Description** {task['description']} \n\n"
        f"{due_line}"
    )
    return result


def fetch_task_tool(args):
    status=args.get('status','all')
    action=args.get('action','all')
    date_filter=args.get('date_filter','all')
    name=args.get('name')

    tasks=get_tasks(status=status,action=action,date_filter=date_filter,name=name)
    if not tasks:
        return "No matching tasks found for that filter."
    else:
        lines= [f"Found **{len(tasks)}** task(s):\n"]
        for t in tasks:
            created=t['created_at']
            created_str = created.strftime('%d %b %Y, %I:%M %p') if created else 'unknown time'
            lines.append(
            f"- **{t.get('title')}** — {t.get('action')} to {t.get('name')} "
            f"— status: *{t.get('status')}* (created {created_str})"
        )
        return "\n".join(lines)

def get_dashboard_summary_tool(args=None):
    metrics=get_dashboard_metrics()
    lines = [f"**{label}**: {value}" for label, value in metrics.items()]
    return "\n".join(lines)

def save_contact_tool(args):
    name=args['name']
    phone=args['phone']

    if not is_valid_phone(phone):
        return f"'{phone}' doesn't look like a valid phone number. Please use international format, e.g. +919876512345."
    
    action=upsert_contact(name=name,phone=phone)
    verb='created' if action=='created' else 'updated'
    return f"Contact **{name}** {verb} with number {phone}."


def get_contact_tool(args):
    contact=get_contact(args['name'])
    if not contact:
        return f"No contact found named **{args['name']}**."
    return f"**{contact['name']}** — {contact['phone']}"

def delete_contact_tool(args):
    deleted=delete_contact(args['name'])
    if  deleted:
        return f"Contact **{args['name']}** deleted."
    return f"No contact found named **{args['name']}** to delete."

def list_contacts_tool(args=None):
    contacts=list_contacts()
    if not contacts:
        return "No contacts saved yet."
    lines = [f"**{len(contacts)}** contact(s):\n"]
    lines += [f"- {c['name']} — {c['phone']}" for c in contacts]
    return "\n".join(lines)


# 2. Define a list of callable tools for the model
tools = [
    {
        "type": "function",
        "name": "save_task",
        "description": "Save the task in MongoDB Atlas",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "Title of the Task",
                },
                "description": {
                    "type": "string",
                    "description": "Description of the Task",
                },
                "name": {
                    "type": "string",
                    "description": "Name of the contact person",
                },
                "action": {
                    "type": "string",
                    "enum":["call","email","message","others"],
                    "description": "Action of the Task can be call, message or email",
                }
                
            },
            "required": ["title", "description", "action"],
        },
    },
    {
        "type": "function",
        "name": "fetch_tasks",
        "description": "Fetch/search tasks, optionally filtered by status, action type, contact name and a relative date range. eg: show pending tasks, tasks from yesterday, how many calls today",
        "parameters": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "enum": ["pending", "calling", "completed", "failed", "all"],
                    "description": "Filter by task status. Use 'all' if not specified.",
                },
                "action": {
                    "type": "string",
                    "enum": ["call", "email", "message", "others", "all"],
                    "description": "Filter by action type. Use 'all' if not specified.",
                },
                "date_filter": {
                    "type": "string",
                    "enum": ["today", "yesterday", "this_week", "last_week", "this_month", "all"],
                    "description": "Relative date range to filter on. Use 'all' if not specified.",
                },
                "name": {
                    "type": "string",
                    "description": "Filter by contact name, if mentioned.",
                },
            },
            "required": [],
        },
    },
    {
        "type": "function",
        "name": "get_dashboard_summary",
        "description": "Get live counts: total calls, total tasks, calls failed, total contacts, calls in progress, calls completed.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
    {
        "type": "function",
        "name": "save_contact",
        "description": "Create a new contact or update an existing contact's phone number.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Contact's name"},
                "phone": {"type": "string", "description": "Phone number in international format, e.g. +919876512345"},
            },
            "required": ["name", "phone"],
        },
    },
    {
        "type": "function",
        "name": "get_contact",
        "description": "Look up a single contact's phone number by name.",
        "parameters": {
            "type": "object",
            "properties": {"name": {"type": "string"}},
            "required": ["name"],
        },
    },
    {
        "type": "function",
        "name": "delete_contact",
        "description": "Delete a contact by name.",
        "parameters": {
            "type": "object",
            "properties": {"name": {"type": "string"}},
            "required": ["name"],
        },
    },
    {
        "type": "function",
        "name": "list_contacts",
        "description": "List all saved contacts.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    },
]

def agentic_save(input_list):
    response = openai_client.responses.create(
        model="gpt-4o-mini",
        tools=tools,
        input=input_list,
    )  

    llm_output = response.model_dump_json(indent=2) # string
    print(llm_output)
    llm_output = json.loads(llm_output) # covert to dictionary
    
    type = llm_output['output'][0]['type']

    result = 'Sorry, I cannot process your request'

    if type == 'function_call':
        arguments = json.loads(llm_output['output'][0]['arguments'])
        function_name = llm_output['output'][0]['name']
        if function_name == 'save_task':
            # add original text written by user from input_list
            arguments['user_original_text'] = input_list[0]['content']
            result = save_task(arguments)
        elif function_name == 'fetch_tasks':
            result= fetch_task_tool(arguments)
        elif function_name == 'get_dashboard_summary':
            result=get_dashboard_summary_tool(arguments)
        elif function_name == 'save_contact':
            result=save_contact_tool(arguments)
        elif function_name == 'get_contact':
            result=get_contact_tool
        elif function_name == 'delete_contact':
            result=delete_contact_tool(arguments)
        elif function_name == 'list_contacts':
            result=list_contacts_tool()

    elif type == 'message':
        content = llm_output['output'][0].get('content', [])
        text_parts = [c.get('text', '') for c in content if isinstance(c, dict)]
        if text_parts:
            result = "".join(text_parts)
    return result