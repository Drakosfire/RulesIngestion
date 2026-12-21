"""Offline, source-indexed companion previews. No admission or execution."""
import hashlib
import json
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Key = Annotated[str, Field(pattern=r'^[a-z][a-z0-9_]{0,63}$')]
Digest = Annotated[str, Field(pattern=r'^[a-f0-9]{64}$')]
Number = Annotated[int, Field(ge=-100000, le=100000)]
Positive = Annotated[int, Field(gt=0, le=100000)]


class Closed(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')


class Region(Closed):
    owner: Key
    box: list[Number] = Field(min_length=4, max_length=4)
    pixels: Digest

    @model_validator(mode='after')
    def ordered(self):
        x, y, right, bottom = self.box
        if not (0 <= x < right and 0 <= y < bottom):
            raise ValueError('invalid source rectangle')
        return self


class Range(Closed):
    cite: Key
    minimum: Number
    maximum: Number


class Formula(Closed):
    """floor((input * scale + offset) / divisor)."""
    ref: Key
    scale: Number = 1
    offset: Number = 0
    divisor: Positive = 1

    def calculate(self, value):
        result = (value * self.scale + self.offset) // self.divisor
        if abs(result) > 100000:
            raise ValueError('result outside supported range')
        return result


class Dice(Closed):
    count: Positive
    sides: Positive
    bonus: Formula


class Group(Closed):
    cite: Key
    fields: dict[Key, Number | Key | Formula | Dice] = Field(min_length=1)

    def preview(self, inputs):
        def resolve(value):
            if isinstance(value, Formula):
                return value.calculate(inputs[value.ref])
            if isinstance(value, Dice):
                return dict(count=value.count, sides=value.sides, bonus=resolve(value.bonus))
            return value
        return {key: resolve(value) for key, value in self.fields.items()}


class Link(Closed):
    cite: Key
    origin: Key
    companion: Key
    count: Positive
    controller: Literal['initiator', 'independent']
    initiative: Literal['shared', 'separate']
    turn: Literal['after_initiator', 'before_initiator', 'independent']
    duration: Positive
    unit: Literal['minute', 'hour', 'round']
    sustain: Key
    end_stat: Key
    at_or_below: Number
    ends_with_origin: bool


class Definition(Closed):
    version: Literal['companion.v1']
    book: Key
    pdf_sha256: Digest
    printed_page: Positive
    pdf_page: Positive
    regions: dict[Key, Region]
    inputs: dict[Key, Range]
    ability: dict[Key, Group] = Field(min_length=1)
    creature: dict[Key, Group] = Field(min_length=1)
    choice: Key
    choice_cite: Key
    variants: dict[Key, Group] = Field(min_length=2)
    link: Link

    @model_validator(mode='after')
    def check(self):
        link = self.link
        if link.origin == link.companion or self.choice in self.inputs:
            raise ValueError('ambiguous identifier')
        if (link.turn == 'independent') != (link.initiative == 'separate'):
            raise ValueError('inconsistent turn order')

        def evidence(cite, owner):
            if cite not in self.regions or self.regions[cite].owner != owner:
                raise ValueError('missing or misattributed evidence')

        evidence(link.cite, link.origin)
        evidence(self.choice_cite, link.origin)
        for spec in self.inputs.values():
            if spec.minimum > spec.maximum or spec.cite not in self.regions:
                raise ValueError('invalid input specification')
        for region in self.regions.values():
            if region.owner not in (link.origin, link.companion):
                raise ValueError('unknown owner')
        for groups, owner in ((self.ability, link.origin), (self.creature, link.companion),
                              (self.variants, link.companion)):
            for group in groups.values():
                evidence(group.cite, owner)
                for value in group.fields.values():
                    formula = value.bonus if isinstance(value, Dice) else value
                    if isinstance(formula, Formula):
                        if formula.ref not in self.inputs:
                            raise ValueError('unknown input')
                        spec = self.inputs[formula.ref]
                        formula.calculate(spec.minimum)
                        formula.calculate(spec.maximum)
        stats = [g.fields[link.end_stat] for g in self.creature.values()
                 if link.end_stat in g.fields]
        if len(stats) != 1 or not isinstance(stats[0], (int, Formula)):
            raise ValueError('termination requires one numeric creature field')
        return self


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('duplicate key')
    return result


def read(data: bytes, *, expected_digest: str) -> Definition:
    if hashlib.sha256(data).hexdigest() != expected_digest:
        raise ValueError('definition changed')
    return Definition.model_validate(json.loads(data, object_pairs_hook=unique))


def preview(definition: Definition, inputs: dict):
    d = Definition.model_validate(definition.model_dump())
    if set(inputs) != set(d.inputs) | {d.choice}:
        raise ValueError('unexpected or missing inputs')
    selected = inputs[d.choice]
    if type(selected) is not str or selected not in d.variants:
        raise ValueError('unknown choice')
    for key, spec in d.inputs.items():
        value = inputs[key]
        if type(value) is not int or not spec.minimum <= value <= spec.maximum:
            raise ValueError('invalid numeric input')
    return dict(ability={k: g.preview(inputs) for k, g in d.ability.items()},
                creature={k: g.preview(inputs) for k, g in d.creature.items()},
                variant={selected: d.variants[selected].preview(inputs)},
                link=d.link.model_dump())


def verify_source(d: Definition, path: Path):
    import pymupdf
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != d.pdf_sha256:
        raise ValueError('source changed')
    with pymupdf.open(stream=data, filetype='pdf') as doc:
        page = doc[d.pdf_page - 1]
        for key, region in d.regions.items():
            box = pymupdf.Rect(region.box)
            if not page.rect.contains(box) or hashlib.sha256(
                page.get_pixmap(clip=box, alpha=False).samples
            ).hexdigest() != region.pixels:
                raise ValueError(f'source region mismatch: {key}')
