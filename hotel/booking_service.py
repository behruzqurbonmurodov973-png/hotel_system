import threading
from datetime import date
from typing import List, Optional

from .errors import (AggregatorTimeout, BookingConflictError, BookingNotFoundError,
                     InvalidDatesError, RoomNotFoundError)
from .models import ApiLog, Booking, Guest, Room
from .pricing import PricingStrategy, StandardPricing
from .repository import BookingRepository
from .validators import validate_guest, validate_stay_length


def validate_dates(check_in: date, check_out: date) -> None:
    if check_out <= check_in:
        raise InvalidDatesError("Ketish sanasi kelish sanasidan keyin bo'lishi kerak")
    validate_stay_length(check_in, check_out)


class BookingService:
    def __init__(self, rooms: List[Room], repo: BookingRepository,
                 gateway=None, pricing: Optional[PricingStrategy] = None,
                 log: Optional[ApiLog] = None):
        self.rooms = {r.room_no: r for r in rooms}
        self.repo = repo
        self.gateway = gateway
        self.pricing = pricing or StandardPricing()
        self.log = log or ApiLog()
        self._lock = threading.RLock()  # tekshirish va saqlash bitta bo'linmas amal bo'lishi uchun

    def _get_room(self, room_no: int) -> Room:
        room = self.rooms.get(room_no)
        if room is None:
            raise RoomNotFoundError(f"{room_no}-xona mavjud emas")
        return room

    def search_rooms(self, check_in: date, check_out: date) -> List[Room]:
        validate_dates(check_in, check_out)
        busy = self.repo.find_busy_room_nos(check_in, check_out)
        return [r for r in self.rooms.values() if r.room_no not in busy]

    def create_booking(self, guest: Guest, room_no: int,
                       check_in: date, check_out: date) -> Booking:
        with self._lock:
            validate_dates(check_in, check_out)
            validate_guest(guest)
            if self.repo.find_overlapping(room_no, check_in, check_out):
                raise BookingConflictError(f"{room_no}-xona shu sanalarda band")
            room = self._get_room(room_no)
            booking = Booking(self.repo.next_id(), guest, room, check_in, check_out,
                              total_price=self.pricing.price(room.price_per_night, check_in, check_out))
            self.repo.save(booking)
        if self.gateway is None:
            booking.confirm()
            return booking
        try:
            self.gateway.push_availability(room_no, check_in, check_out)
            booking.confirm()
        except AggregatorTimeout as exc:
            self.log.write(f"timeout: {exc}")
            booking.mark_under_review()
        return booking

    def cancel_booking(self, booking_id: int, reason: str) -> None:
        booking = self.repo.find_by_id(booking_id)
        if booking is None:
            raise BookingNotFoundError(f"{booking_id}-bron topilmadi")
        booking.cancel(reason)

    def accept_external(self, message: str) -> Booking:
        """Agregatordan kelgan bronni qabul qiladi (takroriy xabarni e'tiborsiz qoldiradi)."""
        incoming = self.gateway.receive_booking(message)
        validate_dates(incoming.check_in, incoming.check_out)
        with self._lock:
            existing = self.repo.find_by_external_id(incoming.external_id)
            if existing is not None:
                return existing
            if self.repo.find_overlapping(incoming.room.room_no, incoming.check_in, incoming.check_out):
                raise BookingConflictError(f"{incoming.room.room_no}-xona shu sanalarda band")
            incoming.booking_id = self.repo.next_id()
            incoming.confirm()
            self.repo.save(incoming)
            return incoming
