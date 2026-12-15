from notebook.math.comp.recursive.recursive import (
    PrimitiveRecursiveFunction,
    ProjectionFunction,
    SuccessorFunction,
    Superposition,
)
lazy from notebook.math.comp.recursive.variable import Variable


def get_multivariate_successor(variable: Variable) -> PrimitiveRecursiveFunction:
    return Superposition(SuccessorFunction(variable), {variable: ProjectionFunction(variable)})
