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
    base=ProjectionFunction(var.a),
    recursive=get_multivariate_successor(var.r),
    var_recursive_internal=var.r,
    var_recursive_param=var.b,
)


multiplication = PrimitiveRecursion(
    base=ConstantFunction(0),
    recursive=Superposition(addition, {var.a: ProjectionFunction(var.r), var.b: ProjectionFunction(var.a)}),
    var_recursive_internal=var.r,
    var_recursive_param=var.b,
)


exponentiation = PrimitiveRecursion(
    base=ConstantFunction(1),
    recursive=Superposition(multiplication, {var.a: ProjectionFunction(var.r), var.b: ProjectionFunction(var.a)}),
    var_recursive_internal=var.r,
    var_recursive_param=var.b,
)


factorial = PrimitiveRecursion(
    base=ConstantFunction(1),
    recursive=Superposition(multiplication, {var.a: ProjectionFunction(var.r), var.b: Superposition(SuccessorFunction(var.a), {var.a: ProjectionFunction(var.a)})}),
    var_recursive_internal=var.r,
    var_recursive_param=var.a,
)


predecessor = PrimitiveRecursion(
    base=ConstantFunction(0),
    recursive=ProjectionFunction(var.a),
    var_recursive_internal=var.b,
    var_recursive_param=var.a,
)


truncated_subtraction = PrimitiveRecursion(
    base=ProjectionFunction(var.a),
    recursive=Superposition(predecessor, {var.a: ProjectionFunction(var.r)}),
    var_recursive_internal=var.r,
    var_recursive_param=var.b,
)


binary_min = Superposition(
    truncated_subtraction,
    {
        var.a: ProjectionFunction(var.a),
        var.b: Superposition(truncated_subtraction, {var.a: ProjectionFunction(var.a), var.b: ProjectionFunction(var.b)}),
    },
)

binary_max = Superposition(
    truncated_subtraction,
    {
        var.a: Superposition(addition, {var.a: ProjectionFunction(var.a), var.b: ProjectionFunction(var.b)}),
        var.b: Superposition(binary_min, {var.a: ProjectionFunction(var.a), var.b: ProjectionFunction(var.b)}),
    },
)

signum = Superposition(
    binary_min,
    {
        var.a: ProjectionFunction(var.a),
        var.b: ConstantFunction(1),
    },
)

_quot4 = BoundedMinimization(
    Superposition(
        truncated_subtraction,
        {
            var.a: Superposition(addition, {var.a: ProjectionFunction(var.a), var.b: ConstantFunction(1)}),
            var.b: Superposition(
                multiplication,
                {
                    var.a: ProjectionFunction(var.b),
                    var.b: Superposition(addition, {var.a: ProjectionFunction(var.c), var.b: ConstantFunction(1)}),
                },
            ),
        },
    ),
    var_bounding=var.u,
    var_subject=var.c,
)

quot = Superposition(
    _quot4,
    {
        var.a: ProjectionFunction(var.a),
        var.b: ProjectionFunction(var.b),
        var.u: Superposition(addition, {var.a: ProjectionFunction(var.a), var.b: ConstantFunction(1)}),
    },
)

rem = Superposition(
    multiplication,
    {
        var.a: Superposition(signum, {var.a: ProjectionFunction(var.b)}),
        var.b: Superposition(
            truncated_subtraction,
            {
                var.a: ProjectionFunction(var.a),
                var.b: Superposition(
                    multiplication,
                    {
                        var.a: ProjectionFunction(var.b),
                        var.b: Superposition(quot, {var.a: ProjectionFunction(var.a), var.b: ProjectionFunction(var.b)}),
                    },
                ),
            },
        ),
    },
)

is_divisible = Superposition(
    truncated_subtraction,
    {
        var.a: ConstantFunction(1),
        var.b: Superposition(
            signum,
            {
                var.a: Superposition(rem, {var.a: ProjectionFunction(var.b), var.b: ProjectionFunction(var.a)}),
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
                var.a: ProjectionFunction(var.r),
                var.b: Superposition(is_divisible, {var.a: ProjectionFunction(var.b), var.b: ProjectionFunction(var.a)}),
            },
        ),
        var_recursive_internal=var.r,
        var_recursive_param=var.b,
    ),
    {
        var.a: ProjectionFunction(var.a),
        var.b: ProjectionFunction(var.a),
    },
)

is_less = Superposition(
    signum,
    {
        var.a: Superposition(
            truncated_subtraction,
            {var.a: ProjectionFunction(var.b), var.b: ProjectionFunction(var.a)},
        ),
    },
)

is_leq = Superposition(
    signum,
    {
        var.a: Superposition(
            truncated_subtraction,
            {var.a: get_multivariate_successor(var.b), var.b: ProjectionFunction(var.a)},
        ),
    },
)

is_greater = Superposition(
    signum,
    {
        var.a: Superposition(
            truncated_subtraction,
            {var.a: ProjectionFunction(var.a), var.b: ProjectionFunction(var.b)},
        ),
    },
)

is_geq = Superposition(
    signum,
    {
        var.a: Superposition(
            truncated_subtraction,
            {var.a: get_multivariate_successor(var.a), var.b: ProjectionFunction(var.b)},
        ),
    },
)

is_equal = Superposition(multiplication, {var.a: is_leq, var.b: is_geq})

is_prime = Superposition(
    is_equal,
    {
        var.a: divisor_count,
        var.b: ConstantFunction(2),
    },
)

_prime_sequence_aux = Superposition(
    truncated_subtraction,
    {
        var.a: ConstantFunction(1),
        var.b: Superposition(
            multiplication,
            {
                var.a: Superposition(is_less, {var.a: ProjectionFunction(var.l), var.b: ProjectionFunction(var.n)}),
                var.b: Superposition(is_prime, {var.a: ProjectionFunction(var.n)}),
            },
        ),
    },
)

prime_sequence = PrimitiveRecursion(
    base=ConstantFunction(2),
    recursive=Superposition(
        BoundedMinimization(
            _prime_sequence_aux,
            var_bounding=var.u,
            var_subject=var.n,
        ),
        {
            var.l: ProjectionFunction(var.r),
            var.u: Superposition(
                addition,
                {
                    var.a: Superposition(factorial, {var.a: ProjectionFunction(var.r)}),
                    var.b: ConstantFunction(2),
                },
            ),
        },
    ),
    var_recursive_internal=var.r,
    var_recursive_param=var.k,
)
