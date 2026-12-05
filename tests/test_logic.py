import random
from datetime import date

import pytest

import logic


def test_roll_dice_range_and_count():
    rolls = logic.roll_dice(5, 20, rng=random.Random(42))
    assert len(rolls) == 5
    assert all(1 <= r <= 20 for r in rolls)


@pytest.mark.parametrize("count, sides", [(0, 6), (1, 1)])
def test_roll_dice_invalid(count, sides):
    with pytest.raises(ValueError):
        logic.roll_dice(count, sides)


@pytest.mark.parametrize(
    "a, b, op, expected",
    [(2, 3, "+", 5), (2, 3, "−", -1), (2, 3, "×", 6), (3, 2, "÷", 1.5), (2, 10, "^", 1024), (10, 3, "%", 1)],
)
def test_calculate(a, b, op, expected):
    assert logic.calculate(a, b, op) == pytest.approx(expected)


@pytest.mark.parametrize("op", ["÷", "%"])
def test_calculate_by_zero(op):
    with pytest.raises(ValueError):
        logic.calculate(1, 0, op)


def test_calculate_complex_result():
    with pytest.raises(ValueError):
        logic.calculate(-8, 0.5, "^")


def test_format_number():
    assert logic.format_number(5.0) == "5"
    assert logic.format_number(1234567.0) == "1,234,567"
    assert logic.format_number(1.5) == "1.5"


def test_guess_feedback():
    assert logic.guess_feedback(50, 50) == "correct"
    assert logic.guess_feedback(10, 50) == "low"
    assert logic.guess_feedback(90, 50) == "high"


def test_guess_hint():
    assert "hot" in logic.guess_hint(49, 50, 100)
    assert "Cold" in logic.guess_hint(1, 100, 100)


def test_age_details_exact():
    d = logic.age_details(date(2000, 5, 20), today=date(2026, 12, 6))
    assert (d.years, d.months, d.days) == (26, 6, 16)
    assert d.weekday_born == "Saturday"
    assert d.next_age == 27
    assert d.days_to_next_birthday == (date(2027, 5, 20) - date(2026, 12, 6)).days


def test_age_details_birthday_today():
    d = logic.age_details(date(1990, 12, 6), today=date(2026, 12, 6))
    assert (d.years, d.months, d.days) == (36, 0, 0)
    assert d.days_to_next_birthday == 0


def test_age_details_leap_day():
    d = logic.age_details(date(2004, 2, 29), today=date(2027, 1, 10))
    assert d.days_to_next_birthday == (date(2027, 2, 28) - date(2027, 1, 10)).days


def test_age_details_future_birth():
    with pytest.raises(ValueError):
        logic.age_details(date(2030, 1, 1), today=date(2026, 1, 1))


def test_generate_password_contains_each_group():
    for _ in range(50):
        pw = logic.generate_password(8, True, True, True, True)
        assert len(pw) == 8
        assert any(c.islower() for c in pw)
        assert any(c.isupper() for c in pw)
        assert any(c.isdigit() for c in pw)
        assert any(c in logic.SYMBOLS for c in pw)


def test_generate_password_avoid_ambiguous():
    pw = logic.generate_password(200, avoid_ambiguous=True)
    assert not set(pw) & logic.AMBIGUOUS


def test_generate_password_invalid():
    with pytest.raises(ValueError):
        logic.generate_password(10, False, False, False, False)
    with pytest.raises(ValueError):
        logic.generate_password(2, True, True, True, True)


def test_entropy_and_strength():
    entropy = logic.password_entropy(16, 94)
    assert entropy == pytest.approx(104.87, rel=1e-3)
    assert logic.strength_label(entropy) == "Very strong"
    assert logic.strength_label(20) == "Very weak"


@pytest.mark.parametrize(
    "value, category, src, dst, expected",
    [
        (1, "Length", "Kilometre", "Metre", 1000),
        (1, "Length", "Mile", "Kilometre", 1.609344),
        (1, "Weight", "Pound", "Gram", 453.59237),
        (100, "Temperature", "Celsius", "Fahrenheit", 212),
        (32, "Temperature", "Fahrenheit", "Kelvin", 273.15),
    ],
)
def test_convert(value, category, src, dst, expected):
    assert logic.convert(value, category, src, dst) == pytest.approx(expected)


def test_convert_below_absolute_zero():
    with pytest.raises(ValueError):
        logic.convert(-300, "Temperature", "Celsius", "Kelvin")
