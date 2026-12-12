"""4-topshiriq: agregatordan kelgan tashqi xabarlarni tekshirish (TC-20, TC-20b)."""
import json

import pytest

from hotel.aggregator import AggregatorAdapterV1, AggregatorAdapterV2, ClientV2, LegacyClientV1
from hotel.booking_service import BookingService
from hotel.errors import HotelError
from hotel.repository import BookingRepository


@pytest.mark.parametrize("message", [
    "<booking><id>E1</id></booking>",
    "<booking",
    '<!DOCTYPE b [<!ENTITY a "x">]><booking><id>E1</id><guest>&a;</guest><room>101</room>'
    "<checkin>2026-12-10</checkin><checkout>2026-12-12</checkout></booking>",
    "<booking><id>E1</id><guest>Vali</guest><room>101</room>"
    "<checkin>2026-12-12</checkin><checkout>2026-12-10</checkout></booking>",
])
def test_tc20_bad_xml_message(rooms, message):
    """TC-20: noto'g'ri yoki xavfli XML xabar boshqariladigan xato bilan rad etiladi."""
    adapter = AggregatorAdapterV1(LegacyClientV1(), {r.room_no: r for r in rooms})
    service = BookingService(rooms, BookingRepository(), gateway=adapter)
    with pytest.raises(HotelError):
        service.accept_external(message)
    assert service.repo.all() == []


@pytest.mark.parametrize("message", [
    "{",
    json.dumps({"booking_id": "E2"}),
    json.dumps({"booking_id": "E2", "guest": {"name": "X"}, "room": 777,
                "dates": {"from": "2026-12-20", "to": "2026-12-23"}}),
    json.dumps({"booking_id": "E2", "guest": {"name": " "}, "room": 101,
                "dates": {"from": "2026-12-20", "to": "2026-12-23"}}),
])
def test_tc20b_bad_json_message(rooms, message):
    """TC-20b: noto'g'ri JSON xabar (yo'q maydon, mavjud bo'lmagan xona) rad etiladi."""
    adapter = AggregatorAdapterV2(ClientV2(), {r.room_no: r for r in rooms})
    service = BookingService(rooms, BookingRepository(), gateway=adapter)
    with pytest.raises(HotelError):
        service.accept_external(message)
    assert service.repo.all() == []
