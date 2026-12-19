from datetime import datetime

from app.enums.timeline_event_type import TimelineEventType
from app.models import TimelineEvent
from app.schemas.base import CamelModel


class TimelineEventDTO(CamelModel):
    id: int
    type: TimelineEventType
    description: str
    staff_username: str
    created_at: datetime

    # Built by hand (not model_validate) because staff_username comes from the related staff row.
    @classmethod
    def parse_to_dto(cls, event: TimelineEvent) -> "TimelineEventDTO":
        return cls(
            id=event.id,
            type=event.type,
            description=event.description,
            staff_username=event.staff.username,
            created_at=event.created_at,
        )
