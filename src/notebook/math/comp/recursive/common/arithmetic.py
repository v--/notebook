from notebook.math.comp.recursive.recursive import (
    ConstantFunction,
    PrimitiveRecursion,
    ProjectionFunction,
    SuccessorFunction,
    Superposition,
)

from . import variables as var


addition = PrimitiveRecursion(
    base=ProjectionFunction(var.x),
    recursive=SuccessorFunction(var.z),
    var_recursive_internal=var.z,
    var_recursive_param=var.y,
)


multiplication = PrimitiveRecursion(
    base=ConstantFunction(0),
    recursive=Superposition.infer(addition, x=ProjectionFunction(var.x), y=ProjectionFunction(var.z)),
    var_recursive_internal=var.z,
    var_recursive_param=var.y,
)
