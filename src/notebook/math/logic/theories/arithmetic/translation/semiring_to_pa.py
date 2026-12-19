from typing import override

from notebook.math.logic.terms import FunctionApplication, Term, TermTransformationVisitor
from notebook.math.logic.theories.arithmetic import ARITHMETIC_SIGNATURE
from notebook.math.logic.theories.exceptions import UnexpectedSymbolError, UnrecognizedSymbolError
from notebook.support.coderefs import collector


class SemiringToPaTermVisitor(TermTransformationVisitor):
    @override
    def visit_function(self, term: FunctionApplication) -> Term:
        match term.symbol.name:
            case '0':
                return term

            case '1':
                return FunctionApplication(
                    ARITHMETIC_SIGNATURE.get_function_symbol('S'),
                    [
                        FunctionApplication(ARITHMETIC_SIGNATURE.get_function_symbol('0'), []),
                    ],
                )

            case '-':
                raise UnexpectedSymbolError('Additive inverses are not supported in Peano arithmetic')

            case '+' | '⋅':
                left, right = (self.visit(arg) for arg in term.arguments)
                return FunctionApplication(term.symbol, [left, right])

            case _:
                raise UnrecognizedSymbolError(f'Unknown {term.symbol.get_kind_string()} symbol {term.symbol}')


@collector.ref('alg:semiring_fol_term_to_pa_term')
def semiring_fol_term_to_pa(term: Term) -> Term:
    return SemiringToPaTermVisitor().visit(term)
