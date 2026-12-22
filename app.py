"""
FreshCheck - demo app.
Run with:  python -m streamlit run app.py
"""

from datetime import date, datetime, timedelta, timezone
from html import escape

import streamlit as st

from days import day_choices, fmt_time, pick_choice
from foods import CATEGORIES, DAILY_TIPS, FRIDGE_ZONES, FoodDataError, load_foods
from items import MAX_ITEMS, MAX_NAME, calendar_file, decode_list, encode_list
from risk import (
    LEVELS, LOOKS, PLACES, SMELLS, evaluate, fmt_duration, room_limit_hours, storage_limit,
)

# Read the shared food table on every run, so edits show up without restarting the app.
try:
    FOODS = load_foods()
except FoodDataError as e:
    st.error(f"**There is a problem in the food table (data/foods.csv):** {e}")
    st.stop()
FOOD_KEYS = list(FOODS.keys())

NAVY = "#1E3A6E"
RED, AMBER, GREEN = "#B42318", "#B54708", "#1E7A3E"
RISK_STYLES = {
    "High": ("#FDECEC", RED, "High risk", "We recommend throwing it away."),
    "Medium": ("#FFF6E5", AMBER, "Medium risk", "If you are not sure, throw it away."),
    "Low": ("#ECF7EF", GREEN, "Low risk", "Based on your answers, the risk looks low."),
}

# What the "days ago" question asks about, so it fits the chosen food.
DAYS_VERB = {"dairy": "open", "meat_fish": "buy", "cooked": "cook", "produce": "buy", "bakery": "buy"}
DAYS_VERB_BY_FOOD = {
    "eggs": "buy", "boiled_eggs": "boil", "hot_dogs": "open", "deli_meat": "open",
    "cut_fruit": "cut", "pizza": "cook or buy",
}

SOON_DAYS = 3  # products with this many days left or fewer are shown as "Use soon"
OTHER = "other"  # choice for a product that is not in the food table

LOGO = (
    '<svg width="34" height="34" viewBox="0 0 24 24" aria-hidden="true">'
    f'<rect width="24" height="24" rx="6" fill="{NAVY}"/>'
    '<path d="M6.5 17.5c0-6 4-10.5 11-10.5 0 6.5-4 10.5-10 10.5" fill="#FFFFFF" opacity="0.95"/>'
    f'<path d="M6.5 17.5l6-6" stroke="{NAVY}" stroke-width="1.4" stroke-linecap="round"/>'
    "</svg>"
)

CSS = """
<style>
.block-container { padding-top: 2rem; max-width: 780px; }
h1, h2, h3 { color: #1C2433; letter-spacing: -0.01em; }
h2 [data-testid="stIconMaterial"] { color: #1E3A6E; }
.q-label { font-size: 0.875rem; margin-bottom: 0.25rem; }
.page-sub { color: #5B6475; margin-top: -0.6rem; margin-bottom: 1.4rem; }

/* Sidebar brand */
.brand { display: flex; align-items: center; gap: 10px; }
.brand-name { font-size: 1.35rem; font-weight: 700; color: #1E3A6E; line-height: 1.1; }
.brand-sub { color: #5B6475; font-size: 0.8rem; }
[data-testid="stSidebar"] { border-right: 1px solid #B4C0D6; }
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] { padding: 0.45rem 0.6rem; }
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"]:hover { background: #DCE3F0; }
hr { border-color: #B4C0D6 !important; }

/* White cards with a soft shadow */
.st-key-test_card, [data-testid="stForm"], [class*="st-key-item_"], [class*="st-key-card_"],
[data-testid="stMetric"], [data-testid="stExpander"] details {
    background: #FFFFFF;
    box-shadow: 0 1px 2px rgba(28, 36, 51, 0.06), 0 4px 14px rgba(28, 36, 51, 0.06);
}

/* Navy selections */
button[data-variant="segmented_control"][aria-checked="true"] {
    background: #1E3A6E !important; color: #FFFFFF !important; border-color: #1E3A6E !important; }
button[data-variant="segmented_control"][aria-checked="true"] * { color: #FFFFFF !important; }
[data-testid="stSelectboxVirtualDropdown"] { border: 1px solid #1E3A6E; }
[role="option"][data-hovered="true"], [role="option"][data-focused="true"] { background: #DCE3F0 !important; }
[role="option"][data-selected="true"] { background: #1E3A6E !important; }
[role="option"][data-selected="true"] * { color: #FFFFFF !important; font-weight: 600; }

/* Spoilage result */
.result { border-radius: 12px; padding: 1.3rem 1.4rem; margin-top: 1rem;
          box-shadow: 0 4px 14px rgba(28, 36, 51, 0.08); }
.result-head { display: flex; align-items: center; gap: 14px; }
.badge { width: 52px; height: 52px; border-radius: 50%; color: #FFFFFF; font-size: 1.8rem;
         font-weight: 800; display: flex; align-items: center; justify-content: center; flex: none; }
.result-title { font-size: 1.6rem; font-weight: 700; line-height: 1.1; }
.meter { display: flex; gap: 6px; margin: 1rem 0 0.2rem; }
.meter div { flex: 1; text-align: center; font-size: 0.75rem; font-weight: 600; padding: 4px 0;
             border-radius: 6px; background: rgba(255, 255, 255, 0.7); color: #8A93A3; }
.used { margin-top: 0.8rem; font-size: 0.875rem; }
.used-row { display: flex; justify-content: space-between; margin-bottom: 4px; }
.used-bar { height: 10px; border-radius: 5px; background: rgba(28, 36, 51, 0.12); overflow: hidden; }
.used-bar div { height: 100%; border-radius: 5px; }
.result ul, .todo ol { margin: 0.3rem 0 0 1.2rem; padding: 0; }
.result-label { font-weight: 600; font-size: 0.8rem; text-transform: uppercase;
                letter-spacing: 0.05em; color: #5B6475; margin-top: 0.9rem; }
.todo { background: #FFFFFF; border: 1px solid #B4C0D6; border-left: 5px solid #1E3A6E;
        border-radius: 12px; padding: 0.2rem 1.2rem 1rem; margin: 0.8rem 0 1rem;
        box-shadow: 0 1px 2px rgba(28, 36, 51, 0.06), 0 4px 14px rgba(28, 36, 51, 0.06); }
.todo li { margin-bottom: 0.25rem; }

/* Fridge map */
.fridge { border: 2px solid #B4C0D6; border-radius: 16px; padding: 6px 12px; margin-bottom: 0.6rem;
          background: #FFFFFF; box-shadow: 0 4px 14px rgba(28, 36, 51, 0.06); }
.shelf { border-radius: 8px; margin: 6px 0; padding: 10px 14px; background: #F3F5F9; color: #1C2433; }
.shelf-name { font-weight: 600; }
.shelf-name span { font-weight: 400; font-size: 0.85rem; margin-left: 8px; opacity: 0.8; }
.shelf-foods { font-size: 0.82rem; margin-top: 2px; color: #5B6475; }
.shelf.active { background: #1E3A6E; color: #FFFFFF; }
.shelf.active .shelf-foods { color: #DCE3F0; }
.shelf.active b { color: #FFFFFF; }

/* Home: how it works */
.st-key-hero_test button { padding: 0.8rem 1rem; }
.st-key-hero_test button p { font-size: 1.1rem; font-weight: 600; }
.steps { display: flex; gap: 1rem; flex-wrap: wrap; margin-bottom: 1rem; }
.step { flex: 1 1 180px; }
.step-no { display: inline-flex; width: 24px; height: 24px; border-radius: 50%; margin-right: 8px;
           align-items: center; justify-content: center; background: #1E3A6E; color: #FFFFFF;
           font-size: 0.8rem; font-weight: 700; }
.step p { color: #5B6475; font-size: 0.875rem; margin: 0.3rem 0 0; }
#result { scroll-margin-top: 4rem; }

/* Larger screens: scale text, cards and sidebar up together (Streamlit sizes are in rem) */
@media (min-width: 1200px) {
    html { font-size: 18px !important; }
    .block-container { max-width: 960px; }
}
@media (min-width: 1600px) {
    html { font-size: 20px !important; }
    .block-container { max-width: 1200px; }
}
.dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 8px; }
</style>
"""


# ---------------------------------------------------------------------- Helpers
def food_name(key):
    return FOODS[key]["name"]


def fmt_range(r):
    """(5, 7) -> "5-7 days", (60, 90) -> "2-3 months", (180, 180) -> "6 months"."""
    if r is None:
        return "Not recommended"
    low, high = r
    unit = "day"
    if low >= 30 and all(d % 30 == 0 or d == 365 for d in r):
        low, high, unit = round(low / 30), round(high / 30), "month"
    if low == high:
        return f"{low} {unit}{'' if low == 1 else 's'}"
    return f"{low}-{high} {unit}s"


def clean_days(widget_key, choices):
    """The days list also accepts a typed number: "0" becomes Today, "9" the range it is in.
    Anything else is cleared."""
    value = st.session_state[widget_key]
    if isinstance(value, str):
        value = value.strip()
        st.session_state[widget_key] = pick_choice(choices, int(value)) if value.isdecimal() else None


def page_header(icon, title, subtitle):
    st.markdown(f"## :material/{icon}: {title}")
    st.markdown(f'<div class="page-sub">{subtitle}</div>', unsafe_allow_html=True)


def draft_warning(food):
    """Team rule: data not yet checked by both reviewers is shown as a draft."""
    if not food["checked_by"]:
        st.warning(
            "Draft data: this food has not been checked by our team against its source yet.",
            icon=":material/pending:",
        )


def go_to(page_key, food_key=None):
    """Button callback: switch page, optionally with a food already selected.
    Runs before widgets are drawn, so it may set their values."""
    if food_key is not None:
        category = FOODS[food_key]["category"]
        st.session_state["test_category"] = category
        st.session_state[f"food_{category}"] = food_key
        st.session_state["guide_food"] = food_key
        st.session_state["map_food"] = food_key
        st.session_state.pop("result", None)
    st.session_state["_goto"] = page_key


# The product list belongs to the visitor's own session, so people using the app at the
# same time never see each other's products. See items.py for how it survives a reload.
def load_items():
    if "items" not in st.session_state:
        items, used, thrown = decode_list(st.query_params.get("list", ""), FOODS)
        st.session_state.update(items=items, used=used, thrown=thrown)
    return st.session_state["items"]


def save_items_in_link():
    items = load_items()
    used, thrown = st.session_state["used"], st.session_state["thrown"]
    text = ""
    if items or used or thrown:
        text = encode_list(items, used, thrown)
        if st.query_params.get("list") != text:
            st.query_params["list"] = text
    elif "list" in st.query_params:
        del st.query_params["list"]

    # Streamlit Cloud shows the app inside a frame and does not copy the link to the address
    # bar, so do it here. It is repeated because a page change rewrites the address a bit later.
    # The page name is in the script so that it runs again on every page.
    st.html(
        f"""<script>(() => {{
            const page = "{nav.url_path}", list = "{text}", top = window.parent;
            if (top === window) return;
            window.freshcheckList = list;
            const copy = () => {{
                if (window.freshcheckList !== list) return;  // a newer list has replaced this one
                try {{
                    const url = new URL(top.location.href);
                    if ((url.searchParams.get("list") || "") === list) return;
                    if (list) url.searchParams.set("list", list); else url.searchParams.delete("list");
                    top.history.replaceState(top.history.state, "", url);
                }} catch (e) {{}}  // embedded in another site: the address is not ours
            }};
            [0, 500, 1500, 3000].forEach((ms) => setTimeout(copy, ms));
        }})()</script>""",
        unsafe_allow_javascript=True,
    )


def add_item(name, expiry, food=None, place=None):
    """Returns False when the list is full."""
    items = load_items()
    if len(items) >= MAX_ITEMS:
        st.toast(f"Your list is full ({MAX_ITEMS} products).", icon=":material/warning:")
        return False
    items.append({"name": name, "expiry": expiry.isoformat(), "food": food, "place": place})
    return True


def finish_item(index, counter=None):
    """Take a product off the list; counter is "used", "thrown" or None (added by mistake)."""
    load_items().pop(index)
    if counter:
        st.session_state[counter] += 1


def freeze_item(index):
    item = load_items()[index]
    item["place"] = "Freezer"
    item["expiry"] = (date.today() + timedelta(days=FOODS[item["food"]]["freezer"][1])).isoformat()


def add_sample_items():
    for key, days in [("milk", 1), ("cooked_rice", 2), ("yogurt", 5), ("hard_cheese", 14)]:
        add_item(food_name(key), date.today() + timedelta(days=days), key, "Fridge")


def sample_button():
    st.button("Load sample products", icon=":material/playlist_add:", on_click=add_sample_items)


def expiry_status(item):
    left = (date.fromisoformat(item["expiry"]) - date.today()).days
    if left < 0:
        return left, RED, f"Expired {-left} day{'s' if left < -1 else ''} ago"
    if left == 0:
        return left, AMBER, "Expires today"
    if left <= SOON_DAYS:
        return left, AMBER, f"{left} day{'s' if left > 1 else ''} left"
    return left, GREEN, f"{left} days left"


def fmt_date(iso):
    """"2026-12-23" -> "23 Dec" (with the year when it is not this year)."""
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%b}" + (f" {d.year}" if d.year != date.today().year else "")


def item_line(item):
    _, color, msg = expiry_status(item)
    place = f' &nbsp;·&nbsp; {item["place"]}' if item["place"] else ""
    return (
        f'<span class="dot" style="background:{color}"></span>'
        f'<b>{escape(item["name"])}</b>{place} &nbsp;·&nbsp; {fmt_date(item["expiry"])} &nbsp;·&nbsp; '
        f'<span style="color:{color}">{msg}</span>'
    )


# -------------------------------------------------------------------------- Home
def home():
    page_header("home", "Welcome to FreshCheck", "Check your food, track expiry dates, waste less.")

    st.markdown(
        '<div class="steps">'
        + "".join(
            f'<div class="step"><span class="step-no">{n}</span><b>{title}</b><p>{text}</p></div>'
            for n, title, text in [
                (1, "Pick a food", f"{len(FOODS)} common foods in {len(CATEGORIES)} categories."),
                (2, "Answer a few questions", "Time, storage, smell and look."),
                (3, "See the risk level", "Low, medium or high, with the reasons and next steps."),
            ]
        )
        + "</div>",
        unsafe_allow_html=True,
    )

    st.button(
        "Run a spoilage test",
        icon=":material/science:",
        type="primary",
        width="stretch",
        on_click=go_to,
        args=("test",),
        key="hero_test",
    )

    items = load_items()
    with st.container(border=True, key="card_soon"):
        st.markdown("#### Coming up this week")
        if items:
            left = [expiry_status(i)[0] for i in items]
            c1, c2, c3 = st.columns(3)
            c1.metric("Products tracked", len(items), border=True)
            c2.metric(f"Expiring in {SOON_DAYS} days", sum(0 <= d <= SOON_DAYS for d in left), border=True)
            c3.metric("Expired", sum(d < 0 for d in left), border=True)
        week = sorted(
            (i for i in items if expiry_status(i)[0] <= 7), key=lambda x: x["expiry"]
        )
        if not items:
            st.caption("Add the food in your fridge and see here what to use first.")
        elif not week:
            st.caption("Nothing expires in the next 7 days.")
        for item in week[:5]:
            st.markdown(item_line(item), unsafe_allow_html=True)
        if len(week) > 5:
            st.caption(f"and {len(week) - 5} more...")
        with st.container(horizontal=True):
            st.button("Add a product", icon=":material/add:", on_click=go_to, args=("reminder",))
            if not items:
                sample_button()

    tip = DAILY_TIPS[date.today().toordinal() % len(DAILY_TIPS)]
    st.info(f"**Tip of the day:** {tip}", icon=":material/lightbulb:")


# ---------------------------------------------------------------- Spoilage test
def time_used(food, days, days_label, place, hours_out, hot_day):
    """Bars for the result card: (label, text, share of the limit used)."""
    bars = []
    # Only the food's own limit for this place; storage_limit may borrow another place's.
    where, limit = {
        "Fridge": ("fridge", food["fridge"]),
        "Freezer": ("freezer", food["freezer"]),
        "Room temperature": ("room", food["pantry"]),
    }[place]
    if limit is not None:
        text = f"{days_label.removesuffix(' ago')} ({where} limit: {fmt_time(limit[1])})"
        bars.append(("Storage time", text, days / limit[1]))
    if place == "Room temperature" and hours_out <= 0:
        hours_out = days * 24  # same assumption as risk.evaluate
    room_limit = room_limit_hours(food, hot_day)
    if room_limit is not None and hours_out > 0:
        bars.append((
            "Time left out", f"{fmt_duration(hours_out)} (limit: {fmt_duration(room_limit)})",
            hours_out / room_limit,
        ))
    return bars


def risk_card(level, reasons, actions, bars):
    bg, fg, title, advice = RISK_STYLES[level]
    symbol = {"High": "!", "Medium": "?", "Low": "i"}[level]
    meter = "".join(
        f'<div style="background:{RISK_STYLES[l][1]};color:#FFFFFF">{l}</div>' if l == level
        else f"<div>{l}</div>"
        for l in LEVELS
    )
    why = "".join(f"<li>{r}</li>" for r in reasons)
    # With a high risk only show the limit that was passed: a short bar next to
    # "throw it away" could look like there is time left.
    used = "".join(
        f'<div class="used"><div class="used-row"><span>{label}</span><b>{text}</b></div>'
        f'<div class="used-bar"><div style="width:{min(share, 1) * 100:.0f}%;'
        f'background:{RED if share > 1 else NAVY}"></div></div></div>'
        for label, text, share in bars if level != "High" or share > 1
    )
    todo = "".join(f"<li>{a}</li>" for a in actions)
    st.markdown(
        f'<div class="result" style="background:{bg};border-left:6px solid {fg}">'
        f'<div class="result-head"><div class="badge" style="background:{fg}">{symbol}</div>'
        f'<div><div class="result-title" style="color:{fg}">{title}</div><div>{advice}</div></div></div>'
        f'<div class="meter">{meter}</div>'
        f'{used}<div class="result-label">Why</div><ul>{why}</ul></div>'
        f'<div class="todo"><div class="result-label">What to do</div><ol>{todo}</ol></div>',
        unsafe_allow_html=True,
    )


def spoilage_test():
    page_header("science", "Spoilage test", "Answer a few questions to estimate the risk.")

    with st.container(border=True, key="test_card"):
        # Only show categories that have foods in the table.
        categories = [c for c in CATEGORIES if any(f["category"] == c for f in FOODS.values())]
        if st.session_state.get("test_category") not in categories:
            st.session_state["test_category"] = categories[0]
        category = st.segmented_control(
            "What kind of food?", categories, format_func=CATEGORIES.get, key="test_category"
        )
        if category is None:
            st.caption("Pick a food type to continue.")
            return
        keys = [k for k in FOOD_KEYS if FOODS[k]["category"] == category]
        if st.session_state.get(f"food_{category}") not in keys:
            st.session_state[f"food_{category}"] = keys[0]
        key = st.segmented_control("Which one?", keys, format_func=food_name, key=f"food_{category}")
        if key is None:
            st.caption("Pick a food to continue.")
            return
        # Nothing is pre-selected, so a result always comes from real answers.
        # The keys include the food, so choosing another food starts with empty answers.
        verb = DAYS_VERB_BY_FOOD.get(key, DAYS_VERB[category])
        place = st.segmented_control("Where was it mainly kept?", PLACES, key=f"place_{key}")
        # The list of days depends on the food and the place, so it opens after the place.
        choices = day_choices(storage_limit(FOODS[key], place)) if place else {}
        days_key = f"days_{key}_{place}"
        days = st.selectbox(
            f"When did you {verb} it?",
            list(choices), index=None, format_func=lambda d: choices.get(d, str(d)),
            placeholder="Choose, or type the number of days" if place else "First choose where it was kept",
            disabled=not place, accept_new_options=True, filter_mode="prefix",
            key=days_key, on_change=clean_days, args=(days_key, choices),
        )
        if place == "Room temperature":
            out_label = "How long has it been out in total?"
        else:
            out_label = "Was it left out at any point? Total time outside (0 if never)"
        st.markdown(f'<div class="q-label">{out_label}</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        out_h = c1.number_input("Hours", min_value=0, max_value=72, value=0, key=f"hours_{key}")
        out_m = c2.number_input("Minutes", min_value=0, max_value=59, value=0, key=f"minutes_{key}")
        hours_out = out_h + out_m / 60
        hot_day = False
        if hours_out > 0 or place == "Room temperature":
            hot_day = st.checkbox("It was a hot day (above 32 °C / 90 °F) while it was out", key=f"hot_{key}")
        smell = st.segmented_control("How does it smell?", SMELLS, key=f"smell_{key}")
        look = st.segmented_control("How does it look?", LOOKS, key=f"look_{key}")

        answers = (key, days, place, hours_out, hot_day, smell, look)
        show = st.button("Show result", type="primary", width="stretch")
        if show:
            missing = [
                label for label, answer in
                [("where it was kept", place), ("how long ago", days), ("smell", smell), ("look", look)]
                if answer is None
            ]
            if missing:
                st.warning(f"Please answer first: {', '.join(missing)}.", icon=":material/edit:")
                st.session_state.pop("result", None)
            else:
                level, reasons, actions = evaluate(
                    FOODS[key], days, place, hours_out, smell, look, hot_day=hot_day
                )
                st.session_state["result"] = {
                    "answers": answers, "days": days, "place": place,
                    "level": level, "reasons": reasons, "actions": actions,
                    "bars": time_used(FOODS[key], days, choices[days], place, hours_out, hot_day),
                }

    result = st.session_state.get("result")
    # Hide the result once any answer changes, so it always matches the answers above.
    if not result or result["answers"] != answers:
        return

    st.markdown('<div id="result"></div>', unsafe_allow_html=True)
    risk_card(result["level"], result["reasons"], result["actions"], result["bars"])
    draft_warning(FOODS[key])

    # Links to the other pages
    limit = storage_limit(FOODS[key], result["place"])
    can_track = result["level"] != "High" and limit is not None and result["place"] != "Freezer"
    c1, c2 = st.columns(2) if can_track else (None, st.container())
    if can_track:
        left = max(limit[1] - result["days"], 0)
        if c1.button("Add to expiry reminder", icon=":material/event:", width="stretch"):
            if add_item(food_name(key), date.today() + timedelta(days=left), key, result["place"]):
                st.toast(f"{food_name(key)} added to your expiry reminder.", icon=":material/check:")
    if result["level"] != "High":  # no storage advice for food we say to throw away
        c2.button(
            "Where does it go in the fridge?",
            icon=":material/kitchen:",
            width="stretch",
            on_click=go_to,
            args=("map", key),
        )

    st.caption(
        "This result is an estimate, not a safety guarantee. Some bacteria do not "
        "change smell or appearance. When in doubt, throw it out."
    )
    if show:
        # The result is below the questions: bring it into view.
        st.html(
            "<script>setTimeout(() => document.getElementById('result')"
            "?.scrollIntoView({behavior: 'smooth', block: 'start'}), 200)</script>",
            unsafe_allow_javascript=True,
        )


# -------------------------------------------------------------- Expiry reminder
def place_limits(food):
    """The food's own day limits: {place: (min, max)}, without the places it has none for."""
    limits = {"Fridge": food["fridge"], "Freezer": food["freezer"], "Room temperature": food["pantry"]}
    return {place: limits[place] for place in PLACES if limits[place]}


def suggest_expiry(form, food):
    """Fill in the date once place and start are known, but keep a date the user typed."""
    place = st.session_state.get(f"add_place_{form}")
    start = st.session_state.get(f"add_start_{form}")
    current = st.session_state.get(f"add_expiry_{form}")
    if current is not None and current != st.session_state.get("suggested"):
        return
    suggested = None
    if place and start:
        suggested = start + timedelta(days=place_limits(FOODS[food])[place][1])
    st.session_state["suggested"] = suggested
    st.session_state[f"add_expiry_{form}"] = suggested


def add_product_card():
    # A new number in the widget keys gives an empty form after each added product.
    n = st.session_state.setdefault("add_count", 0)
    with st.container(border=True, key="card_add"):
        st.markdown("#### Add a product")
        food = st.selectbox(
            "Product", [OTHER, *FOOD_KEYS], index=None, key=f"add_food_{n}",
            format_func=lambda k: "Other (type the name)" if k == OTHER else food_name(k),
            placeholder="Choose a food or type to search",
        )
        name, place, expiry = "", None, None
        form = f"{n}_{food}"
        if food == OTHER:
            name = st.text_input(
                "Product name", placeholder="e.g. Orange juice", max_chars=MAX_NAME, key=f"add_name_{n}"
            ).strip()
        elif food:
            name = food_name(food)
        if food:
            expiry = st.date_input("Use it by", value=None, format="DD/MM/YYYY", key=f"add_expiry_{form}")
        if food and food != OTHER:
            st.caption("Packaged food? Enter the date on the package. No date? Fill in these two and we suggest one:")
            limits = place_limits(FOODS[food])
            verb = DAYS_VERB_BY_FOOD.get(food, DAYS_VERB[FOODS[food]["category"]])
            suggest = {"on_change": suggest_expiry, "args": (form, food)}
            c1, c2 = st.columns(2)
            place = c1.selectbox(
                "Where do you keep it? (optional)", list(limits), index=None,
                placeholder="Choose a place", key=f"add_place_{form}", **suggest,
            )
            start = c2.date_input(
                f"When did you {verb} it? (optional)", value=None, max_value="today",
                format="DD/MM/YYYY", key=f"add_start_{form}", **suggest,
            )
            if place and start and expiry == st.session_state.get("suggested"):
                st.caption(f"Suggested from our food table: up to {fmt_time(limits[place][1])} ({place.lower()}).")
        if st.button("Add product", type="primary", icon=":material/add:"):
            if not food:
                st.warning("Please choose a product first.", icon=":material/edit:")
            elif not name:
                st.warning("Please type the product name.", icon=":material/edit:")
            elif expiry is None:
                st.warning("Please enter the use-by date.", icon=":material/edit:")
            elif add_item(name, expiry, None if food == OTHER else food, place):
                st.session_state["add_count"] += 1
                st.session_state.pop("suggested", None)
                st.toast(f"{name} added.", icon=":material/check:")
                st.rerun()


def item_card(i, item):
    left = expiry_status(item)[0]
    food = FOODS.get(item["food"])
    with st.container(border=True, key=f"item_{i}"):
        st.markdown(item_line(item), unsafe_allow_html=True)
        with st.container(horizontal=True, gap="small"):
            st.button("Used it", key=f"used_{i}", icon=":material/check:", on_click=finish_item, args=(i, "used"))
            st.button(
                "Threw it away", key=f"thrown_{i}", icon=":material/delete:",
                on_click=finish_item, args=(i, "thrown"),
            )
            if food and left <= SOON_DAYS:
                st.button(
                    "Test this food", key=f"test_{i}", icon=":material/science:",
                    on_click=go_to, args=("test", item["food"]),
                )
                if left >= 0 and food["freezer"] and item["place"] != "Freezer":
                    st.button(
                        "I froze it", key=f"freeze_{i}", icon=":material/ac_unit:",
                        help=f"Keeps for up to {fmt_time(food['freezer'][1])} in the freezer. Updates the date.",
                        on_click=freeze_item, args=(i,),
                    )
            st.button(
                "Remove", key=f"remove_{i}", type="tertiary", help="Added by mistake: not counted.",
                on_click=finish_item, args=(i,),
            )


def expiry_reminder():
    page_header("event", "Expiry reminder", "Track your products and see what to use first.")
    items = load_items()

    used, thrown = st.session_state["used"], st.session_state["thrown"]
    if used or thrown:
        c1, c2, c3 = st.columns(3)
        c1.metric("Used", used, border=True)
        c2.metric("Thrown away", thrown, border=True)
        c3.metric("Not wasted", f"{used / (used + thrown):.0%}", border=True)

    add_product_card()

    if not items:
        st.markdown("#### Your products")
        st.caption("No products added yet.")
        sample_button()
        return

    items.sort(key=lambda x: x["expiry"])
    groups = {"Expired": [], "Use soon": [], "Later": []}
    for i, item in enumerate(items):
        left = expiry_status(item)[0]
        groups["Expired" if left < 0 else "Use soon" if left <= SOON_DAYS else "Later"].append((i, item))
    for title, group in groups.items():
        if group:
            st.markdown(f"#### {title} ({len(group)})")
            for i, item in group:
                item_card(i, item)

    upcoming = [i for i in items if expiry_status(i)[0] >= 0]
    if upcoming:
        st.download_button(
            "Add to my calendar", calendar_file(upcoming, datetime.now(timezone.utc)),
            file_name="freshcheck.ics", mime="text/calendar", icon=":material/calendar_add_on:",
            on_click="ignore",
        )
        st.caption("Downloads a calendar file. Open it to get an alert the evening before each date.")
    st.caption(
        "Your list is saved in the link of this page: bookmark it to come back later. "
        "Anyone you send the link to can see the list."
    )


# ---------------------------------------------------------------- Storage guide
def storage_guide():
    page_header("kitchen", "Storage guide", "Where to keep each food and for how long.")

    key = st.selectbox(
        "Food (type to search)", FOOD_KEYS, format_func=food_name, key="guide_food"
    )
    f = FOODS[key]
    if f["pantry"]:
        room = fmt_range(f["pantry"])
    elif f["room_max_hours"]:
        room = f"Max {f['room_max_hours']} hours"
    else:
        room = "Not recommended"
    c1, c2, c3 = st.columns(3)
    c1.metric("Room / pantry", room, border=True)
    c2.metric("Fridge", fmt_range(f["fridge"]), border=True)
    c3.metric("Freezer", fmt_range(f["freezer"]), border=True)
    st.info(f["tip"], icon=":material/lightbulb:")
    if f["source"]:
        st.caption(f"Source: {f['source']}")
    draft_warning(f)

    c1, c2 = st.columns(2)
    c1.button(
        "Test this food",
        icon=":material/science:",
        width="stretch",
        on_click=go_to,
        args=("test", key),
    )
    c2.button(
        "Where does it go in the fridge?",
        icon=":material/grid_view:",
        width="stretch",
        on_click=go_to,
        args=("map", key),
    )

    with st.expander("All foods"):
        st.dataframe(
            [
                {
                    "Food": v["name"],
                    "Pantry": fmt_range(v["pantry"]),
                    "Fridge": fmt_range(v["fridge"]),
                    "Freezer": fmt_range(v["freezer"]),
                    "Source": v["source"],
                    "Checked by": v["checked_by"] or "Not yet (draft)",
                }
                for v in FOODS.values()
            ],
            hide_index=True,
            width="stretch",
            height=36 * (len(FOODS) + 1) + 3,  # show every row without an inner scrollbar
        )


# -------------------------------------------------------------------- Fridge map
def fridge_map():
    page_header("grid_view", "Fridge map", "Pick a food to see where it belongs.")

    key = st.selectbox("Food (type to search)", FOOD_KEYS, format_func=food_name, key="map_food")
    target = FOODS[key]["zone"]

    if target == "outside":
        st.warning(f"{food_name(key)} should not go in the fridge; keep it in a cool, dry place.")

    # Simple placeholder drawing. To be replaced by the Architecture team's SVG design.
    shelves = ""
    for zone, label in FRIDGE_ZONES.items():
        place, _, use = label.partition(" - ")
        here = ", ".join(
            f"<b>{f['name']}</b>" if k == key else f["name"]
            for k, f in FOODS.items() if f["zone"] == zone
        )
        shelves += (
            f'<div class="shelf{" active" if zone == target else ""}">'
            f'<div class="shelf-name">{place}<span>{use}</span></div>'
            f'<div class="shelf-foods">{here}</div></div>'
        )
    st.markdown(f'<div class="fridge">{shelves}</div>', unsafe_allow_html=True)
    st.caption(FOODS[key]["tip"])

    c1, c2 = st.columns(2)
    c1.button(
        "Storage times",
        icon=":material/kitchen:",
        width="stretch",
        on_click=go_to,
        args=("guide", key),
    )
    c2.button(
        "Test this food",
        icon=":material/science:",
        width="stretch",
        on_click=go_to,
        args=("test", key),
    )


# ------------------------------------------------------------------------- About
def about():
    page_header("info", "About FreshCheck", "Why we built it, where the data comes from and what we found.")

    with st.container(border=True, key="card_why"):
        st.markdown("#### Why FreshCheck?")
        st.markdown(
            "Food can look and smell normal and still contain harmful bacteria. FreshCheck helps "
            "students decide what to do with their food by asking about time, storage, smell and "
            "look. It never says that food is safe: when in doubt, throw it out."
        )
        st.markdown(
            "- **SDG 3, target 3.3:** notice risky food before eating it.\n"
            "- **SDG 12, target 12.3:** keep food longer and throw away less."
        )

    with st.container(border=True, key="card_data"):
        st.markdown("#### Where the data comes from")
        st.markdown(
            f"The storage times of our {len(FOODS)} foods come from two official U.S. sources:\n"
            "- [USDA FoodKeeper](https://www.foodsafety.gov/keep-food-safe/foodkeeper-app)\n"
            "- [FoodSafety.gov Cold Food Storage Chart]"
            "(https://www.foodsafety.gov/food-safety-charts/cold-food-storage-charts)\n\n"
            "The source of each food is shown in the Storage guide."
        )

    with st.container(border=True, key="card_pilot"):
        st.markdown("#### Pilot study")
        st.caption("20 university students, two weeks")
        c1, c2 = st.columns(2)
        c1.metric("Food waste records", "100 → 60", "-40%", delta_color="inverse", border=True)
        c2.metric("Average quiz score (out of 10)", "6.92 → 8.75", "+1.83", border=True)
        st.caption("Quiz scores are from the 12 participants whose two quizzes could be matched.")

    with st.container(border=True, key="card_limits"):
        st.markdown("#### Limitations")
        st.markdown(
            "- The pilot was small and short, so we cannot say that FreshCheck alone caused these changes.\n"
            "- The result is an estimate based on the user's answers, not a laboratory test.\n"
            "- Some bacteria do not change how food smells or looks."
        )


# -------------------------------------------------------------------------- Main
st.set_page_config(page_title="FreshCheck", page_icon=":material/eco:", layout="centered")
st.markdown(CSS, unsafe_allow_html=True)

PAGES = {
    "home": st.Page(home, title="Home", icon=":material/home:", url_path="home", default=True),
    "test": st.Page(spoilage_test, title="Spoilage test", icon=":material/science:", url_path="test"),
    "reminder": st.Page(expiry_reminder, title="Expiry reminder", icon=":material/event:", url_path="reminder"),
    "guide": st.Page(storage_guide, title="Storage guide", icon=":material/kitchen:", url_path="guide"),
    "map": st.Page(fridge_map, title="Fridge map", icon=":material/grid_view:", url_path="map"),
    "about": st.Page(about, title="About", icon=":material/info:", url_path="about"),
}
nav = st.navigation(list(PAGES.values()), position="hidden")
if "_goto" in st.session_state:
    st.switch_page(PAGES[st.session_state.pop("_goto")])

# Highlight the current page in the sidebar (the default page's link has an empty href).
active_href = "" if nav is PAGES["home"] else nav.url_path
st.markdown(
    f'<style>[data-testid="stSidebar"] a[href="{active_href}"] '
    f"{{ background: {NAVY} !important; }}"
    f'[data-testid="stSidebar"] a[href="{active_href}"] * {{ color: #FFFFFF !important; }}</style>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown(
        f'<div class="brand">{LOGO}<div><div class="brand-name">FreshCheck</div>'
        f'<div class="brand-sub">When in doubt, throw it out.</div></div></div>',
        unsafe_allow_html=True,
    )
    st.divider()
    for page in PAGES.values():
        st.page_link(page)

nav.run()
save_items_in_link()
