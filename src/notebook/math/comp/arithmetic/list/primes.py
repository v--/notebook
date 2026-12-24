import functools
import operator
from typing import Self, override

from notebook.math.arithmetic.primes import iter_primes
from notebook.math.comp.arithmetic.exceptions import ArithmeticEncodingError
from notebook.support.coderefs import collector

from .base import BaseListEncoding

MAX_LIST_LENGTH = 10
_PRIMES = list(iter_primes(MAX_LIST_LENGTH))


@collector.ref('def:prime_list_encoding')
class PrimePowerListEncoding(BaseListEncoding):
    @classmethod
    def decode(cls, value: int) -> Self:
        current = value
        powers = list[int]()

        for i, p in enumerate(_PRIMES):
            powers.append(0)
            q, r = divmod(current, p)

            while r == 0 and q > 0:
                current = q
                powers[i] += 1
                q, r = divmod(current, p)

            if powers[i] == 0:
                break

        decoded = [p - 1 for p in powers if p > 0]

        if current != 1:
            raise ArithmeticEncodingError(f'We do not know how to proceed with {current} after decoding {decoded} from {value}.')

        return cls(decoded)

    @override
    def encode(self) -> int:
        return functools.reduce(
            operator.mul,
            (p ** (x + 1) for p, x in zip(_PRIMES, self._payload, strict=False)),
            1,
        )
