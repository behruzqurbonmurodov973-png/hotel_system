"""Xavfsizlik moduli: parolni xeshlash va parol siyosati (XT-01, NFR-07)."""
import re

import bcrypt

from .errors import WeakPasswordError

MIN_PASSWORD_LEN = 10
MAX_PASSWORD_BYTES = 72  # bcrypt cheklovi


def validate_password(password: str) -> None:
    """Parol siyosati: kamida 10 belgi, bosh va kichik harf, raqam; bcrypt uchun <= 72 bayt."""
    if len(password) < MIN_PASSWORD_LEN:
        raise WeakPasswordError(f"Parol kamida {MIN_PASSWORD_LEN} belgidan iborat bo'lishi kerak")
    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        raise WeakPasswordError("Parol juda uzun (72 baytdan oshmasligi kerak)")
    if not re.search(r"[A-Z]", password):
        raise WeakPasswordError("Parolda kamida bitta bosh harf bo'lishi kerak")
    if not re.search(r"[a-z]", password):
        raise WeakPasswordError("Parolda kamida bitta kichik harf bo'lishi kerak")
    if not re.search(r"\d", password):
        raise WeakPasswordError("Parolda kamida bitta raqam bo'lishi kerak")


class PasswordHasher:
    """Parolni bcrypt bilan xeshlaydi; har bir parol uchun tasodifiy tuz (salt) ishlatiladi."""

    def __init__(self, rounds: int = 12):
        self.rounds = rounds

    def hash(self, password: str) -> str:
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(self.rounds)).decode("ascii")

    @staticmethod
    def verify(password: str, hashed: str) -> bool:
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("ascii"))
