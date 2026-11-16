from datetime import date

from hotel.pricing import SeasonalPricing, StandardPricing, WeekendPricing
from refactoring.pricing_before import calculate_price

ci, co, base = date(2026, 12, 4), date(2026, 12, 7), 300000
print("Oldin (if/elif):")
for t in ("standart", "hafta_oxiri", "mavsum"):
    print(f"  {t:12s} {calculate_price(base, ci, co, t):>9,}")
print("Keyin (Strategy):")
for name, s in (("standart", StandardPricing()), ("hafta_oxiri", WeekendPricing()),
                ("mavsum", SeasonalPricing(150))):
    print(f"  {name:12s} {s.price(base, ci, co):>9,}")
