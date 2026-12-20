from dataclasses import dataclass, field
from typing import Self
lazy from collections.abc import Mapping

from .exceptions import RecursiveFunctionVariableError
from .variable import Variable


@dataclass(frozen=True)
class VariableAssignment:
    mapping: Mapping[Variable, int] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for var, value in self.mapping.items():
            if value < 0:
                raise RecursiveFunctionVariableError(f'Expected a nonnegative integer assignment for {var}, but got {value}')

    @classmethod
    def infer(cls, **kwargs: int) -> Self:
        return cls({Variable(key): value for key, value in kwargs.items()})

    def get_value(self, var: Variable) -> int:
        if var in self.mapping:
            return self.mapping[var]

        raise RecursiveFunctionVariableError(f'No assignment specified for variable {var}')

    def modify(self, var: Variable, value: int) -> VariableAssignment:
        return VariableAssignment({**self.mapping, var: value})

    def clear(self, var: Variable) -> VariableAssignment:
        return VariableAssignment({v: value for v, value in self.mapping.items() if v != var})

    def __or__(self, other: VariableAssignment) -> VariableAssignment:
        if not isinstance(other, VariableAssignment):
            return NotImplemented

        return VariableAssignment({**self.mapping, **other.mapping})


EMPTY_ASSIGNMENT = VariableAssignment()
