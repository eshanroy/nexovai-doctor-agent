# NexovAI — AI Doctor Appointment Voice Agent

<p align="center">

**A real-time voice AI healthcare appointment assistant built with Pipecat, ElevenLabs, Groq, React, FastAPI, and SQLite.**

<br/>

<img src="https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/Pipecat-1.17-111827?style=for-the-badge" />
<img src="https://img.shields.io/badge/ElevenLabs-Voice_AI-000000?style=for-the-badge" />
<img src="https://img.shields.io/badge/Groq-LLM-F55036?style=for-the-badge" />
<img src="https://img.shields.io/badge/React-Vite-61DAFB?style=for-the-badge&logo=react&logoColor=black" />
<img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
<img src="https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white" />

</p>

---

## ✦ What is NexovAI?

**NexovAI** is a browser-based voice AI doctor appointment assistant designed to make appointment management feel like a natural phone conversation.

Instead of navigating forms, menus, or complicated dashboards, a patient simply **speaks**.

The assistant understands the request, checks doctor availability, asks for the patient's phone number, confirms the number aloud, performs the requested appointment action, and responds naturally using voice.

### The experience

```text
Patient speaks
      ↓
Voice Activity Detection
      ↓
ElevenLabs Speech-to-Text
      ↓
Groq LLM
      ↓
Appointment Tools
      ↓
SQLite Database
      ↓
Groq LLM
      ↓
ElevenLabs Text-to-Speech
      ↓
Patient hears the response
```

---

## 🚀 Core Capabilities

| Capability | What NexovAI does |
|---|---|
| 🩺 Doctor Availability | Finds available slots for a doctor on a requested date |
| 📅 Booking | Books an available appointment through natural conversation |
| ❌ Cancellation | Cancels an existing appointment using the patient's phone number |
| 🔎 Appointment Lookup | Retrieves existing appointments for a confirmed phone number |
| 📞 Voice Identification | Uses the phone number spoken by the patient |
| 🔐 Confirmation | Reads the phone number back before sensitive actions |
| 🎙️ Real-Time Voice | Supports browser microphone conversations |
| 📋 Live Dashboard | Displays transcript, doctors, slots, and appointment updates |

---

# 🧠 Why Voice First?

Traditional appointment systems often make users navigate through:

`Login → Search Doctor → Select Date → Select Slot → Enter Details → Confirm`

NexovAI turns that into:

> **"I'd like to see Dr. Priya Sharma tomorrow morning."**

The agent handles the conversational flow and uses tools when an action is required.

The goal is not simply to add a chatbot to an appointment system.

The goal is to make the appointment system feel like **talking to a real receptionist**.

---

# 🏗️ System Architecture

```text
                         ┌─────────────────────────┐
                         │       React UI           │
                         │    Voice Dashboard       │
                         └────────────┬────────────┘
                                      │
                               Browser Microphone
                                      │
                                      ▼
                         ┌─────────────────────────┐
                         │   Pipecat Voice Layer   │
                         │   SmallWebRTCTransport  │
                         └────────────┬────────────┘
                                      │
                                      ▼
                              ┌──────────────┐
                              │  Silero VAD  │
                              └──────┬───────┘
                                     │
                                     ▼
                         ┌─────────────────────────┐
                         │ ElevenLabs Speech-to-Text│
                         └────────────┬────────────┘
                                      │
                                      ▼
                         ┌─────────────────────────┐
                         │       Groq LLM          │
                         │ Conversation + Reasoning│
                         └────────────┬────────────┘
                                      │
                         ┌────────────┴────────────┐
                         │                         │
                         ▼                         ▼
                ┌─────────────────┐      ┌─────────────────┐
                │ Appointment     │      │ Conversation    │
                │ Tools            │      │ Logic           │
                └────────┬────────┘      └─────────────────┘
                         │
                         ▼
                ┌─────────────────┐
                │ SQLite Database  │
                └────────┬────────┘
                         │
                         ▼
                ┌─────────────────┐
                │ Tool Result      │
                └────────┬────────┘
                         │
                         ▼
                ┌─────────────────┐
                │     Groq LLM     │
                └────────┬────────┘
                         │
                         ▼
                ┌─────────────────┐
                │ ElevenLabs TTS   │
                └────────┬────────┘
                         │
                         ▼
                ┌─────────────────┐
                │ Pipecat Pipeline │
                └────────┬────────┘
                         │
                         ▼
                  Browser Audio
```

---

# 🔄 Conversation Flow

NexovAI follows a tool-driven conversational architecture.

### 1. User speaks

The patient talks naturally through the browser microphone.

### 2. Voice activity is detected

Silero VAD identifies when the user starts and stops speaking.

### 3. Speech becomes text

ElevenLabs STT converts the spoken request into text.

### 4. The LLM understands intent

Groq determines what the patient wants and whether an appointment tool is required.

### 5. Tools interact with the database

The agent can call tools such as:

- `check_doctor_availability`
- `book_appointment`
- `cancel_appointment`
- `list_patient_appointments`

### 6. The result is converted back into conversation

The LLM turns the tool result into a natural response.

### 7. The response becomes speech

ElevenLabs TTS generates the voice response.

### 8. The patient hears the answer

Pipecat streams the response back to the browser.

---

# 🛠️ Technology Stack

## Voice & AI

- **Pipecat** — Real-time voice AI orchestration
- **ElevenLabs STT** — Speech recognition
- **ElevenLabs TTS** — Natural voice synthesis
- **Groq** — LLM inference
- **Silero VAD** — Voice activity detection

## Backend

- **Python**
- **FastAPI**
- **SQLAlchemy**
- **SQLite**

## Frontend

- **React**
- **Vite**
- **JavaScript**
- **CSS**

## Development

- Git
- GitHub
- Python virtual environment
- Environment-based configuration

---

# 🩺 Appointment Tools

The LLM can interact with the appointment system through structured tools.

### `check_doctor_availability`

Returns available appointment slots for a selected doctor and date.

```text
Doctor → Date → Available Slots
```

### `book_appointment`

Books a selected slot for the confirmed patient phone number.

```text
Doctor + Slot + Confirmed Phone
              ↓
          Appointment
```

### `cancel_appointment`

Cancels an existing appointment associated with the confirmed phone number.

### `list_patient_appointments`

Retrieves appointments associated with the confirmed phone number and allows the agent to distinguish between booked and cancelled appointments.

---

# 🔐 Phone Number Confirmation

NexovAI deliberately uses the patient's **spoken phone number** as the identifier.

There is no dependency on:

- Login
- Password
- OTP
- Caller ID
- User accounts

For sensitive operations, the agent follows:

```text
Patient speaks number
        ↓
Agent repeats number
        ↓
Patient confirms
        ↓
Tool executes
```

This prevents the agent from performing booking or cancellation actions based on an incorrectly understood phone number.

---

# 💬 Example Conversation

### Booking

```text
Patient:
"I want to book an appointment."

Agent:
"Sure. Which doctor would you like to see?"

Patient:
"Dr. Priya Sharma."

Agent:
"Dr. Priya Sharma is available tomorrow at 9 AM, 10 AM,
11 AM, 2 PM and 3 PM."

Patient:
"I'll take 9 AM."

Agent:
"What's your phone number?"

Patient:
"Nine eight seven six five four three two one zero."

Agent:
"I heard 9876543210. Is that correct?"

Patient:
"Yes."

Agent:
"Your appointment with Dr. Priya Sharma is confirmed
for tomorrow at 9 AM."
```

---

# 📊 Dashboard

The dashboard provides a visual layer on top of the voice interaction.

### Dashboard includes

- Voice call controls
- Live transcript
- Doctor list
- Available slots
- Appointment status
- Booking updates
- Cancellation updates
- Call timer
- Phone-style interaction

The UI is designed around a **minimal healthcare call-center experience** rather than a generic chatbot interface.

---

# 📁 Project Structure

```text
nexovai-doctor-agent/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── tools.py
│   │   ├── seed.py
│   │   ├── bot.py
│   │   ├── voice_agent.py
│   │   ├── test_tools.py
│   │   ├── test_voice_components.py
│   │   └── test_elevenlabs_voices.py
│   │
│   ├── data/
│   ├── requirements.txt
│   └── venv/
│
├── frontend/
│
├── .env.example
├── .gitignore
└── README.md
```

---

# ⚡ Getting Started

## 1. Clone

```bash
git clone https://github.com/eshanroy/nexovai-doctor-agent.git
cd nexovai-doctor-agent
```

## 2. Create the Python environment

Windows:

```cmd
python -m venv backend\venv
backend\venv\Scripts\activate
```

## 3. Install backend dependencies

```cmd
python -m pip install -r backend\requirements.txt
```

## 4. Configure environment variables

Create a `.env` file in the project root.

```env
APP_NAME=NexovAI Doctor Appointment Assistant
APP_ENV=development

GROQ_API_KEY=your_groq_api_key
ELEVENLABS_API_KEY=your_elevenlabs_api_key

DATABASE_URL=sqlite:///./doctor_appointments.db
```

> Never commit `.env` or API keys to GitHub.

## 5. Initialize the database

```cmd
python -m backend.app.seed
```

## 6. Start the backend

```cmd
python -m backend.app.main
```

## 7. Start the frontend

Open another terminal:

```cmd
cd frontend
npm install
npm run dev
```

Open the local Vite URL shown in the terminal.

---

# 👨‍⚕️ Demo Doctors

The seeded development database contains:

| Doctor | Specialty |
|---|---|
| Dr. Priya Sharma | General Physician |
| Dr. Arjun Mehta | Cardiologist |
| Dr. Neha Reddy | Dermatologist |

Each doctor has multiple appointment slots available for demonstration.

---

# 🧪 Testing

### Test appointment tools

```cmd
python backend\app\test_tools.py
```

### Test voice components

```cmd
python backend\app\test_voice_components.py
```

### Test ElevenLabs voices

```cmd
python backend\app\test_elevenlabs_voices.py
```

### Check Python syntax

```cmd
python -m py_compile backend\app\bot.py
```

---

# 🔒 Security & Secrets

Secrets are managed through environment variables.

The repository excludes:

```text
.env
venv/
backend/venv/
__pycache__/
*.pyc
*.db
*.sqlite
*.sqlite3
frontend/node_modules/
frontend/dist/
```

No API keys should ever be committed to the repository.

---

# 🎯 Design Goals

NexovAI was built around five principles:

### 01 — Natural

The patient should be able to speak normally rather than learn commands.

### 02 — Actionable

The AI should be able to perform real appointment operations rather than only answer questions.

### 03 — Safe

Sensitive operations require explicit phone-number confirmation.

### 04 — Observable

The dashboard exposes the conversation and appointment state in real time.

### 05 — Simple

The patient experience should feel like a phone call, not a complicated software interface.

---

# 🚀 Future Improvements

The current architecture can be extended with:

- PostgreSQL
- Production telephony integration
- SMS appointment reminders
- Email confirmations
- Appointment rescheduling
- Doctor-side scheduling
- Patient profiles
- Multi-language conversations
- Hospital/clinic integrations
- Calendar synchronization
- Authentication and authorization
- Production deployment

---

# 🎥 Demo

The project demonstrates a complete appointment lifecycle:

```text
                 ┌───────────────┐
                 │ Start Call    │
                 └───────┬───────┘
                         │
                         ▼
                 ┌───────────────┐
                 │ Find Doctor   │
                 └───────┬───────┘
                         │
                         ▼
                 ┌───────────────┐
                 │ Check Slots   │
                 └───────┬───────┘
                         │
                         ▼
                 ┌───────────────┐
                 │ Confirm Phone │
                 └───────┬───────┘
                         │
                         ▼
                 ┌───────────────┐
                 │ Book / Cancel │
                 └───────┬───────┘
                         │
                         ▼
                 ┌───────────────┐
                 │ Dashboard     │
                 │ Updates       │
                 └───────────────┘
```

---

# 👨‍💻 Author

**Eshan Roy**

B.Tech Computer Science & Engineering

[GitHub](https://github.com/eshanroy)

---

## Built for the NexovAI SDE Internship — Round 1

**NexovAI Doctor Appointment Assistant**  
*Voice in. Appointment handled.*
