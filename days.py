"""
FreshCheck - choices for the "When did you cook / open / buy it?" question.

The list is short and fits the food: single days at first, then ranges, and it ends with
"More than ..." at the storage limit. Each choice stands for the longest time in its range,
so a range never makes food look fresher than it is. The food's own limits are always range
edges, so a range gives the same risk level as the exact day (see tests/test_days.py).
"""

DEFAULT_LIMIT = (7, 7)  # when the food has no day limit for this place


def fmt_time(days):
    """5 -> "5 days", 21 -> "3 weeks", 60 -> "2 months"."""
    number, unit = _split(days)
    return f"{number} {unit}{'' if number == 1 else 's'}"


def _split(days):
    if days >= 30 and (days % 30 == 0 or days == 365):
        return round(days / 30), "month"
    if days >= 14 and days % 7 == 0:
        return days // 7, "week"
    return days, "day"


def day_choices(limit):
    """limit: (min, max) recommended days, or None. Returns {days: label}."""
    limit = limit or DEFAULT_LIMIT
    longest = limit[1]
    if longest <= 42:
        single_days, steps = 7, [10, 14, 21, 30]
    else:
        single_days, steps = 3, [7, 14, 30, 60, 90, 120, 180, 270, 365]

    choices = {0: "Today"}
    for day in range(1, min(single_days, longest) + 1):
        choices[day] = f"{fmt_time(day)} ago"

    # Skip a step that is almost the same as one of the food's own limits (30 next to 28).
    steps = [s for s in steps if s < longest and not any(s > 21 and abs(s - e) < 7 for e in limit)]
    start = max(choices)
    for end in sorted({*steps, *limit}):
        if end > start:
            choices[end] = _range_label(start, end)
            start = end

    choices[longest + 1] = f"More than {fmt_time(longest)} ago"
    return choices


def _range_label(start, end):
    if end <= 14 and (start, end) != (7, 14):
        return f"{start + 1}-{end} days ago"
    if end <= 42:
        return f"About {round(start / 7)}-{round(end / 7)} weeks ago"
    return f"About {max(round(start / 30), 1)}-{round(end / 30)} months ago"


def pick_choice(choices, days):
    """The choice that a typed number of days belongs to."""
    return next((c for c in choices if days <= c), max(choices))
