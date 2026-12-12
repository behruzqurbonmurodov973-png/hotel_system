# Mehmonxona bron va joylashtirish tizimi

Dasturiy injiniringga kirish fani, 3- va 4-topshiriq uchun loyiha.

## Tarkibi
- `hotel/` — asosiy paket (Factory Method, Adapter, Observer, Strategy patternlari; `security.py`, `controller.py`, `validators.py` — xavfsizlik)
- `refactoring/pricing_before.py` — refaktoringdan oldingi kod
- `tests/` — testlar (pytest)
- `demo_*.py` — patternlar demosi
- `prototype.html` — interaktiv prototip (brauzerda oching)

## Ishga tushirish
```
pip install pytest coverage radon pylint
python -m pytest -v tests
python -m coverage run --source=hotel -m pytest && python -m coverage report -m
python -m radon cc hotel -s -a
python demo_observer.py
```
