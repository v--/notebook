import math.integer
from dataclasses import dataclass
from typing import Self, override

from notebook.math.arithmetic.gcd import ModularEquation, chinese_remainder_theorem_iteration
from notebook.math.comp.arithmetic.exceptions import ArithmeticEncodingError
from notebook.support.coderefs import collector

from .base import BaseListEncoding


def godels_beta_function(c: int, d: int, i: int) -> int:
    return c % ((i + 1) * d + 1)


@dataclass
class ArithmeticPairEncoding:
    a: int
    b: int

    @classmethod
    def decode(cls, value: int) -> Self:
        for s in range(max(value, 2)):
            if (s + 1) ** 2 > value:
                break
        else:
            raise ArithmeticEncodingError(f'Not an encoding of a pair: {value}.')

        b = value - s ** 2
        a = s - b
        return cls(a, b)

    def encode(self) -> int:
        return (self.a + self.b) ** 2 + self.b


@collector.ref('def:beta_function_list_encoding')
class BetaFunctionListEncoding(BaseListEncoding):
    @classmethod
    def decode(cls, value: int, arity: int) -> Self:
        pair = ArithmeticPairEncoding.decode(value)
        return cls([
            godels_beta_function(pair.a, pair.b, i) for i in range(arity)
        ])

    @override
    def encode(self) -> int:
        if len(self._payload) == 0:
            return 0

        k = max(*self._payload, len(self._payload))
        d = math.integer.factorial(k)
        c = chinese_remainder_theorem_iteration([
            ModularEquation(value=value, modulus=(i + 1) * d + 1)
            for i, value in enumerate(self._payload)
        ])

        return ArithmeticPairEncoding(c, d).encode()
