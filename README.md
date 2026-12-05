# 🚀 Python Mini Apps

A collection of seven everyday tools in one **Streamlit** web app, written in Python.

This repository started as **my first Python project**: a single script with five simple tools. I later rebuilt it into a cleaner, tested and more capable app, while keeping the original idea.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.50%2B-FF4B4B?logo=streamlit&logoColor=white)
![Tests](https://github.com/Epoch2030/first-project/actions/workflows/tests.yml/badge.svg)

## Tools

| Tool | What it does |
| --- | --- |
| 🎲 **Dice Roller** | Roll 1–10 dice of type d4, d6, d8, d10, d12 or d20. Shows the total, roll statistics, a chart of how often each face appeared and the full history. |
| 🧮 **Calculator** | Add, subtract, multiply, divide, power and modulo, with clear error messages (e.g. division by zero) and a calculation history. |
| 🔢 **Guess the Number** | Three difficulty levels (Easy 1–50, Medium 1–100, Hard 1–500), an attempts bar, "hot/cold" hints, your list of guesses and a best score per level. |
| 🎂 **Age Calculator** | Exact age in years, months and days from a birth date, total days lived, the weekday you were born and a countdown to your next birthday (handles 29 February). |
| 📝 **To-Do List** | Add tasks, tick them off, delete them, clear completed ones and follow your progress. |
| 🔐 **Password Generator** | Cryptographically secure passwords with Python's `secrets` module. Choose length and character types, avoid look-alike characters, and see entropy, strength and an estimated crack time. Every selected character type is guaranteed to appear. |
| 📏 **Unit Converter** | Length, weight and temperature conversions, with a check for temperatures below absolute zero. |

## Getting started

Requires Python 3.10 or later.

```bash
git clone https://github.com/Epoch2030/first-project.git
cd first-project
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at `http://localhost:8501`.

## Running the tests

```bash
pip install -r requirements-dev.txt
pytest
```

There are 39 tests:

- **`tests/test_logic.py`** checks the calculations: dice rolls, every calculator operation and error case, exact age and leap-year birthdays, password rules and entropy, and unit conversions.
- **`tests/test_app.py`** uses Streamlit's `AppTest` to open every page without a browser and test real interactions, such as dividing by zero and adding and completing a task.

GitHub Actions runs all tests on Python 3.10 and 3.12 on every push and pull request.

## Project structure

```
first-project/
├── app.py                    # Streamlit interface: sidebar navigation and one function per tool
├── logic.py                  # Pure Python logic, independent of the UI
├── tests/
│   ├── test_logic.py         # Unit tests for logic.py
│   └── test_app.py           # UI tests with Streamlit AppTest
├── .streamlit/config.toml    # Dark theme
├── .github/workflows/        # CI: automated tests
├── requirements.txt          # Runtime dependency
├── requirements-dev.txt      # Test dependencies
└── pytest.ini
```

## Design choices

- **Logic separated from UI.** All calculations live in `logic.py`, so they can be tested without Streamlit and reused elsewhere.
- **State kept in `st.session_state`.** Histories, the current game, best scores and tasks survive Streamlit's reruns.
- **Forms for multi-field inputs.** The calculator, guessing game and to-do input use `st.form`, so the app only updates when you submit.
- **Security first for passwords.** The generator uses `secrets` (not `random`), which is the right choice for passwords.

## Deploy

The app can be hosted for free on [Streamlit Community Cloud](https://streamlit.io/cloud): create a new app, select this repository and set the main file to `app.py`.

## From first version to now

| First version | Now |
| --- | --- |
| 5 tools in one script | 7 tools, with UI and logic in separate files |
| One die, basic results | Up to 10 dice of 6 types, statistics, chart and history |
| 4 operations | 6 operations, formatted results and history |
| One fixed game | 3 difficulty levels, hints, attempts bar and best scores |
| Age from birth year only | Exact age from the full birth date, plus birthday facts |
| Tasks removed when checked | Complete, delete, clear completed and progress bar |
| No tests | 39 automated tests and CI |
