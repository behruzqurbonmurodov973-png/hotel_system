# Mehmonxona bron va joylashtirish tizimi

Dasturiy injiniringga kirish fani, 3-topshiriq uchun namuna loyiha.

## Tarkibi
- `hotel/` — asosiy paket (Factory Method, Adapter, Observer, Strategy patternlari)
- `refactoring/pricing_before.py` — refaktoringdan oldingi kod
- `tests/` — 14 ta test (pytest)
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
