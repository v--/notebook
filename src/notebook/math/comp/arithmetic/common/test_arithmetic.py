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
    a=repeat3(random.randint, 0, 10),
    b=repeat3(random.randint, 0, 10),
)
def test_addition(a: int, b: int) -> None:
    assert addition({var.a: a, var.b: b}) == a + b


@pytest_parametrize_lists(
    a=repeat3(random.randint, 0, 10),
    b=repeat3(random.randint, 0, 5),
)
def test_multiplication(a: int, b: int) -> None:
    assert multiplication({var.a: a, var.b: b}) == a * b


@pytest_parametrize_lists(
    a=repeat3(random.randint, 0, 10),
    b=repeat3(random.randint, 0, 3),
)
def test_exponentiation(a: int, b: int) -> None:
    assert exponentiation({var.a: a, var.b: b}) == a ** b


@pytest_parametrize_lists(
    a=[0, 1, 2, 3],
)
def test_factorial(a: int) -> None:
    assert factorial({var.a: a}) == math.integer.factorial(a)


@pytest_parametrize_lists(
    a=repeat3(random.randint, 0, 10),
)
def test_predecessor(a: int) -> None:
    assert predecessor(a=a) == max(a - 1, 0)


@pytest_parametrize_lists(
    a=repeat3(random.randint, 0, 10),
    b=repeat3(random.randint, 0, 10),
)
def test_truncated_subtraction(a: int, b: int) -> None:
    assert truncated_subtraction({var.a: a, var.b: b}) == max(a - b, 0)


@pytest_parametrize_lists(
    a=repeat3(random.randint, 0, 10),
    b=repeat3(random.randint, 0, 10),
)
def test_binary_min(a: int, b: int) -> None:
    assert binary_min({var.a: a, var.b: b}) == min(a, b)


@pytest_parametrize_lists(
    a=repeat3(random.randint, 0, 10),
    b=repeat3(random.randint, 0, 10),
)
def test_binary_max(a: int, b: int) -> None:
    assert binary_max({var.a: a, var.b: b}) == max(a, b)


@pytest_parametrize_lists(
    a=repeat3(random.randint, 0, 10),
)
def test_signum(a: int) -> None:
    assert signum({var.a: a}) == min(a, 1)


@pytest_parametrize_lists(
    a=repeat3(random.randint, 0, 10),
    b=repeat3(random.randint, 0, 10),
)
def test_quot(a: int, b: int) -> None:
    assert quot({var.a: a, var.b: b}) == (a // b if b > 0 else (a + 1))


@pytest_parametrize_lists(
    a=repeat3(random.randint, 0, 10),
    b=repeat3(random.randint, 0, 10),
)
def test_rem(a: int, b: int) -> None:
    assert rem({var.a: a, var.b: b}) == (a % b if b > 0 else 0)


@pytest_parametrize_lists(
    a=repeat3(random.randint, 0, 10),
    b=repeat3(random.randint, 0, 10),
)
def test_is_divisible(a: int, b: int) -> None:
    assert is_divisible({var.a: a, var.b: b}) == int(divides(a, b))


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
    assert divisor_count({var.a: divisor}) == count


@pytest_parametrize_lists(
    a=repeat3(random.randint, 0, 10),
    b=repeat3(random.randint, 0, 10),
)
def test_is_leq(a: int, b: int) -> None:
    assert is_leq({var.a: a, var.b: b}) == int(a <= b)


@pytest_parametrize_lists(
    a=repeat3(random.randint, 0, 10),
    b=repeat3(random.randint, 0, 10),
)
def test_is_equal(a: int, b: int) -> None:
    assert is_equal({var.a: a, var.b: b}) == int(a == b)


@pytest_parametrize_lists(
    a=repeat3(random.randint, 0, 8),
)
def test_is_prime(a: int) -> None:
    assert is_prime({var.a: a}) == int(a > 0 and is_prime_naive(a))


def test_prime_sequence() -> None:
    assert prime_sequence({var.k: 2}) == 5
