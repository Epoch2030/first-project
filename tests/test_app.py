"""Smoke tests that run every page of the Streamlit app headlessly."""

import pytest
from streamlit.testing.v1 import AppTest

TOOLS = [
    "🏠 Home",
    "🎲 Dice Roller",
    "🧮 Calculator",
    "🔢 Guess the Number",
    "🎂 Age Calculator",
    "📝 To-Do List",
    "🔐 Password Generator",
    "📏 Unit Converter",
]


@pytest.mark.parametrize("tool", TOOLS)
def test_every_page_renders(tool):
    at = AppTest.from_file("../app.py").run()
    at.sidebar.radio[0].set_value(tool).run()
    assert not at.exception


def test_calculator_and_division_by_zero():
    at = AppTest.from_file("../app.py").run()
    at.sidebar.radio[0].set_value("🧮 Calculator").run()
    at.number_input[0].set_value(6)
    at.number_input[1].set_value(0)
    at.selectbox[0].set_value("÷")
    at.button[0].click().run()
    assert "Division by zero" in at.error[0].value


def test_todo_add_and_complete():
    at = AppTest.from_file("../app.py").run()
    at.sidebar.radio[0].set_value("📝 To-Do List").run()
    at.text_input[0].set_value("Write README")
    at.button[0].click().run()
    assert at.checkbox[0].label == "Write README"
    at.checkbox[0].check().run()
    assert at.session_state.tasks[0]["done"] is True
