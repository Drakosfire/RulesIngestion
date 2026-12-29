"""Bind reviewed source edges to existing programs. Rules come from the graph."""

from collections import defaultdict
from .funding import program
from .reviewed import canonical, digest, require

REL = "authorizes"


def attach(graph, records):
    """Identify new source relationships explicitly and retain the original witnesses."""
    for source, record in records.items():
        require(
            graph.links(source, "supported_by") and not graph.links(source, REL),
            "missing or repeated grant",
        )
        target = graph.concept(source, record["spell"]) if "spell" in record else source
        graph.edges.append(
            dict(subject=source, predicate=REL, object=target, terms=record)
        )


def profile(graph, programs, policy, menu):
    proof, predicates, accounts, grants, selected = {}, {}, {}, {}, {}
    refs = defaultdict(set)
    for e in graph.edges:
        if e["predicate"] == "supported_by":
            refs[e["subject"]].add(e["object"])

    def cite(key):
        require(
            refs[key] and refs[key] <= graph.evidence.keys(),
            "missing grant evidence " + key,
        )
        value = graph.nodes[key]
        proof[key] = [digest(canonical(value)), sorted(refs[key])]
        return value

    def mechanics(k):
        return cite(k)["mechanics"]

    def first(table):
        n = cite(table)
        row = dict(zip(n["columns"], n["rows"][0], strict=True))
        require(row["Level"] == "1", "rank")
        return row

    def account(k, label, capacity, recovery):
        data = dict(label=label, capacity=int(capacity), recover=recovery)
        require(
            data == accounts.setdefault(k, data) and data["capacity"] > 0 and recovery,
            "conflicting stock",
        )
        return k

    def verified(key):
        row = programs[key]
        p = row["program"]
        require(
            not p["held"] and digest(canonical(p)) == row["sha256"],
            "incomplete provider",
        )
        return p

    slot_rule = mechanics("spell_slot_expenditure")
    require(
        slot_rule["requires_slot_at_least_spell_level"] is True
        and mechanics("spell_one_slot_per_turn")["applies_to_slotless_casts"] is False,
        "slot policy",
    )
    cost = slot_rule["slots_spent_on_cast"]
    bonus = mechanics("proficiency_table")["bands"][0]["bonus"]
    edges = sorted(
        (e for e in graph.edges if e["predicate"] == REL), key=lambda e: e["subject"]
    )

    def emit(source, action, label, operation, pool, units, effect, turns=0):
        require(
            operation in policy["ports"]["economy"]["operations"],
            "unavailable operation",
        )
        grants.setdefault(source, []).append(
            dict(
                action=action,
                label=label,
                operation=operation,
                pool=pool,
                units=units,
                effect=effect,
                turns=turns,
            )
        )

    for edge in edges:
        d = edge["terms"]
        s = edge["subject"]
        target = edge["object"]
        m = cite(s).get("mechanics", {})
        title = d["title"]
        require(
            s not in predicates
            and not set(d)
            - {
                "table",
                "title",
                "job",
                "origin",
                "slots",
                "stock",
                "stockLink",
                "benefits",
                "spell",
                "requires",
                "ritual",
                "selection",
            },
            "grant shape",
        )
        agent = dict(level=1, **{k: d[k] for k in ("job", "origin") if k in d})
        table = d.get("table")
        if table:
            require(
                title in first(table)["Class Features"].split(", ")
                and (
                    s in graph.links(table, "uses_concept")
                    or (
                        "stockLink" in d
                        and table
                        in graph.links(graph.concept(s, d["stockLink"]), "uses_concept")
                    )
                ),
                "rank source",
            )
        for role in d.get("requires", []):
            cite(graph.concept(s, role))
        pool = None
        units = 1
        stock = d.get("stock")
        if stock:
            terms = m[stock]
            if terms == "proficiency_bonus":
                require(
                    "proficiency_bonus" in graph.links(s, "uses_concept"),
                    "proficiency witness",
                )
                events = m["refresh"]
                pool = account(
                    s,
                    title,
                    bonus,
                    dict.fromkeys(
                        events if isinstance(events, list) else [events], "full"
                    ),
                )
            else:
                require(
                    terms["spell"] == target and terms["table"] == table,
                    "alternative grant",
                )
                pool = account(
                    s,
                    title,
                    first(table)[terms["uses_column"]],
                    {terms["restores_all_on"]: "full"},
                )
                units = terms["spend_uses"]
        if "stockLink" in d:
            k = graph.concept(s, d["stockLink"])
            terms = mechanics(k)
            require(terms["table"] == table and m.get("resource", k) == k, "owner")
            col = terms.get("column", terms.get("count_basis"))
            short = terms.get("short_rest_recovery", terms.get("short_rest_restores"))
            require(
                short
                and (
                    "long_rest" in terms
                    or terms["long_rest_restores"] == "all_expended"
                ),
                "recovery",
            )
            pool = account(
                k,
                title,
                first(table)[col],
                {
                    terms.get("short_rest", "finish_short_rest"): short,
                    terms.get("long_rest", "finish_long_rest"): "full",
                },
            )
            units = m.get("cost", m.get("uses_spent"))
        owned = [pool] if pool else []
        if "slots" in d:
            slots = mechanics(d["slots"])
            require(slots["table"] == table, "slot table")
            owned.append(
                account(
                    "slot:1",
                    "Level 1 slot",
                    first(table)["Spell Slots Level 1"],
                    {slots["reset_event"]: "full"},
                )
            )

        if "spell" in d:
            require(
                graph.concept(s, d["spell"]) == target
                and m.get("always_prepared_spell", m.get("always_prepared", target))
                == target,
                "preparation",
            )
            p = verified(target)
            require(
                p["level"] == 1 and p["price"] == cost and p["turn_limit"] == 1, "tier"
            )
            if not table:
                require(
                    m["slot_cast_allowed"] is True
                    and "spell_slot_expenditure" in graph.links(s, "uses_concept"),
                    "alternative",
                )
            label = cite(target)["name"]
            operation = {
                "Bonus Action": "bonus",
                "Action": "Magic",
                "Action or Ritual": "Magic",
            }[p["casting_time"]]
            effect = spell_effect(p)
            emit(
                s,
                target,
                label,
                policy["costs"]["slot"][operation],
                "slot:1",
                cost,
                effect,
            )
            if pool:
                emit(s, target, label, operation, pool, units, effect)
            if d.get("ritual"):
                ritual = p["activation"]["ritual"]
                require(
                    ritual["focus"]
                    and ritual["slots"] == 0
                    and "spell_ritual_general" in graph.links(target, "uses_concept"),
                    "ritual",
                )
                emit(
                    s, target, label, ritual["action"], None, 0, effect, ritual["turns"]
                )
        elif "selection" in d:
            bind_selection(
                graph,
                cite,
                d,
                s,
                agent,
                accounts,
                owned,
                account,
                programs,
                verified,
                emit,
                selected,
                policy,
                cost,
            )
        else:
            require(
                s == target
                and m["action"] == "Bonus Action"
                and "bonus_action_grant" in graph.links(s, "uses_concept"),
                "activation",
            )
            cite("bonus_action_grant")
            effects = []
            for field in d["benefits"]:
                value = m[field]
                if field == "healing_addends":
                    require(
                        value[1] == d["job"].lower() + "_level"
                        and "healing_cap" in graph.links(s, "uses_concept"),
                        "bounded healing",
                    )
                    cite("healing_cap")
                    effects.append(
                        dict(
                            kind="heal",
                            sides=int(value[0].removeprefix("d")),
                            add=agent["level"],
                        )
                    )
                elif field == "forbidden_armor":
                    effects.append(dict(kind="manual", forbid=value))
                elif field == "action_granted":
                    forms = menu["ports"]["standard"]["forms"]
                    (key,) = [
                        k
                        for k, v in forms.items()
                        if v["root"] in graph.links(s, "uses_concept")
                        and v["label"] == value
                        and k == "extend"
                    ]
                    cite(forms[key]["root"])
                    effects.append(dict(kind="standard", form=key))
                elif field == "uses_and_temporary_hp_source":
                    require(
                        value == "proficiency_bonus"
                        and "temporary_hit_points" in graph.links(s, "uses_concept"),
                        "temporary amount",
                    )
                    cite("temporary_hit_points")
                    effects.append(
                        dict(
                            kind="temporary",
                            amount=bonus,
                            choices=mechanics("temp_hp_no_stack")["choices"],
                            until=mechanics("temp_hp_duration")["end_events"],
                        )
                    )
                else:
                    raise ValueError("unsupported consequence")
            require(
                pool and effects and len(set(d["benefits"])) == len(effects),
                "unfunded or repeated effect",
            )
            if "action_granted" in m:
                require(
                    set(d["benefits"]) == set(m) - {"action", "refresh"}, "lost benefit"
                )
            effect = (
                effects[0]
                if len(effects) == 1
                else dict(kind="bundle", effects=effects)
            )
            emit(s, s, title, "bonus", pool, units, effect)
        predicates[s] = dict(agent, accounts=owned)
    evidence = dict(edges=edges, nodes=proof, predicates=predicates, selected=selected)
    return dict(
        predicates=predicates, selected=selected, **program(accounts, grants, evidence)
    )


def spell_effect(p):
    ports = p["ports"]
    sub = ports.get("subscriptions", {})
    if "understanding" in sub:
        require(
            set(sub) == {"understanding", "route"} and len(ports) == 1, "communication"
        )
        return dict(
            kind="communication",
            rounds=p["duration"]["rounds"],
            components=p["components"],
            **sub,
        )
    require(
        len(ports) == 1
        and (
            set(sub) in ({"granted", "hit"}, {"light"}, {"context"})
            or "attack" in ports
            or "save" in ports
            or "automatic" in ports
        ),
        "missing executor",
    )
    return dict(kind="program", program=p, components=p["components"])


def supported(p):
    """Accept only fully bound provider shapes for this first-rank host."""
    if (
        p["held"]
        or p["level"] not in (0, 1)
        or p.get("material")
        or p.get("window")
        or p.get("casting_time") != "Action"
        or len(p["ports"]) != 1
    ):
        return False
    k, t = next(iter(p["ports"].items()))
    if k == "attack":
        return (
            set(t) in ({"entry", "pool", "roll"}, {"entry", "pool", "roll", "next"})
            and t["entry"]["kind"] == "ranged"
            and t["entry"]["count"] == 1
            and t.get("next", {}).get("kind", "next_attack") == "next_attack"
        )
    if k == "save":
        return (
            set(t) == {"entry", "pool"}
            and "direct" in t["entry"]
            and t["entry"]["scope"] == "one"
            and t["pool"]["divisor"] is None
        )
    if k == "automatic":
        a = t.get("contributions", {})
        return (
            set(t) == {"contributions", "entry"}
            and set(a) == {"choices", "rolls"}
            and list(a["choices"]) == ["skill"]
            and len(a["rolls"]) == 1
            and a["rolls"][0]["match"] == "skill"
        )
    if k == "subscriptions":
        if set(t) == {"light"}:
            return t["light"]["origin"] == "object" and t["light"]["recast"] is True
        if set(t) == {"context"}:
            v = t["context"]
            return (
                [x["kind"] for x in v["rules"]] == ["base_ac", "release"]
                and v["select"].get("unarmored_target")
                and v["rules"][1]["event"] == "don_armor"
            )
    return False


def bind_selection(
    graph,
    cite,
    d,
    s,
    agent,
    accounts,
    owned,
    account,
    programs,
    verified,
    emit,
    selected,
    policy,
    cost,
):
    rule = d["selection"]
    entitlement = cite(s)
    source = rule["feature"]
    cite(source)
    school = rule["list"]
    rights = entitlement.get("entitlement", {})
    require(
        source in graph.links(s, "uses_concept")
        and (
            rights.get("list") == school.lower()
            and rights.get("feature") == source
            or entitlement.get("mechanics", {}).get("feat_list") == school
            and entitlement["mechanics"].get("feat") == d["title"]
        ),
        "background entitlement",
    )
    zero, one = [cite(k) for k in rule["selectors"]]
    require(
        zero["op"] == "distinct_subset"
        and one["op"] == "one_of"
        and one["count"] == 1
        and all(
            source in graph.links(k, "uses_concept", "source")
            for k in rule["selectors"]
        )
        and zero["choice_scope"] == one["choice_scope"]
        and zero["list"] == one["list"]
        and school in zero["available_lists"]
        and one["slot_cast_allowed"]
        and one["always_prepared"]
        and one["level"] == 1
        and zero["ability_kind"] == "choice",
        "shared selection scope",
    )
    free = account(
        s,
        d["title"],
        one["free_casts_per_long_rest"],
        {one["free_cast_refresh"]: "full"},
    )
    slots = {}
    for job, (table, provider) in rule["classes"].items():
        n = cite(table)
        row = dict(zip(n["columns"], n["rows"][0], strict=True))
        m = cite(provider).get("mechanics", {})
        require(
            row["Level"] == "1"
            and table.startswith(job.lower() + "_")
            and provider.startswith(job.lower() + "_"),
            "slot source",
        )
        if "common_level_column" in m:
            require(
                row[m["common_level_column"]] == "1"
                and m["casts_at_slot_level"]
                and m["restores_all_expended"],
                "common tier",
            )
            slots[job] = account(
                m["resource"] + ":1",
                "Pact slot",
                row[m["slot_count_column"]],
                dict.fromkeys(m["refresh"], "full"),
            )
        else:
            slots[job] = account(
                "slot:1",
                "Level 1 slot",
                row["Spell Slots Level 1"],
                dict(finish_long_rest="full"),
            )
    candidates = {}
    for tier, (selector, table) in enumerate(
        zip(rule["selectors"], rule["lists"], strict=True)
    ):
        require(table in graph.links(selector, "uses_concept"), "choice list")
        listed = cite(table)["rows"]
        # Some Gold lists carry membership on the spell, others on the table.
        members = graph.links(table, "uses_concept") | {
            e["subject"]
            for e in graph.edges
            if e["predicate"] == "uses_concept" and e["object"] == table
        }
        for key in sorted(members & programs.keys()):
            n = graph.nodes[key]
            if (
                n.get("kind") != "Spell"
                or n["level"] != tier
                or school.lower() not in n["classes"]
            ):
                continue
            if not supported(programs[key]["program"]):
                continue
            require(
                sum(r[:2] == [n["name"], n["school"]] for r in listed) == 1,
                "unique list member",
            )
            p = verified(key)
            require(p["level"] == tier and p["price"] == tier, "selection price")
            label = cite(key)["name"]
            require(label not in candidates, "ambiguous occurrence")
            candidates[label] = dict(action=key, level=tier)
            effect = spell_effect(p)
            if not tier:
                emit(s, key, label, "Magic", None, 0, effect)
            else:
                emit(s, key, label, "Magic", free, 1, effect)
                for pool in sorted(set(slots.values())):
                    emit(
                        s,
                        key,
                        label,
                        policy["costs"]["slot"]["Magic"],
                        pool,
                        cost,
                        effect,
                    )
    require(
        all(
            sum(x["level"] == tier for x in candidates.values()) >= count
            for tier, count in [(0, zero["cantrip_count"]), (1, 1)]
        ),
        "incomplete selection",
    )
    selected[s] = dict(
        label=d["title"],
        background=rule["background"],
        school=school,
        slots=slots,
        count=zero["cantrip_count"],
        abilities=zero["ability_choices"],
        members=candidates,
    )
    agent["selection"] = s
    owned.append(free)
