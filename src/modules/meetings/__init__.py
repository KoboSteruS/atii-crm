"""Модуль встреч."""
from src.modules.meetings.models import Meeting, MeetingFormat, MeetingStatus
from src.modules.meetings.router import router

__all__ = ["Meeting", "MeetingFormat", "MeetingStatus", "router"]
