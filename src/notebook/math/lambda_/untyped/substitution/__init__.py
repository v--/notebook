from .substitution import UntypedTermSubstitution
from .visitor import apply_substitution_to_term, substitute

__all__ = [
    'UntypedTermSubstitution',
    'apply_substitution_to_term',
    'substitute',
]
