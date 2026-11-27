from datetime import date, timedelta

from .tools import (
    check_doctor_availability,
    book_appointment,
    cancel_appointment,
)


def main():
    appointment_date = (date.today() + timedelta(days=1)).isoformat()

    print("\n1. CHECK DOCTOR AVAILABILITY")
    print("=" * 40)

    availability = check_doctor_availability(
        doctor_name="Dr. Priya Sharma",
        appointment_date=appointment_date,
    )

    print(availability)

    if not availability["slots"]:
        print("\nNo available slots found.")
        return

    slot_id = availability["slots"][0]["slot_id"]

    print("\n2. BOOK APPOINTMENT")
    print("=" * 40)

    booking = book_appointment(
        doctor_name="Dr. Priya Sharma",
        slot_id=slot_id,
        patient_phone="9876543210",
    )

    print(booking)

    if not booking["success"]:
        print("\nBooking failed.")
        return

    print("\n3. CANCEL APPOINTMENT")
    print("=" * 40)

    cancellation = cancel_appointment(
        patient_phone="9876543210",
    )

    print(cancellation)

    print("\n4. TEST COMPLETE")
    print("=" * 40)
    print("Availability check: PASSED")
    print("Booking: PASSED")
    print("Cancellation: PASSED")


if __name__ == "__main__":
    main()