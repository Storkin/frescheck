"""
FreshCheck - demo app.
Run with:  python -m streamlit run app.py
"""

from datetime import date, timedelta
from html import escape

import streamlit as st

from foods import CATEGORIES, DAILY_TIPS, FRIDGE_ZONES, FoodDataError, load_foods
from risk import LEVELS, LOOKS, PLACES, SMELLS, evaluate, storage_limit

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

LOGO = (
    '<svg width="34" height="34" viewBox="0 0 24 24" aria-hidden="true">'
    f'<rect width="24" height="24" rx="6" fill="{NAVY}"/>'
    '<path d="M6.5 17.5c0-6 4-10.5 11-10.5 0 6.5-4 10.5-10 10.5" fill="#FFFFFF" opacity="0.95"/>'
    f'<path d="M6.5 17.5l6-6" stroke="{NAVY}" stroke-width="1.4" stroke-linecap="round"/>'
    "</svg>"
)

CSS = """
<style>
.block-container { padding-top: 2.5rem; max-width: 780px; }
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
.steps { display: flex; gap: 1rem; flex-wrap: wrap; margin-bottom: 0.4rem; }
.step { flex: 1 1 180px; }
.step-no { display: inline-flex; width: 24px; height: 24px; border-radius: 50%; margin-right: 8px;
           align-items: center; justify-content: center; background: #1E3A6E; color: #FFFFFF;
           font-size: 0.8rem; font-weight: 700; }
.step p { color: #5B6475; font-size: 0.875rem; margin: 0.3rem 0 0; }
#result { scroll-margin-top: 4rem; }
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


# The product list belongs to the visitor's own session, so people using the app at
# the same time never see each other's products. It is cleared when the page is reloaded.
def load_items():
    return st.session_state.setdefault("items", [])


def add_item(name, expiry):
    load_items().append({"name": name, "expiry": expiry.isoformat()})


def add_sample_items():
    for name, days in [("Milk", 1), ("Cooked rice", 2), ("Yogurt", 5), ("Hard cheese", 14)]:
        add_item(name, date.today() + timedelta(days=days))


def sample_button():
    st.button("Load sample products", icon=":material/playlist_add:", on_click=add_sample_items)


def expiry_status(item):
    left = (date.fromisoformat(item["expiry"]) - date.today()).days
    if left < 0:
        return left, RED, f"Expired {-left} day{'s' if left < -1 else ''} ago"
    if left == 0:
        return left, AMBER, "Expires today"
    if left <= 2:
        return left, AMBER, f"{left} day{'s' if left > 1 else ''} left"
    return left, GREEN, f"{left} days left"


def item_line(item):
    _, color, msg = expiry_status(item)
    return (
        f'<span class="dot" style="background:{color}"></span>'
        f'<b>{escape(item["name"])}</b> &nbsp;·&nbsp; {item["expiry"]} &nbsp;·&nbsp; '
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

    items = load_items()
    soon = [i for i in items if 0 <= expiry_status(i)[0] <= 3]
    expired = [i for i in items if expiry_status(i)[0] < 0]
    c1, c2, c3 = st.columns(3)
    c1.metric("Products tracked", len(items), border=True)
    c2.metric("Expiring in 3 days", len(soon), border=True)
    c3.metric("Expired", len(expired), border=True)

    c1, c2 = st.columns(2)
    c1.button(
        "Run a spoilage test",
        icon=":material/science:",
        type="primary",
        width="stretch",
        on_click=go_to,
        args=("test",),
    )
    c2.button(
        "Add a product",
        icon=":material/add:",
        width="stretch",
        on_click=go_to,
        args=("reminder",),
    )

    with st.container(border=True, key="card_soon"):
        st.markdown("#### Coming up this week")
        week = sorted(
            (i for i in items if expiry_status(i)[0] <= 7), key=lambda x: x["expiry"]
        )
        if not items:
            st.caption("You are not tracking any products yet.")
            sample_button()
        elif not week:
            st.caption("Nothing expires in the next 7 days.")
        for item in week[:5]:
            st.markdown(item_line(item), unsafe_allow_html=True)
        if len(week) > 5:
            st.caption(f"and {len(week) - 5} more...")

    tip = DAILY_TIPS[date.today().toordinal() % len(DAILY_TIPS)]
    st.info(f"**Tip of the day:** {tip}", icon=":material/lightbulb:")


# ---------------------------------------------------------------- Spoilage test
def risk_card(level, reasons, actions):
    bg, fg, title, advice = RISK_STYLES[level]
    symbol = {"High": "!", "Medium": "?", "Low": "i"}[level]
    meter = "".join(
        f'<div style="background:{RISK_STYLES[l][1]};color:#FFFFFF">{l}</div>' if l == level
        else f"<div>{l}</div>"
        for l in LEVELS
    )
    why = "".join(f"<li>{r}</li>" for r in reasons)
    todo = "".join(f"<li>{a}</li>" for a in actions)
    st.markdown(
        f'<div class="result" style="background:{bg};border-left:6px solid {fg}">'
        f'<div class="result-head"><div class="badge" style="background:{fg}">{symbol}</div>'
        f'<div><div class="result-title" style="color:{fg}">{title}</div><div>{advice}</div></div></div>'
        f'<div class="meter">{meter}</div>'
        f'<div class="result-label">Why</div><ul>{why}</ul></div>'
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
        days = st.number_input(
            "How many days ago was it cooked or opened?", min_value=0, max_value=365, value=1
        )
        place = st.segmented_control("Where was it mainly kept?", PLACES, default=PLACES[0])
        if place == "Room temperature":
            out_label = "How long has it been out in total?"
        else:
            out_label = "Was it left out at any point? Total time outside (0 if never)"
        st.markdown(f'<div class="q-label">{out_label}</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        out_h = c1.number_input("Hours", min_value=0, max_value=72, value=0)
        out_m = c2.number_input("Minutes", min_value=0, max_value=59, value=0)
        hours_out = out_h + out_m / 60
        hot_day = False
        if hours_out > 0 or place == "Room temperature":
            hot_day = st.checkbox("It was a hot day (above 32 °C / 90 °F) while it was out")
        smell = st.segmented_control("How does it smell?", SMELLS, default=SMELLS[0])
        look = st.segmented_control("How does it look?", LOOKS, default=LOOKS[0])

        answers = (key, days, place, hours_out, hot_day, smell, look)
        show = st.button("Show result", type="primary", width="stretch")
        if show:
            if None in (key, place, smell, look):
                st.info("Please answer all questions.")
                st.session_state.pop("result", None)
            else:
                level, reasons, actions = evaluate(
                    FOODS[key], days, place, hours_out, smell, look, hot_day=hot_day
                )
                st.session_state["result"] = {
                    "answers": answers, "days": days, "place": place,
                    "level": level, "reasons": reasons, "actions": actions,
                }

    result = st.session_state.get("result")
    # Hide the result once any answer changes, so it always matches the answers above.
    if not result or result["answers"] != answers:
        return

    st.markdown('<div id="result"></div>', unsafe_allow_html=True)
    risk_card(result["level"], result["reasons"], result["actions"])
    draft_warning(FOODS[key])

    # Links to the other pages
    limit = storage_limit(FOODS[key], result["place"])
    can_track = result["level"] != "High" and limit is not None and result["place"] != "Freezer"
    c1, c2 = st.columns(2) if can_track else (None, st.container())
    if can_track:
        left = max(limit[1] - result["days"], 0)
        if c1.button("Add to expiry reminder", icon=":material/event:", width="stretch"):
            add_item(food_name(key), date.today() + timedelta(days=left))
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
def expiry_reminder():
    page_header("event", "Expiry reminder", "Track your products and see what expires soon.")

    with st.form("add_item", clear_on_submit=True, border=True):
        c1, c2 = st.columns([2, 1])
        name = c1.text_input("Product name", placeholder="e.g. Milk")
        expiry = c2.date_input("Expiry date", value=date.today())
        if st.form_submit_button("Add product", type="primary") and name.strip():
            add_item(name.strip(), expiry)

    items = load_items()
    items.sort(key=lambda x: x["expiry"])
    st.markdown("#### Your products")
    if not items:
        st.caption("No products added yet.")
        sample_button()
    for i, item in enumerate(items):
        with st.container(border=True, key=f"item_{i}"):
            c1, c2 = st.columns([5, 1], vertical_alignment="center")
            c1.markdown(item_line(item), unsafe_allow_html=True)
            if c2.button("Remove", key=f"remove_{i}", type="tertiary"):
                items.pop(i)
                st.rerun()
    st.caption("Your list is private to this visit and is cleared when you reload the page.")
    st.caption("The mobile version will send notifications for products about to expire.")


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


# -------------------------------------------------------------------------- Main
st.set_page_config(page_title="FreshCheck", page_icon=":material/eco:", layout="centered")
st.markdown(CSS, unsafe_allow_html=True)

PAGES = {
    "home": st.Page(home, title="Home", icon=":material/home:", url_path="home", default=True),
    "test": st.Page(spoilage_test, title="Spoilage test", icon=":material/science:", url_path="test"),
    "reminder": st.Page(expiry_reminder, title="Expiry reminder", icon=":material/event:", url_path="reminder"),
    "guide": st.Page(storage_guide, title="Storage guide", icon=":material/kitchen:", url_path="guide"),
    "map": st.Page(fridge_map, title="Fridge map", icon=":material/grid_view:", url_path="map"),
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
