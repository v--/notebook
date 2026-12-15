lazy from collections.abc import Collection

import pytest

from .common import variables as var
from .exceptions import RecursiveFunctionVariableError
from .recursive import (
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
    assert succ(x=3) == 4
    assert get_free_variable_names(succ) == {'x'}


def test_successor_wrong_variable() -> None:
    succ = SuccessorFunction(var.x)
    assert get_free_variable_names(succ) == {'x'}

    with pytest.raises(RecursiveFunctionVariableError, match='No assignment specified for variable x'):
        assert succ(y=3)


def test_superposition_passthrough() -> None:
    succ = Superposition.infer(ProjectionFunction(var.y), y=SuccessorFunction(var.x))
    assert get_free_variable_names(succ) == {'x'}
    assert succ(x=3) == 4


def test_superposition_missing_functions() -> None:
    with pytest.raises(RecursiveFunctionVariableError, match='Unassigned variable y in superposition'):
        Superposition.infer(ProjectionFunction(var.y))


def test_superposition_excessive_functions() -> None:
    with pytest.raises(RecursiveFunctionVariableError, match='The main superposition function accepts y, but got z'):
        Superposition.infer(ProjectionFunction(var.y), z=SuccessorFunction(var.x))


def test_primitive_recursion_succ() -> None:
    identity = PrimitiveRecursion(
        base=ConstantFunction(0),
        recursive=Superposition.infer(SuccessorFunction(var.z), z=ProjectionFunction(var.y)),
        var_recursive_internal=var.y,
        var_recursive_param=var.x,
    )

    assert get_free_variable_names(identity) == {'x'}
    assert identity(x=3) == 3
