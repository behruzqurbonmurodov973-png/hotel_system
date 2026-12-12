"""Xavfsizlik demosi: bcrypt xesh, 5 marta xatoda bloklash, RBAC va harakatlar jurnali."""
from datetime import datetime, timedelta

from hotel.booking_service import BookingService
from hotel.controller import BookingController
from hotel.errors import HotelError
from hotel.models import Guest, Room
from hotel.repository import BookingRepository
from hotel.security import AuthService, PasswordHasher, Role

now = [datetime(2026, 12, 12, 9, 0, 0)]
auth = AuthService(PasswordHasher(rounds=12), clock=lambda: now[0])
user = auth.register("admin@hotel.uz", "Qw7kL9pAbc", Role.ADMINISTRATOR)
auth.register("tozalash@hotel.uz", "Qw7kL9pAbc", Role.TOZALASH)
print("Bazada saqlanadigan qiymat:", user.password_hash)
print("Parol ochiq saqlanmaydi:", "Qw7kL9pAbc" not in user.password_hash)

print("\n--- 5 marta noto'g'ri kirish ---")
for i in range(1, 7):
    try:
        auth.login("admin@hotel.uz", "xato-parol" if i < 6 else "Qw7kL9pAbc")
    except HotelError as exc:
        print(f"{i}-urinish: {type(exc).__name__}: {exc}")
now[0] += timedelta(minutes=15, seconds=1)
print("15 daqiqadan keyin to'g'ri parol bilan kirish:", bool(auth.login("admin@hotel.uz", "Qw7kL9pAbc")))

print("\n--- RBAC va jurnal ---")
controller = BookingController(BookingService([Room(101, "Standart", 2, 300000)], BookingRepository()), auth)
admin = auth.login("admin@hotel.uz", "Qw7kL9pAbc")
cleaner = auth.login("tozalash@hotel.uz", "Qw7kL9pAbc")
booking = controller.create_booking(admin, Guest(1, "Ali Valiyev"), 101, datetime(2026, 12, 20).date(),
                                    datetime(2026, 12, 22).date())
try:
    controller.cancel_booking(cleaner, booking.booking_id, "ruxsatsiz urinish")
except HotelError as exc:
    print(f"{type(exc).__name__}: {exc}")
for line in controller.audit_entries(admin):
    print(line)
