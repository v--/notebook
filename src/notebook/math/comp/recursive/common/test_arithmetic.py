import random

from notebook.support.pytest import pytest_parametrize_lists, repeat5

from .arithmetic import addition, multiplication


@pytest_parametrize_lists(
    x=repeat5(random.randint, 0, 10),
    y=repeat5(random.randint, 0, 10),
)
def test_addition(x: int, y: int) -> None:
    assert addition(x=x, y=y) == x + y


@pytest_parametrize_lists(
    x=repeat5(random.randint, 0, 10),
    y=repeat5(random.randint, 0, 10),
)
def test_multiplication(x: int, y: int) -> None:
    assert multiplication(x=x, y=y) == x * y
