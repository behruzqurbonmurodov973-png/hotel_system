import os
import sys
from datetime import date

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from hotel.booking_service import BookingService  # noqa: E402
from hotel.models import Guest, Room  # noqa: E402
from hotel.repository import BookingRepository  # noqa: E402


def d(day: int, month: int = 12) -> date:
    return date(2026, month, day)


@pytest.fixture
def rooms():
    return [Room(101, "Standart", 2, 300000), Room(102, "Standart", 2, 300000),
            Room(201, "Lyuks", 3, 600000)]


@pytest.fixture
def service(rooms):
    return BookingService(rooms, BookingRepository())


@pytest.fixture
def guest():
    return Guest(1, "Ali Valiyev", "+998901234567", "ali@mail.uz")
