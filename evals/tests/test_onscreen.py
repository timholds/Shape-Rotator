import sys
from math import pi, sqrt
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from onscreen import evaluate, false_equations, shows  # noqa: E402


@pytest.mark.parametrize("text,value", [
    (r"\frac{1}{2} + \tfrac13", 5 / 6), (r"2\sqrt{5}", 2 * sqrt(5)), (r"\pi (0.5)^2", pi / 4), ("4/π", 4 / pi),
    (r"(-2)(3)", -6), ("1,023", 1023), (r"9.2\%", 0.092), ("−3²", -9), (r"\frac{\sqrt{2}}{2}", sqrt(2) / 2)])
def test_evaluate(text, value):
    assert evaluate(text)[0] == pytest.approx(value)


@pytest.mark.parametrize("text", ["x + 1", r"\det A", "", "12 tiles", "1 2 3", "1/0", "9**9**9**9", r"\alpha", "f(2)"])
def test_not_a_number(text):
    assert evaluate(text) is None


@pytest.mark.parametrize("text,n", [
    (r"\det A = 3 \cdot 4 - 1 \cdot 1 = 11", 1), (r"\frac{0.009}{0.0981} \approx 9.2\%", 1), ("1/3 = 0.33", 1),
    (r"\frac{1.9}{1.5} \approx 1.27 < 2", 1), (r"180^\circ = \pi", 0), (r"\text{slope at } 0 = 1.27", 0),
    ("x = 2, y = 3", 0), (r"7 \cdot 15 = 1 \quad (\text{mod } 26)", 0), (r"3\frac{1}{2} = 3.5", 0),
    ("1 + 2 + ... + 5 = 15", 0), (r"2 \cdot 3 = 6 \neq 7", 1), (r"0.785 \times 4 \approx 3.14", 1)])
def test_true_equations_are_not_flagged(text, n):
    assert false_equations(text) == (n, [])


@pytest.mark.parametrize("text", [r"3 \cdot 4 - 1 \cdot 1 = 13", "1/3 = 0.34", r"\sqrt{2} \approx 1.42", "2 + 2 = 5",
                                  r"D = 1 + 11 = 13", r"\frac{0.009}{0.0981} \approx 10.6\%"])
def test_false_equations_are_flagged(text):
    assert len(false_equations(text)[1]) == 1


@pytest.mark.parametrize("text,answer,shown", [
    (r"\lambda_1 \approx 3.62", 3.61803, True), (r"\frac{5 + \sqrt{5}}{2}", (5 + sqrt(5)) / 2, True),
    ("about 10.2%", 0.10204, True), ("area = 11 square units", 11, True), ("1,023 moves", 1023, True),
    (r"-0.42", -0.42222, True),
    ("3 · 4 − 1 · 1", 11, False), ("11.5", 11, False), ("x = 111", 11, False), (r"\lambda \approx 3.7", 3.61803, False),
    ("0.3", 1 / 3, False),
    (r"\frac{41}{29}", 41 / 29, True), ("P = 1/6", 1 / 6, True),
    ("x = 0.6", 3 / 5, True), ("-0.8", -4 / 5, True), ("226 cubic cm", 226.19467, True), ("227", 226.19467, False),
    ("167 primes", 168, False), ("12 years", 11.8578, False)])
def test_shows(text, answer, shown):
    assert shows(text, answer) is shown
