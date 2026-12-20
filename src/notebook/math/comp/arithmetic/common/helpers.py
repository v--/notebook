from notebook.math.comp.arithmetic.recursive import (
    ProjectionFunction,
    SuccessorFunction,
    Superposition,
)
from notebook.support.coderefs import collector
lazy from notebook.math.comp.arithmetic.variable import Variable


@collector.ref('ex:def:primitive_recursive_function/multivariate_successor')
def get_multivariate_successor(variable: Variable) -> Superposition:
    return Superposition(SuccessorFunction(variable), {variable: ProjectionFunction(variable)})
