"""The ranges in the days list must give the same risk level as the exact number of days."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from days import day_choices, pick_choice
from foods import load_foods
from risk import PLACES, evaluate, storage_limit


class DayChoices(unittest.TestCase):
    def test_ranges_match_exact_days_for_every_food_and_place(self):
        for key, food in load_foods().items():
            for place in PLACES:
                choices = day_choices(storage_limit(food, place))
                for days in range(401):
                    choice = pick_choice(choices, days)
                    exact = evaluate(food, days, place, 0, "Normal", "Normal")[0]
                    ranged = evaluate(food, choice, place, 0, "Normal", "Normal")[0]
                    self.assertEqual(exact, ranged, f"{key}, {place}, {days} days -> {choices[choice]}")

    def test_list_is_short_and_labels_are_unique(self):
        for food in load_foods().values():
            for place in PLACES:
                labels = list(day_choices(storage_limit(food, place)).values())
                self.assertLessEqual(len(labels), 16)
                self.assertEqual(len(labels), len(set(labels)))
                self.assertEqual(labels[0], "Today")


if __name__ == "__main__":
    unittest.main()
