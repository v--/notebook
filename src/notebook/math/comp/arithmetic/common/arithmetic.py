from notebook.math.comp.arithmetic.common.helpers import get_multivariate_successor
from notebook.math.comp.arithmetic.recursive import (
    BoundedMinimization,
    ConstantFunction,
    PrimitiveRecursion,
    ProjectionFunction,
    SuccessorFunction,
    Superposition,
)

from .variables import variable_factory as var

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

signum = Superposition(
    binary_min,
    {
        var.x: ProjectionFunction(var.x),
        var.y: ConstantFunction(1),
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
    multiplication,
    {
        var.x: Superposition(signum, {var.x: ProjectionFunction(var.y)}),
        var.y: Superposition(
            truncated_subtraction,
            {
                var.x: ProjectionFunction(var.x),
                var.y: Superposition(
                    multiplication,
                    {
                        var.x: ProjectionFunction(var.y),
                        var.y: Superposition(quot, {var.x: ProjectionFunction(var.x), var.y: ProjectionFunction(var.y)}),
                    },
                ),
            },
        ),
    },
)

is_divisible = Superposition(
    truncated_subtraction,
    {
        var.x: ConstantFunction(1),
        var.y: Superposition(
            signum,
            {
                var.x: Superposition(rem, {var.x: ProjectionFunction(var.y), var.y: ProjectionFunction(var.x)}),
            },
        ),
    },
)

divisor_count = Superposition(
    PrimitiveRecursion(
        base=ConstantFunction(0),
        recursive=Superposition(
            addition,
            {
                var.x: ProjectionFunction(var.r),
                var.y: Superposition(is_divisible, {var.x: ProjectionFunction(var.y), var.y: ProjectionFunction(var.x)}),
            },
        ),
        var_recursive_internal=var.r,
        var_recursive_param=var.y,
    ),
    {
        var.x: ProjectionFunction(var.x),
        var.y: ProjectionFunction(var.x),
    },
)

is_less = Superposition(
    signum,
    {
        var.x: Superposition(
            truncated_subtraction,
            {var.x: ProjectionFunction(var.y), var.y: ProjectionFunction(var.x)},
        ),
    },
)

is_leq = Superposition(
    signum,
    {
        var.x: Superposition(
            truncated_subtraction,
            {var.x: get_multivariate_successor(var.y), var.y: ProjectionFunction(var.x)},
        ),
    },
)

is_greater = Superposition(
    signum,
    {
        var.x: Superposition(
            truncated_subtraction,
            {var.x: ProjectionFunction(var.x), var.y: ProjectionFunction(var.y)},
        ),
    },
)

is_geq = Superposition(
    signum,
    {
        var.x: Superposition(
            truncated_subtraction,
            {var.x: get_multivariate_successor(var.x), var.y: ProjectionFunction(var.y)},
        ),
    },
)

is_equal = Superposition(multiplication, {var.x: is_leq, var.y: is_geq})

is_prime = Superposition(
    is_equal,
    {
        var.x: divisor_count,
        var.y: ConstantFunction(2),
    },
)

_prime_sequence_aux = Superposition(
    truncated_subtraction,
    {
        var.x: ConstantFunction(1),
        var.y: Superposition(
            multiplication,
            {
                var.x: Superposition(is_less, {var.x: ProjectionFunction(var.a), var.y: ProjectionFunction(var.n)}),
                var.y: Superposition(is_prime, {var.x: ProjectionFunction(var.n)}),
            },
        ),
    },
)

prime_sequence = PrimitiveRecursion(
    base=ConstantFunction(2),
    recursive=Superposition(
        BoundedMinimization(
            _prime_sequence_aux,
            var_bounding=var.b,
            var_subject=var.n,
        ),
        {
            var.a: ProjectionFunction(var.r),
            var.b: Superposition(
                addition,
                {
                    var.x: Superposition(factorial, {var.x: ProjectionFunction(var.r)}),
                    var.y: ConstantFunction(2),
                },
            ),
        },
    ),
    var_recursive_internal=var.r,
    var_recursive_param=var.k,
)
