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

    @classmethod
    def parse_to_dto(cls, event: TimelineEvent, staff_username: str) -> "TimelineEventDTO":
        return cls(
            id=event.id,
            type=event.type,
            description=event.description,
            staff_username=staff_username,
            created_at=event.created_at,
        )
