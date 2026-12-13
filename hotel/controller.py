"""BookingController: har bir amaldan oldin sessiya va ruxsat tekshiriladi, natija jurnalga yoziladi."""
from datetime import date
from typing import Optional

from .booking_service import BookingService
from .errors import HotelError, PermissionDenied
from .models import Booking, Guest, RoomStatus
from .reports import get_creator
from .security import AuditLog, AuthService, User, require_permission


class BookingController:
    def __init__(self, service: BookingService, auth: AuthService,
                 audit: Optional[AuditLog] = None):
        self.service = service
        self.auth = auth
        self.audit = audit or AuditLog()

    def _authorize(self, token: str, permission: str) -> User:
        user = self.auth.user_for(token)
        try:
            require_permission(user, permission)
        except PermissionDenied:
            self.audit.record(self.auth.clock(), user.login, permission, "RAD ETILDI")
            raise
        return user

    def _done(self, user: User, action: str) -> None:
        self.audit.record(self.auth.clock(), user.login, action, "bajarildi")

    def create_booking(self, token: str, guest: Guest, room_no: int,
                       check_in: date, check_out: date) -> Booking:
        user = self._authorize(token, "booking.create")
        booking = self.service.create_booking(guest, room_no, check_in, check_out)
        self._done(user, f"booking.create #{booking.booking_id}")
        return booking

    def cancel_booking(self, token: str, booking_id: int, reason: str) -> None:
        user = self._authorize(token, "booking.cancel")
        self.service.cancel_booking(booking_id, reason)
        self._done(user, f"booking.cancel #{booking_id}")

    def set_room_status(self, token: str, room_no: int, status: RoomStatus) -> None:
        user = self._authorize(token, "room.set_status")
        room = self.service.rooms.get(room_no)
        if room is None:
            raise HotelError(f"{room_no}-xona mavjud emas")
        room.set_status(status)
        self._done(user, f"room.set_status {room_no}={status.value}")

    def report(self, token: str, kind: str = "csv") -> str:
        user = self._authorize(token, "report.view")
        rows = [{"bron": b.booking_id, "mehmon": b.guest.full_name, "xona": b.room.room_no,
                 "summa": b.total_price} for b in self.service.repo.all()]
        text = get_creator(kind).generate(rows)
        self._done(user, f"report.view {kind}")
        return text

    def audit_entries(self, token: str) -> list:
        self._authorize(token, "audit.view")
        return list(self.audit.entries)
