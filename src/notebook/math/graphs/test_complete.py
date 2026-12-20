import random

from notebook.support.pytest import pytest_parametrize_lists, repeat3

from .complete import complete_graph, is_complete


@pytest_parametrize_lists(k=repeat3(random.randint, 0, 10))
def test_complete_graph(k: int) -> None:
    assert is_complete(complete_graph(k))
