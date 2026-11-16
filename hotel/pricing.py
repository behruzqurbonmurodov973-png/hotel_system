"""Strategy patterni: tarif bo'yicha narxni hisoblash."""
from abc import ABC, abstractmethod
from datetime import date, timedelta


class PricingStrategy(ABC):
    @abstractmethod
    def price(self, base_price: int, check_in: date, check_out: date) -> int:
        """Butun yashash uchun umumiy narx (so'm)."""


class StandardPricing(PricingStrategy):
    def price(self, base_price, check_in, check_out):
        return base_price * (check_out - check_in).days


class WeekendPricing(PricingStrategy):
    """Juma va shanba kechalari 20% qimmat."""

    def price(self, base_price, check_in, check_out):
        total = 0
        day = check_in
        while day < check_out:
            total += base_price * 12 // 10 if day.weekday() in (4, 5) else base_price
            day += timedelta(days=1)
        return total


class SeasonalPricing(PricingStrategy):
    """Mavsumiy koeffitsiyent (foizda, masalan 150 = 1,5 baravar)."""

    def __init__(self, percent: int):
        self.percent = percent

    def price(self, base_price, check_in, check_out):
        return base_price * (check_out - check_in).days * self.percent // 100
