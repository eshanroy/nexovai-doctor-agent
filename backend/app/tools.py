from datetime import date

from sqlalchemy import select

from .database import SessionLocal
from .models import Doctor, DoctorSlot, Appointment


def list_doctors(
    specialty: str | None = None,
):
    """
    List doctors available in the system.
    Optionally filter by specialty.
    """

    db = SessionLocal()

    try:
        query = select(Doctor).order_by(Doctor.name)

        if specialty:
            query = query.where(
                Doctor.specialty.ilike(f"%{specialty}%")
            )

        doctors = db.execute(query).scalars().all()

        doctor_list = [
            {
                "doctor_id": doctor.id,
                "name": doctor.name,
                "specialty": doctor.specialty,
            }
            for doctor in doctors
        ]

        return {
            "success": True,
            "doctors": doctor_list,
        }

    finally:
        db.close()


def check_doctor_availability(
    doctor_name: str,
    appointment_date: str,
):
    """
    Check available appointment slots for a doctor
    on a specific date.
    """

    db = SessionLocal()

    try:
        requested_date = date.fromisoformat(appointment_date)

        doctor = db.execute(
            select(Doctor).where(
                Doctor.name == doctor_name
            )
        ).scalar_one_or_none()

        if not doctor:
            return {
                "success": False,
                "message": (
                    f"Doctor '{doctor_name}' was not found "
                    "in the system."
                ),
                "slots": [],
            }

        slots = db.execute(
            select(DoctorSlot)
            .where(
                DoctorSlot.doctor_id == doctor.id,
                DoctorSlot.slot_date == requested_date,
                DoctorSlot.is_available == True,
            )
            .order_by(DoctorSlot.slot_time)
        ).scalars().all()

        available_slots = [
            {
                "slot_id": slot.id,
                "date": slot.slot_date.isoformat(),
                "time": slot.slot_time.strftime("%H:%M"),
            }
            for slot in slots
        ]

        return {
            "success": True,
            "doctor": doctor.name,
            "specialty": doctor.specialty,
            "date": appointment_date,
            "slots": available_slots,
        }

    finally:
        db.close()


def book_appointment(
    doctor_name: str,
    slot_id: int,
    patient_phone: str,
):
    """
    Book an available appointment slot for a patient.
    """

    db = SessionLocal()

    try:
        doctor = db.execute(
            select(Doctor).where(
                Doctor.name == doctor_name
            )
        ).scalar_one_or_none()

        if not doctor:
            return {
                "success": False,
                "message": (
                    f"Doctor '{doctor_name}' was not found."
                ),
            }

        slot = db.execute(
            select(DoctorSlot).where(
                DoctorSlot.id == slot_id,
                DoctorSlot.doctor_id == doctor.id,
            )
        ).scalar_one_or_none()

        if not slot:
            return {
                "success": False,
                "message": (
                    "The selected appointment slot "
                    "does not exist."
                ),
            }

        if not slot.is_available:
            return {
                "success": False,
                "message": (
                    "Sorry, this appointment slot "
                    "is no longer available."
                ),
            }

        appointment = Appointment(
            doctor_id=doctor.id,
            slot_id=slot.id,
            patient_phone=patient_phone,
            status="booked",
        )

        slot.is_available = False

        db.add(appointment)
        db.commit()
        db.refresh(appointment)

        return {
            "success": True,
            "message": "Appointment booked successfully.",
            "appointment": {
                "id": appointment.id,
                "doctor": doctor.name,
                "specialty": doctor.specialty,
                "date": slot.slot_date.isoformat(),
                "time": slot.slot_time.strftime("%H:%M"),
                "patient_phone": patient_phone,
                "status": appointment.status,
            },
        }

    finally:
        db.close()


def list_patient_appointments(
    patient_phone: str,
):
    """
    List all appointments associated with a patient's
    phone number.

    Only appointments belonging to the spoken phone
    number are returned.
    """

    db = SessionLocal()

    try:
        appointments = db.execute(
            select(Appointment)
            .where(
                Appointment.patient_phone == patient_phone
            )
            .order_by(
                Appointment.created_at.desc()
            )
        ).scalars().all()

        if not appointments:
            return {
                "success": True,
                "count": 0,
                "appointments": [],
                "message": (
                    "No appointments were found "
                    "for this phone number."
                ),
            }

        appointment_list = []

        for appointment in appointments:
            doctor = db.execute(
                select(Doctor).where(
                    Doctor.id == appointment.doctor_id
                )
            ).scalar_one_or_none()

            slot = db.execute(
                select(DoctorSlot).where(
                    DoctorSlot.id == appointment.slot_id
                )
            ).scalar_one_or_none()

            appointment_list.append(
                {
                    "id": appointment.id,
                    "doctor": (
                        doctor.name
                        if doctor
                        else "Unknown"
                    ),
                    "specialty": (
                        doctor.specialty
                        if doctor
                        else "Unknown"
                    ),
                    "date": (
                        slot.slot_date.isoformat()
                        if slot
                        else None
                    ),
                    "time": (
                        slot.slot_time.strftime("%H:%M")
                        if slot
                        else None
                    ),
                    "patient_phone": patient_phone,
                    "status": appointment.status,
                }
            )

        return {
            "success": True,
            "count": len(appointment_list),
            "appointments": appointment_list,
        }

    finally:
        db.close()


def cancel_appointment(
    patient_phone: str,
):
    """
    Cancel the patient's active appointment
    using their phone number.
    """

    db = SessionLocal()

    try:
        appointment = db.execute(
            select(Appointment)
            .where(
                Appointment.patient_phone == patient_phone,
                Appointment.status == "booked",
            )
            .order_by(
                Appointment.created_at.desc()
            )
        ).scalars().first()

        if not appointment:
            return {
                "success": False,
                "message": (
                    "No active appointment was found "
                    "for this phone number."
                ),
            }

        slot = db.execute(
            select(DoctorSlot).where(
                DoctorSlot.id == appointment.slot_id
            )
        ).scalar_one_or_none()

        doctor = db.execute(
            select(Doctor).where(
                Doctor.id == appointment.doctor_id
            )
        ).scalar_one_or_none()

        appointment.status = "cancelled"

        if slot:
            slot.is_available = True

        db.commit()

        return {
            "success": True,
            "message": "Appointment cancelled successfully.",
            "appointment": {
                "id": appointment.id,
                "doctor": (
                    doctor.name
                    if doctor
                    else "Unknown"
                ),
                "date": (
                    slot.slot_date.isoformat()
                    if slot
                    else None
                ),
                "time": (
                    slot.slot_time.strftime("%H:%M")
                    if slot
                    else None
                ),
                "patient_phone": patient_phone,
                "status": "cancelled",
            },
        }

    finally:
        db.close()