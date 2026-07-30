# Proxy

### *Your Digital Representative*

> **Delegate. Execute. Deliver.**

Proxy is an **Agentic AI Executive Assistant** that acts on behalf of the user. Rather than only answering questions, Proxy understands natural language, manages tasks, coordinates workflows, and automatically executes outbound phone calls through an agentic architecture.

---

## Table of Contents

- Project Overview
- Vision
- Key Features
- System Architecture
- Workflow
- Tech Stack
- Project Structure
- Design Philosophy
- Getting Started
- Environment Variables
- Future Enhancements
- Known Limitations
- Author

---

# Project Overview

Proxy (formerly **Delegate AI**) is built using **Streamlit**, **OpenAI Responses API**, **MongoDB Atlas**, **ElevenLabs Conversational AI**, and **APScheduler**.

Its objective is to bridge the gap between conversational AI and real-world execution by allowing users to interact in natural language while the system performs the required actions autonomously.

---

# Vision

Traditional assistants answer questions.

**Proxy executes them.**

The project is designed to become a digital representative capable of managing tasks, coordinating agents, making calls, and automating workflows.

---

# Key Features

- 🤖 Agentic AI with OpenAI Function Calling
- 📞 AI-powered outbound calling
- 📋 Natural language task creation
- 👥 Contact management
- 🔄 Automatic background scheduling
- 📊 Dashboard with live metrics
- ⚡ Retry logic for failed calls
- 🧩 Modular architecture
- ☁️ MongoDB Atlas integration

---

# Why "Proxy"?

A **proxy** is an intermediary that performs actions on behalf of another entity.

Proxy follows the same philosophy by acting as the user's digital representative—understanding requests, coordinating tools, making phone calls, and executing workflows autonomously.

---

# System Architecture

```text
                         +----------------------+
                         |        User          |
                         +----------+-----------+
                                    |
                           Natural Language
                                    |
                                    ▼
                     +----------------------------+
                     |           Proxy            |
                     |   Agent Dispatcher (LLM)   |
                     +-------------+--------------+
                                   |
                +------------------+------------------+
                |                  |                  |
                ▼                  ▼                  ▼
         Task Management    Contact Manager    Dashboard Queries
                |                  |                  |
                +------------------+------------------+
                                   |
                                   ▼
                             MongoDB Atlas
                                   |
                      +------------+------------+
                      |                         |
                      ▼                         ▼
             APScheduler               Execute Calls Page
                      |
                      ▼
          ElevenLabs + Twilio Calling
                      |
                      ▼
                Call Status Updates
                      |
                      ▼
                  Streamlit UI
```

---

# Workflow

```text
User
   │
   ▼
Chat Request
   │
   ▼
OpenAI Responses API
(Function Calling)
   │
   ▼
Tool Selection
   │
   ▼
Agent Dispatcher
   │
   ├── Save Task
   ├── Manage Contacts
   ├── Dashboard Query
   └── Execute Call
          │
          ▼
     MongoDB Atlas
          │
          ▼
 APScheduler Background Jobs
          │
          ▼
 ElevenLabs + Twilio Calls
          │
          ▼
 Status Polling & Retry
          │
          ▼
 Dashboard Updates
```

---

# Tech Stack

| Layer | Technology |
|-------|------------|
| UI | Streamlit |
| Agent | OpenAI Responses API (gpt-4o-mini) |
| Database | MongoDB Atlas |
| Voice | ElevenLabs Conversational AI + Twilio |
| Scheduler | APScheduler |
| Date Parsing | dateparser |
| Config | python-dotenv |

---

# Project Structure

```text
Proxy/
├── app.py
├── aiagent.py
├── calleragent.py
├── database.py
├── nlu_utils.py
├── scheduler.py
├── ui_theme.py
├── config.py
├── contacts.json
├── requirements.txt
└── pages/
    ├── save_tasks.py
    ├── execute_calls.py
    └── dashboard.py
```

---

# Design Philosophy

- **Single Agent, Multiple Interfaces** — One shared agent powers every entry point.
- **Function Calling over Free-text Parsing** — Structured execution with deterministic tools.
- **Background Automation** — Calls execute without manual intervention.
- **Modular Architecture** — Independent UI, scheduler, database, and agent layers.
- **Scalable Foundation** — Easy to extend with additional tools and agents.

---

# Getting Started

```bash
git clone https://github.com/<your-username>/proxy.git
cd proxy

python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt

streamlit run app.py
```

---

# Environment Variables

```env
OPENAI_API_KEY=
ELEVENLABS_API_KEY=
ELEVENLABS_AGENT_ID=
ELEVENLABS_PHONE_NUMBER_ID=
MONGODB_USERNAME=
MONGODB_PASSWORD=
MONGODB_CLUSTER=
```

---

# Future Enhancements

- Voice-to-voice interaction
- Email & Calendar integration
- WhatsApp automation
- Multi-user authentication
- Memory-enabled personalization
- Analytics dashboard
- Enterprise deployment

---

# Known Limitations

- Scheduler is process-wide rather than user-specific.
- Contact matching is currently name-based.
- Retry attempts are capped at three.
- Dashboard metrics query the database live.
- Future API changes may require status handling updates.

---

# Author

**Mannat Kaur**

B.Tech Computer Science & Engineering

Guru Nanak Dev Engineering College

---

⭐ If you found this project interesting, consider giving it a star on GitHub.
