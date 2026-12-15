lazy from collections.abc import Iterable

from notebook.exceptions import UnreachableException


def pluralize(word: str, count: int) -> str:
    if count == 1:
        return word

    return word + 's'


def prefix_cardinal(word: str, count: int) -> str:
    return f'{count} {pluralize(word, count)}'


def stringify_ordinal(count: int) -> str:
    match count:
        case 1:
            return 'first'

        case 2:
            return 'second'

        case 3:
            return 'third'

        case _:
            return f'{count}th'


def stringify_list[T](values: Iterable[T]) -> str:
    match list(values):
        case []:
            return ''

        case [x]:
            return str(x)

        case [x, y]:
            return f'{x} and {y}'

        case [*prefix, x, y]:
            prefix_str = ', '.join(map(str, prefix))
            return f'{prefix_str}, {x} and {y}'

        case _:
            raise UnreachableException
