import math.integer
import random

from notebook.support.pytest import pytest_parametrize_lists, repeat3

from . import variables as var
from .arithmetic import (
    addition,
    binary_max,
    binary_min,
    exponentiation,
    factorial,
    multiplication,
    predecessor,
    quot,
    rem,
    truncated_subtraction,
)


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 10),
    y=repeat3(random.randint, 0, 10),
)
def test_addition(x: int, y: int) -> None:
    assert addition({var.x: x, var.y: y}) == x + y


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 10),
    y=repeat3(random.randint, 0, 5),
)
def test_multiplication(x: int, y: int) -> None:
    assert multiplication({var.x: x, var.y: y}) == x * y


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 10),
    y=repeat3(random.randint, 0, 3),
)
def test_exponentiation(x: int, y: int) -> None:
    assert exponentiation({var.x: x, var.y: y}) == x ** y


@pytest_parametrize_lists(
    x=[0, 1, 2, 3],
)
def test_factorial(x: int) -> None:
    assert factorial({var.x: x}) == math.integer.factorial(x)


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 10),
)
def test_predecessor(x: int) -> None:
    assert predecessor(x=x) == max(x - 1, 0)


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 10),
    y=repeat3(random.randint, 0, 10),
)
def test_truncated_subtraction(x: int, y: int) -> None:
    assert truncated_subtraction({var.x: x, var.y: y}) == max(x - y, 0)


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 10),
    y=repeat3(random.randint, 0, 10),
)
def test_binary_min(x: int, y: int) -> None:
    assert binary_min({var.x: x, var.y: y}) == min(x, y)


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 10),
    y=repeat3(random.randint, 0, 10),
)
def test_quot(x: int, y: int) -> None:
    assert quot({var.x: x, var.y: y}) == (x // y if y > 0 else (x + 1))
