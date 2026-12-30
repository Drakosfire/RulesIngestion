"""Printed control for class resources. These names are independent audit expectations."""

from itertools import permutations
from evals.semantic_lifting.srd_effects.composition.foundations.advancement.source import (
    controls,
)
from evals.semantic_lifting.srd_effects.composition.foundations.components.study import (
    spans,
)
from semantic_lifting.reviewed import require

COLUMNS = {
    "barbarian": ("Rages", "rage_uses"),
    "cleric": ("Channel Divinity", "cleric_channel_uses"),
    "druid": ("Wild Shape", "druid_wild_shape_uses"),
    "fighter": ("Second Wind", "fighter_second_wind_uses"),
    "monk": ("Focus Points", "monk_focus_points"),
    "paladin": ("Channel Divinity", "paladin_channel_uses"),
    "ranger": ("Favored Enemy", "ranger_favored_enemy"),
    "sorcerer": ("Sorcery Points", "sorcerer_font_magic"),
}


def printed(book):
    data = {}
    for k, v in controls(spans(book)).items():
        if v["mode"] != "class":
            continue
        rows = [{} for _ in v["rows"]]
        if k in COLUMNS:
            field, key = COLUMNS[k]
            pos = v["columns"].index(field)
            for row, fields in zip(rows, v["rows"], strict=True):
                text = fields[pos]
                if text != "—":
                    row[key] = dict(owner=k, column=field, capacity=int(text))
        data[k] = rows
    require(len(data) == 12 and COLUMNS.keys() <= data.keys(), "printed scope")
    return data


def cases(data):
    for a in sorted(data):
        for i in range(1, 21):
            yield "single", [[a, i]], data[a][i - 1]
    for a, b in permutations(sorted(data), 2):
        for i in range(1, 20):
            for j in range(1, 21 - i):
                yield "paired", [[a, i], [b, j]], data[a][i - 1] | data[b][j - 1]
