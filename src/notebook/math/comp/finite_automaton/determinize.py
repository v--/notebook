from collections.abc import Collection

from notebook.support.coderefs import collector
from notebook.support.collections import SequentialMapping, SequentialSet

from .finite_automaton import FiniteAutomaton


def is_automata_deterministic[StateT, SymbolT](aut: FiniteAutomaton[StateT, SymbolT]) -> bool:
    if len(aut.initial) != 1:
        return False

    used_symbols = SequentialMapping[StateT, SequentialSet[SymbolT]]()

    for src, _, symbol in aut.transitions:
        used_symbols.setdefault(src, SequentialSet())

        if symbol in used_symbols[src]:
            return False

        used_symbols[src].add(symbol)

    return True


def _determinize_finite_automaton_recurse[StateT, SymbolT](
    nondet: FiniteAutomaton[StateT, SymbolT],
    det: FiniteAutomaton[Collection[StateT], SymbolT],
    visited: Collection[Collection[StateT]],
    src_set: Collection[StateT],
) -> None:
    by_symbol = SequentialMapping[SymbolT, SequentialSet[StateT]]()

    for src, dest, symbol in nondet.transitions:
        if src in src_set:
            by_symbol.setdefault(symbol, SequentialSet())
            by_symbol[symbol].add(dest)

    for symbol, dest_set in by_symbol.items():
        det.add_transition(src_set, dest_set, symbol)

    new_visited = SequentialSet(visited)
    new_visited.add(src_set)

    for dest_set in by_symbol.values():
        if dest_set not in visited:
            _determinize_finite_automaton_recurse(nondet, det, new_visited, dest_set)


@collector.ref('alg:determinization_of_finite_automata')
def determinize_finite_automaton[StateT, SymbolT](nondet: FiniteAutomaton[StateT, SymbolT]) -> FiniteAutomaton[Collection[StateT], SymbolT]:
    det = FiniteAutomaton[Collection[StateT], SymbolT]()
    det.initial.add(nondet.initial)

    _determinize_finite_automaton_recurse(
        nondet,
        det,
        visited=SequentialSet(),
        src_set=nondet.initial,
    )

    for src, dest, _ in det.transitions:
        if any(state in nondet.terminal for state in src):
            det.terminal.add(src)

        if any(state in nondet.terminal for state in dest):
            det.terminal.add(dest)

    return det
