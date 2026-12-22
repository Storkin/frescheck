# FreshCheck

A question-based food safety and food waste app for students (GLB 300, Group 5).

FreshCheck never says that food is "safe". It gives a low, medium or high risk level and
follows the rule **"when in doubt, throw it out"**.

## Features

- **Spoilage test** – answer a few questions about a food and get a risk level, the reasons and what to do next.
- **Expiry reminder** – use-by dates from the food table, used / thrown away counts and a calendar file. The list is kept in the page link.
- **Storage guide** – room, fridge and freezer times for each food, with a tip and a source.
- **Fridge map** – which shelf each food belongs on.
- **About** – why we built it, data sources, pilot results and limitations.

## Run it on your computer

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Project files

| File | What it holds |
|---|---|
| `app.py` | The screens of the app |
| `risk.py` | The spoilage test rules |
| `foods.py` | Reads and checks the food table |
| `days.py` | The choices in the "how long ago" list |
| `items.py` | The product list: saving it in the link, calendar file |
| `data/foods.csv` | The shared food table (edit in Excel, save as CSV) |
| `tests/` | Realistic and cutoff test cases, and checks of the test page: `python -m unittest discover tests -v` |

Data rows with an empty `checked_by` column are drafts and are shown with a warning in the app.
