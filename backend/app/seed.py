from datetime import date, time, timedelta

from sqlalchemy import select

from .database import Base, SessionLocal, engine
from .models import Doctor, DoctorSlot


def seed_database():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        existing_doctors = db.execute(select(Doctor)).scalars().all()

        if existing_doctors:
            print("Database already contains doctors.")
            return

        doctors = [
            Doctor(
                name="Dr. Priya Sharma",
                specialty="General Physician",
            ),
            Doctor(
                name="Dr. Arjun Mehta",
                specialty="Cardiologist",
            ),
            Doctor(
                name="Dr. Neha Reddy",
                specialty="Dermatologist",
            ),
        ]

        db.add_all(doctors)
        db.flush()

        today = date.today()

        slots = []

        for doctor in doctors:
            for day_offset in range(1, 4):
                slot_date = today + timedelta(days=day_offset)

                for slot_time in [
                    time(9, 0),
                    time(10, 0),
                    time(11, 0),
                    time(14, 0),
                    time(15, 0),
                ]:
                    slots.append(
                        DoctorSlot(
                            doctor_id=doctor.id,
                            slot_date=slot_date,
                            slot_time=slot_time,
                            is_available=True,
                        )
                    )

        db.add_all(slots)
        db.commit()

        print("Mock doctors and appointment slots created successfully.")

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()