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
