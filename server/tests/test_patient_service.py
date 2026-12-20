import pytest

from app.core.errors import NothingToUpdateError
from app.enums.ward import Ward
from app.schemas.patient import UpdatePatientDTO
from app.services.patient_service import PatientService


def test_update_records_only_the_fields_that_changed(repository, secretary):
    # first_name is sent but equals the saved value, so only the ward counts as a change.
    data = UpdatePatientDTO(first_name="Maya", ward=Ward.ICU)

    # Calls get_by_id inside, which returns the mock server patient we added in conf
    result = PatientService(repository).update_patient(4, data, secretary)

    assert result.item.ward == Ward.ICU
    assert result.timeline_event.description == "Info updated: ward → ICU"
    # Passes only if save ran
    repository.save.assert_called_once()


def test_update_of_several_fields_lists_them_all(repository, secretary):
    data = UpdatePatientDTO(last_name="Levi", ward=Ward.ICU)

    result = PatientService(repository).update_patient(4, data, secretary)

    # Joined with ", ", "_" made readable, and the ward shown by its label.
    assert result.timeline_event.description == "Info updated: last name, ward → ICU"


def test_update_with_no_real_change_is_rejected(repository, secretary):
    # The code inside must raise this error: if it raises it, the test continues, else the test fails.
    with pytest.raises(NothingToUpdateError):
        PatientService(repository).update_patient(4, UpdatePatientDTO(first_name="Maya"), secretary)

    # Passes only if save never ran: the update was rejected and didn't save.
    repository.save.assert_not_called()

