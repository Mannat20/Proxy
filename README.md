# Proxy – Your Agentic AI Digital Representative for Intelligent Communication

> **Delegate. Execute. Deliver.**  
> An AI-powered digital representative that understands natural language instructions, manages tasks, makes phone calls on your behalf, and reports the outcomes.

## Overview

**Proxy** is an Agentic AI-powered digital representative designed to simplify communication and task delegation.

Instead of manually calling someone to communicate instructions, confirm information, or follow up on a task, users can simply type or speak a request in natural language. Proxy interprets the request using Google Gemini, converts it into a structured task, manages the task through a dedicated workflow, and can initiate an automated phone call to the intended contact.

After the call, Proxy retrieves and stores the conversation summary, call duration, and transcript, allowing users to review what happened without having to participate in the call themselves.

The application combines conversational AI, function calling, database management, automated voice communication, and background scheduling into one integrated system.

Proxy also follows an accessibility-oriented approach by supporting typed input, providing readable call transcripts and summaries, and offering optional audio playback of text-based results.

### Why Proxy?

Traditional digital assistants primarily respond to questions or perform simple commands. Proxy takes the next step by converting user instructions into actions.

**The central idea is simple:**

- Tell Proxy what needs to be done.
- Proxy understands and organises the instruction.
- Proxy executes the supported communication task.
- Proxy reports the outcome for review.

Whether it is coordinating with a colleague, confirming a meeting, communicating instructions, or following up on a task, Proxy acts as a digital representative between the user and the intended contact.

---

## Key Features

### 1. Natural Language Task Management

Users can interact with Proxy through a conversational interface instead of filling out multiple forms.

- Create tasks using ordinary language.
- Extract task titles, descriptions, contact names, priorities, and due dates.
- Identify priority from contextual expressions such as "urgent", "ASAP", "whenever", and "no rush".
- Understand relative date and time expressions such as "tomorrow at 5 PM".
- Search tasks using status, action, contact, priority, and date filters.
- Update pending tasks and re-queue failed tasks.
- Delete tasks, with protection against deleting an ongoing call task.
- Ask for clarification when a task reference is ambiguous.

### 2. Voice Input

Proxy supports both typed and spoken task instructions.

- Users can enter instructions through the chat interface.
- Users can record their instructions using the audio input component.
- Gemini processes the recorded audio and converts it into text.
- The transcribed instruction is passed to the same agent workflow used for typed requests.

This provides an alternative to typing every instruction manually.

### 3. Intelligent Contact Management

Proxy maintains a contact database to identify the people involved in delegated tasks.

- Add new contacts through natural language.
- Update existing contact information.
- Retrieve individual contact details.
- List saved contacts.
- Delete contacts.
- Validate phone numbers using an international phone-number format (E.164).

Example:

`Save Ravi +919876512345`

Proxy identifies the contact details and stores them in the database.

### 4. Agentic AI and Function Calling

Proxy uses Google Gemini to understand user instructions and select the appropriate tool.

Instead of relying only on generated text, the model can choose from predefined functions for actual application operations.

The agent supports:

- Task creation and retrieval.
- Task modification and deletion.
- Contact management.
- Immediate call requests.
- Call-summary retrieval.
- Dashboard information retrieval.

A dispatcher receives the selected function and its arguments, then executes the corresponding Python function.

This connects natural language understanding with real application operations.

### 5. Automated Voice Calling

One of Proxy's central capabilities is automated outbound calling.

- Initiate calls to saved contacts.
- Pass the contact name and task description to the ElevenLabs conversational AI agent as dynamic variables.
- Use ElevenLabs Conversational AI integrated with Twilio for outbound calls.
- Support immediate calls through a natural language instruction.
- Execute scheduled call tasks when their due time is reached.
- Enable or pause automatic execution from the Execute Calls page.
- Manually execute pending calls when automatic execution is paused.

**Scheduled execution:** The background scheduler checks for eligible pending call tasks every 30 seconds.

**Immediate execution:** Users can directly request a call without waiting for the scheduled due time.

### 6. Call Tracking and Retry Management

Proxy monitors the status of initiated calls and updates the corresponding task.

- Poll call status every 20 seconds.
- Track calls that are initiated, in progress, completed, or failed.
- Store the ElevenLabs conversation ID.
- Retry eligible failed calls up to three attempts, with a 10-minute delay between retries.
- Mark tasks as completed or failed based on the call outcome.
- Store failure information for review.

### 7. Post-Call Summary and Transcript

After a completed call, Proxy retrieves the available conversation information.

The stored results include:

- AI-generated call summary.
- Call duration in seconds.
- Full available conversation transcript.
- Speaker labels identifying Proxy and the Contact.
- Call completion information.

Users can review the information from the Execute Calls page or request the latest call summary through the agent.

### 8. Text-to-Speech Playback

Proxy provides optional audio playback for text-based results.

- Listen to call summaries.
- Listen to conversation transcripts.
- Generate audio using Google Text-to-Speech (gTTS).
- Play the generated audio through the Streamlit audio player.
- Cache generated audio to avoid unnecessary repeated processing for identical inputs.

### 9. Dashboard and Analytics

The Dashboard provides an overview of the tasks and calls managed by Proxy.

**Key metrics:**
- Total calls.
- Total tasks.
- Failed calls.
- Total contacts.
- Calls in progress.
- Completed calls.

**Visual analytics:**
- Call activity over the last 7, 14, or 30 days.
- Calls created per day.
- Call/task status distribution.

The dashboard also includes a conversational interface for asking questions about tasks, calls, and contacts.

---

## System Architecture

Proxy follows a modular architecture in which the user interface, AI agent, database, scheduler, and calling service work together.

```mermaid
flowchart TD
    A["User"] --> B["Streamlit Interface"]
    B --> C["Text Input / Voice Input"]
    C --> D["Google Gemini"]
    D --> E["Function Calling"]
    E --> F["Agent Dispatcher"]

    F --> G["Task Management"]
    F --> H["Contact Management"]
    F --> I["Call Management"]
    F --> J["Dashboard Queries"]

    G --> K[("MongoDB Atlas")]
    H --> K
    J --> K
    I --> K

    K --> L["APScheduler"]
    L --> M["ElevenLabs Conversational AI"]
    M --> N["Twilio Outbound Call"]
    N --> O["Conversation Status Polling"]

    O --> P["Summary / Duration / Transcript"]
    P --> K
    P --> Q["Execute Calls Page / Dashboard"]
```

### Main Components

| Component | Responsibility |
|---|---|
| Streamlit | Provides the application's user interface. |
| Google Gemini | Understands natural language and selects appropriate tools. |
| Agent Dispatcher | Executes the function selected by the AI model. |
| MongoDB Atlas | Stores tasks, contacts, and call information. |
| APScheduler | Runs background call-execution and status-polling jobs. |
| ElevenLabs | Provides the conversational AI voice agent. |
| Twilio | Supports outbound phone-call connectivity. |
| gTTS | Converts text-based results into audio. |

---

## Complete Workflow

The following workflow describes how Proxy converts a natural language instruction into an executed communication task.

```mermaid
flowchart TD
    A["User provides an instruction"] --> B{"Input method"}
    B --> C["Typed instruction"]
    B --> D["Recorded voice instruction"]

    D --> E["Gemini audio transcription"]
    C --> F["Natural language instruction"]
    E --> F

    F --> G["Gemini interprets the request"]
    G --> H["Selects an appropriate function"]
    H --> I["Agent dispatcher executes the function"]

    I --> J{"Requested operation"}

    J --> K["Create / Update / Retrieve Task"]
    J --> L["Manage Contact"]
    J --> M["Request Phone Call"]
    J --> N["Retrieve Dashboard / Call Information"]

    K --> O[("MongoDB Atlas")]
    L --> O
    N --> O
    M --> P{"Immediate or scheduled?"}

    P --> Q["Immediate call"]
    P --> R["Pending task waits until due"]

    R --> S["Background scheduler"]
    S --> Q

    Q --> T["ElevenLabs + Twilio"]
    T --> U["Outbound conversation"]
    U --> V["Status polling"]

    V --> W{"Call outcome"}
    W -->|Completed| X["Save summary, duration and transcript"]
    W -->|Failed| Y["Retry if eligible"]
    Y --> S

    X --> O
    X --> Z["Review results in Proxy"]
```

### Task Lifecycle

Every task follows a status-based lifecycle.

```text
                 Task Created
                      |
                      v
                  PENDING
                      |
                      v
                  CALLING
                 /       \
                v         v
           COMPLETED    FAILED
                          |
                          v
                   Retry Eligible?
                     /       \
                   Yes        No
                    |          |
                    v          v
                 PENDING    Permanently
                 (Retry)      FAILED
```

| Status | Meaning |
|---|---|
| `pending` | Task has been created and is waiting for execution or retry. |
| `calling` | An outbound call has been initiated and is being monitored. |
| `completed` | The call has completed successfully and its available results have been stored. |
| `failed` | The task has failed and is not currently awaiting another retry. |

---

## Agent Tools

The AI agent uses predefined tools to interact with the application's functionality.

| Tool | Description |
|---|---|
| `save_task` | Creates a new task with its relevant details. |
| `fetch_tasks` | Retrieves tasks using supported filters and sorting. |
| `update_task` | Updates an eligible task or re-queues a failed task. |
| `delete_task` | Deletes a task when deletion is permitted. |
| `get_dashboard_summary` | Retrieves dashboard metrics. |
| `save_contact` | Creates or updates a contact. |
| `get_contact` | Retrieves a contact's information. |
| `delete_contact` | Deletes a saved contact. |
| `list_contacts` | Lists saved contacts. |
| `call_contact` | Initiates an immediate call to a saved contact. |
| `get_call_summary` | Retrieves the latest completed call's summary, duration, and transcript. |

The agent uses function calling to select a tool and provide structured arguments. The dispatcher then executes the corresponding application function.

---

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Programming Language | Python | Core application development |
| Frontend / UI | Streamlit | Interactive web interface |
| AI Model | Google Gemini (`gemini-3.5-flash-lite`) | Natural language understanding and function calling |
| AI SDK | OpenAI Python SDK | Accesses Google's OpenAI-compatible API endpoint |
| Database | MongoDB Atlas | Task and contact storage |
| Database Driver | PyMongo | MongoDB operations |
| Voice AI | ElevenLabs Conversational AI | AI-powered voice conversations |
| Calling Integration | Twilio | Outbound phone-call connectivity |
| Background Scheduling | APScheduler | Automated execution and status polling |
| Date Parsing | dateparser | Interpreting natural language dates |
| Speech-to-Text | Gemini audio input | Transcribing recorded user instructions |
| Text-to-Speech | gTTS | Audio playback of text-based results |
| Data Processing | pandas | Dashboard data preparation |
| Configuration | python-dotenv | Environment-variable management |

**Important:** Google Gemini is the language model used by Proxy. The OpenAI Python SDK is used as a client interface to Google's OpenAI-compatible endpoint; Proxy does not use an OpenAI GPT model for its agent.

---

## Project Structure

```text
Proxy/
│
├── app.py
│
├── aiagent.py
├── calleragent.py
├── database.py
├── scheduler.py
│
├── config.py
├── nlu_utils.py
├── tts_utils.py
├── ui_theme.py
│
├── contacts.json
├── requirements.txt
├── .gitignore
├── README.md
│
└── pages/
    ├── save_tasks.py
    ├── execute_calls.py
    └── dashboard.py
```

### File Responsibilities

| File | Responsibility |
|---|---|
| `app.py` | Application entry point, Streamlit navigation, and scheduler initialisation. |
| `aiagent.py` | Defines AI tools, handles function calling, and dispatches operations. |
| `calleragent.py` | Handles outbound calls, conversation status polling, retry handling, and call-result retrieval. |
| `database.py` | Manages MongoDB operations, task queries, contacts, and dashboard metrics. |
| `scheduler.py` | Configures and controls background scheduling jobs. |
| `config.py` | Loads environment variables and initialises API clients. |
| `nlu_utils.py` | Validates phone-number formats and parses natural language due dates. |
| `tts_utils.py` | Generates and plays audio for text-based results. |
| `ui_theme.py` | Provides shared interface styling, badges, metric cards, and page headers. |
| `contacts.json` | Contains optional initial contact data. |
| `requirements.txt` | Lists Python dependencies. |

### Streamlit Pages

| Page | Main Functionality |
|---|---|
| Save Tasks | Natural language task creation, chat interaction, and voice input. |
| Execute Calls | Automatic/manual execution controls, task board, call tracking, summaries, and transcripts. |
| Dashboard | Metrics, call activity charts, status distribution, and conversational queries. |

---

## Database Design

Proxy uses MongoDB Atlas as its database.

**Database name:** `delegate_ai`

The application primarily works with two collections: `tasks` and `contacts`.

### 1. Tasks Collection

Each task is stored as a MongoDB document.

| Field | Description |
|---|---|
| `_id` | Unique MongoDB document identifier. |
| `title` | Short title of the task. |
| `description` | Detailed instruction to be communicated. |
| `name` | Name of the associated contact. |
| `action` | Task action such as `call`, `email`, `message`, or `others`. |
| `priority` | Task priority: `high`, `medium`, or `low`. |
| `status` | Current task lifecycle status. |
| `created_at` | Task creation timestamp. |
| `due_at` | Optional scheduled execution time. |
| `called_at` | Time when the call was initiated. |
| `completed_at` | Call completion timestamp, when available. |
| `conversation_id` | ElevenLabs conversation identifier. |
| `call_attempts` | Number of tracked call attempts. |
| `next_retry_at` | Scheduled time for the next eligible retry. |
| `error` | Failure information, when available. |
| `call_summary` | Summary of the completed conversation. |
| `call_duration_secs` | Duration of the call in seconds. |
| `call_transcript` | Available conversation transcript. |
| `user_original_text` | Original natural language instruction provided by the user. |

### 2. Contacts Collection

| Field | Description |
|---|---|
| `name` | Contact name, stored in normalised lowercase form. |
| `phone` | Contact's phone number in international format. |

Contacts are used to resolve the intended recipient before an outbound call is placed.

---

## Accessibility-Oriented Design

Proxy aims to make communication delegation more convenient for users who may face difficulties with conventional phone interactions.

Its current features provide several useful alternatives:

| User Need | Proxy's Supporting Feature |
|---|---|
| Difficulty speaking or making a phone call | Users can type instructions and let Proxy handle the outbound call. |
| Difficulty hearing a phone conversation | Users can review the available conversation transcript and summary in text form. |
| Difficulty reading lengthy text | Users can use the Listen feature to hear summaries and transcripts through text-to-speech. |
| Preference for voice-based interaction | Users can record spoken instructions instead of typing them. |

These features make Proxy an accessibility-oriented communication assistant. They do not, by themselves, establish full WCAG compliance or replace specialised assistive communication services.

---

## Getting Started

### Prerequisites

Before running Proxy, make sure you have:

- Python 3.10 or later.
- A MongoDB Atlas account and configured cluster.
- A Google Gemini API key.
- An ElevenLabs account with a configured Conversational AI agent.
- A Twilio-connected phone number configured for outbound calling.
- The required API credentials and identifiers.

### 1. Clone the Repository

```bash
git clone https://github.com/Mannat20/Proxy.git

cd Proxy
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

**Windows**

```bash
.venv\Scripts\activate
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory of the project.

Add the following variables:

```env
GEMINI_API_KEY=your_gemini_api_key

ELEVENLABS_API_KEY=your_elevenlabs_api_key
ELEVENLABS_AGENT_ID=your_elevenlabs_agent_id
ELEVENLABS_PHONE_NUMBER_ID=your_elevenlabs_phone_number_id

MONGODB_USERNAME=your_mongodb_username
MONGODB_PASSWORD=your_mongodb_password
MONGODB_CLUSTER=your_mongodb_cluster
```

Replace the placeholder values with your own credentials.

**Security Note:** Never upload your `.env` file, API keys, database credentials, or other sensitive information to a public repository.

### 5. Configure the ElevenLabs Agent

Configure your ElevenLabs Conversational AI agent and connect the required Twilio phone number.

Proxy passes the following dynamic variables during an outbound call:

- `contact_name`
- `task_summary`

Ensure that the agent's configuration uses these variables appropriately.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

---

## Usage Examples

The following examples demonstrate how users can interact with Proxy.

| User Instruction | Expected Operation |
|---|---|
| "Ask Ranjit to prepare a report by Saturday." | Creates a task with the relevant description, contact, and due date. |
| "Save Ravi +919876512345." | Creates or updates Ravi's contact information. |
| "Call Ravi and confirm the 5 PM meeting." | Initiates an immediate outbound call. |
| "Show my pending high-priority tasks." | Retrieves matching pending tasks. |
| "Move the Ravi task to tomorrow at 6 PM." | Updates the eligible pending task's due time. |
| "Retry the failed call to Ravi." | Re-queues the eligible failed task. |
| "What did Ravi say on the call?" | Retrieves the latest completed call information for Ravi. |
| "How many calls failed today?" | Retrieves relevant dashboard information. |

---

## Known Limitations

Proxy currently has the following limitations:

1. **Limited communication channels:** Only outbound phone calling is implemented for task execution. Email and message tasks can be stored, but their actual delivery is not implemented.
2. **No multi-user authentication:** The application does not currently provide user authentication or separate task and contact data for multiple users.
3. **Contact matching:** Contacts are primarily identified by name, so duplicate or similar names can cause ambiguity.
4. **Limited conversation memory:** Each AI request is processed independently. Previous chat messages are displayed in the interface but are not passed as persistent conversation context to the model.
5. **Single tool-call handling:** The current dispatcher processes only the first tool call returned by the model.
6. **No second model round:** The tool result is returned directly rather than being sent back to the model for an additional response-generation step.
7. **Limited call interaction:** The user cannot intervene in an ongoing outbound conversation through the current interface.
8. **Fixed retry configuration:** The retry limit and delay are defined in code rather than being configurable through the UI.
9. **Data protection:** Task and contact information is stored in MongoDB without application-level field encryption.
10. **Process-dependent scheduler:** Background scheduling runs within the application process and is not an independent, persistent cloud worker.
11. **Contact seeding:** The optional contact-seeding function is not automatically executed during application startup.

---

## Future Enhancements

The following improvements can extend Proxy beyond its current implementation:

- Email and calendar integration.
- WhatsApp and SMS communication.
- Multi-user authentication and user-specific data management.
- Persistent conversational memory and personalised interactions.
- Configurable retry policies and improved failure handling.
- Better contact identification and duplicate-contact resolution.
- Improved call monitoring and user intervention controls.
- Enhanced accessibility support and interface customisation.
- Independent background-worker deployment.
- Production-level security, encryption, logging, and monitoring.

---

## Author

**Mannat Kaur**  
B.Tech – Computer Science and Engineering  
Guru Nanak Dev Engineering College, Ludhiana

**Project:** Proxy – Your Agentic AI Digital Representative for Intelligent Communication

[GitHub Repository](https://github.com/Mannat20/Proxy)

---

⭐ If you find Proxy interesting, consider giving the repository a star!
