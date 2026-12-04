# FreshCheck

A question-based food safety and food waste app for students (GLB 300, Group 5).

FreshCheck never says that food is "safe". It gives a low, medium or high risk level and
follows the rule **"when in doubt, throw it out"**.

## Features

- **Spoilage test** – answer a few questions about a food and get a risk level, the reasons and what to do next.
- **Expiry reminder** – track products and see which ones expire soon.
- **Storage guide** – room, fridge and freezer times for each food, with a tip and a source.
- **Fridge map** – which shelf each food belongs on.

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
| `data/foods.csv` | The shared food table (edit in Excel, save as CSV) |
| `tests/` | Realistic and cutoff test cases: `python -m unittest discover tests -v` |

Data rows with an empty `checked_by` column are drafts and are shown with a warning in the app.
