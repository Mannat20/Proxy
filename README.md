# Proxy

### *Your Agentic AI Digital Representative for Intelligent Communication*

> **Delegate. Execute. Deliver.**

Proxy (formerly **Delegate AI**) is an agentic AI executive assistant that handles communication tasks on a user's behalf. You type or speak a task in plain language, such as *"Ask Ranjit to prepare a report by Saturday"*. Proxy understands the request, saves it as a structured task, places an automated voice call to the contact, and stores a summary, call duration and full transcript for review.

Every outcome is returned as readable text (and can be played back as audio), which makes Proxy especially useful for people who find phone calls difficult, such as users with hearing or speech impairments. It also helps small businesses, event organisers and busy individuals with follow-ups, reminders and coordination.

---

## Table of Contents

- [Overview](#overview)
- [Vision](#vision)
- [Why "Proxy"?](#why-proxy)
- [Key Features](#key-features)
- [How Proxy Differs from Existing Solutions](#how-proxy-differs-from-existing-solutions)
- [System Architecture](#system-architecture)
- [Workflow](#workflow)
- [Agent Tools](#agent-tools)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Data Model](#data-model)
- [Design Philosophy](#design-philosophy)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Usage Examples](#usage-examples)
- [Known Limitations](#known-limitations)
- [Roadmap](#roadmap)
- [Author](#author)

---

## Overview

Proxy bridges the gap between conversational AI and real-world execution. A Gemini model interprets natural language through function calling, a dispatcher runs the chosen tool, MongoDB Atlas stores tasks and contacts, and ElevenLabs Conversational AI with Twilio places the actual phone calls. A background scheduler tracks call status, retries failures and records the results.

The application is built with Python and Streamlit and has three pages: **Save Tasks**, **Execute Calls** and **Dashboard**.

## Vision

Traditional assistants answer questions. **Proxy executes them.**

The goal is a digital representative that manages tasks, makes calls and automates communication workflows, with an architecture ready to extend to messages, email and other channels.

## Why "Proxy"?

A proxy is an intermediary that performs actions on behalf of another entity. Proxy follows the same idea: it understands your request, coordinates tools, talks to the other person for you, and reports back.

---

## Key Features

**Input**
- Type a task, or speak it (voice input is transcribed by Gemini)

**Task management through natural language**
- Create tasks with title, description, contact, action (`call`, `email`, `message`, `others`), priority and due time
- Priority is inferred from wording: *urgent / asap* → high, *whenever / no rush* → low
- Due times are parsed from phrases like *"tomorrow at 5pm"*
- Search tasks by status, action, contact, priority and relative date (today, yesterday, this week, last week, this month), sorted by newest or priority
- Edit pending tasks, re-queue failed ones, or delete tasks (deletion is blocked while a call is in progress)
- Ambiguous references return a "which one do you mean?" list instead of guessing

**Contact management**
- Create, update, look up, list and delete contacts by chat
- Phone numbers are validated in international (E.164) format, e.g. `+919876512345`

**Automated calling**
- Place an immediate call with *"call Ravi and confirm the 5pm meeting"*
- Task details are passed to the ElevenLabs voice agent as dynamic variables (`contact_name`, `task_summary`) so it knows what to say
- Background scheduler runs due calls every 30 seconds and polls call status every 20 seconds
- Auto-execute is **off by default**; switch it on from the Execute Calls page or run pending calls manually
- Calls only fire once their due time has passed
- Failed calls are retried up to **3 attempts, 10 minutes apart**, then marked failed with the error stored

**Post-call review**
- Stores the call summary, duration (seconds) and full transcript, with speakers labelled *Proxy* and *Contact*
- Ask *"What did Ravi say on the call?"* to get the latest summary, duration and transcript
- 🔊 **Listen** buttons read summaries and transcripts aloud (gTTS)

**Dashboard**
- Live metrics: total calls, total tasks, calls failed, total contacts, calls in progress, calls completed
- Calls-per-day line chart (7 / 14 / 30 days) and calls-by-status bar chart
- "Ask Delegate AI" chat box for questions about your tasks, calls and contacts

---

## How Proxy Differs from Existing Solutions

| Category | Examples | What they do | How Proxy differs |
|---|---|---|---|
| Voice assistants | Siri, Google Assistant, Alexa | Set reminders or dial a number so *you* can talk | Proxy talks to the other person *for you* and returns a transcript |
| Call-assist features | Google Duplex-style tools | Narrow use cases such as bookings; not user-programmable | Proxy handles any task you describe and keeps a persistent task system |
| AI voice-agent platforms | Bland AI, Vapi, Retell, Synthflow | Developer infrastructure for business call campaigns | Proxy is a personal, chat-driven delegate with contacts, scheduling, retries and review built in, with no flow-building |
| AI executive assistants | Lindy, Reclaim, Motion, Zapier-style automation | Work mainly on email, calendar and apps | Proxy handles live phone conversations with people outside your software |
| General chatbots | ChatGPT, Gemini | Conversation only; no persistent tasks or real-world action | Proxy turns requests into tasks and executes them |
| Accessibility tools | Live Transcribe, relay and captioned-call services | Help the user *during their own call* | Proxy takes the user out of the call and delivers a text and audio record afterwards |

**Proxy's value in one line:** natural language → structured, prioritised, scheduled task → autonomous phone call with retries → auditable text and audio record, with accessibility as a first-class goal.

*Competitor feature sets change quickly; verify before quoting this table elsewhere.*

---

## System Architecture

```text
                         +----------------------+
                         |   User (text/voice)  |
                         +----------+-----------+
                                    |
                                    ▼
                         +----------------------+
                         |    Streamlit UI      |
                         | Save Tasks | Execute |
                         | Calls | Dashboard    |
                         +----------+-----------+
                                    |
                                    ▼
                     +----------------------------+
                     |  Gemini (function calling) |
                     |   via OpenAI-compatible    |
                     |        endpoint            |
                     +-------------+--------------+
                                   |
                                   ▼
                     +----------------------------+
                     |   Agent Dispatcher         |
                     |      (aiagent.py)          |
                     +-------------+--------------+
                                   |
        +-----------+--------------+-------------+-------------+
        |           |              |             |             |
        ▼           ▼              ▼             ▼             ▼
   Task tools  Contact tools  Dashboard    Call tools    Call summary
        |           |              |             |             |
        +-----------+--------------+-------------+-------------+
                                   |
                                   ▼
                            MongoDB Atlas
                       (tasks, contacts)
                                   ^
                                   |
                  +----------------+----------------+
                  |                                 |
            APScheduler                      Execute Calls page
         (30s execute, 20s poll)              (manual run / toggle)
                  |
                  ▼
        ElevenLabs + Twilio outbound call
                  |
                  ▼
     Status polling → retry / complete → summary,
        duration and transcript saved
```

## Workflow

```text
1. User types or speaks a task
2. Voice input is transcribed to text (Gemini)
3. Gemini picks a tool via function calling
4. Dispatcher runs the tool and updates MongoDB
5. Task is saved as `pending` (with priority and due time)
6. Scheduler (or the "Run Pending Calls Now" button) dials due calls
7. Task moves to `calling` and stores the ElevenLabs conversation id
8. Status poller checks the conversation
      done    -> `completed` + summary, duration, transcript
      failed  -> retry in 10 min (up to 3 attempts), then `failed`
9. Results appear on the Execute Calls page and Dashboard
```

**Task lifecycle:** `pending → calling → completed | failed` (a failed attempt returns to `pending` with a retry time until attempts run out).

---

## Agent Tools

The LLM chooses one of these tools for each request.

| Tool | Purpose |
|---|---|
| `save_task` | Create a task (title, description, contact, action, priority, due time) |
| `fetch_tasks` | Search tasks by status, action, contact, priority, date range and sort order |
| `update_task` | Edit a pending task or re-queue a failed one |
| `delete_task` | Delete a task (not while it is being called) |
| `get_dashboard_summary` | Return live counts for tasks, calls and contacts |
| `save_contact` | Create a contact or update its phone number |
| `get_contact` | Look up a contact's number |
| `delete_contact` | Delete a contact |
| `list_contacts` | List all saved contacts |
| `call_contact` | Place a call to a saved contact immediately |
| `get_call_summary` | Return the summary, duration and transcript of the latest completed call |

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI | Streamlit |
| LLM / agent | Google Gemini (`gemini-3.5-flash-lite`) via its OpenAI-compatible endpoint, using the `openai` SDK |
| Database | MongoDB Atlas (`pymongo`) |
| Voice calls | ElevenLabs Conversational AI + Twilio |
| Scheduler | APScheduler |
| Date parsing | dateparser |
| Text-to-speech | gTTS |
| Charts / data | Streamlit charts + pandas |
| Config | python-dotenv |
| Language | Python |

---

## Project Structure

```text
Proxy/
├── app.py              # Entry point: page config, scheduler start, navigation
├── aiagent.py          # Tool definitions and dispatcher (Gemini function calling)
├── calleragent.py      # Places ElevenLabs/Twilio calls, polls status, retries, stores results
├── database.py         # MongoDB connection, contact CRUD, task queries, dashboard metrics
├── nlu_utils.py        # Phone validation (E.164) and due-date parsing
├── scheduler.py        # APScheduler jobs and auto-execute pause/resume
├── tts_utils.py        # gTTS "Listen" button helper
├── ui_theme.py         # Styling, badges, metric cards, page headers
├── config.py           # Environment variables and API clients
├── contacts.json       # Optional seed contacts (use dummy numbers)
├── requirements.txt
└── pages/
    ├── save_tasks.py       # Chat + voice input
    ├── execute_calls.py    # Auto/manual toggle, task board, call details
    └── dashboard.py        # Metrics, charts, "Ask Delegate AI" chat
```

## Data Model

Database: `delegate_ai`

**`tasks`**

| Field | Description |
|---|---|
| `title`, `description` | What the task is |
| `name` | Contact the task is for |
| `action` | `call`, `email`, `message` or `others` |
| `priority` | `high`, `medium` (default) or `low` |
| `status` | `pending`, `calling`, `completed` or `failed` |
| `created_at`, `due_at` | Creation time and optional due time |
| `called_at`, `completed_at` | Call start and completion times |
| `conversation_id` | ElevenLabs conversation id |
| `call_attempts`, `next_retry_at`, `error` | Retry tracking and failure reason |
| `call_summary`, `call_duration_secs`, `call_transcript` | Post-call results |
| `user_original_text` | The user's original wording |

**`contacts`**

| Field | Description |
|---|---|
| `name` | Lowercase contact name |
| `phone` | Phone number in international format |

---

## Design Philosophy

- **Single agent, multiple interfaces:** one shared agent powers every entry point (task chat and dashboard chat).
- **Function calling over free-text parsing:** structured, deterministic tool execution.
- **Background automation with manual control:** calls can run on their own or on demand.
- **Modular architecture:** independent UI, scheduler, database, agent and calling layers.
- **Accessibility first:** every result is text, with optional audio playback.
- **Scalable foundation:** new channels are added by adding new tools.

---

## Getting Started

**Prerequisites:** Python 3.10+, a MongoDB Atlas cluster, a Gemini API key, and an ElevenLabs account with a conversational agent and a Twilio phone number connected.

```bash
git clone https://github.com/Mannat20/Proxy.git
cd Proxy

python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt

streamlit run app.py
```

Create a `.env` file in the project root (see below) before running.

**ElevenLabs agent setup:** your ElevenLabs agent should use two dynamic variables, `contact_name` and `task_summary`, which Proxy fills in for every call.

## Environment Variables

```env
GEMINI_API_KEY=
ELEVENLABS_API_KEY=
ELEVENLABS_AGENT_ID=
ELEVENLABS_PHONE_NUMBER_ID=
MONGODB_USERNAME=
MONGODB_PASSWORD=
MONGODB_CLUSTER=
```

Never commit your `.env` file.

## Usage Examples

| You say | What Proxy does |
|---|---|
| "Ask Ranjit to prepare a report by Saturday" | Saves a call task with a due date |
| "Save Ravi +919876512345" | Creates or updates the contact |
| "Call Ravi and confirm the 5pm meeting" | Places the call immediately |
| "Show pending high priority tasks" | Lists matching tasks, most urgent first |
| "Move the Ravi task to tomorrow 6pm" | Updates the pending task's due time |
| "Retry the failed call to Ravi" | Re-queues the failed task |
| "What did Ravi say on the call?" | Returns summary, duration and transcript |
| "How many calls failed today?" | Reads live dashboard counts |

---

## Known Limitations

- Only the **call** channel is executed today. `email` and `message` are stored as task types but nothing is sent yet.
- The scheduler is process-wide, not per user; there is no authentication or multi-user separation.
- Contacts are matched by name only, so duplicate or similar names can be ambiguous.
- Each chat message is handled independently (no conversation memory), and only the first tool call in a response is executed.
- Calls are one-way delegation; the user cannot intervene mid-call.
- Retry count (3) and delay (10 minutes) are fixed in code.
- Task and call data are stored unencrypted in MongoDB.
- Dashboard metrics query the database live on each refresh.

## Roadmap

- Voice-to-voice interaction
- Email and calendar integration
- WhatsApp / SMS automation
- Multi-user authentication
- Memory-enabled personalization
- Configurable retry policy
- Enterprise deployment

---

## Author

**Mannat Kaur**
B.Tech Computer Science & Engineering
Guru Nanak Dev Engineering College

⭐ If you found this project interesting, consider giving it a star on GitHub.
