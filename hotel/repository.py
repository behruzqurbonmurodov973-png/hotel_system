from datetime import date
from typing import List, Optional

from .models import Booking, BookingStatus


class BookingRepository:
    """Bronlarni xotirada saqlaydi (haqiqiy tizimda — PostgreSQL)."""

    def __init__(self):
        self._bookings: List[Booking] = []
        self._next_id = 1

    def next_id(self) -> int:
        value = self._next_id
        self._next_id += 1
        return value

    def save(self, booking: Booking) -> None:
        if booking not in self._bookings:
            self._bookings.append(booking)

    def all(self) -> List[Booking]:
        return list(self._bookings)

    def find_by_id(self, booking_id: int) -> Optional[Booking]:
        return next((b for b in self._bookings if b.booking_id == booking_id), None)

    def find_by_external_id(self, external_id: str) -> Optional[Booking]:
        return next((b for b in self._bookings if b.external_id == external_id), None)

    def find_overlapping(self, room_no: int, check_in: date, check_out: date) -> List[Booking]:
        return [b for b in self._bookings
                if b.room.room_no == room_no and b.status != BookingStatus.BEKOR_QILINGAN
                and b.overlaps(check_in, check_out)]

    def find_busy_room_nos(self, check_in: date, check_out: date) -> List[int]:
        return sorted({b.room.room_no for b in self._bookings
                       if b.status != BookingStatus.BEKOR_QILINGAN
                       and b.overlaps(check_in, check_out)})
