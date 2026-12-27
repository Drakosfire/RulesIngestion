"""Independently bind routes, languages, disclosures and observed notifications."""

from semantic_lifting.disclosure import count, strings
from semantic_lifting.interaction import extent
from semantic_lifting.reviewed import require
from semantic_lifting.subscriptions import take


def fixed(m, **expected):
    for name, value in expected.items():
        actual = take(m, name)
        require(type(value) is type(actual) and actual == value, "unresolved " + name)


def priced(root, m):
    gp = count(take(m, "minimum_gp"))
    consume = take(m, "consume")
    require(
        type(consume) is bool
        and f"{gp}+ GP" in root["components"]
        and ("consumes" in root["components"]) == consume,
        "component evidence",
    )
    return dict(minimum_gp=gp, consume=consume)


def lower(r, p, root, m, fields):
    out = {}
    if "channel" in m:
        medium = take(m, "channel")
        require(medium in {"whisper", "mental", "speech"}, "unknown medium")
        route = dict(medium=medium)
        if "absolute_blockers" in m:
            fixed(
                m,
                absolute_blockers=[
                    "magical_silence",
                    "one_foot_stone_metal_or_wood",
                    "thin_lead",
                ],
                solid_barrier_requires=["familiar", "known_beyond"],
            )
            route["barrier"] = dict(
                forms=["thin_lead_sheet"], thickness=dict(stone=12, wood=12, metal=12)
            )
        if "message_listener" in m:
            fixed(
                m,
                message_listener="target_only",
                reply_listener="caster_only",
                allow_reply=True,
            )
            require(
                root.get("mechanics") == dict(range_feet=extent(root))
                and "barrier" in route,
                "header range",
            )
            route.update(pair=True, reply=True, range=extent(root))
        elif "telepathic_link" in m:
            fixed(
                m,
                telepathic_link=True,
                willing=True,
                requires_language=True,
                shared_plane=True,
            )
            route.update(
                group=count(take(m, "maximum_participants")), range=extent(root)
            )
        elif "distant_reply" in m:
            fixed(m, distant_reply=True, requires_contact=True, recognize_if_known=True)
            require(root["range"] == "Unlimited", "reach")
            chance = count(take(m, "cross_plane_failure_percent"))
            require(chance <= 100, "percent")
            route.update(
                reply=True,
                words=count(take(m, "maximum_words")),
                failure=chance,
                block_hours=count(take(m, "recipient_block_hours")),
            )
        elif "communicate_with_beasts" in m:
            fixed(m, communicate_with_beasts=True)
            r.node(
                r.concept(
                    fields["communicate_with_beasts"],
                    "beast_communication_skill_options",
                )
            )
            route.update(
                category="Beast",
                influence=True,
                recall_hours=count(take(m, "perception_hours")),
                topics=strings(take(m, "minimum_topics")),
            )
        else:
            require(False, "channel participants")
        out["route"] = route
    if "understanding" in m:
        v = take(m, "understanding")
        require(v in ("meaning", "species"), "meaning")
        out["understanding"] = v
    if "literal_translation" in m:
        fixed(
            m,
            literal_translation=True,
            literal_only=True,
            written_requires_surface_touch=True,
            excluded=["symbols", "secret_messages"],
        )
        out["literal"] = dict(
            modes=strings(take(m, "modalities")),
            minutes=count(take(m, "approx_minutes_per_page")),
        )
    if "intruder_trigger" in m:
        fixed(
            m,
            intruder_trigger=True,
            designated_do_not_trigger=True,
            mental_wakes_caster=True,
            range_feet=extent(root),
        )
        out["signal"] = dict(
            range=extent(root),
            targets=strings(take(m, "targets")),
            edge=count(take(m, "cube_side_max_feet")),
            events=strings(take(m, "events")),
            audible=count(take(m, "audible_feet")),
            seconds=count(take(m, "audible_seconds")),
            mental=count(take(m, "mental_miles")) * 5280,
        )
    if "query_divinity" in m or "query_omen" in m:
        step = count(
            take(
                m,
                "additional_no_answer_percent_per_cast",
                "additional_no_reply_percentage_per_cast",
            )
        )
        fixed(m, reset="finish_long_rest")
        inquiry = dict(repeat=step)
        if "query_omen" in m:
            fixed(
                m,
                query_omen=True,
                chooser="GM",
                accounts_for_changed_circumstances=False,
            )
            table = r.links(fields["query_omen"], "uses_concept", "gm_selected_omen")
            values = sorted(r.mechanics(k)["results"] for k in table)
            require(len(set(values)) == len(values) == 4, "incomplete table")
            inquiry.update(
                choices=values, questions=1, minutes=count(take(m, "horizon_minutes"))
            )
        else:
            fixed(m, query_divinity=True)
            if "format" in m:
                fixed(
                    m,
                    format="yes_no",
                    can_use_short_phrase=True,
                    answers="correct",
                    unknown_answer="unclear",
                )
                inquiry.update(
                    yes_no=True, questions=count(take(m, "maximum_questions"))
                )
            else:
                fixed(
                    m,
                    truthful=True,
                    accounts_for_changed_circumstances=False,
                    reply_owner="GM",
                )
                inquiry.update(
                    minutes=count(take(m, "horizon_days")) * 1440,
                    questions=count(take(m, "questions")),
                )
        if "GP" in root["components"]:
            cost = priced(root, m)
            if cost["consume"]:
                p["material"] = cost
            else:
                inquiry["focus_gp"] = cost["minimum_gp"]
        out["inquiry"] = inquiry
    if not out:
        return None
    require(
        not root.get("mechanics") or out.get("route", {}).get("pair"),
        "additional root fields",
    )
    require(
        ("understanding" in out) == ("route" in out and "pair" not in out["route"]),
        "incomplete language binding",
    )
    if "duration" not in p:
        require(
            "inquiry" in out or "failure" in out.get("route", {}),
            "unsupported instantaneous relationship",
        )
        out["immediate"] = "ask" if "inquiry" in out else "deliver"
    return out
