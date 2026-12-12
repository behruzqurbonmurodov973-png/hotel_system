"""4-topshiriq: xavfsizlik modulini tekshirish (TC-32...)."""
import pytest

from hotel.errors import WeakPasswordError
from hotel.security import PasswordHasher, validate_password


def test_tc32_password_is_hashed_with_bcrypt():
    """TC-32 (XT-01): parol ochiq ko'rinishda saqlanmaydi, bcrypt xeshi hosil bo'ladi."""
    hasher = PasswordHasher(rounds=4)
    hashed = hasher.hash("Qw7kL9pAbc")
    assert hashed.startswith("$2b$") and "Qw7kL9pAbc" not in hashed
    assert hasher.verify("Qw7kL9pAbc", hashed)
    assert not hasher.verify("Qw7kL9pAbd", hashed)


def test_tc33_same_password_gives_different_hashes():
    """TC-33: bir xil parol uchun tuz tufayli xeshlar har xil."""
    hasher = PasswordHasher(rounds=4)
    assert hasher.hash("Qw7kL9pAbc") != hasher.hash("Qw7kL9pAbc")


@pytest.mark.parametrize("password", [
    "Qw7kL9",            # qisqa
    "qw7kl9pabcd",       # bosh harf yo'q
    "QW7KL9PABCD",       # kichik harf yo'q
    "QwertyuiopAs",      # raqam yo'q
    "Aa1" + "x" * 80,    # juda uzun
])
def test_tc34_weak_passwords_rejected(password):
    """TC-34: parol siyosatiga mos kelmagan parollar rad etiladi."""
    with pytest.raises(WeakPasswordError):
        validate_password(password)


def test_tc35_strong_password_accepted():
    """TC-35: siyosatga mos parol qabul qilinadi."""
    validate_password("Qw7kL9pAbc")


# ---- Autentifikatsiya va bloklash (XT-02) ----
from datetime import datetime, timedelta  # noqa: E402

from hotel.errors import AccountLockedError, AuthenticationError  # noqa: E402
from hotel.security import AuthService, Role  # noqa: E402


class FakeClock:
    def __init__(self):
        self.now = datetime(2026, 12, 12, 9, 0, 0)

    def __call__(self):
        return self.now


@pytest.fixture
def auth():
    clock = FakeClock()
    service = AuthService(PasswordHasher(rounds=4), clock)
    service.register("admin@hotel.uz", "Qw7kL9pAbc", Role.ADMINISTRATOR)
    return service, clock


def test_tc36_login_success_returns_token(auth):
    """TC-36: to'g'ri login va parol sessiya tokenini beradi."""
    service, _ = auth
    token = service.login("admin@hotel.uz", "Qw7kL9pAbc")
    assert len(token) >= 32 and service.user_for(token).role == Role.ADMINISTRATOR


def test_tc37_unknown_login_and_wrong_password_same_message(auth):
    """TC-37: mavjud bo'lmagan login va noto'g'ri parol bir xil xabar beradi (foydalanuvchini aniqlab bo'lmaydi)."""
    service, _ = auth
    with pytest.raises(AuthenticationError) as e1:
        service.login("yoq@hotel.uz", "Qw7kL9pAbc")
    with pytest.raises(AuthenticationError) as e2:
        service.login("admin@hotel.uz", "noto'g'ri-parol")
    assert str(e1.value) == str(e2.value)


def test_tc38_account_locked_after_five_failures(auth):
    """TC-38 (XT-02): 5 marta noto'g'ri kirishdan keyin to'g'ri parol ham 15 daqiqa qabul qilinmaydi."""
    service, clock = auth
    for _ in range(5):
        with pytest.raises(AuthenticationError):
            service.login("admin@hotel.uz", "xato-parol")
    with pytest.raises(AccountLockedError):
        service.login("admin@hotel.uz", "Qw7kL9pAbc")
    clock.now += timedelta(minutes=14, seconds=59)
    with pytest.raises(AccountLockedError):
        service.login("admin@hotel.uz", "Qw7kL9pAbc")
    clock.now += timedelta(seconds=2)
    assert service.login("admin@hotel.uz", "Qw7kL9pAbc")


def test_tc39_four_failures_do_not_lock_and_success_resets_counter(auth):
    """TC-39: 4 ta xato bloklamaydi; muvaffaqiyatli kirish hisoblagichni nolga tushiradi."""
    service, _ = auth
    for _ in range(4):
        with pytest.raises(AuthenticationError):
            service.login("admin@hotel.uz", "xato-parol")
    assert service.login("admin@hotel.uz", "Qw7kL9pAbc")
    for _ in range(4):
        with pytest.raises(AuthenticationError):
            service.login("admin@hotel.uz", "xato-parol")
    assert service.login("admin@hotel.uz", "Qw7kL9pAbc")


def test_tc40_invalid_token_and_logout(auth):
    """TC-40: noto'g'ri token va chiqib ketgandan keyingi token yaroqsiz."""
    service, _ = auth
    with pytest.raises(AuthenticationError):
        service.user_for("soxta-token")
    token = service.login("admin@hotel.uz", "Qw7kL9pAbc")
    service.logout(token)
    with pytest.raises(AuthenticationError):
        service.user_for(token)
