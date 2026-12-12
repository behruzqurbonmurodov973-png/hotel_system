"""4-topshiriq: kiritish ma'lumotlarini tekshirish bo'yicha testlar (TC-16..TC-19)."""
from datetime import date

import pytest

from hotel.errors import BookingNotFoundError, HotelError, RoomNotFoundError, ValidationError

from conftest import d


def test_tc16_unknown_room_is_controlled_error(service, guest):
    """TC-16: mavjud bo'lmagan xona raqami boshqariladigan xato beradi (KeyError emas)."""
    with pytest.raises(RoomNotFoundError):
        service.create_booking(guest, 999, d(1), d(3))


def test_tc17_cancel_unknown_booking(service):
    """TC-17: mavjud bo'lmagan bronni bekor qilish boshqariladigan xato beradi."""
    with pytest.raises(BookingNotFoundError):
        service.cancel_booking(12345, "sabab")


def test_tc18_max_stay_limit(service, guest):
    """TC-18: 100 yillik bron rad etiladi (xizmatni to'xtatish hujumining oldini olish)."""
    with pytest.raises(HotelError):
        service.create_booking(guest, 101, date(2026, 1, 1), date(2126, 1, 1))
    with pytest.raises(HotelError):
        service.search_rooms(date(2026, 1, 1), date(2126, 1, 1))


@pytest.mark.parametrize("full_name, phone, email", [
    ("", "+998901234567", "ali@mail.uz"),
    ("A", "+998901234567", "ali@mail.uz"),
    ("Ali", "tel-emas", "ali@mail.uz"),
    ("Ali", "+998901234567", "mail-emas"),
    ("X" * 101, "", ""),
])
def test_tc19_guest_data_validated(service, full_name, phone, email):
    """TC-19: noto'g'ri ism, telefon yoki e-pochta bilan bron yaratib bo'lmaydi."""
    from hotel.models import Guest
    with pytest.raises(ValidationError):
        service.create_booking(Guest(1, full_name, phone, email), 101, d(1), d(2))


def test_tc19b_valid_guest_without_contacts_accepted(service):
    """TC-19b: aloqa ma'lumoti ixtiyoriy; to'g'ri ism bilan bron qabul qilinadi."""
    from hotel.models import Guest
    assert service.create_booking(Guest(2, "Nodira Karimova"), 102, d(1), d(2)).booking_id == 1
