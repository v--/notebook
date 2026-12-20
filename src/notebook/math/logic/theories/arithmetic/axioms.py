from notebook.math.logic.common import variable_factory as var
from notebook.math.logic.common import variable_placeholder_factory as varp
from notebook.math.logic.instantiation import AtomicLogicSchemaInstantiation, instantiate_formula_schema
from notebook.math.logic.parsing import (
    parse_formula,
    parse_formula_placeholder,
    parse_formula_schema,
)
from notebook.math.logic.transformation import universal_closure
lazy from notebook.math.logic.formulas import Formula
lazy from notebook.math.logic.terms import Variable

from .signature import ARITHMETIC_SIGNATURE

PEANO_NO_ZERO_PREDECESSOR = parse_formula('¬∃x.(Sx = 0)', ARITHMETIC_SIGNATURE)
PEANO_INJECTIVITY = universal_closure(parse_formula('((Sx = Sy) → (x = y))', ARITHMETIC_SIGNATURE))
PEANO_INDUCTION_SCHEMA = parse_formula_schema(
    '((φ[x ↦ 0] ∧ ∀n.(φ[x ↦ n] → φ[x ↦ Sn])) → ∀n.φ[x ↦ n])',
    ARITHMETIC_SIGNATURE,
)


def get_induction_axiom(formula: Formula, var_x: Variable | None = None, var_n: Variable | None = None) -> Formula:
    instantiation = AtomicLogicSchemaInstantiation(
        formula_mapping={parse_formula_placeholder('φ'): formula},
        variable_mapping={
            varp.x: var_x or var.x,
            varp.n: var_n or var.n,
        },
    )

    return instantiate_formula_schema(PEANO_INDUCTION_SCHEMA, instantiation)


PEANO_ADDITION_AXIOMS = [
    universal_closure(parse_formula('((x + 0) = x)', ARITHMETIC_SIGNATURE)),
    universal_closure(parse_formula('((x + Sy) = S(x + y))', ARITHMETIC_SIGNATURE)),
]

PEANO_MULTIPLICATION_AXIOMS = [
    universal_closure(parse_formula('((x ⋅ 0) = 0)', ARITHMETIC_SIGNATURE)),
    universal_closure(parse_formula('((x ⋅ Sy) = ((x ⋅ y) + x))', ARITHMETIC_SIGNATURE)),
]
