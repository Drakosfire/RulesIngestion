"""Join native casting history to durable decision and independent effect clocks."""

from shutil import which
from semantic_lifting import activation
from semantic_lifting.candidates import indexed
from semantic_lifting.common_terms import with_locations
from semantic_lifting.reviewed import require, digest, canonical
from evals.semantic_lifting.srd_effects.composition.areas.behavior import request
from scripts.common_replay import batch
from notation import define
from fixtures import step, scenario
from admission import quote


def extend(bank, data, nodes):
    define(
        bank,
        "progress",
        "spell_long_cast spell_ritual_general combat_round_duration spell_casting_time",
        "source:id observed:id previous:id prefix:id token:id phase:casting|interrupted|component elapsed:n prior:n needed:n spent:n",
        """? source==observed and previous==prefix and elapsed>=prior and elapsed<=needed
ready phase=='component'
broken phase=='interrupted'
? ready==(elapsed==needed) and (ready or spent==0)
counted 0 if broken else elapsed
kept phase=='casting'
restart broken and '#spell_long_cast.mechanics.retry'=='start_over'""",
        "source token ready restart kept counted",
    )
    import re

    spans = {}
    for k, v in data["spells"].items():
        raw = v["duration"]
        parts = re.fullmatch(
            r"(Concentration,? )?([Uu]p to )?([0-9]+) (round|minute|hour|day)s?", raw
        )
        if parts:
            seconds = (
                int(parts[3])
                * dict(
                    round=nodes["combat_round_duration"]["mechanics"]["approx_seconds"],
                    minute=60,
                    hour=3600,
                    day=86400,
                )[parts[4]]
            )
            spans[k] = dict(seconds=seconds, kind="focus" if parts[1] else "timed")
        else:
            require(raw == "Instantaneous", raw)
            spans[k] = dict(seconds=0, kind="instant")
    nodes["spell_duration_types"]["spans"] = spans
    define(
        bank,
        "begin",
        "spell_duration_types combat_round_duration " + " ".join(sorted(spans)),
        "profile:id spell:id began:n",
        """? profile==spell
plan lookup('#spell_duration_types.spans',spell)
length lookup(plan,'seconds')//'#combat_round_duration.mechanics.approx_seconds'
kind lookup(plan,'kind')""",
        "length kind began",
    )
    define(
        bank,
        "focus",
        "glossary_concentration_damage glossary_concentration_replacement glossary_concentration_incapacitated_dead glossary_concentration_duration",
        "owner:id subject:id source:id observed:id event:damage|replace|incapacitated|dies|release damage:n save:i pending:b sequence:n last:n",
        """? pending and owner==subject and source==observed and sequence>last
roll event=='damage' and damage>0
dc min('#glossary_concentration_damage.mechanics.maximum_dc',max('#glossary_concentration_damage.mechanics.minimum_dc',damage//'#glossary_concentration_damage.mechanics.divisor')) if roll else 0
kept event=='damage' and (not roll or save>=dc)
released not kept""",
        "kept released dc roll sequence source",
    )
    define(
        bank,
        "expiry",
        "spell_duration_types glossary_concentration_duration spell_effect_overlap",
        "owner:id issuer:id source:id observed:id kind:instant|timed|focus began:n now:n duration:n maintained:b dismiss:b unable:b first:b second:b remove:none|first|second",
        """? source==observed and now>=began and (kind=='instant' or duration>0)
? not dismiss or (issuer==owner and kind=='timed' and not unable)
alive kind!='instant' and not dismiss and now-began<=duration-1 and (kind!='focus' or maintained)
one alive and first and remove!='first'
two alive and second and remove!='second'
active one or two""",
        "one two active source",
    )
    define(
        bank,
        "rank",
        "spell_effect_overlap",
        "same:b comparable:b first:b second:b a:n b:n at:n bt:n",
        """? not (same and first and second) or (comparable and (a!=b or at!=bt))
latest a>b or (a==b and at>bt)
left first and (not same or not second or latest)
right second and (not same or not first or not latest)""",
        "left right",
    )


def native(g, units, bundle, cases):
    graph = indexed(with_locations(g))
    for spell, mode, turns in [
        ("spell_alarm", "extended", 10),
        ("spell_alarm", "ritual", 110),
        ("spell_speak_with_animals", "ritual", 100),
    ]:
        action = activation.component(graph, spell, units)["program"]
        require(action["activation"][mode]["turns"] == turns, spell)

        def prefix(t, reason=None):
            args = dict(mode=mode, progress=t)
            if reason:
                args.update({"break": reason}, elapsed=t - 1)
            return request(spell, args, 1)

        samples = [
            prefix(2),
            prefix(3, "maintained"),
            prefix(3, "magic"),
            prefix(turns),
            prefix(1),
        ]
        bad = prefix(2)
        bad["casting"]["progress"][1]["turn"] = "0"
        results = batch(
            dict(probe=which("composition-probe"), bundle=bundle),
            {spell: action},
            cases=[*samples, bad],
        )
        require(
            [r["status"] for r in results]
            == [
                "casting",
                "interrupted",
                "interrupted",
                "component",
                "casting",
                "hold",
            ],
            str(results)[:280],
        )

        def part(i, want, prior=0):
            r = results[i]
            q = samples[i]
            log = q["casting"]["progress"]
            token = digest(canonical(log))
            before = digest(canonical(log[:prior]))
            paid = (r.get("payment") or r["quote"])["spent"]
            facts = dict(
                source=q["cast"],
                observed=log[-1]["source"],
                prefix=before,
                previous=before,
                token=token,
                phase=r["status"],
                elapsed=q["start"],
                prior=prior,
                needed=turns,
                spent=paid,
            )
            return step(
                "progress",
                facts,
                want,
                resume=dict(previous="token", prior="counted", source="source")
                if prior
                else {},
            )

        start = part(0, dict(kept=True, counted=2, ready=False))
        for stop in [1, 2]:
            scenario(
                cases,
                [122],
                start,
                part(stop, dict(kept=False, restart=True, counted=0), 2),
                part(4, dict(kept=True, counted=1)),
                slots=2,
            )
        invalid = part(3, None, 2)
        invalid["facts"]["prefix"] = "stale"
        scenario(cases, [122], start, invalid)
        final = part(3, dict(kept=False, ready=True, counted=turns), 2)
        cost = int(mode == "extended")
        require(results[3]["quote"]["spent"] == cost, spell)
        paid = step(
            "cast",
            quote(
                spell,
                route="slot" if cost else "ritual",
                method="pouch" if "M" in g.nodes[spell]["components"] else "none",
            ),
            dict(used=cost, slots_after=2 - cost, need=turns),
            resume=dict(turns="counted", targets="ready"),
            read=dict(slots="slots"),
            write=dict(slots="slots_after"),
            balance=dict(slots=2 - cost),
        )
        duration = {"8 hours": 4800, "10 minutes": 100}[g.nodes[spell]["duration"]]
        scenario(
            cases,
            [29, 32, 122],
            start,
            final,
            paid,
            step(
                "expiry",
                clock("timed", duration, turns, turns + duration - 1),
                dict(active=True),
            ),
            step(
                "expiry",
                clock("timed", duration, turns, turns + duration),
                dict(active=False),
                resume=dict(first="one", second="two"),
            ),
            slots=2,
        )


def clock(kind="focus", duration=10, began=0, now=1):
    return dict(
        owner="a",
        issuer="a",
        source="x",
        observed="x",
        kind=kind,
        began=began,
        now=now,
        duration=duration,
        maintained=True,
        dismiss=False,
        unable=False,
        first=True,
        second=True,
        remove="none",
    )


def cases(cases, data):
    for k, facts, kind, n in [
        ("spell_mage_armor", dict(method="pouch"), "timed", 4800),
        ("spell_fire_bolt", dict(route="cantrip"), "instant", 0),
        (
            "spell_bless",
            dict(method="item", component="a Holy Symbol", value=500),
            "focus",
            10,
        ),
    ]:
        spent = int(kind != "instant")
        scenario(
            cases,
            [29, 32],
            step(
                "cast",
                quote(k, **facts),
                dict(used=spent),
                read=dict(slots="slots"),
                write=dict(slots="slots_after"),
                balance=dict(slots=2 - spent),
            ),
            step(
                "begin",
                dict(profile=k, spell=k, began=3),
                dict(length=n, kind=kind),
                resume=dict(spell="spell"),
            ),
            step(
                "expiry",
                clock(now=3),
                dict(active=n > 0),
                resume=dict(duration="length", kind="kind", began="began"),
            ),
            step(
                "expiry",
                clock(now=3 + n),
                dict(active=False),
                resume=dict(duration="length", kind="kind", began="began"),
            ),
            slots=2,
        )
    f = dict(
        owner="a",
        subject="a",
        source="x",
        observed="x",
        event="damage",
        damage=23,
        save=11,
        pending=True,
        sequence=1,
        last=0,
    )
    for dmg, dc in [(0, 0), (1, 10), (21, 10), (23, 11), (80, 30)]:
        scenario(
            cases,
            [31],
            step(
                "focus",
                dict(f, damage=dmg, save=dc),
                dict(dc=dc, roll=bool(dmg), kept=True),
            ),
        )
    for change in [
        dict(subject="b"),
        dict(observed="other"),
        dict(last=1),
        dict(pending=False),
    ]:
        scenario(cases, [31], step("focus", dict(f, **change), None))
    for event in ["damage", "replace", "incapacitated", "dies", "release"]:
        scenario(
            cases,
            [31, 32],
            step("focus", f, dict(dc=11, kept=True)),
            step(
                "focus",
                dict(f, sequence=2, event=event, save=9),
                dict(released=True),
                resume=dict(last="sequence", pending="kept"),
            ),
            step(
                "expiry",
                clock(),
                dict(one=False, two=False, active=False),
                resume=dict(maintained="kept", observed="source"),
            ),
        )
    scenario(
        cases,
        [32],
        step(
            "expiry",
            dict(clock(), remove="first"),
            dict(one=False, two=True),
            effects=dict(Bless="two"),
        ),
        step(
            "expiry",
            clock(now=10),
            dict(one=False, two=False),
            resume=dict(first="one", second="two"),
            effects=dict(Bless="two"),
        ),
    )
    for x, want in [
        (clock("instant"), dict(active=False)),
        (clock("timed", 4800, 0, 4799), dict(active=True)),
        (dict(clock("timed"), dismiss=True), dict(active=False)),
        (dict(clock("timed"), dismiss=True, unable=True), None),
        (dict(clock("timed"), dismiss=True, issuer="other"), None),
        (dict(clock(), observed="other"), None),
    ]:
        scenario(cases, [32], step("expiry", x, want))
    base = dict(
        same=True, comparable=True, first=True, second=True, a=3, b=2, at=1, bt=2
    )
    for extra, want in [
        ({}, dict(left=True, right=False)),
        (dict(a=2), dict(left=False, right=True)),
        (dict(same=False), dict(left=True, right=True)),
        (dict(comparable=False), None),
        (dict(a=2, at=2), None),
    ]:
        scenario(cases, [31], step("rank", dict(base, **extra), want))
    scenario(
        cases,
        [31, 32],
        step("expiry", clock(now=10), dict(active=False)),
        step("rank", base, dict(left=False, right=True), resume=dict(first="active")),
    )
