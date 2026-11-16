from hotel.reports import get_creator

rows = [
    {"bron": 1, "mehmon": "Ali Valiyev", "xona": 101, "summa": 600000},
    {"bron": 2, "mehmon": "Nodira Karimova", "xona": 201, "summa": 1800000},
]
for kind in ("html", "csv", "txt"):
    print(f"--- {kind.upper()} hisobot ---")
    print(get_creator(kind).generate(rows))
try:
    get_creator("pdf")
except ValueError as exc:
    print("Xato:", exc)
