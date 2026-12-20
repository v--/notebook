import abc
from dataclasses import dataclass
from typing import Self, override
lazy from collections.abc import Collection, Iterable, Mapping

from notebook.support.unicode import pluralize, stringify_list

from .assignment import RecursiveFunctionVariableError, VariableAssignment
lazy from .variable import Variable


class RecursiveFunctionMixin(abc.ABC):
    @abc.abstractmethod
    def evaluate(self, assignment: VariableAssignment) -> int:
        ...

    def __call__(self, assignment: VariableAssignment | Mapping[Variable, int] | None = None, /, **kwargs: int) -> int:
        match assignment:
            case VariableAssignment():
                return self.evaluate(assignment | VariableAssignment.infer(**kwargs))

            case Mapping():
                return self.evaluate(VariableAssignment(assignment) | VariableAssignment.infer(**kwargs))

            case None:
                return self.evaluate(VariableAssignment.infer(**kwargs))

    @abc.abstractmethod
    def iter_free_variables(self) -> Iterable[Variable]:
        ...

    def get_free_variables(self) -> Collection[Variable]:
        return set(self.iter_free_variables())


@dataclass(frozen=True)
class SuccessorFunction(RecursiveFunctionMixin):
    variable: Variable

    def evaluate(self, assignment: VariableAssignment) -> int:
        # This will error out if the variable is not in the assignment
        value = assignment.get_value(self.variable)
        others = {var for var in assignment.mapping if var != self.variable}

        if len(assignment.mapping) > 1:
            raise RecursiveFunctionVariableError(f'Unexpected {pluralize('variable', len(others))} {stringify_list(others)} for successor function for {self.variable}')

        return value + 1

    @override
    def iter_free_variables(self) -> Iterable[Variable]:
        yield self.variable


@dataclass(frozen=True)
class ConstantFunction(RecursiveFunctionMixin):
    value: int

    # ruff: ignore[unused-method-parameter]
    def evaluate(self, assignment: VariableAssignment) -> int:
        return self.value

    @override
    def iter_free_variables(self) -> Iterable[Variable]:
        return []


@dataclass(frozen=True)
class ProjectionFunction(RecursiveFunctionMixin):
    variable: Variable

    def evaluate(self, assignment: VariableAssignment) -> int:
        return assignment.get_value(self.variable)

    @override
    def iter_free_variables(self) -> Iterable[Variable]:
        yield self.variable


@dataclass(frozen=True)
class Superposition(RecursiveFunctionMixin):
    main: PrimitiveRecursiveFunction
    nested: Mapping[Variable, PrimitiveRecursiveFunction]

    def __post_init__(self) -> None:
        main_vars = set(self.main.get_free_variables())
        remaining_vars = set(self.main.get_free_variables())

        for var in self.nested:
            try:
                remaining_vars.remove(var)
            except KeyError:
                raise RecursiveFunctionVariableError(f'The main superposition function accepts only {stringify_list(main_vars)}, but got {var}') from None

        if len(remaining_vars) > 0:
            raise RecursiveFunctionVariableError(f'Unassigned {pluralize('variable', len(remaining_vars))} {stringify_list(remaining_vars)} in superposition') from None

    @classmethod
    def infer(cls, main: PrimitiveRecursiveFunction, **kwargs: PrimitiveRecursiveFunction) -> Self:
        return cls(main, {Variable(key): value for key, value in kwargs.items()})

    def evaluate(self, assignment: VariableAssignment) -> int:
        return self.main(
            VariableAssignment({var: nested(assignment) for var, nested in self.nested.items()}),
        )

    @override
    def iter_free_variables(self) -> Iterable[Variable]:
        for var in self.main.iter_free_variables():
            yield from self.nested[var].iter_free_variables()


@dataclass(frozen=True)
class PrimitiveRecursion(RecursiveFunctionMixin):
    base: PrimitiveRecursiveFunction
    recursive: PrimitiveRecursiveFunction
    var_recursive_param: Variable
    var_recursive_internal: Variable

    def evaluate(self, assignment: VariableAssignment) -> int:
        value = assignment.get_value(self.var_recursive_param)

        if value == 0:
            return self.base(assignment.clear(self.var_recursive_param))

        recursive_call_assignment = assignment.modify(self.var_recursive_param, value - 1)
        return self.recursive(
            recursive_call_assignment.modify(self.var_recursive_internal, self.evaluate(recursive_call_assignment)),
        )

    @override
    def iter_free_variables(self) -> Iterable[Variable]:
        yield self.var_recursive_param
        yield from self.base.iter_free_variables()

        for var in self.recursive.iter_free_variables():
            if var != self.var_recursive_internal:
                yield var


@dataclass(frozen=True)
class BoundedMinimization(RecursiveFunctionMixin):
    objective: PrimitiveRecursiveFunction
    var_bounding: Variable
    var_subject: Variable

    def evaluate(self, assignment: VariableAssignment) -> int:
        bound = assignment.get_value(self.var_bounding)

        for k in range(bound):
            if self.objective.evaluate(assignment.modify(self.var_subject, k)) == 0:
                return k

        return bound

    @override
    def iter_free_variables(self) -> Iterable[Variable]:
        yield self.var_bounding

        for var in self.objective.iter_free_variables():
            if var != self.var_subject:
                yield var


type PrimitiveRecursiveFunction = SuccessorFunction | ConstantFunction | ProjectionFunction | Superposition | PrimitiveRecursion | BoundedMinimization
