lazy from collections.abc import Mapping

import pytest

from notebook.math.lambda_.algebraic_types import SIMPLE_ALGEBRAIC_SIGNATURE
from notebook.math.lambda_.common import variable_factory as var
from notebook.math.lambda_.common import variable_placeholder_factory as varp
from notebook.math.lambda_.parsing import (
    parse_term_placeholder,
    parse_type,
    parse_type_placeholder,
    parse_typed_term,
    parse_typed_term_schema,
    parse_variable,
    parse_variable_placeholder,
)
from notebook.support.pytest import pytest_parametrize_kwargs
from notebook.support.schemas import SchemaInferenceError

from .base import AtomicLambdaSchemaInstantiation
from .term_inference import infer_instantiation_from_term


@pytest_parametrize_kwargs(
    dict(
        schema='x',
        term='y',
        variable_mapping={'x': 'y'},
        term_mapping={},
        type_mapping={},
    ),
    dict(
        schema='M',
        term='y',
        variable_mapping={},
        term_mapping={'M': 'y'},
        type_mapping={},
    ),
    dict(
        schema='(xx)',
        term='(yy)',
        variable_mapping={'x': 'y'},
        term_mapping={},
        type_mapping={},
    ),
    dict(
        schema='(xM)',
        term='(yy)',
        variable_mapping={'x': 'y'},
        term_mapping={'M': 'y'},
        type_mapping={},
    ),
    dict(
        schema='(λx:τ.M)',
        term='(λy:σ.y)',
        variable_mapping={'x': 'y'},
        term_mapping={'M': 'y'},
        type_mapping={'τ': 'σ'},
    ),
)
def test_infer_success(
    term: str,
    schema: str,
    variable_mapping: Mapping[str, str],
    term_mapping: Mapping[str, str],
    type_mapping: Mapping[str, str],
) -> None:
    instantiation = infer_instantiation_from_term(parse_typed_term_schema(schema), parse_typed_term(term))
    expected = AtomicLambdaSchemaInstantiation(
        variable_mapping={parse_variable_placeholder(placeholder): parse_variable(value) for placeholder, value in variable_mapping.items()},
        term_mapping={parse_term_placeholder(placeholder): parse_typed_term(value) for placeholder, value in term_mapping.items()},
        type_mapping={parse_type_placeholder(placeholder): parse_type(value) for placeholder, value in type_mapping.items()},
    )

    assert instantiation == expected


def test_constant_infer_success() -> None:
    schema = parse_typed_term_schema('U₊', SIMPLE_ALGEBRAIC_SIGNATURE)
    term = parse_typed_term('U₊', SIMPLE_ALGEBRAIC_SIGNATURE)
    assert infer_instantiation_from_term(schema, term) == AtomicLambdaSchemaInstantiation()


def test_constant_instantiation_failure() -> None:
    with pytest.raises(SchemaInferenceError, match='Cannot match constant U₊ to x'):
        infer_instantiation_from_term(
            parse_typed_term_schema('U₊', SIMPLE_ALGEBRAIC_SIGNATURE),
            parse_typed_term('x', SIMPLE_ALGEBRAIC_SIGNATURE),
        )


def test_variable_instantiation_failure() -> None:
    with pytest.raises(SchemaInferenceError, match=r'Cannot match variable placeholder x to \(xx\)'):
        infer_instantiation_from_term(
            parse_typed_term_schema('x'),
            parse_typed_term('(xx)'),
        )


def test_application_instantiation_failure() -> None:
    with pytest.raises(SchemaInferenceError, match=r'Cannot match application schema \(xx\) to \(λx:τ.x\)'):
        infer_instantiation_from_term(
            parse_typed_term_schema('(xx)'),
            parse_typed_term('(λx:τ.x)'),
        )


def test_abstraction_instantiation_failure() -> None:
    with pytest.raises(SchemaInferenceError, match=r'Cannot match abstraction schema \(λx:τ.x\) to \(xx\)'):
        infer_instantiation_from_term(
            parse_typed_term_schema('(λx:τ.x)'),
            parse_typed_term('(xx)'),
        )


def test_abstraction_annotation_success() -> None:
    schema = parse_typed_term_schema('(λx:τ.x)')
    term = parse_typed_term('(λx:ι.x)', SIMPLE_ALGEBRAIC_SIGNATURE)
    assert infer_instantiation_from_term(schema, term) == AtomicLambdaSchemaInstantiation(
        variable_mapping={varp.x: var.x},
        type_mapping={parse_type_placeholder('τ'): parse_type('ι', SIMPLE_ALGEBRAIC_SIGNATURE)},
    )


def test_incompatible_subterm_instantiation_failure() -> None:
    with pytest.raises(SchemaInferenceError, match=r'Cannot instantiate variable placeholder x to both y and z'):
        infer_instantiation_from_term(
            parse_typed_term_schema('(xx)'),
            parse_typed_term('(yz)'),
        )
