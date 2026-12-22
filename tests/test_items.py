"""The product list must survive the trip through the link, and bad links must not break the app."""

import base64
import json
import sys
import unittest
import zlib
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from items import MAX_ITEMS, calendar_file, decode_list, encode_list

MILK = {"name": "Milk (opened)", "expiry": "2026-12-25", "food": "milk", "place": "Fridge"}
OTHER = {"name": "Çilek reçeli, 1; <b>", "expiry": "2027-01-10", "food": None, "place": None}


def pack(data):
    return base64.urlsafe_b64encode(zlib.compress(json.dumps(data).encode())).decode()


class Link(unittest.TestCase):
    def test_round_trip(self):
        text = encode_list([MILK, OTHER], 3, 1)
        self.assertEqual(decode_list(text, {"milk"}), ([MILK, OTHER], 3, 1))

    def test_bad_links_give_an_empty_list(self):
        for text in ("", "abc", "çöp!", pack("x"), pack([1, 2]), pack([0, 0, [["Milk", "soon", None, None]]]),
                     pack([None, 0, []]), pack([0, 0, [["a"]]]), pack([0, 0, [["a", "2026-12-25", [], None]]])):
            self.assertEqual(decode_list(text, {"milk"}), ([], 0, 0), text)

    def test_unknown_food_and_long_lists_are_limited(self):
        rows = [["x" * 500, "2026-12-25", "nope", "Moon"]] * 100
        items, _, _ = decode_list(pack([0, 0, rows]), {"milk"})
        self.assertEqual(len(items), MAX_ITEMS)
        self.assertEqual((len(items[0]["name"]), items[0]["food"], items[0]["place"]), (60, None, None))

    def test_full_list_fits_in_a_link(self):
        items = [{**OTHER, "name": f"Product number {n} with quite a long name"} for n in range(MAX_ITEMS)]
        self.assertLess(len(encode_list(items, 9, 9)), 2000)


class Calendar(unittest.TestCase):
    def test_events(self):
        text = calendar_file([MILK, {**OTHER, "name": "ç" * 60}], datetime(2026, 12, 22, 10, 0))
        self.assertEqual(text.count("BEGIN:VEVENT"), 2)
        self.assertIn("DTSTART;VALUE=DATE:20261225\r\nDTEND;VALUE=DATE:20261226\r\n", text)
        self.assertTrue(all(len(line.encode()) <= 75 for line in text.split("\r\n")))
        self.assertIn(r"SUMMARY:Use a\, b\; c", calendar_file([{**MILK, "name": "a, b; c"}], datetime.now()))


if __name__ == "__main__":
    unittest.main()
