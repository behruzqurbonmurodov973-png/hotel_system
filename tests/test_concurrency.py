"""4-topshiriq: bir vaqtdagi so'rovlarda dublikat bron bo'lmasligi (TC-21, FR-05)."""
import threading
import time

from hotel.booking_service import BookingService
from hotel.errors import HotelError
from hotel.models import BookingStatus
from hotel.repository import BookingRepository

from conftest import d


class SlowRepository(BookingRepository):
    """Tekshiruv va saqlash orasida kechikish hosil qiladi (poyga holatini ko'rsatish uchun)."""

    def find_overlapping(self, room_no, check_in, check_out):
        result = super().find_overlapping(room_no, check_in, check_out)
        time.sleep(0.05)
        return result


def test_tc21_concurrent_booking_no_double_booking(rooms, guest):
    """TC-21: ikki oqim bir vaqtda bitta xonani bron qilsa, faqat bittasi o'tadi."""
    service = BookingService(rooms, SlowRepository())
    outcomes = []

    def worker():
        try:
            outcomes.append(service.create_booking(guest, 101, d(1), d(3)))
        except HotelError as exc:
            outcomes.append(exc)

    threads = [threading.Thread(target=worker) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    confirmed = [b for b in service.repo.all() if b.status == BookingStatus.TASDIQLANGAN]
    assert len(confirmed) == 1
    assert sum(isinstance(o, HotelError) for o in outcomes) == 4
