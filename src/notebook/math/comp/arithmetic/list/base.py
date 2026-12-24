import abc
from collections.abc import Iterable, Iterator, Sequence
from typing import Self, overload

from notebook.math.comp.arithmetic.exceptions import ArithmeticEncodingError, ArithmeticEncodingKeyError

MAX_LIST_LENGTH = 10


class BaseListEncoding(Sequence[int], abc.ABC):
    _payload: Sequence[int]

    def __init__(self, values: Iterable[int]) -> None:
        payload = list(values)

        if len(payload) > MAX_LIST_LENGTH:
            raise ArithmeticEncodingError(f'Tuple with {len(payload)} elements exceeds the allowed {MAX_LIST_LENGTH} elements.')

        self._payload = list(payload)

    @overload
    def __getitem__(self, key: int) -> int: ...
    @overload
    def __getitem__(self, key: slice[int | None, int | None, int | None]) -> Self: ...
    def __getitem__(self, key: int | slice[int | None, int | None, int | None]) -> int | Self:
        try:
            result = self._payload[key]
        except KeyError:
            raise ArithmeticEncodingKeyError(key) from None

        if isinstance(result, Sequence):
            return type(self)(result)

        return result

    def __len__(self) -> int:
        return len(self._payload)

    def __iter__(self) -> Iterator[int]:
        return iter(self._payload)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, type(self)):
            return NotImplemented

        return self._payload == other._payload

    @abc.abstractmethod
    def encode(self) -> int:
        ...

    def __int__(self) -> int:
        return self.encode()

    def __hash__(self) -> int:
        return self.encode()
