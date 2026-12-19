from .collapse_constants import collapse_constants, collapse_constants_prop
from .collapse_repeated_negation import collapse_repeated_negation, collapse_repeated_negation_prop
from .dualize_formula import dualize_formula, dualize_formula_prop
from .expand_constants import expand_constants, expand_constants_prop
from .pull_quantifiers import pull_quantifiers
from .quantifier_closure import existential_closure, quantifier_closure, universal_closure

__all__ = [
    'collapse_constants',
    'collapse_constants_prop',
    'collapse_repeated_negation',
    'collapse_repeated_negation_prop',
    'dualize_formula',
    'dualize_formula_prop',
    'existential_closure',
    'expand_constants',
    'expand_constants_prop',
    'pull_quantifiers',
    'quantifier_closure',
    'universal_closure',
]
