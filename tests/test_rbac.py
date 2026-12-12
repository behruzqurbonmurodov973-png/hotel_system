"""4-topshiriq: rollar asosida kirish (RBAC) va harakatlar jurnali (TC-41...)."""
import pytest

from hotel.booking_service import BookingService
from hotel.controller import BookingController
from hotel.errors import AuthenticationError, PermissionDenied
from hotel.models import BookingStatus, RoomStatus
from hotel.repository import BookingRepository
from hotel.security import AuthService, PasswordHasher, Role

from conftest import d


@pytest.fixture
def app(rooms):
    auth = AuthService(PasswordHasher(rounds=4))
    auth.register("admin@hotel.uz", "Qw7kL9pAbc", Role.ADMINISTRATOR)
    auth.register("tozalash@hotel.uz", "Qw7kL9pAbc", Role.TOZALASH)
    auth.register("buxgalter@hotel.uz", "Qw7kL9pAbc", Role.BUXGALTER)
    controller = BookingController(BookingService(rooms, BookingRepository()), auth)
    tokens = {r: auth.login(f"{r}@hotel.uz", "Qw7kL9pAbc") for r in ("admin", "tozalash", "buxgalter")}
    return controller, tokens


def test_tc41_admin_can_create_and_cancel(app, guest):
    """TC-41: administrator bron yaratadi va bekor qiladi."""
    controller, tokens = app
    booking = controller.create_booking(tokens["admin"], guest, 101, d(1), d(3))
    assert booking.status == BookingStatus.TASDIQLANGAN
    controller.cancel_booking(tokens["admin"], booking.booking_id, "mehmon rad etdi")
    assert booking.status == BookingStatus.BEKOR_QILINGAN


def test_tc42_cleaning_staff_cannot_cancel(app, guest):
    """TC-42 (NFR-08): tozalash xodimi bronni bekor qila olmaydi (PermissionDenied)."""
    controller, tokens = app
    booking = controller.create_booking(tokens["admin"], guest, 101, d(1), d(3))
    with pytest.raises(PermissionDenied):
        controller.cancel_booking(tokens["tozalash"], booking.booking_id, "ruxsatsiz")
    assert booking.status == BookingStatus.TASDIQLANGAN


def test_tc43_cleaning_staff_can_set_room_status(app):
    """TC-43: tozalash xodimi xona holatini o'zgartira oladi (V4)."""
    controller, tokens = app
    controller.set_room_status(tokens["tozalash"], 101, RoomStatus.TOZALASH_KERAK)
    assert controller.service.rooms[101].status == RoomStatus.TOZALASH_KERAK


def test_tc44_request_without_valid_token_rejected(app, guest):
    """TC-44: tokensiz yoki soxta token bilan hech qanday amal bajarilmaydi."""
    controller, _ = app
    with pytest.raises(AuthenticationError):
        controller.create_booking("soxta-token", guest, 101, d(1), d(3))
    assert controller.service.repo.all() == []


def test_tc45_accountant_sees_report_but_cannot_book(app, guest):
    """TC-45: buxgalter hisobotni ko'radi, lekin bron yarata olmaydi."""
    controller, tokens = app
    controller.create_booking(tokens["admin"], guest, 101, d(1), d(3))
    assert "Ali Valiyev" in controller.report(tokens["buxgalter"], "txt")
    with pytest.raises(PermissionDenied):
        controller.create_booking(tokens["buxgalter"], guest, 102, d(1), d(3))


def test_tc46_audit_log_records_actions_and_denials(app, guest):
    """TC-46: muvaffaqiyatli va rad etilgan amallar jurnalga yoziladi (hisobdorlik)."""
    controller, tokens = app
    controller.create_booking(tokens["admin"], guest, 101, d(1), d(3))
    with pytest.raises(PermissionDenied):
        controller.cancel_booking(tokens["tozalash"], 1, "ruxsatsiz")
    entries = controller.audit_entries(tokens["admin"])
    assert any("admin@hotel.uz" in e and "booking.create #1" in e and "bajarildi" in e for e in entries)
    assert any("tozalash@hotel.uz" in e and "RAD ETILDI" in e for e in entries)
    with pytest.raises(PermissionDenied):
        controller.audit_entries(tokens["tozalash"])
