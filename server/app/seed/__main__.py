import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.core.database import SessionLocal
from app.enums.role import Role
from app.enums.timeline_event_type import TimelineEventType
from app.models import Medication, Patient, Staff, TimelineEvent, Vitals
from app.seed.data import PATIENTS, STAFF

logger = logging.getLogger("seed")

# TODO: rebuild the seed on top of the services

def add_vitals(patient: Patient, values: tuple, staff: Staff, at: datetime) -> None:
    heart_rate, bp_systolic, bp_diastolic, temperature = values
    patient.vitals.append(
        Vitals(
            heart_rate=heart_rate,
            bp_systolic=bp_systolic,
            bp_diastolic=bp_diastolic,
            temperature=temperature,
            recorded_at=at,
        )
    )
    patient.timeline_events.append(
        TimelineEvent(
            type=TimelineEventType.VITALS,
            description=f"Vitals: HR {heart_rate}, BP {bp_systolic}/{bp_diastolic}, Temp {temperature}",
            staff_id=staff.id,
            created_at=at,
        )
    )


def build_patient(data: dict, doctor: Staff, nurse: Staff, now: datetime) -> Patient:
    admitted_at = now - timedelta(days=data["admitted_days_ago"])
    patient = Patient(
        national_id=data["national_id"],
        first_name=data["first_name"],
        last_name=data["last_name"],
        sex=data["sex"],
        birth_date=data["birth_date"],
        health_plan=data["health_plan"],
        ward=data["ward"],
        diagnosis=data["diagnosis"],
    )

    patient.timeline_events.append(
        TimelineEvent(
            type=TimelineEventType.VISIT,
            description=f"Admission exam: {data['diagnosis']}",
            staff_id=doctor.id,
            created_at=admitted_at,
        )
    )

    for name in data["medications"]:
        patient.medications.append(Medication(name=name))
        patient.timeline_events.append(
            TimelineEvent(
                type=TimelineEventType.MED_PRESCRIBED,
                description=f"Prescribed {name}",
                staff_id=doctor.id,
                created_at=admitted_at + timedelta(hours=1),
            )
        )

    add_vitals(patient, data["vitals"][0], nurse, admitted_at + timedelta(hours=2))

    given_at = now - timedelta(days=1)
    first_medication = patient.medications[0]
    first_medication.last_given_at = given_at
    patient.timeline_events.append(
        TimelineEvent(
            type=TimelineEventType.MED_GIVEN,
            description=f"Gave {first_medication.name}",
            staff_id=nurse.id,
            created_at=given_at,
        )
    )

    add_vitals(patient, data["vitals"][1], nurse, now - timedelta(hours=2))
    return patient


def seed() -> None:
    with SessionLocal() as session:
        if session.scalar(select(Staff).limit(1)):
            logger.info("Database already seeded, skipping")
            return

        staff = [Staff(**member) for member in STAFF]
        session.add_all(staff)
        session.flush()
        doctor = next(member for member in staff if member.role == Role.DOCTOR)
        nurse = next(member for member in staff if member.role == Role.NURSE)

        now = datetime.now(UTC)
        session.add_all(build_patient(data, doctor, nurse, now) for data in PATIENTS)
        session.commit()
        logger.info("Seeded %d staff and %d patients", len(STAFF), len(PATIENTS))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    seed()
