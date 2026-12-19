lazy from collections.abc import Collection

import pytest

from notebook.support.coderefs import collector

from .common import variables as var
from .exceptions import RecursiveFunctionVariableError
from .recursive import (
    BoundedMinimization,
    ConstantFunction,
    PrimitiveRecursion,
    PrimitiveRecursiveFunction,
    ProjectionFunction,
    SuccessorFunction,
    Superposition,
)


def get_free_variable_names(fun: PrimitiveRecursiveFunction) -> Collection[str]:
    return {str(var) for var in fun.get_free_variables()}


def test_successor() -> None:
    succ = SuccessorFunction(var.x)
    assert succ({var.x: 3}) == 4
    assert succ.get_free_variables() == {var.x}


def test_successor_wrong_variable() -> None:
    succ = SuccessorFunction(var.x)
    assert succ.get_free_variables() == {var.x}

    with pytest.raises(RecursiveFunctionVariableError, match='No assignment specified for variable x'):
        assert succ({var.y: 3})


def test_superposition_passthrough() -> None:
    succ = Superposition.infer(ProjectionFunction(var.y), y=SuccessorFunction(var.x))
    assert succ.get_free_variables() == {var.x}
    assert succ({var.x: 3}) == 4


def test_superposition_missing_functions() -> None:
    with pytest.raises(RecursiveFunctionVariableError, match='Unassigned variable y in superposition'):
        Superposition.infer(ProjectionFunction(var.y))


def test_superposition_excessive_functions() -> None:
    with pytest.raises(RecursiveFunctionVariableError, match='The main superposition function accepts only y, but got z'):
        Superposition.infer(ProjectionFunction(var.y), z=SuccessorFunction(var.x))


@collector.ref('ex:def:primitive_recursive_function/constant')
def test_primitive_recursion_identity_first() -> None:
    identity = PrimitiveRecursion(
        base=ConstantFunction(0),
        # Here we project the parameter that gets passed down by the recursion
        recursive=Superposition(SuccessorFunction(var.z), {var.z: ProjectionFunction(var.x)}),
        var_recursive_internal=var.y,
        var_recursive_param=var.x,
    )

    assert identity.get_free_variables() == {var.x}
    assert identity({var.x: 3}) == 3


def test_primitive_recursion_identity_second() -> None:
    identity = PrimitiveRecursion(
        base=ConstantFunction(0),
        # Here we project the result of the recursive evaluation
        recursive=Superposition(SuccessorFunction(var.z), {var.z: ProjectionFunction(var.y)}),
        var_recursive_internal=var.y,
        var_recursive_param=var.x,
    )

    assert identity.get_free_variables() == {var.x}
    assert identity({var.x: 3}) == 3
