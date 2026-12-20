from typing import override

from notebook.math.comp.arithmetic.common.arithmetic import addition, multiplication
from notebook.math.logic.terms import FunctionApplication, Term, TermVisitor
from notebook.math.logic.terms import Variable as FolVariable
from notebook.math.logic.theories.exceptions import UnexpectedSymbolError, UnrecognizedSymbolError
from notebook.support.coderefs import collector

from .common import variable_factory as var
from .recursive import (
    ConstantFunction,
    PrimitiveRecursiveFunction,
    ProjectionFunction,
    SuccessorFunction,
    Superposition,
)
from .variable import Variable as RecVariable


class TermVariableVisitor(TermVisitor[PrimitiveRecursiveFunction]):
    @override
    def visit_variable(self, term: FolVariable) -> ProjectionFunction:
        return ProjectionFunction(RecVariable(str(term.identifier)))

    @override
    def visit_function(self, term: FunctionApplication) -> PrimitiveRecursiveFunction:
        match term.symbol.name:
            case '0':
                return ConstantFunction(0)

            case '1':
                return Superposition(SuccessorFunction(var.x), {var.x: ConstantFunction(0)})

            case 'S':
                return Superposition(SuccessorFunction(var.x), {var.x: self.visit(term.arguments[0])})

            case '-':
                raise UnexpectedSymbolError('Additive inverses are not supported when converting to primitive recursive functions')

            case '+':
                left, right = (self.visit(arg) for arg in term.arguments)
                return Superposition(addition, {var.x: left, var.y: right})

            case '⋅':
                left, right = (self.visit(arg) for arg in term.arguments)
                return Superposition(multiplication, {var.x: left, var.y: right})

            case _:
                raise UnrecognizedSymbolError(f'Unknown {term.symbol.get_kind_string()} symbol {term.symbol}')


@collector.ref('alg:pa_term_to_primitive_recursive_function')
def fol_term_to_recursive_function(term: Term) -> PrimitiveRecursiveFunction:
    return TermVariableVisitor().visit(term)
