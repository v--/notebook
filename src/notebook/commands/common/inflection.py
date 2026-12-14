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
