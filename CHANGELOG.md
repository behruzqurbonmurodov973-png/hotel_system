# O'zgarishlar jurnali (CHANGELOG)

Format: [Keep a Changelog](https://keepachangelog.com/), versiyalash: [SemVer](https://semver.org/).

## [Unreleased]

## [1.0.1] - 2026-12-12
### Tuzatildi
- CSV hisobotida formula in'eksiyasi (`=`, `+`, `-`, `@` bilan boshlanadigan qiymatlar) — Issue #1, TC-15.

## [1.0.0] - 2026-12-12
### Qo'shildi
- `hotel/security.py`: parolni bcrypt bilan xeshlash, parol siyosati, 5 marta noto'g'ri kirishda 15 daqiqalik blok, sessiya tokeni, rollar asosida ruxsat (RBAC), harakatlar jurnali.
- `hotel/controller.py`: har bir amaldan oldin sessiya va ruxsat tekshiriladigan `BookingController`.
- `hotel/validators.py`: mehmon ma'lumotlari va yashash muddati (<= 30 kecha) tekshiruvi.
- Yangi testlar: TC-16..TC-46 (jami 60 ta test).
### O'zgartirildi
- Agregator xabarlari (XML/JSON) majburiy maydonlar, DOCTYPE/ENTITY va xona mavjudligi bo'yicha tekshiriladi.
### Tuzatildi
- Mavjud bo'lmagan xona yoki bron ID'si `KeyError`/`AttributeError` o'rniga boshqariladigan xato beradi.
- Bir vaqtdagi so'rovlarda bir xonaga ikki marta bron yaratilishi mumkin edi (poyga holati).
### Ma'lum muammolar
- Hisobotni CSV ko'rinishida chiqarishda formula in'eksiyasi (Issue #1; 1.0.1 da tuzatildi).

## [0.3.0] - 2026-11-16
### Qo'shildi
- 3-amaliy ish: Factory Method, Adapter, Observer, Strategy patternlari, 14 ta test.

## [0.2.0] - 2026-11-16
### Qo'shildi
- 2-amaliy ish: talablar tahlili va UML modellari asosida `hotel/` paketi.

## [0.1.0] - 2026-11-16
### Qo'shildi
- 1-amaliy ish: loyiha pasporti va interaktiv prototip (`prototype.html`).
