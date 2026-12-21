"""Validate a two-test profile before translating to the SL3 wire format."""
from semantic_lifting.automatic_source import key
from semantic_lifting.srd_program import one, require


class Facts:
    def __init__(self, candidate, index):
        self.root = key(candidate["start"])
        self.refs = {}
        self.evidence = {}
        aliases = index.select([candidate["start"], *candidate["selected"]])
        require(aliases == candidate["aliases"], "selection drift")
        for fact in candidate["reviewed"]["facts"]:
            op, subject, value = (key(fact[k]) for k in ("op", "subject", "value"))
            refs = fact["refs"]
            require(isinstance(refs, list) and refs and set(refs) <= aliases.keys(), "unknown citation")
            ids = {aliases[a] for a in refs}
            for name in ids:
                self.evidence[name] = index.rows[name]["binding"]["citations"]
            quotes = key(" ".join(e["quote"] for n in ids for e in index.rows[n]["evidence"]))
            names = []
            if op in {"breaks", "entails", "persists", "loss_ends", "kind", "maintained_by", "target_end"}:
                names.append(subject)
            if op in {"breaks", "entails", "persists", "test_failure", "maintained_by"}:
                names.append(value)
            require(all(n and n in quotes for n in names), "uncited endpoint " + op)
            self.refs.setdefault((op, subject), {}).setdefault(value, set()).update(ids)

    def values(self, op, subject):
        values = self.refs.get((op, subject), {})
        require(values, "missing " + op + " " + subject)
        return set(values)

    def get(self, op, subject, expected=None):
        value = one(self.values(op, subject), "ambiguous " + op)
        require(expected is None or value == expected, "unsupported " + op + " " + value)
        return value

    def support(self, op, subject):
        return set.union(*self.refs[op, subject].values())

    def derive_priority(self, local):
        """Apply a cited exception principle only across strict entry/general scopes."""
        self.get("conflict", "exception", "overrides_general")
        self.get("can_choose_failure", "save", "without_roll")
        general = self.support("can_choose_failure", "save")
        principle = self.support("conflict", "exception")
        require(not (general | principle) & local and not general & principle, "overlapping scopes")
        derived = {}
        for stage in ("initial", "repeat"):
            self.values("auto_pass", stage)
            exceptions = self.refs["auto_pass", stage]
            require(all(refs <= local for refs in exceptions.values()), "nonlocal exception")
            if ("priority", stage) in self.refs:
                continue
            refs = general | principle | self.support("auto_pass", stage)
            self.refs["priority", stage] = {"auto_pass": refs}
            derived[stage] = sorted(refs)
        return derived

    def validate(self):
        self.get("kind", self.root, "spell")
        mode = self.get("maintained_by", self.root)
        first = self.get("test_failure", "initial")
        final = self.get("test_failure", "repeat")
        self.get("initial_until", "target", "next_turn_end")
        self.get("repeat_when", "target", "next_turn_end")
        self.get("repeat_until", "target", "duration")
        self.get("repeat_success", "target", "unspecified")
        self.get("loss_ends", mode, "creator_effect")
        self.get("breaks", first, mode)
        implied = self.values("entails", final)
        require(first in implied and self.values("persists", final) <= implied, "condition scope")
        require(self.values("target_end", self.root) == {"damage", "wake_action_5ft"}, "stop scope")
        self.get("can_choose_failure", "save", "without_roll")
        self.get("conflict", "exception", "overrides_general")
        require(self.values("auto_pass", "initial") == self.values("auto_pass", "repeat"), "scope")
        for stage in ("initial", "repeat"):
            self.get("priority", stage, "auto_pass")
            refs = self.support("priority", stage)
            for pair in (("conflict", "exception"), ("can_choose_failure", "save"), ("auto_pass", stage)):
                require(refs & self.support(*pair), "priority missing " + pair[0])
        return mode, first, final
