"""Xavfsizlik moduli: parolni xeshlash va parol siyosati (XT-01, NFR-07)."""
import re
import secrets
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Callable, Dict, Optional

import bcrypt

from .errors import AccountLockedError, AuthenticationError, PermissionDenied, WeakPasswordError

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


class Role(Enum):
    ADMINISTRATOR = "administrator"
    TOZALASH = "tozalash"
    BUXGALTER = "buxgalter"
    RAHBAR = "rahbar"


@dataclass
class User:
    login: str
    password_hash: str
    role: Role
    failed_attempts: int = 0
    locked_until: Optional[datetime] = None


class AuthService:
    """Autentifikatsiya: parol tekshiruvi, 5 marta xatoda 15 daqiqalik blok (XT-02), sessiya tokeni."""

    MAX_ATTEMPTS = 5
    LOCK_MINUTES = 15
    GENERIC_ERROR = "Login yoki parol noto'g'ri"

    def __init__(self, hasher: Optional[PasswordHasher] = None,
                 clock: Callable[[], datetime] = datetime.now):
        self.hasher = hasher or PasswordHasher()
        self.clock = clock
        self._users: Dict[str, User] = {}
        self._sessions: Dict[str, str] = {}
        # Mavjud bo'lmagan login uchun ham xesh tekshiriladi: javob vaqti bir xil bo'lishi uchun
        self._dummy_hash = self.hasher.hash("Dummy-parol-0")

    def register(self, login: str, password: str, role: Role) -> User:
        validate_password(password)
        user = User(login, self.hasher.hash(password), role)
        self._users[login] = user
        return user

    def login(self, login: str, password: str) -> str:
        user = self._users.get(login)
        if user is None:
            self.hasher.verify(password, self._dummy_hash)
            raise AuthenticationError(self.GENERIC_ERROR)
        now = self.clock()
        if user.locked_until is not None and now < user.locked_until:
            raise AccountLockedError(f"Hisob {self.LOCK_MINUTES} daqiqaga bloklangan")
        if not self.hasher.verify(password, user.password_hash):
            user.failed_attempts += 1
            if user.failed_attempts >= self.MAX_ATTEMPTS:
                user.locked_until = now + timedelta(minutes=self.LOCK_MINUTES)
                user.failed_attempts = 0
            raise AuthenticationError(self.GENERIC_ERROR)
        user.failed_attempts = 0
        user.locked_until = None
        token = secrets.token_urlsafe(32)
        self._sessions[token] = login
        return token

    def user_for(self, token: str) -> User:
        login = self._sessions.get(token)
        if login is None:
            raise AuthenticationError("Sessiya yaroqsiz yoki tugagan")
        return self._users[login]

    def logout(self, token: str) -> None:
        self._sessions.pop(token, None)


# ---- Rollar asosida kirishni boshqarish (RBAC, FR-18, NFR-08) ----
PERMISSIONS = {
    Role.ADMINISTRATOR: {"booking.search", "booking.create", "booking.cancel", "room.set_status",
                         "report.view", "audit.view"},
    Role.TOZALASH: {"room.set_status"},
    Role.BUXGALTER: {"report.view"},
    Role.RAHBAR: {"report.view"},
}


def has_permission(user: User, permission: str) -> bool:
    return permission in PERMISSIONS.get(user.role, set())


def require_permission(user: User, permission: str) -> None:
    if not has_permission(user, permission):
        raise PermissionDenied(f"{user.role.value} roli uchun '{permission}' amali taqiqlangan")


@dataclass
class AuditLog:
    """Harakatlar jurnali: kim, nima qildi va natijasi qanday (Repudiation tahdidiga qarshi)."""

    entries: list = field(default_factory=list)

    def record(self, when: datetime, login: str, action: str, outcome: str) -> None:
        self.entries.append(f"{when:%Y-%m-%d %H:%M:%S} | {login} | {action} | {outcome}")
