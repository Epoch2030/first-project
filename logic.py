"""Pure logic for the Python Mini Apps toolkit.

Everything here is independent of Streamlit so it can be unit tested.
"""

from __future__ import annotations

import math
import random
import secrets
import string
from dataclasses import dataclass
from datetime import date

# ---------------------------------------------------------------------------
# Dice roller
# ---------------------------------------------------------------------------

DICE_SIDES = (4, 6, 8, 10, 12, 20)


def roll_dice(count: int, sides: int, rng: random.Random | None = None) -> list[int]:
    """Roll `count` dice with `sides` faces each and return the results."""
    if count < 1:
        raise ValueError("You need at least one die.")
    if sides < 2:
        raise ValueError("A die needs at least two sides.")
    rng = rng or random.Random()
    return [rng.randint(1, sides) for _ in range(count)]


# ---------------------------------------------------------------------------
# Calculator
# ---------------------------------------------------------------------------

OPERATORS = {
    "+": "Add",
    "−": "Subtract",
    "×": "Multiply",
    "÷": "Divide",
    "^": "Power",
    "%": "Modulo",
}


def calculate(a: float, b: float, operator: str) -> float:
    """Apply `operator` to `a` and `b`. Raises ValueError on invalid input."""
    if operator == "+":
        return a + b
    if operator == "−":
        return a - b
    if operator == "×":
        return a * b
    if operator == "÷":
        if b == 0:
            raise ValueError("Division by zero is not allowed.")
        return a / b
    if operator == "^":
        try:
            result = a**b
        except OverflowError as exc:
            raise ValueError("The result is too large.") from exc
        if isinstance(result, complex):
            raise ValueError("The result is not a real number.")
        return result
    if operator == "%":
        if b == 0:
            raise ValueError("Modulo by zero is not allowed.")
        return a % b
    raise ValueError(f"Unknown operator: {operator}")


def format_number(value: float, decimals: int = 6) -> str:
    """Show whole numbers without a decimal point and trim trailing zeros."""
    if math.isfinite(value) and value == int(value) and abs(value) < 1e15:
        return f"{int(value):,}"
    return f"{round(value, decimals):,.{decimals}f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------------------
# Guess the number
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Difficulty:
    name: str
    maximum: int
    attempts: int


DIFFICULTIES = {
    "Easy": Difficulty("Easy", 50, 10),
    "Medium": Difficulty("Medium", 100, 7),
    "Hard": Difficulty("Hard", 500, 9),
}


def guess_feedback(guess: int, secret: int) -> str:
    """Return 'correct', 'low' or 'high'."""
    if guess == secret:
        return "correct"
    return "low" if guess < secret else "high"


def guess_hint(guess: int, secret: int, maximum: int) -> str:
    """Give a hot/cold hint based on how far the guess is from the secret."""
    distance = abs(guess - secret) / maximum
    if distance <= 0.03:
        return "🔥 Very hot"
    if distance <= 0.10:
        return "♨️ Warm"
    if distance <= 0.25:
        return "🌤️ Cool"
    return "🧊 Cold"


# ---------------------------------------------------------------------------
# Age calculator
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class AgeDetails:
    years: int
    months: int
    days: int
    total_days: int
    weekday_born: str
    days_to_next_birthday: int
    next_age: int


def _safe_birthday(year: int, birth: date) -> date:
    """Birthday in `year`; people born on 29 February celebrate on 28 February."""
    try:
        return birth.replace(year=year)
    except ValueError:
        return date(year, 2, 28)


def age_details(birth: date, today: date | None = None) -> AgeDetails:
    """Exact age in years, months and days plus birthday facts."""
    today = today or date.today()
    if birth > today:
        raise ValueError("The birth date cannot be in the future.")

    years = today.year - birth.year
    months = today.month - birth.month
    days = today.day - birth.day
    if days < 0:
        months -= 1
        prev_month_end = date(today.year, today.month, 1).toordinal() - 1
        days += date.fromordinal(prev_month_end).day
    if months < 0:
        years -= 1
        months += 12

    next_birthday = _safe_birthday(today.year, birth)
    if next_birthday < today:
        next_birthday = _safe_birthday(today.year + 1, birth)

    return AgeDetails(
        years=years,
        months=months,
        days=days,
        total_days=(today - birth).days,
        weekday_born=birth.strftime("%A"),
        days_to_next_birthday=(next_birthday - today).days,
        next_age=next_birthday.year - birth.year,
    )


# ---------------------------------------------------------------------------
# Password generator
# ---------------------------------------------------------------------------

SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?/"
AMBIGUOUS = set("O0oIl1|")


def build_pool(lower: bool, upper: bool, digits: bool, symbols: bool, avoid_ambiguous: bool) -> str:
    pool = ""
    if lower:
        pool += string.ascii_lowercase
    if upper:
        pool += string.ascii_uppercase
    if digits:
        pool += string.digits
    if symbols:
        pool += SYMBOLS
    if avoid_ambiguous:
        pool = "".join(c for c in pool if c not in AMBIGUOUS)
    return pool


def generate_password(
    length: int = 16,
    lower: bool = True,
    upper: bool = True,
    digits: bool = True,
    symbols: bool = True,
    avoid_ambiguous: bool = False,
) -> str:
    """Generate a password with the `secrets` module.

    The password always contains at least one character from every selected group.
    """
    groups = [
        build_pool(lower, False, False, False, avoid_ambiguous),
        build_pool(False, upper, False, False, avoid_ambiguous),
        build_pool(False, False, digits, False, avoid_ambiguous),
        build_pool(False, False, False, symbols, avoid_ambiguous),
    ]
    groups = [g for g in groups if g]
    if not groups:
        raise ValueError("Select at least one character type.")
    if length < len(groups):
        raise ValueError(f"Length must be at least {len(groups)} for the selected options.")

    pool = "".join(groups)
    chars = [secrets.choice(g) for g in groups]
    chars += [secrets.choice(pool) for _ in range(length - len(chars))]
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def password_entropy(length: int, pool_size: int) -> float:
    """Entropy in bits for a random password."""
    if pool_size < 2 or length < 1:
        return 0.0
    return length * math.log2(pool_size)


def strength_label(entropy: float) -> str:
    if entropy < 28:
        return "Very weak"
    if entropy < 36:
        return "Weak"
    if entropy < 60:
        return "Moderate"
    if entropy < 80:
        return "Strong"
    return "Very strong"


def crack_time(entropy: float, guesses_per_second: float = 1e10) -> str:
    """Rough time to try half of all combinations at the given guess rate."""
    if entropy > 120:
        return "longer than the age of the universe"
    seconds = (2**entropy / 2) / guesses_per_second
    units = [
        ("years", 31_536_000),
        ("days", 86_400),
        ("hours", 3_600),
        ("minutes", 60),
        ("seconds", 1),
    ]
    for name, size in units:
        if seconds >= size:
            value = seconds / size
            if name == "years" and value >= 1e6:
                return f"{value:.1e} years"
            return f"{value:,.0f} {name}"
    return "less than a second"


# ---------------------------------------------------------------------------
# Unit converter
# ---------------------------------------------------------------------------

LENGTH_UNITS = {  # metres per unit
    "Millimetre": 0.001,
    "Centimetre": 0.01,
    "Metre": 1.0,
    "Kilometre": 1000.0,
    "Inch": 0.0254,
    "Foot": 0.3048,
    "Yard": 0.9144,
    "Mile": 1609.344,
}

WEIGHT_UNITS = {  # kilograms per unit
    "Gram": 0.001,
    "Kilogram": 1.0,
    "Tonne": 1000.0,
    "Ounce": 0.028349523125,
    "Pound": 0.45359237,
}

TEMPERATURE_UNITS = ("Celsius", "Fahrenheit", "Kelvin")

UNIT_CATEGORIES = {
    "Length": tuple(LENGTH_UNITS),
    "Weight": tuple(WEIGHT_UNITS),
    "Temperature": TEMPERATURE_UNITS,
}


def _to_celsius(value: float, unit: str) -> float:
    if unit == "Celsius":
        return value
    if unit == "Fahrenheit":
        return (value - 32) * 5 / 9
    if unit == "Kelvin":
        return value - 273.15
    raise ValueError(f"Unknown temperature unit: {unit}")


def _from_celsius(value: float, unit: str) -> float:
    if unit == "Celsius":
        return value
    if unit == "Fahrenheit":
        return value * 9 / 5 + 32
    if unit == "Kelvin":
        return value + 273.15
    raise ValueError(f"Unknown temperature unit: {unit}")


def convert(value: float, category: str, from_unit: str, to_unit: str) -> float:
    """Convert `value` between two units of the same category."""
    if category == "Length":
        return value * LENGTH_UNITS[from_unit] / LENGTH_UNITS[to_unit]
    if category == "Weight":
        return value * WEIGHT_UNITS[from_unit] / WEIGHT_UNITS[to_unit]
    if category == "Temperature":
        celsius = _to_celsius(value, from_unit)
        if celsius < -273.15:
            raise ValueError("Temperature cannot be below absolute zero.")
        return _from_celsius(celsius, to_unit)
    raise ValueError(f"Unknown category: {category}")
