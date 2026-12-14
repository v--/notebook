from .recursive import ConstantFunction, PrimitiveRecursion, ProjectionFunction, Superposition, successor


addition = PrimitiveRecursion(
    ProjectionFunction(0),
    Superposition(successor, [ProjectionFunction(2)]),
)


multiplication = PrimitiveRecursion(
    ConstantFunction(0),
    Superposition(addition, [ProjectionFunction(2), ProjectionFunction(0)]),
)
