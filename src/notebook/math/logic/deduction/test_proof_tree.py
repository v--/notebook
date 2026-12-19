import re
from textwrap import dedent

import pytest

from notebook.math.logic.classical_logic import CLASSICAL_NATURAL_DEDUCTION_SYSTEM
from notebook.math.logic.instantiation import AtomicLogicSchemaInstantiation
from notebook.math.logic.parsing import (
    parse_formula,
    parse_formula_placeholder,
    parse_formula_with_substitution,
    parse_marker,
    parse_term_placeholder,
)
from notebook.math.logic.parsing.parser import parse_term
from notebook.math.logic.propositional import parse_prop_formula
from notebook.support.coderefs import collector
lazy from notebook.math.logic.signature import FormalLogicSignature

from .exceptions import RuleApplicationError
from .markers import MarkedFormula, MarkedFormulaWithSubstitution
from .proof_tree import AssumptionTree, apply, assume, premise_config


def prop_assume(formula: str, marker: str) -> AssumptionTree:
    return assume(parse_prop_formula(formula), parse_marker(marker))


def prop_marked_formula(formula: str, marker: str) -> MarkedFormula:
    return MarkedFormula(
        parse_prop_formula(formula),
        parse_marker(marker),
    )


def test_assumption_tree() -> None:
    tree = prop_assume('p', 'u')
    assert tree.get_cumulative_assumptions() == {prop_marked_formula('p', 'u')}
    assert str(tree) == dedent("""\
        [p]ᵘ
        """,
    )


def test_single_implication_intro() -> None:
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₊'],
        prop_assume('q', 'u'),
        instantiation=AtomicLogicSchemaInstantiation(
            formula_mapping={
                parse_formula_placeholder('φ'): parse_prop_formula('p'),
            },
        ),
    )

    assert tree.get_cumulative_assumptions() == {prop_marked_formula('q', 'u')}
    assert str(tree) == dedent("""\
          [q]ᵘ
         _______ →₊
         (p → q)
        """,
    )


def test_double_implication_intro() -> None:
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₊'],
        premise_config(
            attachments=[prop_marked_formula('p', 'u')],
            tree=apply(
                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₊'],
                prop_assume('p', 'u'),
                instantiation=AtomicLogicSchemaInstantiation(
                    formula_mapping={
                        parse_formula_placeholder('φ'): parse_prop_formula('q'),
                    },
                ),
            ),
        ),
    )

    assert tree.get_cumulative_assumptions() == set()
    assert str(tree) == dedent("""\
              [p]ᵘ
             _______ →₊
             (q → p)
        u _____________ →₊
          (p → (q → p))
        """,
    )


def test_efq() -> None:
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['EFQ'],
        prop_assume('⊥', 'u'),
        instantiation=AtomicLogicSchemaInstantiation(
            formula_mapping={
                parse_formula_placeholder('φ'): parse_prop_formula('p'),
            },
        ),
    )

    assert tree.get_cumulative_assumptions() == {prop_marked_formula('⊥', 'u')}
    assert str(tree) == dedent("""\
        [⊥]ᵘ
        ____ EFQ
         p
        """,
    )


def test_or_intro() -> None:
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∨₊ₗ'],
        prop_assume('p', 'u'),
        instantiation=AtomicLogicSchemaInstantiation(
            formula_mapping={
                parse_formula_placeholder('ψ'): parse_prop_formula('q'),
            },
        ),
    )

    assert tree.get_cumulative_assumptions() == {prop_marked_formula('p', 'u')}
    assert str(tree) == dedent("""\
         [p]ᵘ
        _______ ∨₊ₗ
        (p ∨ q)
        """,
    )


@collector.ref('ex:def:propositional_natural_deduction/efq_vs_dne')
def test_dne() -> None:
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₊'],
        premise_config(
            attachments=[prop_marked_formula('¬¬p', 'u')],
            tree=apply(
                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['RAA'],
                premise_config(
                    attachments=[prop_marked_formula('¬p', 'v')],
                    tree=apply(
                        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['¬₋'],
                        prop_assume('¬¬p', 'u'),
                        prop_assume('¬p', 'v'),
                    ),
                ),
            ),
        ),
    )

    assert str(tree) == dedent("""\
          [¬¬p]ᵘ    [¬p]ᵛ
          _______________ ¬₋
                 ⊥
        v _______________ RAA
                 p
        u _______________ →₊
             (¬¬p → p)
        """,
    )


# thm:minimal_implicational_logic_axioms_nd_proof
def test_implication_distributivity_axiom_tree() -> None:
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₊'],
        premise_config(
            attachments=[prop_marked_formula('(p → (q → r))', 'u')],
            tree=apply(
                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₊'],
                premise_config(
                    attachments=[prop_marked_formula('(p → q)', 'w')],
                    tree=apply(
                        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₊'],
                        premise_config(
                            attachments=[prop_marked_formula('p', 'v')],
                            tree=apply(
                                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₋'],
                                apply(
                                    CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₋'],
                                    prop_assume('(p → (q → r))', 'u'),
                                    prop_assume('p', 'v'),
                                ),
                                apply(
                                    CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₋'],
                                    prop_assume('(p → q)', 'w'),
                                    prop_assume('p', 'v'),
                                ),
                            ),
                        ),
                    ),
                ),
            ),
        ),
    )

    assert tree.get_cumulative_assumptions() == set()
    assert str(tree) == dedent("""\
          [(p → (q → r))]ᵘ    [p]ᵛ       [(p → q)]ʷ    [p]ᵛ
          ________________________ →₋    __________________ →₋
                  (q → r)                        q
          _________________________________________________ →₋
                                  r
        v _________________________________________________ →₊
                               (p → r)
        w _________________________________________________ →₊
                         ((p → q) → (p → r))
        u _________________________________________________ →₊
                ((p → (q → r)) → ((p → q) → (p → r)))
        """,
    )


# inf:thm:fol_natural_deduction_equality/refl
def test_self_biconditional() -> None:
    premise_ = premise_config(
        attachments=[prop_marked_formula('p', 'u')],
        tree=prop_assume('p', 'u'),
    )

    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['↔₊'],
        premise_,
        premise_,
    )

    assert tree.get_cumulative_assumptions() == set()
    assert str(tree) == dedent("""\
          [p]ᵘ    [p]ᵘ
        u ____________ ↔₊
            (p ↔ p)
        """,
    )


def test_invalid_application_arity() -> None:
    with pytest.raises(RuleApplicationError, match='The rule ∧₊ has 2 premises, but the application has 1'):
        apply(
            CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∧₊'],
            prop_assume('p', 'u'),
            # Should have one more premise
        )


def test_invalid_application_duplicate_marker() -> None:
    with pytest.raises(RuleApplicationError, match='Multiple assumptions cannot have the same marker'):
        apply(
            CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∧₊'],
            prop_assume('p', 'u'),
            prop_assume('q', 'u'),
        )


@collector.ref('ex:def:fol_natural_deduction/verum')
def test_forall_introduction() -> None:
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₊'],
        premise_config(
            tree=apply(CLASSICAL_NATURAL_DEDUCTION_SYSTEM['⊤₊']),
            main=parse_formula_with_substitution('⊤[x ↦ x]'),
        ),
    )

    assert str(tree) == dedent("""\
         _ ⊤₊
         ⊤
        ____ ∀₊
        ∀x.⊤
        """,
    )


@collector.ref('rem:fol_empty_universe/natural_deduction')
def test_forall_elimination(dummy_signature: FormalLogicSignature) -> None:
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₋'],
        assume(parse_formula('∀x.p¹(x)', dummy_signature), parse_marker('u')),
        conclusion_config=parse_formula_with_substitution('p¹(x)[x ↦ y]', dummy_signature),
    )

    assert tree.get_open_variables() == set()
    assert str(tree) == dedent("""\
        [∀x.p¹(x)]ᵘ
        ___________ ∀₋
           p¹(y)
        """,
    )


@collector.ref('ex:def:fol_natural_deduction/reintroduction')
def test_forall_reintroduction(dummy_signature: FormalLogicSignature) -> None:
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₊'],
        premise_config(
            main=parse_formula_with_substitution('p¹(x)[x ↦ y]', dummy_signature),
            tree=apply(
                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₋'],
                assume(parse_formula('∀x.p¹(x)', dummy_signature), parse_marker('u')),
                conclusion_config=parse_formula_with_substitution('p¹(x)[x ↦ y]', dummy_signature),
            ),
        ),
    )

    assert tree.get_open_variables() == set()
    assert str(tree) == dedent("""\
        [∀x.p¹(x)]ᵘ
        ___________ ∀₋
           p¹(y)
        ___________ ∀₊
         ∀x.p¹(x)
        """,
    )


def test_forall_reintroduction_with_renaming(dummy_signature: FormalLogicSignature) -> None:
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₊'],
        premise_config(
            tree=apply(
                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₋'],
                assume(parse_formula('∀x.p¹(x)', dummy_signature), parse_marker('u')),
                conclusion_config=parse_formula_with_substitution('p¹(x)[x ↦ y]', dummy_signature),
            ),
            main=parse_formula_with_substitution('p¹(z)[z ↦ y]', dummy_signature),
        ),
    )

    assert tree.get_open_variables() == set()
    assert str(tree) == dedent("""\
        [∀x.p¹(x)]ᵘ
        ___________ ∀₋
           p¹(y)
        ___________ ∀₊
         ∀z.p¹(z)
        """,
    )


def test_forall_to_exists(dummy_signature: FormalLogicSignature) -> None:
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∃₊'],
        premise_config(
            main=parse_formula_with_substitution('p¹(x)[x ↦ y]', dummy_signature),
            tree=apply(
                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₋'],
                assume(parse_formula('∀x.p¹(x)', dummy_signature), parse_marker('u')),
                conclusion_config=parse_formula_with_substitution('p¹(x)[x ↦ y]', dummy_signature),
            ),
        ),
    )

    assert tree.get_open_variables() == set()
    assert str(tree) == dedent("""\
        [∀x.p¹(x)]ᵘ
        ___________ ∀₋
           p¹(y)
        ___________ ∃₊
         ∃x.p¹(x)
        """,
    )


@collector.ref('ex:def:fol_natural_deduction/forall_to_exists')
def test_forall_to_exists_with_constant(dummy_signature: FormalLogicSignature) -> None:
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∃₊'],
        premise_config(
            main=parse_formula_with_substitution('p¹(x)[x ↦ f⁰]', dummy_signature),
            tree=apply(
                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₋'],
                assume(parse_formula('∀x.p¹(x)', dummy_signature), parse_marker('u')),
                conclusion_config=parse_formula_with_substitution('p¹(x)[x ↦ f⁰]', dummy_signature),
            ),
        ),
    )

    assert tree.get_open_variables() == set()
    assert str(tree) == dedent("""\
        [∀x.p¹(x)]ᵘ
        ___________ ∀₋
          p¹(f⁰)
        ___________ ∃₊
         ∃x.p¹(x)
        """,
    )


@collector.ref('ex:def:fol_natural_deduction/quantifier_duality')
def test_quantifier_duality(dummy_signature: FormalLogicSignature) -> None:
    u = parse_formula('¬∀x.¬p¹(x)', dummy_signature)
    v = parse_formula('¬∃x.p¹(x)', dummy_signature)
    w = parse_formula('p¹(x)', dummy_signature)

    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₊'],
        premise_config(
            attachments=[MarkedFormula(u, parse_marker('u'))],
            tree=apply(
                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['RAA'],
                premise_config(
                    attachments=[MarkedFormula(v, parse_marker('v'))],
                    tree=apply(
                        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['¬₋'],
                        assume(u, parse_marker('u')),
                        apply(
                            CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₊'],
                            premise_config(
                                main=parse_formula_with_substitution('¬p¹(x)[x ↦ x]', dummy_signature),
                                tree=apply(
                                    CLASSICAL_NATURAL_DEDUCTION_SYSTEM['¬₊'],
                                    premise_config(
                                        attachments=[MarkedFormula(w, parse_marker('w'))],
                                        tree=apply(
                                            CLASSICAL_NATURAL_DEDUCTION_SYSTEM['¬₋'],
                                            assume(v, parse_marker('v')),
                                            apply(
                                                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∃₊'],
                                                premise_config(
                                                    tree=assume(w, parse_marker('w')),
                                                    main=parse_formula_with_substitution('p¹(x)[x ↦ x]', dummy_signature),
                                                ),
                                            ),
                                        ),
                                    ),
                                ),
                            ),
                        ),
                    ),
                ),
            ),
        ),
    )

    assert tree.get_open_variables() == set()
    assert str(tree) == dedent("""\
                                             [p¹(x)]ʷ
                                             ________ ∃₊
                             [¬∃x.p¹(x)]ᵛ    ∃x.p¹(x)
                             ________________________ ¬₋
                                        ⊥
                           w ________________________ ¬₊
                                      ¬p¹(x)
                           ________________________ ∀₊
          [¬∀x.¬p¹(x)]ᵘ             ∀x.¬p¹(x)
          ___________________________________________ ¬₋
                               ⊥
        v ___________________________________________ RAA
                           ∃x.p¹(x)
        u ___________________________________________ →₊
                    (¬∀x.¬p¹(x) → ∃x.p¹(x))
        """,
    )


@collector.ref('ex:def:fol_natural_deduction/implicit_premises')
def test_forall_introduction_with_implicit_premise(dummy_signature: FormalLogicSignature) -> None:
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₊'],
        premise_config(
            tree=apply(
                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∨₊ₗ'],
                apply(CLASSICAL_NATURAL_DEDUCTION_SYSTEM['⊤₊']),
                instantiation=AtomicLogicSchemaInstantiation(
                    formula_mapping={
                        parse_formula_placeholder('ψ'): parse_formula('p¹(x)', dummy_signature),
                    },
                ),
            ),
            main=parse_formula_with_substitution('(⊤ ∨ p¹(x))[x ↦ x]', dummy_signature),
        ),
    )

    assert tree.get_open_variables() == set()
    assert str(tree) == dedent("""\
              _ ⊤₊
              ⊤
         ___________ ∨₊ₗ
         (⊤ ∨ p¹(x))
        ______________ ∀₊
        ∀x.(⊤ ∨ p¹(x))
        """,
    )


def test_forall_introduction_eigenvariable_failure_free_in_self(dummy_signature: FormalLogicSignature) -> None:
    with pytest.raises(RuleApplicationError, match=re.escape('The eigenvariable y of the unsubstituted premise conclusion p²(x, y) cannot be free in it')):
        apply(
            CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₊'],
            premise_config(
                tree=assume(
                    parse_formula('p²(y, y)', dummy_signature),
                    parse_marker('u'),
                ),
                main=parse_formula_with_substitution('p²(x, y)[x ↦ y]', dummy_signature),
            ),
        )


def test_forall_introduction_eigenvariable_failure_free_in_derivation(dummy_signature: FormalLogicSignature) -> None:
    with pytest.raises(RuleApplicationError, match=re.escape('The eigenvariable x cannot be free in the derivation of p¹(x)')):
        apply(
            CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₊'],
            premise_config(
                tree=assume(
                    parse_formula('p¹(x)', dummy_signature),
                    parse_marker('u'),
                ),
                main=parse_formula_with_substitution('p¹(x)[x ↦ x]', dummy_signature),
            ),
        )


@collector.ref('ex:def:fol_natural_deduction/exists_elimination')
def test_exists_elimination(dummy_signature: FormalLogicSignature) -> None:
    u = parse_formula('∃x.p¹(x)', dummy_signature)
    v = parse_formula('∀y.(p¹(y) → q¹(z))', dummy_signature)
    w = parse_formula('p¹(y)', dummy_signature)

    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∃₋'],
        assume(u, parse_marker('u')),
        premise_config(
            attachments=[
                MarkedFormulaWithSubstitution(
                    parse_formula_with_substitution('p¹(x)[x ↦ y]', dummy_signature),  # So that we can discharge it here
                    parse_marker('w'),
                ),
            ],
            tree=apply(
                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₋'],
                apply(
                    CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₋'],
                    assume(v, parse_marker('v')),
                    conclusion_config=parse_formula_with_substitution('(p¹(y) → q¹(z))[y ↦ y]', dummy_signature),
                ),
                assume(w, parse_marker('w')),  # We avoid discharging w here
            ),
        ),
    )

    assert str(tree) == dedent("""\
                         [∀y.(p¹(y) → q¹(z))]ᵛ
                         _____________________ ∀₋
                            (p¹(y) → q¹(z))          [p¹(y)]ʷ
                         ____________________________________ →₋
          [∃x.p¹(x)]ᵘ                   q¹(z)
        w ___________________________________________________ ∃₋
                                 q¹(z)
        """,
    )


@collector.ref('thm:fol_definitional_extension_equation')
# To actually agree with rem:fol_exists_unique_abbreviation, we would have to swap the arguments in u,
# however that would complicate the proof unnecessarily.
def test_term_to_formula(dummy_signature: FormalLogicSignature) -> None:
    u = parse_formula('(f¹(x) = y)', dummy_signature)

    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∃₊'],
        premise_config(
            main=parse_formula_with_substitution('((f¹(x) = y) ∧ ∀z.((f¹(x) = z) → (y = z)))[y ↦ f¹(x)]', dummy_signature),
            tree=apply(
                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∧₊'],
                apply(
                    CLASSICAL_NATURAL_DEDUCTION_SYSTEM['=₊'],
                    instantiation=AtomicLogicSchemaInstantiation(
                        term_mapping={
                            parse_term_placeholder('τ'): parse_term('f¹(x)', dummy_signature),
                        },
                    ),
                ),
                apply(
                    CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₊'],
                    premise_config(
                        main=parse_formula_with_substitution('((f¹(x) = z) → (f¹(x) = z))[z ↦ y]', dummy_signature),
                        tree=apply(
                            CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₊'],
                            premise_config(
                                attachments=[MarkedFormula(u, parse_marker('u'))],
                                tree=assume(u, parse_marker('u')),
                            ),
                        ),
                    ),
                ),
            ),
        ),
    )

    assert str(tree) == dedent("""\
                                       [(f¹(x) = y)]ᵘ
                               u ___________________________ →₊
                                 ((f¹(x) = y) → (f¹(x) = y))
        _______________ =₊    ______________________________ ∀₊
        (f¹(x) = f¹(x))         ∀z.((f¹(x) = z) → (f¹(x) = z))
        ______________________________________________________ ∧₊
          ((f¹(x) = f¹(x)) ∧ ∀z.((f¹(x) = z) → (f¹(x) = z)))
        ______________________________________________________ ∃₊
            ∃y.((f¹(x) = y) ∧ ∀z.((f¹(x) = z) → (y = z)))
        """,
    )


@collector.ref('thm:natural_deduction_pulling_existential_quantifier')
def test_pulling_existential_quantifier(dummy_signature: FormalLogicSignature) -> None:
    u = parse_formula('(p⁰ → ∃x.p¹(x))', dummy_signature)
    v = parse_formula('p⁰', dummy_signature)
    w = parse_formula('p¹(y)', dummy_signature)
    t = parse_formula('¬∃x.(p⁰ → p¹(x))', dummy_signature)

    # This is the bulk of the proof tree
    main_subtree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∃₋'],
        apply(
            CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₋'],
            assume(u, parse_marker('u')),
            assume(v, parse_marker('v')),
        ),
        premise_config(
            attachments=[
                MarkedFormulaWithSubstitution(
                    parse_formula_with_substitution('p¹(x)[x ↦ y]', dummy_signature),
                    parse_marker('w'),
                ),
            ],
            tree=apply(
                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∃₊'],
                premise_config(
                    main=parse_formula_with_substitution('(p⁰ → p¹(x))[x ↦ y]', dummy_signature),
                    tree=apply(
                        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₊'],
                        assume(w, parse_marker('w')),
                        instantiation=AtomicLogicSchemaInstantiation(
                            formula_mapping={
                                parse_formula_placeholder('φ'): parse_formula('p⁰', dummy_signature),
                            },
                        ),
                    ),
                ),
            ),
        ),
    )

    # The only addition to the main_subtree is our attempt to eliminate the assumption v
    tree = apply(
        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['RAA'],
        premise_config(
            attachments=[MarkedFormula(t, parse_marker('t'))],
            tree=apply(
                CLASSICAL_NATURAL_DEDUCTION_SYSTEM['¬₋'],
                assume(t, parse_marker('t')),
                apply(
                    CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∃₊'],
                    premise_config(
                        main=parse_formula_with_substitution('(p⁰ → p¹(x))[x ↦ y]', dummy_signature),
                        tree=apply(
                            CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₊'],
                            premise_config(
                                attachments=[MarkedFormula(v, parse_marker('v'))],
                                tree=apply(
                                    CLASSICAL_NATURAL_DEDUCTION_SYSTEM['RAA'],
                                    apply(
                                        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['¬₋'],
                                        assume(t, parse_marker('t')),
                                        main_subtree,
                                    ),
                                    instantiation=AtomicLogicSchemaInstantiation(
                                        formula_mapping={
                                            parse_formula_placeholder('φ'): w,
                                        },
                                    ),
                                ),
                            ),
                        ),
                    ),
                ),
            ),
        ),
    )

    assert tree.get_cumulative_assumptions() == {MarkedFormula(u, parse_marker('u'))}
    assert str(tree) == dedent("""\
                                                                                                 [p¹(y)]ʷ
                                                                                               ____________ →₊
                                                            [(p⁰ → ∃x.p¹(x))]ᵘ    [p⁰]ᵛ        (p⁰ → p¹(y))
                                                            ___________________________ →₋    _______________ ∃₊
                                                                     ∃x.p¹(x)                 ∃x.(p⁰ → p¹(x))
                                                          w _________________________________________________ ∃₋
                                   [¬∃x.(p⁰ → p¹(x))]ᵗ                       ∃x.(p⁰ → p¹(x))
                                   __________________________________________________________________________ ¬₋
                                                                       ⊥
                                   __________________________________________________________________________ RAA
                                                                     p¹(y)
                                 v __________________________________________________________________________ →₊
                                                                  (p⁰ → p¹(y))
                                 __________________________________________________________________________ ∃₊
          [¬∃x.(p⁰ → p¹(x))]ᵗ                                   ∃x.(p⁰ → p¹(x))
          ___________________________________________________________________________________________________ ¬₋
                                                           ⊥
        t ___________________________________________________________________________________________________ RAA
                                                    ∃x.(p⁰ → p¹(x))
        """,
    )


def test_simple_invalid_exists_elimination(dummy_signature: FormalLogicSignature) -> None:
    u = parse_formula('∃x.p¹(x)', dummy_signature)
    v = parse_formula('p¹(y)', dummy_signature)

    # If not for its invalidity, the tree would look as follows:
    #
    #   [∃x.p¹(x)]ᵘ    [p¹(y)]ᵛ
    # v _______________________ ∃₋
    #            p¹(y)

    with pytest.raises(RuleApplicationError, match=re.escape('The attached formula eigenvariable y cannot be free in the conclusion p¹(y) of premise number 2 of the rule ∃₋')):
        apply(
            CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∃₋'],
            assume(u, parse_marker('u')),
            premise_config(
                tree=assume(v, parse_marker('v')),
                attachments=[
                    MarkedFormulaWithSubstitution(
                        parse_formula_with_substitution('p¹(x)[x ↦ y]', dummy_signature),  # So that we can discharge it here
                        parse_marker('v'),
                    ),
                ],
            ),
        )


def test_invalid_exists_elimination_with_leftover_variable(dummy_signature: FormalLogicSignature) -> None:
    # A variation of test_exists_elimination with the constant f replaced by the variable y
    u = parse_formula('∃x.p¹(x)', dummy_signature)
    v = parse_formula('∀y.(p¹(y) → q¹(y))', dummy_signature)
    w = parse_formula('p¹(y)', dummy_signature)

    # If not for its invalidity, the tree would look as follows:
    #
    #                  [∀y.(p¹(y) → q¹(y))]ᵛ
    #                  _____________________ ∀₋
    #                     (p¹(y) → q¹(y))          [p¹(y)]ʷ
    #                  ____________________________________ →₋
    #   [∃x.p¹(x)]ᵘ                   q¹(y)
    # w ___________________________________________________ ∃₋
    #                          q¹(y)

    with pytest.raises(RuleApplicationError, match=re.escape('The attached formula eigenvariable y cannot be free in the conclusion q¹(y) of premise number 2 of the rule ∃₋')):
        apply(
            CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∃₋'],
            assume(u, parse_marker('u')),
            premise_config(
                attachments=[
                    MarkedFormulaWithSubstitution(
                        parse_formula_with_substitution('p¹(x)[x ↦ y]', dummy_signature),  # So that we can discharge it here
                        parse_marker('w'),
                    ),
                ],
                tree=apply(
                    CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₋'],
                    apply(
                        CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∀₋'],
                        assume(v, parse_marker('v')),
                        conclusion_config=parse_formula_with_substitution('(p¹(y) → q¹(y))[y ↦ y]', dummy_signature),
                    ),
                    assume(w, parse_marker('w')),  # We avoid discharging w here
                ),
            ),
        )


def test_invalid_exists_elimination_with_imprecise_quantification(dummy_signature: FormalLogicSignature) -> None:
    # A variation of test_exists_elimination without universal quantification
    u = parse_formula('∃x.p¹(x)', dummy_signature)
    v = parse_formula('(p¹(y) → q¹(f))', dummy_signature)
    w = parse_formula('p¹(y)', dummy_signature)

    # If not for its invalidity, the tree would look as follows:
    #
    #                  [(p¹(y) → q¹(f))]ᵛ    [p¹(y)]ʷ
    #                  _______________________________ →₋
    #   [∃x.p¹(x)]ᵘ                q¹(f)
    # w ______________________________________________ ∃₋
    #                       q¹(f)

    with pytest.raises(RuleApplicationError, match=re.escape('The eigenvariable y cannot be free in the derivation of q¹(f), except possibly in [p¹(y)]ʷ')):
        apply(
            CLASSICAL_NATURAL_DEDUCTION_SYSTEM['∃₋'],
            assume(u, parse_marker('u')),
            premise_config(
                attachments=[
                    MarkedFormulaWithSubstitution(
                        parse_formula_with_substitution('p¹(x)[x ↦ y]', dummy_signature),  # So that we can discharge it here
                        parse_marker('w'),
                    ),
                ],
                tree=apply(
                    CLASSICAL_NATURAL_DEDUCTION_SYSTEM['→₋'],
                    assume(v, parse_marker('v')),
                    assume(w, parse_marker('w')),  # We avoid discharging w here
                ),
            ),
        )
