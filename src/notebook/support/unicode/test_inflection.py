lazy from collections.abc import Sequence

from notebook.support.pytest import pytest_parametrize_kwargs

from .inflection import stringify_list


@pytest_parametrize_kwargs(
    dict(list_=[],                   expected=''),
    dict(list_=['a'],                expected='a'),
    dict(list_=['a', 'b'],           expected='a and b'),
    dict(list_=['a', 'b', 'c'],      expected='a, b and c'),
    dict(list_=['a', 'b', 'c', 'd'], expected='a, b, c and d'),
)
def test_stringify_list(list_: Sequence[str], expected: str) -> None:
    assert stringify_list(list_) == expected
