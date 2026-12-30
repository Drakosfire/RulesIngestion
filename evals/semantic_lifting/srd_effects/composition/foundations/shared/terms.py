"""Declarative Gold extensions. Clauses and expected results stay in the replay."""

from semantic_lifting.reviewed import require

B = "boolean"
N = [0, 999999]
INT = "integer"
D = [1, 20]
ID = "id"


def op(k):
    return lambda *xs: [k, *xs]


(
    eq,
    le,
    bt,
    add,
    sub,
    mul,
    div,
    lo,
    hi,
    all_,
    any_,
    no,
    iff,
    has,
    lit,
    get,
    copy,
    count,
    same,
    pick,
    total,
    rng,
) = map(
    op,
    "eq le between add sub mul div min max all any not if in literal lookup copy count set_equal choose sum range".split(),
)


def one(x, *vs):
    return has(x, lit(list(vs)))


def gt(x, y):
    return no(le(x, y))


def guard(x):
    return ("?", x)


def roll(adv, dis):
    return iff(eq(adv, dis), "normal", iff(adv, "advantage", "disadvantage"))


def term(bank, name, refs, inputs, steps, outputs):
    require(name not in bank, name)
    bank[name] = dict(
        sources=refs.split(), inputs=inputs, steps=steps, outputs=outputs.split()
    )
