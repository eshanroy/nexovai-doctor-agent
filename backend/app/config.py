import os

from dotenv import load_dotenv


load_dotenv()


APP_NAME = os.getenv(
    "APP_NAME",
    "NexovAI Doctor Appointment Assistant",
)

APP_ENV = os.getenv(
    "APP_ENV",
    "development",
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./doctor_appointments.db",
)