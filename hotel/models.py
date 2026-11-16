from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import List, Optional


class BookingStatus(Enum):
    YANGI = "yangi"
    TASDIQLANGAN = "tasdiqlangan"
    BEKOR_QILINGAN = "bekor qilingan"
    TEKSHIRILMOQDA = "tekshirilmoqda"


class RoomStatus(Enum):
    TAYYOR = "tayyor"
    BAND = "band"
    TOZALASH_KERAK = "tozalash kerak"


@dataclass
class Guest:
    guest_id: int
    full_name: str
    phone: str = ""
    email: str = ""


class Room:
    """Xona. Observer patternida — Subject (kuzatiladigan obyekt)."""

    def __init__(self, room_no: int, room_type: str, capacity: int, price_per_night: int):
        self.room_no = room_no
        self.room_type = room_type
        self.capacity = capacity
        self.price_per_night = price_per_night
        self.status = RoomStatus.TAYYOR
        self._observers: list = []

    def attach(self, observer) -> None:
        self._observers.append(observer)

    def detach(self, observer) -> None:
        self._observers.remove(observer)

    def notify(self, old_status: RoomStatus) -> None:
        for observer in self._observers:
            observer.update(self, old_status)

    def set_status(self, status: RoomStatus) -> None:
        old_status = self.status
        self.status = status
        self.notify(old_status)


@dataclass
class Booking:
    booking_id: int
    guest: Guest
    room: Room
    check_in: date
    check_out: date
    total_price: int = 0
    status: BookingStatus = BookingStatus.YANGI
    source: str = "ichki"
    external_id: Optional[str] = None
    cancel_reason: str = ""

    def overlaps(self, check_in: date, check_out: date) -> bool:
        return self.check_in < check_out and check_in < self.check_out

    def confirm(self) -> None:
        self.status = BookingStatus.TASDIQLANGAN

    def mark_under_review(self) -> None:
        self.status = BookingStatus.TEKSHIRILMOQDA

    def cancel(self, reason: str) -> None:
        self.status = BookingStatus.BEKOR_QILINGAN
        self.cancel_reason = reason


@dataclass
class CleaningTask:
    room_no: int
    state: str = "tozalash kerak"


@dataclass
class ApiLog:
    entries: List[str] = field(default_factory=list)

    def write(self, message: str) -> None:
        self.entries.append(message)
