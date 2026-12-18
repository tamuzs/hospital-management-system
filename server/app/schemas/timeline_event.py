from datetime import datetime

from app.enums.timeline_event_type import TimelineEventType
from app.schemas.base import CamelModel


class TimelineEventDTO(CamelModel):
    id: int
    type: TimelineEventType
    description: str
    staff_username: str
    created_at: datetime
