from notebook.math.comp.recursive.common.helpers import get_multivariate_successor
from notebook.math.comp.recursive.recursive import (
    BoundedMinimization,
    ConstantFunction,
    PrimitiveRecursion,
    ProjectionFunction,
    SuccessorFunction,
    Superposition,
)

from . import variables as var

addition = PrimitiveRecursion(
    base=ProjectionFunction(var.x),
    recursive=get_multivariate_successor(var.r),
    var_recursive_internal=var.r,
    var_recursive_param=var.y,
)


multiplication = PrimitiveRecursion(
    base=ConstantFunction(0),
    recursive=Superposition(addition, {var.x: ProjectionFunction(var.r), var.y: ProjectionFunction(var.x)}),
    var_recursive_internal=var.r,
    var_recursive_param=var.y,
)


exponentiation = PrimitiveRecursion(
    base=ConstantFunction(1),
    recursive=Superposition(multiplication, {var.x: ProjectionFunction(var.r), var.y: ProjectionFunction(var.x)}),
    var_recursive_internal=var.r,
    var_recursive_param=var.y,
)


factorial = PrimitiveRecursion(
    base=ConstantFunction(1),
    recursive=Superposition(multiplication, {var.x: ProjectionFunction(var.r), var.y: Superposition(SuccessorFunction(var.x), {var.x: ProjectionFunction(var.x)})}),
    var_recursive_internal=var.r,
    var_recursive_param=var.x,
)


predecessor = PrimitiveRecursion(
    base=ConstantFunction(0),
    recursive=ProjectionFunction(var.x),
    var_recursive_internal=var.y,
    var_recursive_param=var.x,
)


truncated_subtraction = PrimitiveRecursion(
    base=ProjectionFunction(var.x),
    recursive=Superposition(predecessor, {var.x: ProjectionFunction(var.r)}),
    var_recursive_internal=var.r,
    var_recursive_param=var.y,
)


binary_min = Superposition(
    truncated_subtraction,
    {
        var.x: ProjectionFunction(var.x),
        var.y: Superposition(truncated_subtraction, {var.x: ProjectionFunction(var.x), var.y: ProjectionFunction(var.y)}),
    },
)

binary_max = Superposition(
    truncated_subtraction,
    {
        var.x: Superposition(addition, {var.x: ProjectionFunction(var.x), var.y: ProjectionFunction(var.y)}),
        var.y: Superposition(binary_min, {var.x: ProjectionFunction(var.x), var.y: ProjectionFunction(var.y)}),
    },
)

_quot4 = BoundedMinimization(
    Superposition(
        truncated_subtraction,
        {
            var.x: Superposition(addition, {var.x: ProjectionFunction(var.x), var.y: ConstantFunction(1)}),
            var.y: Superposition(
                multiplication,
                {
                    var.x: ProjectionFunction(var.y),
                    var.y: Superposition(addition, {var.x: ProjectionFunction(var.z), var.y: ConstantFunction(1)}),
                },
            ),
        },
    ),
    var_bounding=var.b,
    var_subject=var.z,
)

quot = Superposition(
    _quot4,
    {
        var.x: ProjectionFunction(var.x),
        var.y: ProjectionFunction(var.y),
        var.b: Superposition(addition, {var.x: ProjectionFunction(var.x), var.y: ConstantFunction(1)}),
    },
)

rem = Superposition(
    truncated_subtraction,
    {
        var.x: Superposition(addition, {var.x: ProjectionFunction(var.x), var.y: ProjectionFunction(var.y)}),
        var.y: Superposition(binary_min, {var.x: ProjectionFunction(var.x), var.y: ProjectionFunction(var.y)}),
    },
)
