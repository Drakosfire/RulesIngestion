"""Reviewed communication cases. No text generation or privileged answer read."""

from .cases import cases, run, ask
from ..interaction.detection import hut, layers
from ..interaction.wards import path


def whisper(**kw):
    return (
        dict(kind="deliver", actor="c", to="a", feet=120, layers=[], silence=False) | kw
    )


def speech(**kw):
    return dict(kind="deliver", actor="c", to="a", audible=True) | kw


def controls():
    reply = whisper(kind="reply", actor="a", to="c")
    direct = dict(delivered=True, to="a", medium="whisper")
    no = dict(delivered=False)
    wall = whisper(layers=layers("wood", 11), familiar=True, known_beyond=True)
    beast = dict(actors={"a": {"type": "Beast"}})
    return {
        "spell_message": cases(
            run(
                [whisper(), reply],
                {"trace.0": direct, "trace.1": direct | dict(to="c")},
            ),
            ask(wall, direct),
            ask(wall | dict(familiar=False), no),
            ask(wall | dict(layers=layers("metal", 12)), no),
            ask(whisper(layers=layers("thin_lead_sheet")), no),
            ask(whisper(silence=True), no),
            ask(whisper(paths={"other": path()}), no, data={"sources": [hut()]}),
            ask(reply),
            ask(whisper(feet=121)),
            run([whisper(), reply, reply]),
            ask(whisper(to="b")),
            ask(whisper(layers=[{}])),
        ),
        "spell_speak_with_animals": cases(
            run(
                [speech(), speech(actor="a", to="c")],
                {
                    "trace.0.delivered": True,
                    "trace.0.influence": True,
                    "trace.0.understood": True,
                    "trace.1.recall_hours": 24,
                    "trace.1.to": "c",
                },
                **beast,
            ),
            ask(speech(), no, actors={"a": {"type": "Ooze"}}),
            ask(speech(audible=False), no, mode="ritual", progress=100, **beast),
            run(
                [
                    dict(kind="suppress", by="x"),
                    speech(),
                    dict(kind="restore", by="x"),
                    speech(),
                    speech(tick=100),
                ],
                {
                    "trace.1.available": False,
                    "trace.3.delivered": True,
                    "trace.4.available": False,
                },
                **beast,
            ),
            ask(speech()),
            ask(speech(actor="d"), **beast),
        ),
    }


def bond():
    return dict(participants=[dict(id=k, willing=True, feet=30) for k in "abc"])


def reading(**kw):
    return (
        dict(
            kind="understand",
            actor="c",
            mode="heard",
            perceived=True,
            symbol=False,
            secret=False,
        )
        | kw
    )


def candidates():
    item = dict(owner="c", id="stock", eligible=True, gp=25, revision=1)
    approval = dict(
        audience="c", value="yes", truthful=True, known=True, private="never"
    )
    question = dict(kind="ask", actor="c", approved=approval, yes_no=True)
    inquiry = question | dict(specific=True, horizon_minutes=30)
    ritual = dict(mode="extended", progress=10)
    first = dict(prior_since_rest=0)
    repeat = dict(prior_since_rest=2, repeat_roll=50)
    offer = first | dict(material=item)
    omen = inquiry | dict(approved=dict(audience="c", value="good"))
    participants = dict(data=bond(), actors={k: {"language": k != "b"} for k in "abc"})
    tell = dict(kind="deliver", actor="c", to="a", same_plane=True)
    send = tell | dict(
        met=True,
        words=25,
        known=True,
        block_again=True,
        reply_words=2,
        blocked_ticks_left=0,
    )
    target = dict(
        id="gate", feet=30, mode="mental", form="cube", edge=20, except_=["b"]
    )
    target["except"] = target.pop("except_")
    alert = dict(
        kind="notice", event="enters", watch="gate", caster_feet=5280, asleep=True
    )
    watch = dict(watch=target)
    return {
        "spell_comprehend_languages": cases(
            ask(reading(), dict(literal=True, minutes_per_page=None)),
            ask(
                reading(mode="seen_written", touch=True),
                dict(literal=True, minutes_per_page=1),
                mode="ritual",
                progress=100,
            ),
            ask(
                reading(mode="seen_written", touch=False),
                dict(literal=False, minutes_per_page=None),
            ),
            ask(reading(symbol=True), dict(literal=False, minutes_per_page=None)),
            ask(
                reading(secret=True, mode="seen_signed"),
                dict(literal=False, minutes_per_page=None),
            ),
            ask(reading(actor="b")),
            ask(speech()),
        ),
        "spell_telepathic_bond": cases(
            run(
                [tell, tell | dict(actor="a", to="c")],
                {"trace.0.understood": True, "trace.1.to": "c"},
                **participants,
            ),
            ask(tell | dict(to="b"), dict(delivered=False), **participants),
            ask(tell | dict(same_plane=False), dict(delivered=False), **participants),
            ask(tell, data=dict(participants=[])),
            ask(tell, data=bond()),
        ),
        "spell_sending": cases(
            ask(
                send,
                dict(
                    delivered=True,
                    to="a",
                    medium="mental",
                    understood=True,
                    recognized=True,
                    reply_to="c",
                    block_hours=8,
                ),
            ),
            ask(
                send | dict(same_plane=False, plane_roll=5),
                dict(delivered=False, known="failed"),
            ),
            ask(
                send | dict(blocked_ticks_left=1),
                dict(delivered=False, known="blocked"),
            ),
            ask(send | dict(words=26)),
            ask(send | dict(met=False)),
            ask(send | dict(reply_words=26)),
        ),
        "spell_alarm": cases(
            ask(alert, dict(to="c", wake=True), data=watch, **ritual),
            ask(
                alert | dict(actor="b"),
                dict(alert=False),
                data=watch,
                mode="ritual",
                progress=110,
            ),
            ask(
                alert | dict(caster_feet=5281), dict(alert=False), data=watch, **ritual
            ),
            ask(
                alert | dict(event="touches"),
                dict(sound="bell", feet=60, seconds=10),
                data=dict(watch=target | dict(mode="audible")),
                **ritual,
            ),
            ask(alert, data=dict(watch=target | dict(edge=21)), **ritual),
            ask(alert | dict(event="attempt"), data=watch, **ritual),
        ),
        "spell_commune": cases(
            run(
                [question] * 3,
                {"trace.2": {"answer": "yes"}, "sources.z.state.remaining": 0},
                data=first,
                **ritual,
            ),
            ask(question, dict(answer=None), data=repeat, **ritual),
            ask(
                question | dict(approved=approval | dict(known=False)),
                dict(answer="unclear"),
                data=repeat | dict(repeat_roll=51),
                mode="ritual",
                progress=110,
            ),
            run([question] * 4, data=first, **ritual),
            ask(
                question | dict(approved=approval | dict(audience="a")),
                data=first,
                **ritual,
            ),
        ),
        "spell_augury": cases(
            ask(omen, dict(answer="good"), data=offer, **ritual),
            ask(
                omen,
                dict(answer=None),
                data=offer | repeat,
                mode="ritual",
                progress=110,
            ),
            ask(
                omen | dict(approved=dict(audience="c", value="neither")),
                dict(answer="neither"),
                data=offer,
                **ritual,
            ),
            ask(omen, data=first, **ritual),
            ask(inquiry, data=offer, **ritual),
            ask(omen | dict(horizon_minutes=31), data=offer, **ritual),
        ),
        "spell_divination": cases(
            ask(inquiry, dict(answer="yes"), data=offer),
            ask(inquiry, dict(answer=None), data=offer | repeat),
            ask(inquiry | dict(horizon_minutes=10080), dict(answer="yes"), data=offer),
            ask(inquiry | dict(horizon_minutes=10081), data=offer),
            ask(inquiry, data=first),
        ),
    }
