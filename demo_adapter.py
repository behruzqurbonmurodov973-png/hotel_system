import json
from datetime import date

from hotel.aggregator import AggregatorAdapterV1, AggregatorAdapterV2, ClientV2, LegacyClientV1
from hotel.booking_service import BookingService
from hotel.models import Guest, Room
from hotel.repository import BookingRepository

rooms = [Room(101, "Standart", 2, 300000), Room(102, "Standart", 2, 300000), Room(201, "Lyuks", 3, 600000)]
by_no = {r.room_no: r for r in rooms}

xml = ("<booking><id>EXT-1001</id><guest>Vali Aliyev</guest><room>102</room>"
       "<checkin>2026-12-10</checkin><checkout>2026-12-12</checkout></booking>")
js = json.dumps({"booking_id": "EXT-2002", "guest": {"name": "Nodira Karimova"},
                 "room": 201, "dates": {"from": "2026-12-20", "to": "2026-12-23"}})

for name, adapter, msg in (("V1 (XML)", AggregatorAdapterV1(LegacyClientV1(), by_no), xml),
                           ("V2 (JSON)", AggregatorAdapterV2(ClientV2(), by_no), js)):
    service = BookingService(rooms, BookingRepository(), gateway=adapter)
    b = service.accept_external(msg)
    print(f"{name}: {b.external_id} | {b.guest.full_name} | xona {b.room.room_no} | "
          f"{b.check_in} -> {b.check_out} | {b.status.value}")

slow = AggregatorAdapterV2(ClientV2(slow=True), by_no)
service = BookingService(rooms, BookingRepository(), gateway=slow)
b = service.create_booking(Guest(1, "Ali Valiyev"), 101, date(2026, 12, 1), date(2026, 12, 3))
print("Timeout holatida bron:", b.status.value, "| jurnal:", service.log.entries)
