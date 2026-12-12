"""4-topshiriq: kiritish ma'lumotlarini tekshirish bo'yicha testlar (TC-16..TC-19)."""
from datetime import date

import pytest

from hotel.errors import BookingNotFoundError, HotelError, RoomNotFoundError

from conftest import d


def test_tc16_unknown_room_is_controlled_error(service, guest):
    """TC-16: mavjud bo'lmagan xona raqami boshqariladigan xato beradi (KeyError emas)."""
    with pytest.raises(RoomNotFoundError):
        service.create_booking(guest, 999, d(1), d(3))


def test_tc17_cancel_unknown_booking(service):
    """TC-17: mavjud bo'lmagan bronni bekor qilish boshqariladigan xato beradi."""
    with pytest.raises(BookingNotFoundError):
        service.cancel_booking(12345, "sabab")
