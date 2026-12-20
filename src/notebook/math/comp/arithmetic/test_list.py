import pytest

from notebook.math.comp.arithmetic.exceptions import ArithmeticEncodingError
from notebook.support.pytest import pytest_parametrize_lists

from .list import ListEncoding


def test_empty_tuple() -> None:
    l1 = ListEncoding([])
    assert list(l1) == []
    assert len(l1) == 0

    l2 = ListEncoding.decode(l1.encode())
    assert l1 == l2


def test_singleton_tuple() -> None:
    l1 = ListEncoding([3])
    assert list(l1) == [3]
    assert len(l1) == 1
    assert l1.encode() == 2 ** (3 + 1)

    l2 = ListEncoding.decode(l1.encode())
    assert l1 == l2


def test_pair() -> None:
    l1 = ListEncoding([3, 4])
    assert list(l1) == [3, 4]
    assert len(l1) == 2
    assert l1.encode() == 2 ** (3 + 1) * 3 ** (4 + 1)

    l2 = ListEncoding.decode(l1.encode())
    assert l1 == l2


@pytest_parametrize_lists(
    x=[0, 3, 10, 17],
)
def test_bad_encoding(x: int) -> None:
    with pytest.raises(ArithmeticEncodingError):
        ListEncoding.decode(x)
