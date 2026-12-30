# Daylog Official `.dlmod` Modules

[![Validate .dlmod Modules](https://github.com/DenisVargaeu/daylog-modules/actions/workflows/validate.yml/badge.svg)](https://github.com/DenisVargaeu/daylog-modules/actions/workflows/validate.yml)
[![Daylog Main App](https://img.shields.io/badge/Daylog_App-DenisVargaeu%2Fdaylog-2B6A58)](https://github.com/DenisVargaeu/daylog)
[![Web Library](https://img.shields.io/badge/Web_Library-denisvarga.eu%2Fdaylog-357F6A)](https://denisvarga.eu/daylog/modules.html)
[![License: MIT](https://img.shields.io/badge/License-MIT-5EB89C)](LICENSE)

Official & community **100% offline, data-only `.dlmod` extension modules** for **[Daylog](https://github.com/DenisVargaeu/daylog)** (`v3.3.0+`).

Every `.dlmod` file is plain UTF-8 JSON (strictly **zero executable code** and **zero internet permissions** inside the Daylog Android app) and provides mandatory **English (`en`), Slovak (`sk`), and German (`de`)** translations for every single item so switching languages in Daylog updates every food, sport, habit, caffeine drink, and day tag immediately.

---

## Official Modules

| Module | File | Contents | Direct Download |
| --- | --- | --- | --- |
| **Slovak & Central European Kitchen** | `daylog.slovak-kitchen` | 18 foods · 2 caffeine drinks · 2 tags | [Download `.dlmod`](https://raw.githubusercontent.com/DenisVargaeu/daylog-modules/main/modules/slovak-kitchen.dlmod) |
| **Winter & Mountain Sports** | `daylog.winter-mountain-sports` | 12 sports · 2 habits · 3 tags | [Download `.dlmod`](https://raw.githubusercontent.com/DenisVargaeu/daylog-modules/main/modules/winter-mountain-sports.dlmod) |
| **Specialty Coffee & Tea Bar** | `daylog.specialty-coffee-tea` | 12 caffeine drinks · 4 foods · 1 habit · 2 tags | [Download `.dlmod`](https://raw.githubusercontent.com/DenisVargaeu/daylog-modules/main/modules/specialty-coffee-tea.dlmod) |
| **Gym, Martial Arts & Recovery** | `daylog.gym-combat-recovery` | 10 sports · 7 foods · 3 habits · 4 tags | [Download `.dlmod`](https://raw.githubusercontent.com/DenisVargaeu/daylog-modules/main/modules/gym-combat-recovery.dlmod) |
| **Student & Deep Focus Pack** | `daylog.student-deep-focus` | 5 habits · 6 tags · 4 foods · 2 caffeine drinks | [Download `.dlmod`](https://raw.githubusercontent.com/DenisVargaeu/daylog-modules/main/modules/student-deep-focus.dlmod) |

You can also browse and download these packs on the **[Official Web `.dlmod` Library](https://denisvarga.eu/daylog/modules.html)** or read the machine-readable [`registry.json`](registry.json).

---

## How to Install on Android (Daylog v3.3.0+)

1. Download any `.dlmod` file from the table above or from [denisvarga.eu/daylog/modules.html](https://denisvarga.eu/daylog/modules.html).
2. **Tap the downloaded `.dlmod` file** in Android Downloads / Files — or open **Daylog → More → Modules (`.dlmod`) → Import `.dlmod`**.
3. Review every included item in the offline preview sheet and tap **Install**.
4. Toggle any module on/off, update it in-place, or uninstall anytime without affecting past journal entries.

---

## Contributing a Community `.dlmod` Module

Pull Requests are welcome! Before opening a PR:

1. Place your file in `modules/<your-pack>.dlmod` with a unique `id` (e.g. `community.asian-kitchen`).
2. Every module `name`, optional `description`, and **every item** (`foods[].name`, `foods[].servingLabel`, `sports[].name`, `habits[].name`, `caffeineDrinks[].name`, `dayTags[].name`) **MUST** include non-empty `"en"`, `"sk"`, and `"de"` translations.
3. Keep health philosophy neutral — rough everyday reference kcal/MET estimates only, zero diet pressure or medical claims.
4. Validate locally and regenerate `registry.json`:
   ```bash
   python3 scripts/validate_modules.py --write-registry
   ```
5. Open a Pull Request — GitHub Actions CI automatically verifies schema, bounds, and `EN / SK / DE` translation coverage.

---

## Related Links

- **Main Android App:** [github.com/DenisVargaeu/daylog](https://github.com/DenisVargaeu/daylog)
- **Web Modules Library:** [denisvarga.eu/daylog/modules.html](https://denisvarga.eu/daylog/modules.html)
- **Author:** [Denis Varga (denisvarga.eu)](https://denisvarga.eu) · MIT License
