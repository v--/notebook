from .beta import BetaFunctionListEncoding


def test_empty_tuple() -> None:
    l1 = BetaFunctionListEncoding([])
    assert list(l1) == []
    assert len(l1) == 0

    l2 = BetaFunctionListEncoding.decode(l1.encode(), len(l1))
    assert l1 == l2


def test_singleton_tuple() -> None:
    l1 = BetaFunctionListEncoding([3])
    assert list(l1) == [3]
    assert len(l1) == 1

    l2 = BetaFunctionListEncoding.decode(l1.encode(), len(l1))
    assert l1 == l2


def test_pair() -> None:
    l1 = BetaFunctionListEncoding([3, 4])
    assert list(l1) == [3, 4]
    assert len(l1) == 2

    l2 = BetaFunctionListEncoding.decode(l1.encode(), len(l1))
    assert l1 == l2
