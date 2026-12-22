"""Offline level-one casting profile. Each route carries its own proof."""


class Unresolved(Exception):
    pass


def resolve(edges, sheet, spell):
    cls = sheet["class"].title()
    routes = {}
    for route in ("class", "feat"):
        proof = []
        result = routes[route] = dict(proof=proof, status="unresolved")

        def need(*key):
            candidates = edges.get(key, [])
            proof.append(dict(key=key, candidates=candidates))
            values = {v for v, _, _ in candidates}
            if len(values) != 1:
                raise Unresolved
            return values.pop()

        try:
            if sheet["level"] != 1:
                continue
            if route == "class":
                source = cls.lower() + "_preparation"
                owner = need("preparation", cls)
                limit = need("requires_book", owner)
                size = need("book", cls)
                book = sheet["spellbook"]
                prepared = sheet["prepared"]
                for item in dict.fromkeys(book + prepared):
                    need("list", cls, 1, item)
                pb, count, slots = need("progress", cls)
                if count != limit or slots < 1:
                    continue
                outside = [item for item in prepared if item not in book]
                result["outside_book"] = outside
                if (
                    outside
                    or len(book) != size
                    or len(set(book)) != size
                    or len(prepared) != limit
                    or len(set(prepared)) != limit
                ):
                    result["status"] = "invalid"
                    continue
                if spell not in prepared:
                    result["status"] = "inactive"
                    continue
                ability = need("class_ability", cls)
            else:
                feat, school = need("background", sheet["background"])
                source = feat.lower().replace(" ", "_")
                choice = sheet["feat_choices"]
                if not choice or not all(
                    choice.get(k) for k in ("ability", "cantrips", "spell")
                ):
                    result["status"] = "incomplete"
                    continue
                ability = choice["ability"]
                cantrips = choice["cantrips"]
                if (
                    school not in need("cantrips", feat)
                    or ability not in need("choices", feat)
                    or len(cantrips) != 2
                    or len(set(cantrips)) != 2
                ):
                    result["status"] = "invalid"
                    continue
                if need("always", feat) != 1 or not need("separate"):
                    continue
                for item in cantrips:
                    need("list", school, 0, item)
                need("list", school, 1, choice["spell"])
                if spell != choice["spell"]:
                    result["status"] = "inactive"
                    continue
                pb, _, _ = need("progress", cls)
            if ability not in sheet["scores"]:
                continue
            dc = need("dc") + pb + need("modifier", sheet["scores"][ability])
            result.update(
                status="ready",
                option=dict(spell=spell, source=source, ability=ability, dc=dc),
            )
        except Unresolved:
            continue
    return routes
