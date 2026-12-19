from notebook.math.logic.parsing import parse_term
from notebook.math.logic.theories.arithmetic import ARITHMETIC_SIGNATURE
from notebook.support.pytest import pytest_parametrize_kwargs

from .semiring_to_pa import semiring_fol_term_to_pa


@pytest_parametrize_kwargs(
    dict(semiring_term='0',             pa_term='0'),
    dict(semiring_term='1',             pa_term='S0'),
    dict(semiring_term='((x ⋅ y) + z)', pa_term='((x ⋅ y) + z)'),
)
def test_semiring_fol_term_to_pa(semiring_term: str, pa_term: str) -> None:
    semiring_term_ = parse_term(semiring_term, ARITHMETIC_SIGNATURE)
    pa_term_ = parse_term(pa_term, ARITHMETIC_SIGNATURE)
    assert semiring_fol_term_to_pa(semiring_term_) == pa_term_
