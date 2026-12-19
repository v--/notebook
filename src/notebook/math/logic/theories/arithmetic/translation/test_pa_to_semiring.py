from notebook.math.logic.parsing import parse_term
from notebook.math.logic.theories.arithmetic import ARITHMETIC_SIGNATURE
from notebook.support.pytest import pytest_parametrize_kwargs

from .pa_to_semiring import pa_fol_term_to_semiring


@pytest_parametrize_kwargs(
    dict(pa_term='0',             semiring_term='0'),
    dict(pa_term='S0',            semiring_term='(0 + 1)'),
    dict(pa_term='(Sx + y)',      semiring_term='((x + 1) + y)'),
    dict(pa_term='((x ⋅ y) + z)', semiring_term='((x ⋅ y) + z)'),
)
def test_semiring_fol_term_to_pa(pa_term: str, semiring_term: str) -> None:
    pa_term_ = parse_term(pa_term, ARITHMETIC_SIGNATURE)
    semiring_term_ = parse_term(semiring_term, ARITHMETIC_SIGNATURE)
    assert pa_fol_term_to_semiring(pa_term_) == semiring_term_
