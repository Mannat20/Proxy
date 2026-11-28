import datetime 
from database import DBHelper,get_tasks,get_dashboard_metrics,upsert_contact,get_contact,delete_contact,list_contacts,normalize_priority, VALID_PRIORITIES, VALID_ACTIONS, find_tasks_by_ref, update_task_fields, delete_task_by_id
from config import openai_client,LLM_MODEL
import json
from nlu_utils import is_valid_phone,parse_due_at
from calleragent import get_call_details,call_contact_now
# DB Initialization
db_helper = DBHelper()
db_helper.select_collection(collection_name='tasks')
def save_task(task):
    due_at_text = task.pop('due_at', None)
    parsed_due_at = parse_due_at(due_at_text) if due_at_text else None
    # Adding 2 more keys in task
    task['status'] = 'pending'
    task['priority'] = normalize_priority(task.get('priority'))
    task['created_at'] = datetime.datetime.now()
    if parsed_due_at:
            task['due_at'] = parsed_due_at
    db_helper.save(task)
    due_line = f"**Due** {parsed_due_at.strftime('%d %b %Y, %I:%M %p')}  \n" if parsed_due_at else ""

    result = (
        f"✅ Task saved successfully as **pending** \n\n"
        f"**Action** {task['action']} \n\n"
        f"**Priority** {task['priority']} \n\n"
        f"**Title** {task['title']} \n\n"
        f"**Contact Name** {task.get('name')} \n\n"
        f"**Description** {task['description']} \n\n"
        f"{due_line}"
    )
    return result


def fetch_task_tool(args):
    status=args.get('status','all')
    action=args.get('action','all')
    date_filter=args.get('date_filter','all')
    name=args.get('name')

    priority=args.get('priority','all')
    sort_by=args.get('sort_by','newest')
    tasks=get_tasks(status=status,action=action,date_filter=date_filter,name=name,
                    priority=priority,sort_by=sort_by)
    if not tasks:
        return "No matching tasks found for that filter."
    else:
        lines= [f"Found **{len(tasks)}** task(s):\n"]
        for t in tasks:
            created=t['created_at']
            created_str = created.strftime('%d %b %Y, %I:%M %p') if created else 'unknown time'
            lines.append(
            f"- **{t.get('title')}** — {t.get('action')} to {t.get('name')} "
            f"— status: *{t.get('status')}*, priority: *{t.get('priority','medium')}* (created {created_str})"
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

def _resolve_task(title, name, prefer_statuses=None):
    if not title and not name:
        return None, "Tell me which task - give its title and/or the contact's name."
    matches = find_tasks_by_ref(title=title, name=name)
    if not matches:
        what = f"'{title}'" if title else f"for {name}"
        return None, f"No task found matching {what}."
    if len(matches) > 1 and title:
        exact = [t for t in matches if t.get('title', '').strip().lower() == title.strip().lower()]
        if exact:
            matches = exact
    if len(matches) > 1 and prefer_statuses:
        narrowed = [t for t in matches if t.get('status') in prefer_statuses]
        if narrowed:
            matches = narrowed
    if len(matches) > 1:
        lines = [f"I found **{len(matches)}** matching tasks - which one do you mean?\n"]
        for t in matches[:8]:
            lines.append(f"- **{t.get('title')}** — {t.get('action')} to {t.get('name')} — *{t.get('status')}*")
        return None, "\n".join(lines)
    return matches[0], None


def update_task_tool(args):
    task, error = _resolve_task(args.get('task_title'), args.get('task_name'), prefer_statuses={'pending'})
    if error:
        return error

    status = task.get('status')
    requeue = bool(args.get('requeue'))
    if not (status == 'pending' or (status == 'failed' and requeue)):
        if status == 'failed':
            return f"**{task['title']}** failed. To edit it and try again, ask me to update it and re-queue it."
        return f"**{task['title']}** is *{status}*, so it can't be edited. Only pending tasks can be changed."

    changes, notes, unset = {}, [], []

    if args.get('new_title'):
        changes['title'] = args['new_title'].strip()
    if args.get('new_description'):
        changes['description'] = args['new_description'].strip()
    if args.get('new_name'):
        changes['name'] = args['new_name'].strip()
    if args.get('new_action'):
        if args['new_action'] not in VALID_ACTIONS:
            return f"'{args['new_action']}' isn't a valid action. Use call, email, message or others."
        changes['action'] = args['new_action']
    if args.get('new_priority'):
        if args['new_priority'].strip().lower() not in VALID_PRIORITIES:
            return f"'{args['new_priority']}' isn't a valid priority. Use high, medium or low."
        changes['priority'] = args['new_priority'].strip().lower()
    if args.get('new_due_at'):
        parsed = parse_due_at(args['new_due_at'])
        if not parsed:
            return f"I couldn't understand the time '{args['new_due_at']}'. Try something like 'tomorrow at 5pm'."
        changes['due_at'] = parsed
        unset.append('next_retry_at')

    if requeue:
        changes['status'] = 'pending'
        unset += ['error', 'call_attempts', 'next_retry_at']
        notes.append("re-queued as **pending**")

    if not changes:
        return "Nothing to change - tell me what to update (title, description, contact, action, priority or due time)."

    final_action = changes.get('action', task.get('action'))
    final_name = changes.get('name', task.get('name'))
    if final_action == 'call' and final_name and not get_contact(final_name):
        notes.append(f"⚠️ no saved contact named **{final_name}** yet - the call will fail until you add them")

    update_task_fields(task['_id'], changes, unset)

    labels = {'title': 'Title', 'description': 'Description', 'name': 'Contact', 'action': 'Action',
              'priority': 'Priority', 'due_at': 'Due'}
    fmt = lambda v: v.strftime('%d %b %Y, %I:%M %p') if isinstance(v, datetime.datetime) else (v or 'none')
    lines = [f"✏️ Updated **{task['title']}**:"]
    for key, label in labels.items():
        if key in changes:
            lines.append(f"- {label}: {fmt(task.get(key))} → {fmt(changes[key])}")
    lines += [f"- {n}" for n in notes]
    return "\n".join(lines)


def delete_task_tool(args):
    task, error = _resolve_task(args.get('task_title'), args.get('task_name'))
    if error:
        return error
    if task.get('status') == 'calling':
        return f"**{task['title']}** is being called right now, so I won't delete it. Try again once the call ends."
    delete_task_by_id(task['_id'])
    return f"🗑️ Deleted task **{task['title']}** ({task.get('action')} to {task.get('name')}, was *{task.get('status')}*)."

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
                },
                "priority": {
                    "type": "string",
                    "enum": ["high", "medium", "low"],
                    "description": "Urgency of the task. Use 'high' for words like urgent/asap/important, 'low' for whenever/no rush, otherwise 'medium'.",
                },
                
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
                "priority": {
                    "type": "string", "enum": ["high", "medium", "low", "all"], 
                    "description": "Filter by priority. Use 'all' if not specified."
                },
                "sort_by": {
                    "type": "string", "enum": ["newest", "priority"], 
                    "description": "Use 'priority' when the user asks for most urgent / highest priority first."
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
        "description": "ONLY look up a contact's phone number when the user asks for the number. Never use this to make a call - use call_contact for that.",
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
    {
        "type": "function",
        "name": "call_contact",
        "description": "Place a phone call to a saved contact RIGHT NOW. Use when the user says call, ring, phone, execute or place the call for a person. eg: call Ravi and confirm the 5pm meeting",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Name of the saved contact to call"},
                "description": {"type": "string", "description": "What the call is about / what the caller should say or ask"},
                "title": {"type": "string", "description": "Short title for the call task"},
            },
            "required": ["name"],
        },
    },
    {
    "type": "function",
    "name": "get_call_summary",
    "description": "Get the summary, duration and transcript of the most recent completed call, optionally for one contact. eg: what did Ravi say on the call?",
    "parameters": {
        "type": "object",
        "properties": {"name": {"type": "string", "description": "Contact name, if mentioned."}},
        "required": [],
    },
    
},
    {
    "type": "function",
    "name": "update_task",
    "description": "Edit an existing PENDING task: change its title, description, contact, action, priority or due time, or re-queue a failed task. eg: make the Ravi task high priority, move the call to tomorrow 6pm",
    "parameters": {
        "type": "object",
        "properties": {
            "task_title": {"type": "string", "description": "Title (or part of it) of the task to edit"},
            "task_name": {"type": "string", "description": "Contact name of the task to edit, if mentioned"},
            "new_title": {"type": "string"},
            "new_description": {"type": "string"},
            "new_name": {"type": "string", "description": "New contact person"},
            "new_action": {"type": "string", "enum": ["call", "email", "message", "others"]},
            "new_priority": {"type": "string", "enum": ["high", "medium", "low"]},
            "new_due_at": {"type": "string", "description": "New due time as the user said it, e.g. 'tomorrow at 5pm'"},
            "requeue": {"type": "boolean", "description": "True to put a FAILED task back to pending so it is tried again"},
        },
        "required": [],
    },
},
{
    "type": "function",
    "name": "delete_task",
    "description": "Delete a task. eg: delete the Ravi task, remove the meeting call",
    "parameters": {
        "type": "object",
        "properties": {
            "task_title": {"type": "string", "description": "Title (or part of it) of the task to delete"},
            "task_name": {"type": "string", "description": "Contact name of the task to delete, if mentioned"},
        },
        "required": [],
    },
},

]
def _to_chat_tools(tool_list):
    """Convert the flat tool format into the Chat Completions format (works with Gemini)."""
    converted = []
    for t in tool_list:
        fn = {"name": t["name"], "description": t["description"]}
        params = t.get("parameters") or {}
        # Gemini rejects an empty object schema, so omit parameters for no-argument tools
        if params.get("properties"):
            fn["parameters"] = params
        converted.append({"type": "function", "function": fn})
    return converted

def agentic_save(input_list):
    response = openai_client.chat.completions.create(
        model=LLM_MODEL,
        tools=_to_chat_tools(tools),
        messages=input_list,
    )  

    # llm_output = response.model_dump_json(indent=2) # string
    # print(llm_output)
    # llm_output = json.loads(llm_output) # covert to dictionary
    
    # type = llm_output['output'][0]['type']
    message = response.choices[0].message
    result = 'Sorry, I cannot process your request'

    # if type == 'function_call':
    #     arguments = json.loads(llm_output['output'][0]['arguments'])
    #     function_name = llm_output['output'][0]['name']
    if message.tool_calls:
        call = message.tool_calls[0]
        function_name = call.function.name
        arguments = json.loads(call.function.arguments or '{}')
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
            result=get_contact_tool(arguments)
        elif function_name == 'delete_contact':
            result=delete_contact_tool(arguments)
        elif function_name == 'list_contacts':
            result=list_contacts_tool()
        elif function_name == 'call_contact':
            result=call_contact_now(arguments['name'], arguments.get('description'), arguments.get('title'))
        elif function_name == 'get_call_summary':
            result=get_call_details(arguments.get('name'))
        elif function_name == 'update_task':
            result=update_task_tool(arguments)
        elif function_name == 'delete_task':
            result=delete_task_tool(arguments)

    # elif type == 'message':
    #     content = llm_output['output'][0].get('content', [])
    #     text_parts = [c.get('text', '') for c in content if isinstance(c, dict)]
    #     if text_parts:
    #         result = "".join(text_parts)
    elif message.content:
        result = message.content
    return result