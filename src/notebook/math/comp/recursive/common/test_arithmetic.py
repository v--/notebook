import math.integer
import random

from notebook.math.arithmetic.divisibility import divides
from notebook.math.arithmetic.primes import is_prime_naive
from notebook.support.pytest import pytest_parametrize_kwargs, pytest_parametrize_lists, repeat3

from .arithmetic import (
    addition,
    binary_max,
    binary_min,
    divisor_count,
    exponentiation,
    factorial,
    is_divisible,
    is_equal,
    is_leq,
    is_prime,
    multiplication,
    predecessor,
    prime_sequence,
    quot,
    rem,
    signum,
    truncated_subtraction,
)
from .variables import variable_factory as var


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
def test_binary_max(x: int, y: int) -> None:
    assert binary_max({var.x: x, var.y: y}) == max(x, y)


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 10),
)
def test_signum(x: int) -> None:
    assert signum({var.x: x}) == min(x, 1)


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 10),
    y=repeat3(random.randint, 0, 10),
)
def test_quot(x: int, y: int) -> None:
    assert quot({var.x: x, var.y: y}) == (x // y if y > 0 else (x + 1))


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 10),
    y=repeat3(random.randint, 0, 10),
)
def test_rem(x: int, y: int) -> None:
    assert rem({var.x: x, var.y: y}) == (x % y if y > 0 else 0)


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 10),
    y=repeat3(random.randint, 0, 10),
)
def test_is_divisible(x: int, y: int) -> None:
    assert is_divisible({var.x: x, var.y: y}) == int(divides(x, y))


@pytest_parametrize_kwargs(
    dict(divisor=0, count=0),
    dict(divisor=1, count=1),
    dict(divisor=2, count=2),
    dict(divisor=3, count=2),
    dict(divisor=4, count=3),
    dict(divisor=5, count=2),
    dict(divisor=6, count=4),
    dict(divisor=7, count=2),
    dict(divisor=8, count=4),
)
def test_divisor_count(divisor: int, count: int) -> None:
    assert divisor_count({var.x: divisor}) == count


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 10),
    y=repeat3(random.randint, 0, 10),
)
def test_is_leq(x: int, y: int) -> None:
    assert is_leq({var.x: x, var.y: y}) == int(x <= y)


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 10),
    y=repeat3(random.randint, 0, 10),
)
def test_is_equal(x: int, y: int) -> None:
    assert is_equal({var.x: x, var.y: y}) == int(x == y)


@pytest_parametrize_lists(
    x=repeat3(random.randint, 0, 8),
)
def test_is_prime(x: int) -> None:
    assert is_prime({var.x: x}) == int(x > 0 and is_prime_naive(x))


def test_prime_sequence() -> None:
    assert prime_sequence({var.k: 2}) == 5
