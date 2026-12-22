"""
FreshCheck - the product list of the expiry reminder.

There are no accounts: the list lives in the visitor's session and is copied into the page
link (?list=...), so it is still there after a reload or from a bookmark. Text from a link
can be anything, so decode_list() checks every field.

An item is a dict: name, expiry (ISO date), food (key in foods.csv or None), place (or None).
"""

import base64
import hashlib
import json
import zlib
from datetime import date, timedelta

from risk import PLACES

MAX_ITEMS = 50  # keeps the link short enough for every browser
MAX_NAME = 60


def encode_list(items, used, thrown):
    """Pack the list and the two counters into a short text for the link."""
    rows = [[i["name"], i["expiry"], i["food"], i["place"]] for i in items]
    raw = json.dumps([used, thrown, rows], ensure_ascii=False, separators=(",", ":"))
    return base64.urlsafe_b64encode(zlib.compress(raw.encode("utf-8"), 9)).decode().rstrip("=")


def decode_list(text, food_keys):
    """Opposite of encode_list. Returns (items, used, thrown); an unreadable link gives an empty list."""
    try:
        packed = base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
        raw = zlib.decompressobj().decompress(packed, 100_000)
        used, thrown, rows = json.loads(raw)
        items = []
        for name, expiry, food, place in rows[:MAX_ITEMS]:
            items.append({
                "name": str(name)[:MAX_NAME],
                "expiry": date.fromisoformat(expiry).isoformat(),
                "food": food if food in food_keys else None,
                "place": place if place in PLACES else None,
            })
        return items, max(int(used), 0), max(int(thrown), 0)
    except (ValueError, TypeError, zlib.error, RecursionError):
        return [], 0, 0


def _ics_text(text):
    for old, new in (("\\", "\\\\"), (";", "\\;"), (",", "\\,"), ("\r", " "), ("\n", " ")):
        text = text.replace(old, new)
    return text


def calendar_file(items, now):
    """An .ics file: one all-day event per product, with an alert at 18:00 the day before."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//FreshCheck//Expiry reminder//EN"]
    for item in items:
        day = date.fromisoformat(item["expiry"])
        uid = hashlib.sha256(f"{item['name']}|{item['expiry']}".encode()).hexdigest()[:24]
        title = _ics_text(f"Use {item['name']}")
        lines += [
            "BEGIN:VEVENT",
            f"UID:{uid}@freshcheck",
            f"DTSTAMP:{now:%Y%m%dT%H%M%SZ}",
            f"DTSTART;VALUE=DATE:{day:%Y%m%d}",
            f"DTEND;VALUE=DATE:{day + timedelta(days=1):%Y%m%d}",
            f"SUMMARY:{title}",
            "BEGIN:VALARM",
            "ACTION:DISPLAY",
            f"DESCRIPTION:{title}",
            "TRIGGER:-PT6H",
            "END:VALARM",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(_fold(line) for line in lines) + "\r\n"


def _fold(line):
    """Calendar files allow 75 bytes per line; longer lines continue after a space."""
    parts, current = [], ""
    for char in line:
        if len((current + char).encode("utf-8")) > 73:
            parts.append(current)
            current = ""
        current += char
    return "\r\n ".join(parts + [current])
