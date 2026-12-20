from notebook.math.logic.parsing import parse_term
from notebook.math.logic.theories.arithmetic.signature import ARITHMETIC_SIGNATURE
from notebook.math.logic.theories.rings.polynomial_to_term import polynomial_to_term
from notebook.math.polynomials.polynomial import int as int_poly

from .common import variable_factory as var
from .from_fol import fol_term_to_recursive_function


def test_variable() -> None:
    term = parse_term('x')
    fun = fol_term_to_recursive_function(term)
    assert fun.get_free_variables() == {var.x}
    assert fun({var.x: 3}) == 3


def test_zero() -> None:
    term = parse_term('0', ARITHMETIC_SIGNATURE)
    fun = fol_term_to_recursive_function(term)
    assert fun.get_free_variables() == set()
    assert fun({var.x: 3}) == 0


def test_one() -> None:
    term = parse_term('1', ARITHMETIC_SIGNATURE)
    fun = fol_term_to_recursive_function(term)
    assert fun.get_free_variables() == set()
    assert fun({var.x: 3}) == 1


def test_successor() -> None:
    term = parse_term('Sx', ARITHMETIC_SIGNATURE)
    fun = fol_term_to_recursive_function(term)
    assert fun({var.x: 3}) == 4


def test_addition() -> None:
    term = parse_term('(x + y)', ARITHMETIC_SIGNATURE)
    fun = fol_term_to_recursive_function(term)
    assert fun.get_free_variables() == {var.x, var.y}
    assert fun({var.x: 1, var.y: 2}) == 3


def test_polynomial() -> None:
    pol = int_poly.x ** 2 + int_poly.y ** 2 + int_poly.const
    term = polynomial_to_term(pol)
    fun = fol_term_to_recursive_function(term)
    assert fun.get_free_variables() == {var.x, var.y}
    assert fun({var.x: 2, var.y: 2}) == 9
