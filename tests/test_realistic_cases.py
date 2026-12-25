"""
FreshCheck - realistic test cases (Week 3 decision: test before the pilot).

Each case is an everyday student situation. The expected level comes from official
guidance (USDA FSIS, USDA FoodKeeper). Run after every change to data/foods.csv:

    python -m unittest discover tests -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from foods import CATEGORIES, FRIDGE_ZONES, load_foods  # noqa: E402
from risk import LOOKS, PLACES, SMELLS, evaluate  # noqa: E402

FOODS = load_foods()

# (description, food key, days, place, hours out, smell, look, expected level, guidance)
CASES = [
    ("Cooked rice left on the table for 3 hours",
     "cooked_rice", 0, "Room temperature", 3, "Normal", "Normal", "High",
     "Max. 2 hours at room temperature (USDA FSIS)"),
    ("Cooked chicken leftovers, 5 days in the fridge",
     "cooked_meal", 5, "Fridge", 0, "Normal", "Normal", "High",
     "Cooked leftovers: 3-4 days in the fridge (USDA)"),
    ("Raw minced meat, 3 days in the fridge",
     "ground_meat", 3, "Fridge", 0, "Normal", "Normal", "High",
     "Raw ground meat: 1-2 days in the fridge (USDA FoodKeeper)"),
    ("Opened milk on a fridge shelf for 2 days, normal smell",
     "milk", 2, "Fridge", 0, "Normal", "Normal", "Low",
     "Opened milk: about 5-7 days in the fridge (USDA FoodKeeper)"),
    ("Yoghurt with visible mould",
     "yogurt", 2, "Fridge", 0, "Normal", "Mold / slimy / bloated package", "High",
     "Soft foods with mould should be thrown away (USDA FSIS)"),
]


class RealisticCases(unittest.TestCase):
    def test_cases_match_official_guidance(self):
        for desc, key, days, place, hours, smell, look, expected, guidance in CASES:
            with self.subTest(desc):
                level, reasons, _ = evaluate(FOODS[key], days, place, hours, smell, look)
                self.assertEqual(level, expected, f"{desc} -> {level}. Guidance: {guidance}. Reasons: {reasons}")


# Week 4 decision: for every limit, one case just below and one just above it.
# (description, food key, days, place, hours out, hot day, must be high?, official limit)
CUTOFF_CASES = [
    ("Cooked rice on the table for 1 h 50 min",
     "cooked_rice", 0, "Room temperature", 1 + 50 / 60, False, False,
     "Max. 2 hours at room temperature (USDA FSIS)"),
    ("Cooked rice on the table for 2 h 10 min",
     "cooked_rice", 0, "Room temperature", 2 + 10 / 60, False, True,
     "Max. 2 hours at room temperature (USDA FSIS)"),
    ("Cooked food outside for 1 h 10 min on a day above 32 C",
     "cooked_meal", 0, "Room temperature", 1 + 10 / 60, True, True,
     "Max. 1 hour above 32 C (USDA FSIS)"),
    ("Cooked chicken leftovers, 3 days in the fridge",
     "cooked_meal", 3, "Fridge", 0, False, False,
     "Cooked leftovers: 3-4 days (USDA)"),
    ("Raw minced meat, 1 day in the fridge",
     "ground_meat", 1, "Fridge", 0, False, False,
     "Raw ground meat: 1-2 days (USDA FoodKeeper)"),
    ("Raw minced meat, 3 days in the fridge",
     "ground_meat", 3, "Fridge", 0, False, True,
     "Raw ground meat: 1-2 days (USDA FoodKeeper)"),
]


class CutoffCases(unittest.TestCase):
    def test_cases_around_the_limits(self):
        for desc, key, days, place, hours, hot, must_be_high, limit in CUTOFF_CASES:
            with self.subTest(desc):
                level, reasons, _ = evaluate(FOODS[key], days, place, hours, "Normal", "Normal", hot_day=hot)
                # USDA gives one limit: inside it we expect Low risk, beyond it High risk.
                expected = "High" if must_be_high else "Low"
                self.assertEqual(level, expected, f"{desc} -> {level}. Limit: {limit}. Reasons: {reasons}")

    def test_entered_time_is_used_as_it_is(self):
        """Demo bug (Week 4 feedback): with the default '1 day ago', 1 h 50 min out was counted as 24 h."""
        for days in (0, 1, 2):
            level, _, _ = evaluate(FOODS["cooked_rice"], days, "Room temperature", 1 + 50 / 60, "Normal", "Normal")
            self.assertNotEqual(level, "High", f"1 h 50 min out, cooked {days} day(s) ago -> {level}")
            level, _, _ = evaluate(FOODS["cooked_rice"], days, "Room temperature", 2 + 10 / 60, "Normal", "Normal")
            self.assertEqual(level, "High", f"2 h 10 min out, cooked {days} day(s) ago -> {level}")

    def test_room_temperature_without_time_counts_whole_days(self):
        """If no time out is entered, a food kept at room temperature for a day is still high risk."""
        level, _, _ = evaluate(FOODS["cooked_meal"], 1, "Room temperature", 0, "Normal", "Normal")
        self.assertEqual(level, "High")

    def test_hot_day_only_matters_for_perishables(self):
        """Bread is not perishable at room temperature, so a hot day alone must not make it high risk."""
        level, _, _ = evaluate(FOODS["bread"], 0, "Room temperature", 3, "Normal", "Normal", hot_day=True)
        self.assertNotEqual(level, "High")


class FishSmell(unittest.TestCase):
    def test_any_off_smell_in_fish_is_high(self):
        """FDA: do not eat raw or cooked seafood that smells sour, rancid, fishy or like ammonia."""
        for key in ("raw_fish", "cooked_fish"):
            for place in PLACES:
                for look in LOOKS:
                    for days in (0, 1, 3, 10):
                        for smell in ("Slightly off", "Bad / sour"):
                            with self.subTest(food=key, place=place, look=look, days=days, smell=smell):
                                level, _, _ = evaluate(FOODS[key], days, place, 0, smell, look)
                                self.assertEqual(level, "High")

    def test_fresh_fish_with_normal_smell_stays_low(self):
        for key in ("raw_fish", "cooked_fish"):
            level, _, _ = evaluate(FOODS[key], 0, "Fridge", 0, "Normal", "Normal")
            self.assertEqual(level, "Low")

    def test_other_foods_keep_the_medium_rule(self):
        level, _, _ = evaluate(FOODS["raw_chicken"], 0, "Fridge", 0, "Slightly off", "Normal")
        self.assertEqual(level, "Medium")

    def test_every_fish_in_the_table_is_marked(self):
        words = ("fish", "salmon", "tuna", "shrimp", "seafood", "mussel")
        for key, food in FOODS.items():
            if any(w in food["name"].lower() for w in words):
                self.assertTrue(food["is_fish"], f"{key} is missing from FISH_KEYS in foods.py")


class SafetyWording(unittest.TestCase):
    def test_never_says_safe(self):
        """The app must never tell the user that food is safe, in any combination of answers."""
        for key, food in FOODS.items():
            for place in PLACES:
                for smell in SMELLS:
                    for look in LOOKS:
                        for days in (0, 1, 3, 10):
                            level, reasons, actions = evaluate(food, days, place, 0, smell, look)
                            text = " ".join(reasons + actions).lower()
                            with self.subTest(food=key, place=place, smell=smell, look=look, days=days):
                                self.assertNotIn(" safe", " " + text)

    def test_doubt_never_gives_low(self):
        """When in doubt, throw it out: an uncertain answer can never give a low risk."""
        for key, food in FOODS.items():
            for place in PLACES:
                level, _, _ = evaluate(food, 0, place, 0, "Not sure", "Normal")
                self.assertNotEqual(level, "Low", f"{key} in {place} with 'Not sure' smell gave Low")


class FoodTable(unittest.TestCase):
    def test_every_food_has_valid_data(self):
        for key, food in FOODS.items():
            with self.subTest(key):
                self.assertIn(food["category"], CATEGORIES)
                self.assertTrue(food["zone"] in FRIDGE_ZONES or food["zone"] == "outside")
                self.assertTrue(food["source"], "every food needs a source")
                self.assertTrue(
                    food["fridge"] or food["pantry"] or food["freezer"],
                    "every food needs at least one storage time",
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
