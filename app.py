"""Python Mini Apps — a small Streamlit toolkit.

Run with:  streamlit run app.py
"""

from __future__ import annotations

import random
from collections import Counter
from datetime import date

import streamlit as st

import logic

st.set_page_config(page_title="Python Mini Apps", page_icon="🚀", layout="centered")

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


def init_state() -> None:
    defaults = {
        "dice_history": [],
        "calc_history": [],
        "tasks": [],
        "task_id": 0,
        "guess_best": {},
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------


def home() -> None:
    st.title("🚀 Python Mini Apps")
    st.write(
        "A collection of small everyday tools built with **Python** and **Streamlit**. "
        "Pick a tool from the sidebar to get started."
    )
    cols = st.columns(2)
    descriptions = {
        "🎲 Dice Roller": "Roll up to 10 dice (d4 to d20) and track your history.",
        "🧮 Calculator": "Six operations with a running history.",
        "🔢 Guess the Number": "Three difficulty levels, hints and best scores.",
        "🎂 Age Calculator": "Exact age, total days lived and next birthday.",
        "📝 To-Do List": "Add, complete and delete tasks with a progress bar.",
        "🔐 Password Generator": "Secure passwords with an entropy-based strength check.",
        "📏 Unit Converter": "Length, weight and temperature conversions.",
    }
    for i, (name, text) in enumerate(descriptions.items()):
        with cols[i % 2].container(border=True):
            st.markdown(f"**{name}**")
            st.caption(text)


def dice_roller() -> None:
    st.header("🎲 Dice Roller")
    col1, col2 = st.columns(2)
    count = col1.number_input("Number of dice", min_value=1, max_value=10, value=2, step=1)
    sides = col2.selectbox("Die type", logic.DICE_SIDES, index=1, format_func=lambda s: f"d{s}")

    if st.button("Roll the dice", type="primary"):
        rolls = logic.roll_dice(int(count), int(sides))
        st.session_state.dice_history.insert(0, {"dice": f"{count}d{sides}", "rolls": rolls, "total": sum(rolls)})

    history = st.session_state.dice_history
    if history:
        last = history[0]
        st.success(f"You rolled **{', '.join(map(str, last['rolls']))}** → total **{last['total']}**")

        st.subheader("Statistics")
        c1, c2, c3 = st.columns(3)
        totals = [h["total"] for h in history]
        c1.metric("Rolls", len(history))
        c2.metric("Average total", f"{sum(totals) / len(totals):.1f}")
        c3.metric("Highest total", max(totals))

        faces = Counter(v for h in history for v in h["rolls"])
        st.caption("How often each face came up")
        st.bar_chart({"Count": {str(k): faces[k] for k in sorted(faces)}})

        with st.expander("Roll history"):
            st.dataframe(
                [{"Dice": h["dice"], "Rolls": ", ".join(map(str, h["rolls"])), "Total": h["total"]} for h in history],
                hide_index=True,
                width="stretch",
            )
        if st.button("Clear history"):
            st.session_state.dice_history = []
            st.rerun()


def calculator() -> None:
    st.header("🧮 Calculator")
    with st.form("calculator"):
        col1, col2, col3 = st.columns([3, 2, 3])
        a = col1.number_input("First number", value=0.0, format="%g")
        op = col2.selectbox("Operator", list(logic.OPERATORS), format_func=lambda o: f"{o}  {logic.OPERATORS[o]}")
        b = col3.number_input("Second number", value=0.0, format="%g")
        submitted = st.form_submit_button("Calculate", type="primary")

    if submitted:
        try:
            result = logic.calculate(a, b, op)
        except ValueError as err:
            st.error(str(err))
        else:
            expression = f"{logic.format_number(a)} {op} {logic.format_number(b)} = {logic.format_number(result)}"
            st.success(expression)
            st.session_state.calc_history.insert(0, expression)

    if st.session_state.calc_history:
        st.subheader("History")
        for line in st.session_state.calc_history[:10]:
            st.text(line)
        if st.button("Clear history"):
            st.session_state.calc_history = []
            st.rerun()


def new_guess_game(difficulty: logic.Difficulty) -> None:
    st.session_state.guess_game = {
        "difficulty": difficulty.name,
        "secret": random.randint(1, difficulty.maximum),
        "attempts_left": difficulty.attempts,
        "guesses": [],
        "status": "playing",
    }


def guess_the_number() -> None:
    st.header("🔢 Guess the Number")
    level = st.radio("Difficulty", list(logic.DIFFICULTIES), horizontal=True)
    difficulty = logic.DIFFICULTIES[level]

    game = st.session_state.get("guess_game")
    if game is None or game["difficulty"] != level:
        new_guess_game(difficulty)
        game = st.session_state.guess_game

    st.write(f"I picked a number between **1 and {difficulty.maximum}**. You have **{difficulty.attempts}** tries.")

    if game["status"] == "playing":
        with st.form("guess", clear_on_submit=True):
            guess = st.number_input("Your guess", min_value=1, max_value=difficulty.maximum, step=1)
            if st.form_submit_button("Guess", type="primary"):
                guess = int(guess)
                result = logic.guess_feedback(guess, game["secret"])
                game["attempts_left"] -= 1
                game["guesses"].append((guess, result))
                if result == "correct":
                    game["status"] = "won"
                    used = difficulty.attempts - game["attempts_left"]
                    best = st.session_state.guess_best.get(level)
                    if best is None or used < best:
                        st.session_state.guess_best[level] = used
                elif game["attempts_left"] == 0:
                    game["status"] = "lost"

    st.progress(game["attempts_left"] / difficulty.attempts, text=f"Attempts left: {game['attempts_left']}")

    if game["guesses"]:
        last_guess, last_result = game["guesses"][-1]
        if game["status"] == "won":
            st.balloons()
            st.success(f"🎉 Correct! The number was {game['secret']}. You needed {len(game['guesses'])} tries.")
        elif game["status"] == "lost":
            st.error(f"No tries left. The number was **{game['secret']}**.")
        else:
            direction = "Too low ⬆️ Try a bigger number." if last_result == "low" else "Too high ⬇️ Try a smaller number."
            hint = logic.guess_hint(last_guess, game["secret"], difficulty.maximum)
            st.warning(f"{last_guess}: {direction}  {hint}")

        st.caption("Your guesses: " + ", ".join(str(g) for g, _ in game["guesses"]))

    best = st.session_state.guess_best.get(level)
    if best:
        st.caption(f"🏆 Best score on {level}: {best} tries")

    if st.button("New game"):
        new_guess_game(difficulty)
        st.rerun()


def age_calculator() -> None:
    st.header("🎂 Age Calculator")
    birth = st.date_input(
        "Date of birth",
        value=date(2000, 1, 1),
        min_value=date(1900, 1, 1),
        max_value=date.today(),
        format="DD.MM.YYYY",
    )
    details = logic.age_details(birth)

    st.success(f"You are **{details.years} years, {details.months} months and {details.days} days** old.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Days lived", f"{details.total_days:,}")
    c2.metric("Born on a", details.weekday_born)
    if details.days_to_next_birthday == 0:
        c3.metric("Birthday", "Today! 🎉")
        st.balloons()
    else:
        c3.metric(f"Until you turn {details.next_age}", f"{details.days_to_next_birthday} days")


def todo_list() -> None:
    st.header("📝 To-Do List")
    with st.form("add_task", clear_on_submit=True):
        col1, col2 = st.columns([4, 1])
        text = col1.text_input("New task", label_visibility="collapsed", placeholder="What do you need to do?")
        if col2.form_submit_button("Add", type="primary", width="stretch") and text.strip():
            st.session_state.task_id += 1
            st.session_state.tasks.append({"id": st.session_state.task_id, "text": text.strip(), "done": False})

    tasks = st.session_state.tasks
    if not tasks:
        st.info("No tasks yet. Add your first one above.")
        return

    done = sum(t["done"] for t in tasks)
    st.progress(done / len(tasks), text=f"{done} of {len(tasks)} done")

    for task in list(tasks):
        col1, col2 = st.columns([6, 1])
        task["done"] = col1.checkbox(task["text"], value=task["done"], key=f"task_{task['id']}")
        if col2.button("🗑️", key=f"delete_{task['id']}", help="Delete task"):
            st.session_state.tasks = [t for t in tasks if t["id"] != task["id"]]
            st.rerun()

    if done and st.button("Clear completed"):
        st.session_state.tasks = [t for t in tasks if not t["done"]]
        st.rerun()


def password_generator() -> None:
    st.header("🔐 Password Generator")
    length = st.slider("Length", min_value=6, max_value=64, value=16)
    col1, col2 = st.columns(2)
    lower = col1.checkbox("Lowercase (a–z)", value=True)
    upper = col1.checkbox("Uppercase (A–Z)", value=True)
    digits = col2.checkbox("Numbers (0–9)", value=True)
    symbols = col2.checkbox("Symbols (!@#…)", value=True)
    avoid = st.checkbox("Avoid look-alike characters (O, 0, l, 1)")

    if st.button("Generate", type="primary") or "password" not in st.session_state:
        try:
            st.session_state.password = logic.generate_password(length, lower, upper, digits, symbols, avoid)
        except ValueError as err:
            st.error(str(err))
            return

    st.code(st.session_state.password, language=None)

    pool = logic.build_pool(lower, upper, digits, symbols, avoid)
    entropy = logic.password_entropy(length, len(pool))
    label = logic.strength_label(entropy)
    st.progress(min(entropy / 100, 1.0), text=f"Strength: {label} ({entropy:.0f} bits)")
    st.caption(f"Estimated time to crack at 10 billion guesses per second: {logic.crack_time(entropy)}")


def unit_converter() -> None:
    st.header("📏 Unit Converter")
    category = st.radio("Category", list(logic.UNIT_CATEGORIES), horizontal=True)
    units = logic.UNIT_CATEGORIES[category]
    col1, col2, col3 = st.columns([2, 2, 2])
    value = col1.number_input("Value", value=1.0, format="%g")
    from_unit = col2.selectbox("From", units, index=0)
    to_unit = col3.selectbox("To", units, index=1)

    try:
        result = logic.convert(value, category, from_unit, to_unit)
    except ValueError as err:
        st.error(str(err))
    else:
        st.success(f"{logic.format_number(value)} {from_unit} = **{logic.format_number(result, 4)} {to_unit}**")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

PAGES = {
    "🏠 Home": home,
    "🎲 Dice Roller": dice_roller,
    "🧮 Calculator": calculator,
    "🔢 Guess the Number": guess_the_number,
    "🎂 Age Calculator": age_calculator,
    "📝 To-Do List": todo_list,
    "🔐 Password Generator": password_generator,
    "📏 Unit Converter": unit_converter,
}


def main() -> None:
    init_state()
    with st.sidebar:
        st.title("🚀 Mini Apps")
        choice = st.radio("Choose a tool", TOOLS, label_visibility="collapsed")
        st.divider()
        st.caption("Built with Python & Streamlit")
    PAGES[choice]()


main()
