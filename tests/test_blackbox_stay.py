"""Qora quti testi: «yashash muddati (kechalar soni)» maydoni, to'g'ri oraliq 1–30 kecha.

Ekvivalent sinflar: A) < 1 kecha (noto'g'ri), B) 1..30 kecha (to'g'ri), C) > 30 kecha (noto'g'ri).
Chegaraviy qiymatlar: 0, 1, 2, 29, 30, 31.
"""
from datetime import timedelta

import pytest

from hotel.errors import InvalidDatesError
from hotel.models import BookingStatus

from conftest import d

CASES = [
    pytest.param(-1, False, id="TC-22-minus-1-kecha-A"),
    pytest.param(0, False, id="TC-23-0-kecha-chegara"),
    pytest.param(1, True, id="TC-24-1-kecha-chegara-min"),
    pytest.param(2, True, id="TC-25-2-kecha"),
    pytest.param(15, True, id="TC-26-15-kecha-B"),
    pytest.param(29, True, id="TC-27-29-kecha"),
    pytest.param(30, True, id="TC-28-30-kecha-chegara-max"),
    pytest.param(31, False, id="TC-29-31-kecha-chegara"),
    pytest.param(365, False, id="TC-30-365-kecha-C"),
]


@pytest.mark.parametrize("nights, accepted", CASES)
def test_stay_length_boundaries(service, guest, nights, accepted):
    check_in = d(1)
    check_out = check_in + timedelta(days=nights)
    if accepted:
        booking = service.create_booking(guest, 101, check_in, check_out)
        assert booking.status == BookingStatus.TASDIQLANGAN
    else:
        with pytest.raises(InvalidDatesError):
            service.create_booking(guest, 101, check_in, check_out)
