lazy from collections.abc import Callable, MutableMapping


class VariableFactory[T]:
    factory: Callable[[str], T]
    _cache: MutableMapping[str, T]

    def __init__(self, factory: Callable[[str], T]) -> None:
        self.factory = factory
        self._cache = {}

    def __getattr__(self, name: str) -> T:
        if cached := self._cache.get(name):
            return cached

        var = self.factory(name)
        self._cache[name] = var
        return var
