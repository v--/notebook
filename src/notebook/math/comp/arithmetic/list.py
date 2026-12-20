import functools
import operator
from collections.abc import Iterable, Iterator, Sequence
from typing import Self, overload

from notebook.math.arithmetic.primes import iter_primes
from notebook.support.coderefs import collector

from .exceptions import ArithmeticEncodingError, ArithmeticEncodingKeyError

MAX_LIST_LENGTH = 10
_PRIMES = list(iter_primes(MAX_LIST_LENGTH))


@collector.ref('def:arithmetic_encoding_of_lists')
class ListEncoding(Sequence[int]):
    _payload: Sequence[int]

    def __init__(self, values: Iterable[int]) -> None:
        payload = list(values)

        if len(payload) > MAX_LIST_LENGTH:
            raise ArithmeticEncodingError(f'Tuple with {len(payload)} elements exceeds the allowed {MAX_LIST_LENGTH} elements.')

        self._payload = list(payload)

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

    @overload
    def __getitem__(self, key: int) -> int: ...
    @overload
    def __getitem__(self, key: slice[int | None, int | None, int | None]) -> ListEncoding: ...
    def __getitem__(self, key: int | slice[int | None, int | None, int | None]) -> int | ListEncoding:
        try:
            result = self._payload[key]
        except KeyError:
            raise ArithmeticEncodingKeyError(key) from None

        if isinstance(result, Sequence):
            return ListEncoding(result)

        return result

    def __len__(self) -> int:
        return len(self._payload)

    def __iter__(self) -> Iterator[int]:
        return iter(self._payload)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ListEncoding):
            return NotImplemented

        return self._payload == other._payload

    def encode(self) -> int:
        return functools.reduce(
            operator.mul,
            (p ** (x + 1) for p, x in zip(_PRIMES, self._payload, strict=False)),
            1,
        )

    def __int__(self) -> int:
        return self.encode()

    def __hash__(self) -> int:
        return self.encode()
