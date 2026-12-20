import pytest

from app.core.errors import MedicationNotFoundError
from app.models import Medication
from app.services.medication_service import MedicationService


def test_mark_given_sets_last_given_at_and_timeline_event(repository, nurse):
    medication = Medication(id=10, patient_id=4, name="IV Saline", last_given_at=None)
    repository.get_patient_medication.return_value = medication

    result = MedicationService(repository).mark_medication_given(4, 10, nurse)

    assert medication.last_given_at is not None
    assert result.timeline_event.description == "Gave IV Saline"
    repository.save.assert_called_once()


def test_mark_given_rejects_another_patients_medication(repository, nurse):
    # The repository looks the medication up together with the patient id,
    # so another patient's medication comes back as None.
    repository.get_patient_medication.return_value = None

    with pytest.raises(MedicationNotFoundError):
        MedicationService(repository).mark_medication_given(4, 99, nurse)

    repository.save.assert_not_called()
