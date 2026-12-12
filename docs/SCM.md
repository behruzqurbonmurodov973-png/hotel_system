# Konfiguratsiya elementlari ro'yxati (CI — Configuration Items)

| ID | Element | Joylashuvi | Versiya / nazorat |
|----|---------|------------|-------------------|
| CI-01 | Manba kodi | `hotel/*.py` | Git, `main` tarmog'i, teglar (v1.0, v1.0.1) |
| CI-02 | Testlar | `tests/*.py` | Git, har bir o'zgarish bilan birga |
| CI-03 | Bog'liqliklar | `requirements.txt` | Versiyalar `==` bilan qotirilgan |
| CI-04 | Hujjatlar | `README.md`, `CHANGELOG.md`, `docs/` | Git |
| CI-05 | Prototip | `prototype.html` | Git |
| CI-06 | Sozlamalar | `.gitignore` | Git |
| CI-07 | Hisobotlar (testlar, metrikalar natijasi) | `docs/*.txt` | Git |

## O'zgarishlarni boshqarish jarayoni
1. GitHub Issue ochiladi (tavsif, ta'sir, xavf darajasi).
2. Tahlil: qaysi fayllar va testlarga ta'sir qiladi.
3. Tasdiq: loyiha egasi Issue'ga `approved` yorlig'ini qo'yadi.
4. Alohida tarmoqda (`fix/...`, `feature/...`) amalga oshiriladi.
5. Pull Request ochiladi, testlar o'tishi tekshiriladi.
6. `main` ga birlashtiriladi, CHANGELOG yangilanadi, kerak bo'lsa teg qo'yiladi.
