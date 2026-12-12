class HotelError(Exception):
    """Tizimdagi barcha xatolarning asosiy sinfi."""


class InvalidDatesError(HotelError):
    """Ketish sanasi kelish sanasidan keyin emas."""


class BookingConflictError(HotelError):
    """Xona tanlangan sanalarda band."""


class AggregatorTimeout(HotelError):
    """Agregator belgilangan vaqtda javob bermadi."""


class RoomNotFoundError(HotelError):
    """Berilgan raqamli xona mavjud emas."""


class BookingNotFoundError(HotelError):
    """Berilgan ID bilan bron topilmadi."""


class ValidationError(HotelError):
    """Kiritilgan ma'lumot (mehmon ismi, telefon, e-pochta) noto'g'ri."""
