#!/usr/bin/env python3
"""
Strict offline validator & registry generator for Daylog `.dlmod` modules.

Enforces the exact same rules as Daylog's Dart `DaylogModuleParser`:
- format == "daylog.module"
- schemaVersion == 1
- id matches ^[a-z0-9][a-z0-9._-]{1,63}$
- Mandatory non-empty EN, SK, and DE translations for module name, optional
  description, and every single item (foods name + servingLabel, sports,
  habits, caffeineDrinks, dayTags)
- Max file size: 2 MB, max 300 items per category
- Strict bounds: calories 0..5000, approxKcalPerMinute 0.5..30.0, caffeineMg 1..1000
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULES_DIR = ROOT / "modules"
REGISTRY_PATH = ROOT / "registry.json"

ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,63}$")
REQUIRED_LANGS = ("en", "sk", "de")
MAX_BYTES = 2 * 1024 * 1024
MAX_ITEMS = 300
VALID_FOOD_CATS = {"meal", "snack", "sweet", "fruit", "drink", "other"}
VALID_TAG_CATS = {"body", "mind", "context"}
RAW_BASE = "https://raw.githubusercontent.com/DenisVargaeu/daylog-modules/main/modules"


def require_i18n(val: object, label: str, max_len: int) -> dict[str, str]:
    if not isinstance(val, dict):
        raise ValueError(f'{label} must be an object with mandatory "en", "sk", and "de" translations.')
    out: dict[str, str] = {}
    for lang in REQUIRED_LANGS:
        raw = val.get(lang)
        if not isinstance(raw, str) or not raw.strip():
            raise ValueError(f'{label} is missing a non-empty "{lang}" translation.')
        cleaned = re.sub(r"[\r\n\t]+", " ", raw).strip()
        if len(cleaned) > max_len:
            raise ValueError(f'{label}.{lang} exceeds max length ({max_len}).')
        out[lang] = cleaned
    return out


def validate_module_file(path: Path) -> dict:
    raw_bytes = path.read_bytes()
    if len(raw_bytes) > MAX_BYTES:
        raise ValueError(f"{path.name}: exceeds 2 MB limit.")

    data = json.loads(raw_bytes.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path.name}: root must be a JSON object.")
    if data.get("format") != "daylog.module":
        raise ValueError(f'{path.name}: format must be "daylog.module".')
    if data.get("schemaVersion") != 1:
        raise ValueError(f"{path.name}: schemaVersion must be 1.")

    mod_id = data.get("id")
    if not isinstance(mod_id, str) or not ID_RE.match(mod_id):
        raise ValueError(f"{path.name}: invalid id {mod_id!r}.")

    name = require_i18n(data.get("name"), f"{path.name} name", 80)
    desc = (
        require_i18n(data.get("description"), f"{path.name} description", 400)
        if data.get("description") is not None
        else None
    )

    version = data.get("version")
    author = data.get("author")
    if not isinstance(version, str) or not version.strip():
        raise ValueError(f"{path.name}: version is required.")
    if not isinstance(author, str) or not author.strip():
        raise ValueError(f"{path.name}: author is required.")

    counts = {
        "foods": 0,
        "sports": 0,
        "habits": 0,
        "caffeineDrinks": 0,
        "dayTags": 0,
    }

    foods = data.get("foods") or []
    if not isinstance(foods, list) or len(foods) > MAX_ITEMS:
        raise ValueError(f"{path.name}: foods must be a list (<= {MAX_ITEMS}).")
    for idx, f in enumerate(foods, 1):
        if not isinstance(f, dict):
            raise ValueError(f"{path.name}: food #{idx} must be an object.")
        require_i18n(f.get("name"), f"{path.name} food #{idx} name", 80)
        require_i18n(f.get("servingLabel"), f"{path.name} food #{idx} servingLabel", 48)
        kcal = f.get("caloriesPerServing")
        if not isinstance(kcal, int) or not (0 <= kcal <= 5000):
            raise ValueError(f"{path.name}: food #{idx} invalid caloriesPerServing.")
        if f.get("category") not in VALID_FOOD_CATS:
            raise ValueError(f"{path.name}: food #{idx} invalid category {f.get('category')!r}.")
    counts["foods"] = len(foods)

    sports = data.get("sports") or []
    if not isinstance(sports, list) or len(sports) > MAX_ITEMS:
        raise ValueError(f"{path.name}: sports must be a list (<= {MAX_ITEMS}).")
    for idx, s in enumerate(sports, 1):
        if not isinstance(s, dict):
            raise ValueError(f"{path.name}: sport #{idx} must be an object.")
        require_i18n(s.get("name"), f"{path.name} sport #{idx} name", 60)
        rate = s.get("approxKcalPerMinute")
        if not isinstance(rate, (int, float)) or not (0.5 <= float(rate) <= 30.0):
            raise ValueError(f"{path.name}: sport #{idx} invalid approxKcalPerMinute.")
    counts["sports"] = len(sports)

    habits = data.get("habits") or []
    if not isinstance(habits, list) or len(habits) > MAX_ITEMS:
        raise ValueError(f"{path.name}: habits must be a list (<= {MAX_ITEMS}).")
    for idx, h in enumerate(habits, 1):
        if not isinstance(h, dict):
            raise ValueError(f"{path.name}: habit #{idx} must be an object.")
        require_i18n(h.get("name"), f"{path.name} habit #{idx} name", 64)
    counts["habits"] = len(habits)

    caffeine = data.get("caffeineDrinks") or []
    if not isinstance(caffeine, list) or len(caffeine) > MAX_ITEMS:
        raise ValueError(f"{path.name}: caffeineDrinks must be a list (<= {MAX_ITEMS}).")
    for idx, c in enumerate(caffeine, 1):
        if not isinstance(c, dict):
            raise ValueError(f"{path.name}: caffeineDrink #{idx} must be an object.")
        require_i18n(c.get("name"), f"{path.name} caffeineDrink #{idx} name", 60)
        mg = c.get("caffeineMg")
        if not isinstance(mg, int) or not (1 <= mg <= 1000):
            raise ValueError(f"{path.name}: caffeineDrink #{idx} invalid caffeineMg.")
    counts["caffeineDrinks"] = len(caffeine)

    tags = data.get("dayTags") or []
    if not isinstance(tags, list) or len(tags) > MAX_ITEMS:
        raise ValueError(f"{path.name}: dayTags must be a list (<= {MAX_ITEMS}).")
    for idx, t in enumerate(tags, 1):
        if not isinstance(t, dict):
            raise ValueError(f"{path.name}: dayTag #{idx} must be an object.")
        require_i18n(t.get("name"), f"{path.name} dayTag #{idx} name", 32)
        if t.get("category") not in VALID_TAG_CATS:
            raise ValueError(f"{path.name}: dayTag #{idx} invalid category {t.get('category')!r}.")
    counts["dayTags"] = len(tags)

    if sum(counts.values()) == 0:
        raise ValueError(f"{path.name}: module contains zero items.")

    return {
        "id": mod_id,
        "file": f"modules/{path.name}",
        "downloadUrl": f"{RAW_BASE}/{path.name}",
        "sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "sizeBytes": len(raw_bytes),
        "version": version.strip(),
        "author": author.strip(),
        "name": name,
        "description": desc,
        "tags": data.get("tags") or [],
        "counts": counts,
    }


def main() -> int:
    write_registry = "--write-registry" in sys.argv
    files = sorted(MODULES_DIR.glob("*.dlmod"))
    if not files:
        print("ERROR: No .dlmod files found in modules/.", file=sys.stderr)
        return 1

    seen_ids: set[str] = set()
    entries: list[dict] = []
    for path in files:
        entry = validate_module_file(path)
        if entry["id"] in seen_ids:
            raise ValueError(f"Duplicate module id {entry['id']!r} in {path.name}.")
        seen_ids.add(entry["id"])
        entries.append(entry)
        print(
            f"OK  {path.name:34s}  id={entry['id']:30s}  "
            f"items={sum(entry['counts'].values()):2d}  EN/SK/DE=verified"
        )

    registry = {
        "format": "daylog.module.registry",
        "schemaVersion": 1,
        "repository": "https://github.com/DenisVargaeu/daylog-modules",
        "webLibrary": "https://denisvarga.eu/daylog/modules.html",
        "modules": entries,
    }
    rendered = json.dumps(registry, indent=2, ensure_ascii=False) + "\n"

    if write_registry:
        REGISTRY_PATH.write_text(rendered, encoding="utf-8")
        print(f"\nUpdated {REGISTRY_PATH.name} ({len(entries)} modules).")
    elif REGISTRY_PATH.exists():
        current = REGISTRY_PATH.read_text(encoding="utf-8")
        if current != rendered:
            print(
                "\nERROR: registry.json is out of sync. Run: python3 scripts/validate_modules.py --write-registry",
                file=sys.stderr,
            )
            return 1

    print(f"\nValidated {len(entries)} .dlmod module(s) successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
