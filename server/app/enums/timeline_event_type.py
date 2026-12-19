from enum import StrEnum


class TimelineEventType(StrEnum):
    VISIT = "visit"
    MED_PRESCRIBED = "med_prescribed"
    MED_GIVEN = "med_given"
    VITALS = "vitals"
    DIAGNOSIS_CHANGED = "diagnosis_changed"
    ADMITTED = "admitted"
    INFO_UPDATED = "info_updated"
