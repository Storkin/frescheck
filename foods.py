"""
FreshCheck - food data.

The foods themselves live in data/foods.csv (the team's shared table), so they can be
added or changed in Excel without touching the code. This file reads that table and
holds the fixed lists the app needs (categories, fridge zones, daily tips).

CSV columns:
  key                    short unique id, lowercase with underscores (e.g. raw_chicken)
  name                   name shown in the app
  category               one of the CATEGORIES keys below
  room_min_days / room_max_days        days at room temperature (empty = not recommended)
  fridge_min_days / fridge_max_days    days in the fridge (empty = not recommended)
  freezer_min_days / freezer_max_days  days in the freezer (empty = not recommended)
  room_max_hours         longest time a perishable food may stay out (empty = not perishable)
  zone                   one of the FRIDGE_ZONES keys below, or "outside"
  tip                    short storage tip
  source                 where the values come from
  checked_by             who checked the row against its source (team rule: both the
                         biology and mechanical engineering members, e.g. "Esra, Ahmet").
                         Empty = draft; the app shows a warning for it.
"""

import csv
from pathlib import Path

FOODS_FILE = Path(__file__).parent / "data" / "foods.csv"

# Food categories shown on the spoilage test (order = display order).
CATEGORIES = {
    "dairy": "🥛 Dairy & eggs",
    "meat_fish": "🍗 Raw meat & fish",
    "cooked": "🍲 Cooked food",
    "produce": "🥬 Fruit & veg",
    "bakery": "🍞 Bakery",
}

# Shown on the home page, one per day. DRAFT - to be reviewed by the team.
DAILY_TIPS = [
    "Put leftovers in the fridge within 2 hours of cooking.",
    "Keep your fridge at 4°C or below and your freezer at -18°C or below.",
    "Store raw meat on the bottom shelf so its juices can't drip onto other food.",
    "\"Best before\" is about quality; \"use by\" is about safety. Never eat food past its use-by date.",
    "Thaw frozen food in the fridge, not on the kitchen counter.",
    "Reheat leftovers only once, until steaming hot all the way through.",
    "Some harmful bacteria don't change how food smells or looks. When in doubt, throw it out.",
    "Freeze bread, cooked rice and leftovers you won't eat in time, instead of throwing them away.",
    "Write the date on containers when you put leftovers in the fridge.",
    "Don't overfill the fridge; cold air needs room to move around.",
]

# Fridge zones (top to bottom) - the Architecture team will design the visual.
FRIDGE_ZONES = {
    "top_shelf": "Top shelf - cooked / ready-to-eat food",
    "middle_shelf": "Middle shelf - dairy, eggs",
    "bottom_shelf": "Bottom shelf (coldest) - raw meat, chicken, fish",
    "crisper": "Crisper drawer - fruit and vegetables",
    "door": "Door (warmest) - drinks, sauces, jam",
}

# Fish and seafood: any off smell means high risk (see risk.py).
# Add the key here when a new fish or seafood is added to the table.
FISH_KEYS = {"raw_fish", "cooked_fish"}

REQUIRED = ["key", "name", "category", "zone"]


class FoodDataError(Exception):
    """A problem in data/foods.csv, with a message the team can act on."""


def _number(row, column, line):
    value = (row.get(column) or "").strip()
    if not value:
        return None
    try:
        return int(float(value))
    except ValueError:
        raise FoodDataError(f"Line {line}, column '{column}': '{value}' is not a number.")


def _range(row, prefix, line):
    low = _number(row, f"{prefix}_min_days", line)
    high = _number(row, f"{prefix}_max_days", line)
    if low is None and high is None:
        return None
    if low is None or high is None:
        raise FoodDataError(f"Line {line}: fill in both {prefix}_min_days and {prefix}_max_days, or leave both empty.")
    if low > high:
        raise FoodDataError(f"Line {line}: {prefix}_min_days ({low}) is bigger than {prefix}_max_days ({high}).")
    return (low, high)


def load_foods(path=FOODS_FILE):
    """Read the foods table. Returns {key: food dict}; raises FoodDataError on bad data."""
    if not path.exists():
        raise FoodDataError(f"Food table not found: {path}")

    foods = {}
    # utf-8-sig: Excel saves CSV files with a BOM.
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            raise FoodDataError(f"Missing column(s) in the food table: {', '.join(missing)}")

        for line, row in enumerate(reader, start=2):
            if not any((v or "").strip() for v in row.values()):
                continue  # skip empty rows
            for column in REQUIRED:
                if not (row.get(column) or "").strip():
                    raise FoodDataError(f"Line {line}: column '{column}' is empty.")

            key = row["key"].strip()
            category = row["category"].strip()
            zone = row["zone"].strip()
            if key in foods:
                raise FoodDataError(f"Line {line}: key '{key}' is used twice.")
            if category not in CATEGORIES:
                raise FoodDataError(
                    f"Line {line}: unknown category '{category}'. Use one of: {', '.join(CATEGORIES)}."
                )
            if zone not in FRIDGE_ZONES and zone != "outside":
                raise FoodDataError(
                    f"Line {line}: unknown zone '{zone}'. Use one of: {', '.join(FRIDGE_ZONES)}, outside."
                )

            foods[key] = {
                "name": row["name"].strip(),
                "category": category,
                "is_fish": key in FISH_KEYS,
                "pantry": _range(row, "room", line),
                "fridge": _range(row, "fridge", line),
                "freezer": _range(row, "freezer", line),
                "room_max_hours": _number(row, "room_max_hours", line),
                "zone": zone,
                "tip": (row.get("tip") or "").strip(),
                "source": (row.get("source") or "").strip(),
                "checked_by": (row.get("checked_by") or "").strip(),
            }

    if not foods:
        raise FoodDataError("The food table is empty.")
    return foods
