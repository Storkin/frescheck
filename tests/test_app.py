"""The spoilage test page must not give a result before the user has answered."""

import unittest
from datetime import date, timedelta
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent.parent / "app.py")


def open_page(name):
    at = AppTest.from_file(APP, default_timeout=30)
    at.session_state["_goto"] = name
    return at.run()


def click(at, label):
    next(b for b in at.button if b.label == label).click()
    return at.run()


def show_result(at):
    return click(at, "Show result")


class SpoilageTestPage(unittest.TestCase):
    def test_no_result_without_answers(self):
        at = show_result(open_page("test"))
        self.assertFalse(at.exception)
        self.assertNotIn("result", at.session_state)
        self.assertIn("Please answer first", at.warning[0].value)

    def test_result_after_answers(self):
        at = open_page("test")
        at.button_group(key="place_milk").set_value("Fridge")
        at.run()  # the days list opens after the place is chosen
        at.selectbox(key="days_milk_Fridge").set_value(1)
        at.button_group(key="smell_milk").set_value("Normal")
        at.button_group(key="look_milk").set_value("Normal")
        at = show_result(at)
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state["result"]["level"], "Low")


class AddProduct(unittest.TestCase):
    def setUp(self):
        self.at = open_page("reminder")
        self.at.selectbox(key="add_food_0").set_value("milk").run()

    def test_packaged_food_needs_only_the_date(self):
        day = date.today() + timedelta(days=4)
        self.at.date_input(key="add_expiry_0_milk").set_value(day).run()
        at = click(self.at, "Add product")
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state["items"][0]["expiry"], day.isoformat())
        self.assertIsNone(at.session_state["items"][0]["place"])

    def test_date_is_required(self):
        at = click(self.at, "Add product")
        self.assertIn("use-by date", at.warning[0].value)
        self.assertEqual(at.session_state["items"], [])

    def fill_optional(self):
        self.at.selectbox(key="add_place_0_milk").set_value("Fridge").run()
        self.at.date_input(key="add_start_0_milk").set_value(date.today()).run()

    def test_suggestion_follows_the_answers(self):
        self.fill_optional()
        expiry = self.at.date_input(key="add_expiry_0_milk")
        self.assertEqual(expiry.value, date.today() + timedelta(days=7))
        self.at.selectbox(key="add_place_0_milk").set_value("Freezer").run()
        expiry = self.at.date_input(key="add_expiry_0_milk")
        self.assertEqual(expiry.value, date.today() + timedelta(days=90))

    def test_suggestion_keeps_a_typed_date(self):
        day = date.today() + timedelta(days=4)
        self.at.date_input(key="add_expiry_0_milk").set_value(day).run()
        self.fill_optional()
        self.assertEqual(self.at.date_input(key="add_expiry_0_milk").value, day)


if __name__ == "__main__":
    unittest.main()
