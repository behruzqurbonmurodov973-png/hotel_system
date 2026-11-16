"""REFAKTORINGDAN OLDIN: tarif turi if/elif orqali tanlanadi."""
from datetime import date, timedelta


def calculate_price(base_price: int, check_in: date, check_out: date, tariff: str) -> int:
    nights = (check_out - check_in).days
    if tariff == "standart":
        return base_price * nights
    elif tariff == "hafta_oxiri":
        total = 0
        day = check_in
        while day < check_out:
            if day.weekday() in (4, 5):
                total += base_price * 12 // 10
            else:
                total += base_price
            day += timedelta(days=1)
        return total
    elif tariff == "mavsum":
        return base_price * nights * 150 // 100
    else:
        raise ValueError("Noma'lum tarif")
