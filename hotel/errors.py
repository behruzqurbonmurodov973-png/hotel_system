class HotelError(Exception):
    """Tizimdagi barcha xatolarning asosiy sinfi."""


class InvalidDatesError(HotelError):
    """Ketish sanasi kelish sanasidan keyin emas."""


class InvalidMessageError(HotelError):
    """Agregatordan kelgan xabar noto'g'ri yoki xavfli."""


class WeakPasswordError(HotelError):
    """Parol xavfsizlik siyosatiga mos kelmaydi."""


class AuthenticationError(HotelError):
    """Login yoki parol noto'g'ri."""


class AccountLockedError(AuthenticationError):
    """Ko'p marta noto'g'ri urinish tufayli hisob vaqtincha bloklangan."""


class PermissionDenied(HotelError):
    """Foydalanuvchining bu amalni bajarishga huquqi yo'q."""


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
