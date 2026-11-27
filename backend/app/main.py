from datetime import date, time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .database import Base, engine, SessionLocal
from .models import Doctor, DoctorSlot, Appointment


app = FastAPI(
    title="NexovAI Doctor Appointment Assistant",
    version="1.0.0",
)


# Create database tables
Base.metadata.create_all(bind=engine)


# Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "NexovAI Doctor Appointment Assistant API",
        "status": "running",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
    }


@app.get("/api/doctors")
def get_doctors():
    db: Session = SessionLocal()

    try:
        doctors = db.query(Doctor).all()

        return [
            {
                "id": doctor.id,
                "name": doctor.name,
                "specialty": doctor.specialty,
            }
            for doctor in doctors
        ]

    finally:
        db.close()


@app.get("/api/doctors/{doctor_id}/slots")
def get_doctor_slots(doctor_id: int):
    db: Session = SessionLocal()

    try:
        doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()

        if not doctor:
            return {
                "error": "Doctor not found",
            }

        slots = (
            db.query(DoctorSlot)
            .filter(
                DoctorSlot.doctor_id == doctor_id,
                DoctorSlot.is_available == True,
            )
            .order_by(
                DoctorSlot.slot_date,
                DoctorSlot.slot_time,
            )
            .all()
        )

        return [
            {
                "id": slot.id,
                "date": slot.slot_date.isoformat(),
                "time": slot.slot_time.strftime("%H:%M"),
                "available": slot.is_available,
            }
            for slot in slots
        ]

    finally:
        db.close()


@app.get("/api/appointments")
def get_appointments():
    db: Session = SessionLocal()

    try:
        appointments = (
            db.query(Appointment)
            .order_by(Appointment.created_at.desc())
            .all()
        )

        result = []

        for appointment in appointments:
            doctor = (
                db.query(Doctor)
                .filter(Doctor.id == appointment.doctor_id)
                .first()
            )

            slot = (
                db.query(DoctorSlot)
                .filter(DoctorSlot.id == appointment.slot_id)
                .first()
            )

            result.append(
                {
                    "id": appointment.id,
                    "doctor_id": appointment.doctor_id,
                    "doctor_name": doctor.name if doctor else "Unknown Doctor",
                    "specialty": doctor.specialty if doctor else "",
                    "slot_id": appointment.slot_id,
                    "date": slot.slot_date.isoformat() if slot else "",
                    "time": slot.slot_time.strftime("%H:%M") if slot else "",
                    "patient_phone": appointment.patient_phone,
                    "status": appointment.status,
                    "created_at": (
                        appointment.created_at.isoformat()
                        if appointment.created_at
                        else None
                    ),
                }
            )

        return result

    finally:
        db.close()


@app.get("/api/dashboard")
def get_dashboard():
    db: Session = SessionLocal()

    try:
        doctors = db.query(Doctor).all()

        appointments = (
            db.query(Appointment)
            .order_by(Appointment.created_at.desc())
            .all()
        )

        available_slots = (
            db.query(DoctorSlot)
            .filter(DoctorSlot.is_available == True)
            .count()
        )

        booked_appointments = (
            db.query(Appointment)
            .filter(Appointment.status == "booked")
            .count()
        )

        doctor_data = [
            {
                "id": doctor.id,
                "name": doctor.name,
                "specialty": doctor.specialty,
            }
            for doctor in doctors
        ]

        appointment_data = []

        for appointment in appointments:
            doctor = (
                db.query(Doctor)
                .filter(Doctor.id == appointment.doctor_id)
                .first()
            )

            slot = (
                db.query(DoctorSlot)
                .filter(DoctorSlot.id == appointment.slot_id)
                .first()
            )

            appointment_data.append(
                {
                    "id": appointment.id,
                    "doctor_id": appointment.doctor_id,
                    "doctor_name": doctor.name if doctor else "Unknown Doctor",
                    "specialty": doctor.specialty if doctor else "",
                    "slot_id": appointment.slot_id,
                    "date": slot.slot_date.isoformat() if slot else "",
                    "time": slot.slot_time.strftime("%H:%M") if slot else "",
                    "patient_phone": appointment.patient_phone,
                    "status": appointment.status,
                    "created_at": (
                        appointment.created_at.isoformat()
                        if appointment.created_at
                        else None
                    ),
                }
            )

        return {
            "doctors": doctor_data,
            "appointments": appointment_data,
            "stats": {
                "doctors": len(doctor_data),
                "available_slots": available_slots,
                "booked_appointments": booked_appointments,
            },
        }

    finally:
        db.close()