"""Kiritish ma'lumotlarini tekshirish (XT-04, XT-05: xavfsiz kiritish)."""
import re
from datetime import date

from .errors import InvalidDatesError, ValidationError
from .models import Guest

MAX_NIGHTS = 30


def validate_stay_length(check_in: date, check_out: date) -> None:
    """Bir bronda yashash muddati MAX_NIGHTS kechadan oshmasligi kerak.

    Cheklov bo'lmasa, juda uzoq sanalar narx hisoblash siklini (har kun uchun)
    haddan tashqari uzoq ishlatib, tizimni to'xtatib qo'yishi mumkin.
    """
    nights = (check_out - check_in).days
    if nights > MAX_NIGHTS:
        raise InvalidDatesError(f"Bir bronda eng ko'pi bilan {MAX_NIGHTS} kecha bo'lishi mumkin")


_PHONE_RE = re.compile(r"^\+?\d{9,15}$")
_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$")


def validate_guest(guest: Guest) -> None:
    """Mehmon ismi majburiy; telefon va e-pochta ko'rsatilgan bo'lsa, formati to'g'ri bo'lishi kerak."""
    name = guest.full_name.strip()
    if not 2 <= len(name) <= 100:
        raise ValidationError("Ism-familiya 2 dan 100 gacha belgidan iborat bo'lishi kerak")
    if guest.phone and not _PHONE_RE.match(guest.phone):
        raise ValidationError("Telefon raqami noto'g'ri formatda")
    if guest.email and not _EMAIL_RE.match(guest.email):
        raise ValidationError("E-pochta manzili noto'g'ri formatda")
