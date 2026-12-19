from typing import override

from notebook.math.logic.terms import FunctionApplication, Term, TermTransformationVisitor
from notebook.math.logic.theories.arithmetic.signature import ARITHMETIC_SIGNATURE
from notebook.math.logic.theories.exceptions import UnexpectedSymbolError, UnrecognizedSymbolError
from notebook.support.coderefs import collector


class PaToSemiringTermVisitor(TermTransformationVisitor):
    @override
    def visit_function(self, term: FunctionApplication) -> Term:
        match term.symbol.name:
            case '0':
                return term

            case 'S':
                return FunctionApplication(
                    ARITHMETIC_SIGNATURE.get_function_symbol('+'),
                    [
                        self.visit(term.arguments[0]),
                        FunctionApplication(ARITHMETIC_SIGNATURE.get_function_symbol('1'), []),
                    ],
                )

            case '-':
                raise UnexpectedSymbolError('Additive inverses are not supported in semirings')

            case '+' | '⋅':
                left, right = (self.visit(arg) for arg in term.arguments)
                return FunctionApplication(term.symbol, [left, right])

            case _:
                raise UnrecognizedSymbolError(f'Unknown {term.symbol.get_kind_string()} symbol {term.symbol}')


@collector.ref('alg:pa_fol_term_to_semiring_term')
def pa_fol_term_to_semiring(term: Term) -> Term:
    return PaToSemiringTermVisitor().visit(term)
