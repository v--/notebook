import random
from fractions import Fraction

from notebook.support.pytest import pytest_parametrize_lists, repeat3

from .rational import power_bisection


@pytest_parametrize_lists(
    a=repeat3(random.randint, 1, 200),
    b=repeat3(random.randint, 10, 20),
    c=repeat3(random.randint, 300, 500),
    d=repeat3(random.randint, 5, 10),
    n=repeat3(random.randint, 2, 5),
)
def test_power_bisection(a: int, b: int, c: int, d: int, n: int) -> None:
    x = Fraction(a, b)
    y = Fraction(c, d)
    assert x < power_bisection(x, y, n) ** n < y
