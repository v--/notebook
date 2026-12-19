from notebook.math.comp.recursive.recursive import (
    PrimitiveRecursiveFunction,
    ProjectionFunction,
    SuccessorFunction,
    Superposition,
)
from notebook.support.coderefs import collector
lazy from notebook.math.comp.recursive.variable import Variable


@collector.ref('ex:def:primitive_recursive_function/multivariate_successor')
def get_multivariate_successor(variable: Variable) -> PrimitiveRecursiveFunction:
    return Superposition(SuccessorFunction(variable), {variable: ProjectionFunction(variable)})
