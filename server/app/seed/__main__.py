import argparse
import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import select, text

from app.core.database import SessionLocal
from app.enums.role import Role
from app.enums.timeline_event_type import TimelineEventType
from app.enums.ward import WARD_LABELS
from app.models import Medication, Patient, Staff, TimelineEvent, Vitals
from app.seed.data import PATIENTS, STAFF

logger = logging.getLogger("seed")

# Demo data: 3 wards x 4 patients, each with a history spread over the last few days.
# Rows are written directly (not through the services) because the services always stamp "now",
# while a demo needs back-dated events; it also keeps seed actions out of the ops logs.
# With a few entities it's easy to keep the seed in sync with the services; with many, the usual next step
# is to seed through the services and give them a clock (a fake one here returns past times).


def add_event(
    patient: Patient, event_type: TimelineEventType, description: str, staff: Staff, at: datetime
) -> None:
    patient.timeline_events.append(
        TimelineEvent(type=event_type, description=description, staff_id=staff.id, created_at=at)
    )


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
    description = f"Vitals: HR {heart_rate}, BP {bp_systolic}/{bp_diastolic}, Temp {temperature}"
    add_event(patient, TimelineEventType.VITALS, description, staff, at)


def build_patient(data: dict, doctor: Staff, nurse: Staff, secretary: Staff, now: datetime) -> Patient:
    admitted_at = now - timedelta(hours=data["admitted_hours_ago"])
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

    admitted_ward = data.get("transferred_from", data["ward"])
    first_diagnosis = data.get("initial_diagnosis", data["diagnosis"])
    add_event(
        patient,
        TimelineEventType.ADMITTED,
        f"Admitted to {WARD_LABELS[admitted_ward]}: {first_diagnosis}",
        secretary,
        admitted_at,
    )
    add_event(
        patient,
        TimelineEventType.VISIT,
        f"Admission exam: {first_diagnosis}",
        doctor,
        admitted_at + timedelta(minutes=30),
    )

    add_vitals(patient, data["vitals"][0], nurse, admitted_at + timedelta(hours=2))

    if "transferred_from" in data:
        description = f"Info updated: ward → {WARD_LABELS[data['ward']]}"
        add_event(
            patient, TimelineEventType.INFO_UPDATED, description, secretary, admitted_at + timedelta(hours=4)
        )
    if "initial_diagnosis" in data:
        description = f"Diagnosis changed to {data['diagnosis']}"
        add_event(
            patient, TimelineEventType.DIAGNOSIS_CHANGED, description, doctor, admitted_at + timedelta(days=1)
        )

    # Each medication is prescribed after the doctor visit, then given at the hours listed in data.py.
    for med_name, doses_hours_ago in data["medications"].items():
        medication = Medication(name=med_name)
        patient.medications.append(medication)
        prescribed_at = admitted_at + timedelta(hours=1)
        add_event(patient, TimelineEventType.MED_PRESCRIBED, f"Prescribed {med_name}", doctor, prescribed_at)
        for dose_given_hour_ago in doses_hours_ago:
            given_at = now - timedelta(hours=dose_given_hour_ago)
            add_event(patient, TimelineEventType.MED_GIVEN, f"Gave {med_name}", nurse, given_at)
            # The list is oldest first, so after the loop this holds the latest dose.
            medication.last_given_at = given_at

    add_vitals(patient, data["vitals"][1], nurse, now - timedelta(hours=data["last_vitals_hours_ago"]))
    return patient


def seed(reset: bool) -> None:
    with SessionLocal() as session:
        if reset:
            # Empties every table (CASCADE: the tables that point to these too) and restarts ids from 1.
            session.execute(text("TRUNCATE patients, staff RESTART IDENTITY CASCADE"))
            logger.info("Database emptied")
        elif session.scalar(select(Staff).limit(1)):
            logger.info("Database already seeded, skipping")
            return

        staff = [Staff(**member) for member in STAFF]
        session.add_all(staff)
        session.flush()
        # the first staff member whose role is ...
        doctor = next(member for member in staff if member.role == Role.DOCTOR)
        nurse = next(member for member in staff if member.role == Role.NURSE)
        secretary = next(member for member in staff if member.role == Role.SECRETARY)

        now = datetime.now(UTC)
        session.add_all(build_patient(data, doctor, nurse, secretary, now) for data in PATIENTS)
        session.commit()
        logger.info("Seeded %d staff and %d patients", len(STAFF), len(PATIENTS))


if __name__ == "__main__":
    # python -m app.seed          -> seeds only an empty database (what Docker runs on start)
    # python -m app.seed --reset  -> deletes all data first, then seeds fresh
    parser = argparse.ArgumentParser()  # allows cmd writing
    parser.add_argument("--reset", action="store_true", help="delete all data, then seed fresh")
    logging.basicConfig(level=logging.INFO)  # to see logs in terminal
    seed(parser.parse_args().reset)
