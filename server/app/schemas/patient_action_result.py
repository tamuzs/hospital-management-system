from app.schemas.base import CamelModel
from app.schemas.timeline_event import TimelineEventDTO


# Response of every patient action: what changed (item) + the timeline event it created,
# so the page can update just those parts instead of reloading the whole patient.
class PatientActionResultDTO[T](CamelModel):
    item: T
    timeline_event: TimelineEventDTO
