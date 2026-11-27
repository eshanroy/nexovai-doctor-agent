\# NexovAI Doctor Appointment Assistant



A voice-first AI doctor appointment booking assistant built with \*\*Pipecat, ElevenLabs, Groq, React, FastAPI, and SQLite\*\*.



The assistant allows patients to interact naturally through voice to:



\- Check doctor availability

\- Book appointments

\- Cancel appointments

\- Check existing appointments

\- Confirm their phone number before booking or cancellation

\- View live appointment updates through a web dashboard



\---



\## Features



\### Voice AI

\- Browser-based voice interaction

\- ElevenLabs Speech-to-Text

\- Groq LLM

\- ElevenLabs Text-to-Speech

\- Silero Voice Activity Detection

\- Pipecat real-time voice pipeline



\### Appointment Management

\- Doctor availability lookup

\- Appointment booking

\- Appointment cancellation

\- Existing appointment lookup

\- Phone-number-based patient identification

\- Spoken phone-number confirmation before sensitive actions



\### Dashboard

\- Start and end voice calls

\- Live transcript

\- Doctor availability

\- Appointment status

\- Booking and cancellation updates

\- Phone-style call interface

\- Call timer and call controls



\---



\## Architecture



```text

&#x20;                ┌──────────────────────┐

&#x20;                │      React UI        │

&#x20;                │   Voice Dashboard    │

&#x20;                └──────────┬───────────┘

&#x20;                           │

&#x20;                    Browser Microphone

&#x20;                           │

&#x20;                           ▼

&#x20;                ┌──────────────────────┐

&#x20;                │   Pipecat Pipeline   │

&#x20;                └──────────┬───────────┘

&#x20;                           │

&#x20;                           ▼

&#x20;                   Silero VAD

&#x20;                           │

&#x20;                           ▼

&#x20;                ElevenLabs Speech-to-Text

&#x20;                           │

&#x20;                           ▼

&#x20;                     Groq LLM

&#x20;                           │

&#x20;                    ┌──────┴──────┐

&#x20;                    │             │

&#x20;                    ▼             ▼

&#x20;             Appointment      Conversation

&#x20;                Tools             Logic

&#x20;                    │

&#x20;                    ▼

&#x20;                 SQLite

&#x20;                    │

&#x20;                    ▼

&#x20;                Tool Result

&#x20;                    │

&#x20;                    ▼

&#x20;                 Groq LLM

&#x20;                    │

&#x20;                    ▼

&#x20;             ElevenLabs TTS

&#x20;                    │

&#x20;                    ▼

&#x20;                Pipecat

&#x20;                    │

&#x20;                    ▼

&#x20;               Browser Audio

