class HotelError(Exception):
    """Tizimdagi barcha xatolarning asosiy sinfi."""


class InvalidDatesError(HotelError):
    """Ketish sanasi kelish sanasidan keyin emas."""


class BookingConflictError(HotelError):
    """Xona tanlangan sanalarda band."""


class AggregatorTimeout(HotelError):
    """Agregator belgilangan vaqtda javob bermadi."""
