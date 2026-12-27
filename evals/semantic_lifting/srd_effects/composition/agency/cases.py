"""Input observations and independent assertions for the common replay."""

from ..interaction.illusions import suite
from ..interaction.wards import case


def cases(*items):
    return suite(*items)


def run(events, checks=None, **kw):
    return case(kw.pop("data", {}), events, checks, **kw)


def ask(event, answer=None, **kw):
    return run([event], {"trace.0": answer} if answer is not None else None, **kw)
