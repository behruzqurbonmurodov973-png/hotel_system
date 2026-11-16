import json
import time
from datetime import date

import pytest

from hotel.aggregator import (AggregatorAdapterV1, AggregatorAdapterV2, AggregatorGateway,
                              ClientV2, LegacyClientV1)
from hotel.booking_service import BookingService
from hotel.errors import AggregatorTimeout, BookingConflictError, InvalidDatesError
from hotel.models import Booking, BookingStatus, Guest, Room, RoomStatus
from hotel.observers import CleaningObserver, GuestEmailObserver, ReceptionObserver
from hotel.pricing import SeasonalPricing, WeekendPricing
from hotel.repository import BookingRepository
from hotel.reports import get_creator

from conftest import d


def test_tc01_search_excludes_booked_room(service, guest):
    """TC-01: bo'sh xonalarni sana bo'yicha qidirish."""
    assert len(service.search_rooms(d(1), d(3))) == 3
    service.create_booking(guest, 101, d(1), d(3))
    assert [r.room_no for r in service.search_rooms(d(1), d(3))] == [102, 201]


def test_tc02_invalid_dates_rejected(service, guest):
    """TC-02: ketish sanasi kelishdan oldin yoki teng bo'lsa xato beriladi."""
    with pytest.raises(InvalidDatesError):
        service.search_rooms(d(5), d(5))
    with pytest.raises(InvalidDatesError):
        service.create_booking(guest, 101, d(5), d(3))


def test_tc03_conflict_detected(service, guest):
    """TC-03: band xonani ikkinchi marta bron qilib bo'lmaydi (FR-05)."""
    service.create_booking(guest, 101, d(1), d(5))
    with pytest.raises(BookingConflictError):
        service.create_booking(guest, 101, d(3), d(7))


def test_tc04_back_to_back_allowed(service, guest):
    """TC-04: bir mehmon ketgan kuni boshqasi kelishi mumkin."""
    service.create_booking(guest, 101, d(1), d(3))
    second = service.create_booking(guest, 101, d(3), d(5))
    assert second.status == BookingStatus.TASDIQLANGAN


def test_tc05_cancelled_booking_frees_room(service, guest):
    """TC-05: bekor qilingan bron xonani bo'shatadi."""
    first = service.create_booking(guest, 101, d(1), d(5))
    service.cancel_booking(first.booking_id, "mehmon rad etdi")
    again = service.create_booking(guest, 101, d(2), d(4))
    assert again.status == BookingStatus.TASDIQLANGAN


def test_tc06_observer_creates_cleaning_task(rooms):
    """TC-06: xona «tozalash kerak» bo'lsa, tozalash vazifasi yaratiladi."""
    room, cleaning, reception = rooms[0], CleaningObserver(), ReceptionObserver()
    room.attach(cleaning)
    room.attach(reception)
    room.set_status(RoomStatus.TOZALASH_KERAK)
    assert [t.room_no for t in cleaning.tasks] == [101]
    assert "tayyor -> tozalash kerak" in reception.messages[0]


def test_tc07_observer_notifies_waiting_guest(rooms):
    """TC-07: xona tayyor bo'lganda kutayotgan mehmon xabar oladi."""
    room, mail = rooms[0], GuestEmailObserver("aziz@mail.uz")
    room.attach(mail)
    room.set_status(RoomStatus.TOZALASH_KERAK)
    assert mail.messages == []
    room.set_status(RoomStatus.TAYYOR)
    assert mail.messages == ["Email aziz@mail.uz: 101-xona tayyor"]


def test_tc08_adapter_v1_parses_xml(rooms):
    """TC-08: eski (XML) agregator xabari ichki Booking'ga aylanadi."""
    adapter = AggregatorAdapterV1(LegacyClientV1(), {r.room_no: r for r in rooms})
    xml = ("<booking><id>EXT-1001</id><guest>Vali Aliyev</guest><room>102</room>"
           "<checkin>2026-12-10</checkin><checkout>2026-12-12</checkout></booking>")
    booking = adapter.receive_booking(xml)
    assert (booking.external_id, booking.room.room_no, booking.check_out) == \
        ("EXT-1001", 102, date(2026, 12, 12))


def test_tc09_adapter_v2_and_duplicate_message(rooms):
    """TC-09: JSON xabar qabul qilinadi, takroriy xabar ikkinchi bron yaratmaydi (FR-16)."""
    adapter = AggregatorAdapterV2(ClientV2(), {r.room_no: r for r in rooms})
    service = BookingService(rooms, BookingRepository(), gateway=adapter)
    msg = json.dumps({"booking_id": "EXT-2002", "guest": {"name": "Nodira"},
                      "room": 201, "dates": {"from": "2026-12-20", "to": "2026-12-23"}})
    first = service.accept_external(msg)
    second = service.accept_external(msg)
    assert first is second and len(service.repo._bookings) == 1
    with pytest.raises(BookingConflictError):
        service.accept_external(json.dumps({"booking_id": "EXT-3003", "guest": {"name": "X"},
                                            "room": 201, "dates": {"from": "2026-12-21", "to": "2026-12-22"}}))


def test_tc10_timeout_marks_under_review(rooms, guest):
    """TC-10: agregator javob bermasa, bron «tekshirilmoqda» bo'ladi va jurnalga yoziladi."""
    adapter = AggregatorAdapterV1(LegacyClientV1(slow=True), {r.room_no: r for r in rooms})
    service = BookingService(rooms, BookingRepository(), gateway=adapter)
    booking = service.create_booking(guest, 101, d(1), d(3))
    assert booking.status == BookingStatus.TEKSHIRILMOQDA
    assert service.log.entries and "timeout" in service.log.entries[0]


def test_tc11_factory_method_reports():
    """TC-11: hisobot turi bo'yicha to'g'ri mahsulot yaratiladi; noma'lum tur xato beradi."""
    rows = [{"id": 1, "xona": 101}, {"id": 2, "xona": 102}]
    assert get_creator("csv").generate(rows) == "id,xona\n1,101\n2,102\n"
    assert get_creator("html").generate(rows).startswith("<table><tr><th>id</th>")
    assert get_creator("txt").generate(rows) == "1 | 101\n2 | 102"
    assert get_creator("csv").generate([]) == "" and get_creator("html").generate([]) == "<table></table>"
    with pytest.raises(ValueError):
        get_creator("pdf")


def test_tc12_strategy_pricing():
    """TC-12: tarif strategiyasi narxni to'g'ri hisoblaydi."""
    fri, mon = date(2026, 12, 4), date(2026, 12, 7)
    assert WeekendPricing().price(300000, fri, mon) == 360000 * 2 + 300000
    assert SeasonalPricing(150).price(300000, fri, mon) == 1350000


def test_tc13_new_gateway_needs_no_service_change(rooms, guest):
    """TC-13: yangi adapter (V3) qo'shilganda BookingService o'zgarmaydi."""
    class AdapterV3(AggregatorGateway):
        def __init__(self):
            self.pushed = []

        def push_availability(self, room_no, check_in, check_out):
            self.pushed.append(room_no)
            return True

        def receive_booking(self, message):
            raise NotImplementedError

    v3 = AdapterV3()
    booking = BookingService(rooms, BookingRepository(), gateway=v3).create_booking(guest, 101, d(1), d(2))
    assert v3.pushed == [101] and booking.status == BookingStatus.TASDIQLANGAN


def test_tc14_search_performance():
    """TC-14: 40 xona va 1000 bron bilan qidiruv ≤ 0.1 soniya (NFR-01)."""
    rooms = [Room(100 + i, "Standart", 2, 300000) for i in range(40)]
    repo = BookingRepository()
    guest = Guest(1, "Test")
    for i in range(1000):
        start = date.fromordinal(date(2026, 1, 1).toordinal() + i % 300)
        repo.save(Booking(i + 1, guest, rooms[i % 40], start, date.fromordinal(start.toordinal() + 2)))
    service = BookingService(rooms, repo)
    t0 = time.perf_counter()
    service.search_rooms(date(2026, 6, 1), date(2026, 6, 4))
    assert time.perf_counter() - t0 <= 0.1
