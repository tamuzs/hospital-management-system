# Shared test setup. pytest finds this file by its exact name (conftest.py) and loads it before the tests
# in this folder and below; it then gives each test the fixtures it names as parameters.
from datetime import UTC, date, datetime
from unittest.mock import Mock

import pytest

from app.enums.health_plan import HealthPlan
from app.enums.role import Role
from app.enums.sex import Sex
from app.enums.ward import Ward
from app.models import Patient, TimelineEvent
from app.repositories.patient_repository import PatientRepository
from app.schemas.staff import StaffTokenDTO


# @pytest.fixture parameters pytest can read, and can be used in tests.
# Fixtures are functions, so each test gets a fresh object.
# A shared state changed by one test would leak into the next ones,
# and the results would depend on the order the tests run in.
@pytest.fixture
def secretary() -> StaffTokenDTO:
    return StaffTokenDTO(id=3, username="pam_beesly", role=Role.SECRETARY)


@pytest.fixture
def nurse() -> StaffTokenDTO:
    return StaffTokenDTO(id=2, username="nurse_joy", role=Role.NURSE)


def make_patient() -> Patient:
    return Patient(
        id=4,
        national_id="039874512",
        first_name="Maya",
        last_name="Friedman",
        sex=Sex.FEMALE,
        birth_date=date(1983, 6, 15),
        health_plan=HealthPlan.LEUMIT,
        ward=Ward.ER,
        diagnosis="Severe dehydration",
    )


# Mocks the real save: when save is called, it also fills id and created_at, like the database
def fill_db_values(*rows) -> None:
    for row in rows:
        if isinstance(row, TimelineEvent):
            row.id = 1
            row.created_at = datetime.now(UTC)


# A fake repository: pretends to be PatientRepository, It has the same methods, but no database connected.
# Adds here Shared defaults like patient, a test changes what it needs.
@pytest.fixture
def repository() -> Mock:
    repository = Mock(spec=PatientRepository)
    repository.get_by_id.return_value = make_patient()
    # When the service calls save(...), the fake runs fill_db_values
    repository.save.side_effect = fill_db_values
    return repository
