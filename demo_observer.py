from hotel.models import Room, RoomStatus
from hotel.observers import CleaningObserver, GuestEmailObserver, ReceptionObserver

room = Room(101, "Standart", 2, 300000)
cleaning, reception, mail = CleaningObserver(), ReceptionObserver(), GuestEmailObserver("aziz@mail.uz")
for observer in (cleaning, reception, mail):
    room.attach(observer)

room.set_status(RoomStatus.BAND)
room.set_status(RoomStatus.TOZALASH_KERAK)
room.set_status(RoomStatus.TAYYOR)

for observer in (reception, cleaning, mail):
    for line in observer.messages:
        print(line)
