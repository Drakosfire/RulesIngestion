"""Authoring notation for Gold expressions. No eval, callbacks or code in a program."""

import ast
from terms import B, N, INT, D, ID, term
from semantic_lifting.reviewed import require

TYPES = dict(
    b=B,
    n=N,
    i=INT,
    d=D,
    id=ID,
    ids="ids",
    score=[1, 20],
    arr=dict(length=6, each=[3, 18]),
)
OPS = {
    ast.Add: "add",
    ast.Sub: "sub",
    ast.Mult: "mul",
    ast.FloorDiv: "div",
    ast.Eq: "eq",
    ast.LtE: "le",
    ast.In: "in",
    ast.And: "all",
    ast.Or: "any",
}


def lower(v):
    if isinstance(v, ast.Constant) and type(v.value) in (str, bool, int):
        return v.value
    if isinstance(v, ast.Name):
        return "$" + v.id
    if isinstance(v, ast.UnaryOp) and isinstance(v.op, ast.Not):
        return ["not", lower(v.operand)]
    if isinstance(v, ast.UnaryOp) and isinstance(v.op, ast.USub):
        return ["sub", 0, lower(v.operand)]
    if isinstance(v, ast.IfExp):
        return ["if", lower(v.test), lower(v.body), lower(v.orelse)]
    if isinstance(v, (ast.List, ast.Dict)):
        return ["literal", ast.literal_eval(v)]
    if isinstance(v, ast.BinOp):
        return [OPS[type(v.op)], lower(v.left), lower(v.right)]
    if isinstance(v, ast.BoolOp):
        return [OPS[type(v.op)], *map(lower, v.values)]
    if isinstance(v, ast.Compare) and len(v.ops) == 1:
        a, b = lower(v.left), lower(v.comparators[0])
        if isinstance(v.ops[0], ast.Gt):
            return ["not", ["le", a, b]]
        if isinstance(v.ops[0], ast.GtE):
            return ["le", b, a]
        if isinstance(v.ops[0], ast.NotEq):
            return ["not", ["eq", a, b]]
        return [OPS[type(v.ops[0])], a, b]
    if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and not v.keywords:
        if v.func.id == "mode":
            a, b = map(lower, v.args)
            return [
                "if",
                ["eq", a, b],
                "normal",
                ["if", a, "advantage", "disadvantage"],
            ]
        require(
            v.func.id
            in {
                "max",
                "min",
                "subset",
                "lookup",
                "set_equal",
                "sum",
                "count",
                "choose",
                "range",
                "between",
            },
            "operation",
        )
        return [v.func.id, *map(lower, v.args)]
    raise ValueError(ast.dump(v))


def define(bank, key, refs, inputs, formulas, outputs):
    params = {}
    for decl in inputs.split():
        k, t = decl.split(":")
        if ".." in t:
            params[k] = list(map(int, t.split("..")))
        elif t == "integers":
            params[k] = t
        elif "|" in t:
            params[k] = t.split("|")
        else:
            params[k] = TYPES[t]
    steps = []
    for line in formulas.strip().splitlines():
        target, expr = line.strip().split(" ", 1)
        steps.append((target, lower(ast.parse(expr, mode="eval").body)))
    term(bank, key, refs, params, steps, outputs)
