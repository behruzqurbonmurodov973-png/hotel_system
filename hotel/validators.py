"""Kiritish ma'lumotlarini tekshirish (XT-04, XT-05: xavfsiz kiritish)."""
from datetime import date

from .errors import InvalidDatesError

MAX_NIGHTS = 30


def validate_stay_length(check_in: date, check_out: date) -> None:
    """Bir bronda yashash muddati MAX_NIGHTS kechadan oshmasligi kerak.

    Cheklov bo'lmasa, juda uzoq sanalar narx hisoblash siklini (har kun uchun)
    haddan tashqari uzoq ishlatib, tizimni to'xtatib qo'yishi mumkin.
    """
    nights = (check_out - check_in).days
    if nights > MAX_NIGHTS:
        raise InvalidDatesError(f"Bir bronda eng ko'pi bilan {MAX_NIGHTS} kecha bo'lishi mumkin")
