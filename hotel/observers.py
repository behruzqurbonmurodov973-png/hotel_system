"""Observer patterni: xona holati o'zgarganda obunachilar avtomatik xabar oladi."""
from abc import ABC, abstractmethod
from typing import List

from .models import CleaningTask, Room, RoomStatus


class RoomObserver(ABC):
    @abstractmethod
    def update(self, room: Room, old_status: RoomStatus) -> None:
        ...


class CleaningObserver(RoomObserver):
    """Xona «tozalash kerak» bo'lsa, tozalash vazifasini yaratadi."""

    def __init__(self):
        self.tasks: List[CleaningTask] = []
        self.messages: List[str] = []

    def update(self, room, old_status):
        if room.status == RoomStatus.TOZALASH_KERAK:
            self.tasks.append(CleaningTask(room.room_no))
            self.messages.append(f"Tozalash: {room.room_no}-xona uchun vazifa yaratildi")


class ReceptionObserver(RoomObserver):
    """Administrator panelida xona holati o'zgarishini ko'rsatadi."""

    def __init__(self):
        self.messages: List[str] = []

    def update(self, room, old_status):
        self.messages.append(
            f"Resepshn: {room.room_no}-xona: {old_status.value} -> {room.status.value}")


class GuestEmailObserver(RoomObserver):
    """Xonani kutayotgan mehmonga xona tayyor bo'lganda xabar yuboradi."""

    def __init__(self, email: str):
        self.email = email
        self.messages: List[str] = []

    def update(self, room, old_status):
        if room.status == RoomStatus.TAYYOR and old_status == RoomStatus.TOZALASH_KERAK:
            self.messages.append(f"Email {self.email}: {room.room_no}-xona tayyor")
