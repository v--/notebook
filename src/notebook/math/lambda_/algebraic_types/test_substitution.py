import re

import pytest

from notebook.math.lambda_.arrow_types import derive_type
from notebook.math.lambda_.common.variables import variable_factory as var
from notebook.math.lambda_.instantiation import AtomicLambdaSchemaInstantiation
from notebook.math.lambda_.parsing import (
    parse_type,
    parse_type_placeholder,
    parse_typed_term,
    parse_typing_rule,
    parse_variable_assertion,
)
from notebook.math.lambda_.signature import BaseTypeSymbol, ConstantTermSymbol, LambdaSignature
from notebook.math.lambda_.type_context import TypeContext
from notebook.math.lambda_.type_derivation import (
    TypeDerivationError,
    UnknownDerivationRuleError,
    apply,
    assume,
    premise_config,
)
from notebook.support.coderefs import collector
from notebook.support.inference import ImproperInferenceRuleSymbol

from .substitution import substitute_in_tree
from .system import SIMPLE_ALGEBRAIC_SIGNATURE, SIMPLE_ALGEBRAIC_TYPE_SYSTEM


def test_substitute_variable_noop() -> None:
    tree = assume(parse_variable_assertion('x: τ'))
    src = var.y
    dest = assume(parse_variable_assertion('z: τ'))

    assert substitute_in_tree(tree, variable_mapping={src: dest}) == tree


def test_substitute_incompatible_type() -> None:
    tree = assume(parse_variable_assertion('x: τ'))
    src = var.x
    dest = assume(parse_variable_assertion('z: σ'))

    with pytest.raises(TypeDerivationError, match='Cannot substitute x: τ for z: σ in x: τ due to incompatible types'):
        substitute_in_tree(tree, {src: dest})


def test_substitute_variable() -> None:
    tree = assume(parse_variable_assertion('x: τ'))
    src = var.x
    dest = assume(parse_variable_assertion('y: τ'))

    assert substitute_in_tree(tree, variable_mapping={src: dest}) == dest


def test_substitute_application() -> None:
    context = TypeContext({
        var.x: parse_type('(τ → σ)'),
        var.y: parse_type('τ'),
        var.z: parse_type('τ'),
    })

    tree = derive_type(
        parse_typed_term('(xy)'),
        context,
    )
    src = var.y
    dest = derive_type(
        parse_typed_term('z'),
        context,
    )

    expected = derive_type(
        parse_typed_term('(xz)'),
        context,
    )

    assert substitute_in_tree(tree, {src: dest}) == expected


def test_substitute_abstraction_noop() -> None:
    context = TypeContext({
        var.x: parse_type('τ'),
    })
    tree = derive_type(
        parse_typed_term('(λx:τ.x)'),
    )
    src = var.x
    dest = derive_type(src, context)
    assert substitute_in_tree(tree, {src: dest}) == tree


def test_substitute_abstraction_renaming() -> None:
    tree = derive_type(
        parse_typed_term('(λx:(τ → σ).(xy))'),
        TypeContext({var.y: parse_type('τ')}),
    )
    src = var.y
    dest = assume(parse_variable_assertion('x: τ'))
    expected = derive_type(
        parse_typed_term('(λa:(τ → σ).(ax))'),
        TypeContext({var.x: parse_type('τ')}),
    )

    assert substitute_in_tree(tree, variable_mapping={src: dest}) == expected


@collector.ref('ex:alg:lambda_term_substitution/composed_vs_iterated')
def test_substitute_abstraction_renaming_simultaneous() -> None:
    tree = derive_type(
        parse_typed_term('(λa:(τ → σ).(xb))'),
        TypeContext({
            var.x: parse_type('(τ → σ)'),
            var.b: parse_type('τ'),
        }),
    )
    mapping = {
        var.x: assume(parse_variable_assertion('a: (τ → σ)')),
        var.b: assume(parse_variable_assertion('x: τ')),
    }
    expected = derive_type(
        parse_typed_term('(λb:(τ → σ).(ax))'),
        TypeContext({
            var.a: parse_type('(τ → σ)'),
            var.x: parse_type('τ'),
        }),
    )

    assert substitute_in_tree(tree, variable_mapping=mapping) == expected


def test_substitute_abstraction_no_renaming() -> None:
    tree = derive_type(
        parse_typed_term('(λx:(τ → σ).(xy))'),
        TypeContext({var.y: parse_type('τ')}),
    )
    src = var.y
    dest = assume(parse_variable_assertion('z: τ'))

    expected = derive_type(
        parse_typed_term('(λx:(τ → σ).(xz))'),
        TypeContext({var.z: parse_type('τ')}),
    )

    assert substitute_in_tree(tree, variable_mapping={src: dest}) == expected


def test_substitute_nested_abstraction_noop() -> None:
    tree = derive_type(
        parse_typed_term('(λx:τ.(λy:τ.x))'),
    )
    src = var.y
    dest = assume(parse_variable_assertion('x: τ'))
    assert substitute_in_tree(tree, {src: dest}) == tree


def test_substitute_unknown_rule() -> None:
    signature = LambdaSignature(ConstantTermSymbol('𝕔'), BaseTypeSymbol('𝕥'))
    rule = parse_typing_rule('R', f'{ImproperInferenceRuleSymbol.SEQUENT} 𝕔: 𝕥', signature)
    tree = apply(rule)
    src = var.x
    dest = assume(parse_variable_assertion('y: 𝕥', signature))

    with pytest.raises(UnknownDerivationRuleError, match=re.escape("Unrecognized inference rule '(R) ⊩ 𝕔: 𝕥'")):
        substitute_in_tree(tree, {src: dest})


# Analogous to the previous test, but with a rule name that collides with an arrow type rule
def test_substitute_unknown_rule_with_matching_name() -> None:
    signature = LambdaSignature(ConstantTermSymbol('𝕔'), BaseTypeSymbol('𝕥'))
    rule = parse_typing_rule('→₊', f'{ImproperInferenceRuleSymbol.SEQUENT} 𝕔: 𝕥', signature)
    tree = apply(rule)
    src = var.x
    dest = assume(parse_variable_assertion('y: 𝕥', signature))

    with pytest.raises(UnknownDerivationRuleError, match=re.escape("Unrecognized inference rule '(→₊) ⊩ 𝕔: 𝕥'")):
        substitute_in_tree(tree, {src: dest})


def test_substitute_top_intro_noop() -> None:
    tree = apply(SIMPLE_ALGEBRAIC_TYPE_SYSTEM['𝟙₊'])
    src = var.x
    dest = assume(parse_variable_assertion('x: 𝟘', SIMPLE_ALGEBRAIC_SIGNATURE))

    assert substitute_in_tree(tree, {src: dest}) == tree


def test_substitute_bot_elim() -> None:
    tree = apply(
        SIMPLE_ALGEBRAIC_TYPE_SYSTEM['𝟘₋'],
        assume(
            parse_variable_assertion('x: 𝟘', SIMPLE_ALGEBRAIC_SIGNATURE),
        ),
        instantiation=AtomicLambdaSchemaInstantiation(
            type_mapping={
                parse_type_placeholder('τ'): parse_type('τ', SIMPLE_ALGEBRAIC_SIGNATURE),
            },
        ),
    )

    src = var.x
    dest = assume(parse_variable_assertion('y: 𝟘', SIMPLE_ALGEBRAIC_SIGNATURE))

    expected = apply(
        SIMPLE_ALGEBRAIC_TYPE_SYSTEM['𝟘₋'],
        dest,
        instantiation=AtomicLambdaSchemaInstantiation(
            type_mapping={
                parse_type_placeholder('τ'): parse_type('τ', SIMPLE_ALGEBRAIC_SIGNATURE),
            },
        ),
    )

    assert substitute_in_tree(tree, {src: dest}) == expected


def test_substitute_sum_elim_without_renaming() -> None:
    tree = apply(
        SIMPLE_ALGEBRAIC_TYPE_SYSTEM['+₋'],

        apply(
            SIMPLE_ALGEBRAIC_TYPE_SYSTEM['+₊ₗ'],
            assume(parse_variable_assertion('x: 𝟙', SIMPLE_ALGEBRAIC_SIGNATURE)),
            instantiation=AtomicLambdaSchemaInstantiation(
                type_mapping={
                    parse_type_placeholder('σ'): parse_type('σ', SIMPLE_ALGEBRAIC_SIGNATURE),
                },
            ),
        ),

        premise_config(
            tree=assume(parse_variable_assertion('a: 𝟙', SIMPLE_ALGEBRAIC_SIGNATURE)),
            attachments=[parse_variable_assertion('y: 𝟙', SIMPLE_ALGEBRAIC_SIGNATURE)],
        ),

        premise_config(
            tree=apply(SIMPLE_ALGEBRAIC_TYPE_SYSTEM['𝟙₊']),
            attachments=[parse_variable_assertion('z: σ', SIMPLE_ALGEBRAIC_SIGNATURE)],
        ),
    )

    # "a" gets replaced with "y", and due to renaming "y" gets replaced with "a"
    src = var.a
    dest = assume(parse_variable_assertion('y: 𝟙', SIMPLE_ALGEBRAIC_SIGNATURE))

    expected = apply(
        SIMPLE_ALGEBRAIC_TYPE_SYSTEM['+₋'],

        apply(
            SIMPLE_ALGEBRAIC_TYPE_SYSTEM['+₊ₗ'],
            assume(parse_variable_assertion('x: 𝟙', SIMPLE_ALGEBRAIC_SIGNATURE)),
            instantiation=AtomicLambdaSchemaInstantiation(
                type_mapping={
                    parse_type_placeholder('σ'): parse_type('σ', SIMPLE_ALGEBRAIC_SIGNATURE),
                },
            ),
        ),

        premise_config(
            tree=assume(parse_variable_assertion('y: 𝟙', SIMPLE_ALGEBRAIC_SIGNATURE)),
            attachments=[parse_variable_assertion('a: 𝟙', SIMPLE_ALGEBRAIC_SIGNATURE)],
        ),

        premise_config(
            tree=apply(SIMPLE_ALGEBRAIC_TYPE_SYSTEM['𝟙₊']),
            attachments=[parse_variable_assertion('z: σ', SIMPLE_ALGEBRAIC_SIGNATURE)],
        ),
    )

    assert substitute_in_tree(tree, variable_mapping={src: dest}) == expected
