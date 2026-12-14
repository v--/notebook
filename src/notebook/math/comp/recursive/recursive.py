from dataclasses import dataclass
lazy from collections.abc import Sequence

from notebook.commands.common.inflection import stringify_ordinal

from .exceptions import RecursiveFunctionArityError


@dataclass(frozen=True)
class SuccessorFunction:
    def __call__(self, *args: int) -> int:
        match args:
            case [x] if x >= 0:
                return x + 1

            case _:
                raise RecursiveFunctionArityError('The successor function accepts a single nonnegative integer')


successor = SuccessorFunction()


@dataclass(frozen=True)
class ConstantFunction:
    value: int

    # ruff: ignore[unused-method-parameter]
    def __call__(self, *arg: int) -> int:
        return self.value


@dataclass(frozen=True)
class ProjectionFunction:
    index: int

    def __call__(self, *args: int) -> int:
        try:
            return args[self.index]
        except KeyError:
            raise RecursiveFunctionArityError(f'The {stringify_ordinal(self.index)} successor function cannot operate on {len(args)} arguments') from None


@dataclass(frozen=True)
class Superposition:
    main: PrimitiveRecursiveFunction
    nested: Sequence[PrimitiveRecursiveFunction]

    def __call__(self, *args: int) -> int:
        return self.main(*(f(*args) for f in self.nested))


@dataclass(frozen=True)
class PrimitiveRecursion:
    base: PrimitiveRecursiveFunction
    inductive: PrimitiveRecursiveFunction

    def __call__(self, *args: int) -> int:
        if len(args) == 0:
            raise RecursiveFunctionArityError('Primitive recursion cannot operate on an empty argument list') from None

        *prefix, x = args

        if x < 0:
            raise RecursiveFunctionArityError(f'Expected a nonnegative integer for primitive recursion, but got {x}') from None

        if x == 0:
            return self.base(*prefix)

        return self.inductive(*prefix, x - 1, self.__call__(*prefix, x - 1))


type PrimitiveRecursiveFunction = SuccessorFunction | ConstantFunction | ProjectionFunction | Superposition | PrimitiveRecursion
