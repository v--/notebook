from notebook.math.logic.common import variable_factory as var
from notebook.math.logic.parsing import parse_term
from notebook.math.logic.substitution import AtomicLogicSubstitution, apply_substitution_to_term
from notebook.math.logic.theories.arithmetic import ARITHMETIC_SIGNATURE, ModularArithmeticStructure
from notebook.math.rings.modular import Z5

from .assignment import VariableAssignment
from .assignment_substitution import apply_substitution_to_assignment
from .term_visitor import evaluate_term


def test_apply_substitution_to_assignment() -> None:
    term = parse_term('(x + y)', ARITHMETIC_SIGNATURE)
    structure = ModularArithmeticStructure(Z5)

    substitution = AtomicLogicSubstitution(
        variable_mapping={
            var.x: parse_term('Sy', ARITHMETIC_SIGNATURE),
            var.y: parse_term('Sx', ARITHMETIC_SIGNATURE),
        },
    )
    subst_term = apply_substitution_to_term(term, substitution)

    assignment = VariableAssignment.infer(x=Z5(2), y=Z5(1))
    subst_assignment = apply_substitution_to_assignment(structure, assignment, substitution)

    assert evaluate_term(subst_term, structure, assignment) == evaluate_term(term, structure, subst_assignment)
