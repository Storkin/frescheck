"""
FreshCheck - spoilage test rules.

DRAFT RULES: The Molecular Biology team should review the thresholds and questions.
Principle: the system never says "safe". Any doubt raises the risk by one level.
"""

LEVELS = ["Low", "Medium", "High"]

PLACES = ["Fridge", "Freezer", "Room temperature"]
SMELLS = ["Normal", "Slightly off", "Bad / sour", "Not sure"]
LOOKS = ["Normal", "Color/texture changed", "Mold / slimy / bloated package", "Not sure"]

SAFE_TEMP = "until steaming hot all the way through (at least 75°C / 165°F)"


def evaluate(food, days, place, hours_out, smell, look):
    """
    food: a dict from foods.FOODS
    days: days since it was cooked / opened
    place: one of PLACES - where it was mainly kept
    hours_out: total hours it spent at room temperature (asked for every place)
    smell: one of SMELLS
    look: one of LOOKS

    Returns: (level_text, reasons, actions)
    """
    level = 0
    reasons = []
    over_room_limit = False
    if place == "Room temperature":
        # Kept out the whole time: every day counts as 24 hours outside.
        hours_out = max(hours_out, days * 24)

    # 1) Clear warning signs: straight to high risk
    if smell == "Bad / sour":
        level = 2
        reasons.append("A bad or sour smell is a strong sign of spoilage.")
    if look == "Mold / slimy / bloated package":
        level = 2
        reasons.append("Mold, a slimy surface or a bloated package is visible.")

    # 2) Time out of the fridge - applies wherever it is normally kept
    if food["room_max_hours"] is not None and hours_out > food["room_max_hours"]:
        level = 2
        over_room_limit = True
        reasons.append(
            f"This food should stay at room temperature for at most "
            f"{food['room_max_hours']} hours in total; it was out for {hours_out} hours."
        )

    # 3) Storage place and time
    limit = storage_limit(food, place)
    if place == "Freezer":
        if limit is None:
            reasons.append("Freezing is not recommended for this food; quality may be affected.")
            level = max(level, 1)
        elif days > limit[1]:
            reasons.append("It has passed the recommended freezer time; taste and quality may have dropped.")
            level = max(level, 1)
    elif limit is not None:
        where = "in the fridge" if place == "Fridge" else "at room temperature"
        level = max(level, _time_level(days, limit, reasons, where))

    # 4) Mild signs: at least medium risk
    if smell == "Slightly off":
        level = max(level, 1)
        reasons.append("The smell has changed slightly.")
    if look == "Color/texture changed":
        level = max(level, 1)
        reasons.append("The color or texture has changed.")

    # 5) Uncertainty: one level up (when in doubt, throw it out)
    if "Not sure" in (smell, look):
        level = min(level + 1, 2)
        reasons.append("Some answers were uncertain, so the risk was raised by one level.")

    if not reasons:
        reasons.append("No clear warning signs were found.")

    actions = _actions(food, LEVELS[level], days, place, limit, over_room_limit)
    return LEVELS[level], reasons, actions


def storage_limit(food, place):
    """Recommended (min, max) days for this food in this place, or None."""
    if place == "Fridge":
        return food["fridge"] or food["pantry"]
    if place == "Freezer":
        return food["freezer"]
    # Room temperature: perishables have no pantry time, only the hour limit.
    if food["pantry"] is None and food["room_max_hours"] is None:
        return food["fridge"]
    return food["pantry"]


def _time_level(days, limit, reasons, where):
    low, high = limit
    if days > high:
        reasons.append(f"Recommended time {where} is {low}-{high} days; {days} days have passed.")
        return 2
    if days > low:
        reasons.append(f"It is near the end of the recommended time ({low}-{high} days).")
        return 1
    return 0


def _actions(food, level, days, place, limit, over_room_limit):
    """What the user should do next. Never tells them the food is safe."""
    category = food["category"]
    actions = []

    if level == "High":
        actions.append("Throw it away. Do not taste it to check.")
        if category == "meat_fish":
            actions.append("Wash your hands and any surface or container it touched.")
        if over_room_limit:
            actions.append("Next time, put it in the fridge within 2 hours.")
        return actions

    if level == "Medium":
        actions.append("If you eat it, eat it today. Do not save it for later.")
    else:
        if limit is not None and place != "Freezer":
            left = limit[1] - days
            if left <= 0:
                actions.append("Use it today.")
            else:
                actions.append(f"Use it within {left} day{'s' if left > 1 else ''}.")
        if place != "Freezer" and food["freezer"] is not None:
            months = food["freezer"][1] // 30
            actions.append(
                f"Not going to use it soon? Freeze it now; it keeps for about {months} "
                f"month{'s' if months > 1 else ''} in the freezer."
            )

    if place == "Freezer":
        actions.append("Thaw it in the fridge, not on the counter.")
    if category == "cooked":
        actions.append(f"Reheat only the portion you will eat, {SAFE_TEMP}. Reheat only once.")
    elif category == "meat_fish":
        actions.append("Cook it thoroughly: at least 75°C / 165°F in the center.")

    if level == "Medium":
        actions.append("If anything still seems off, throw it away.")
    return actions
