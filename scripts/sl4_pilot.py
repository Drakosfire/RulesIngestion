"""Host-only integration with Buddy's pinned and metered ingestion provider."""
import json
from pathlib import Path

from evals.rules_pilot_runner import RulesPilotRunner
from evals.rules_pilot_spend import DEEPSEEK_FLASH, PILOT_ROUTES, PilotSpend, PilotTariff
from semantic_lifting.automatic_source import digest
from semantic_lifting.srd_program import require

ROUTE = PILOT_ROUTES[DEEPSEEK_FLASH]
CAP = 1_000_000_000
RATES = (200, 600)
STAGES = ("object", "edge", "mechanics")


class Pilot:
    def __init__(self, directory: Path, secret: str | None):
        self.directory = directory
        self.remote = bool(secret)
        spend = PilotSpend(directory/"budget.sqlite", cap=CAP,
                           tariff=PilotTariff(DEEPSEEK_FLASH, ROUTE.context_tokens, *RATES))
        self.runner = RulesPilotRunner(spend=spend, arm="sl4", api_key=secret or "cache-only",
                                       receipt=directory/"usage.jsonl")
        self.next = iter(STAGES)

    def ask(self, prompt, packet):
        stage = next(self.next)
        text = json.dumps(packet, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        require(len(text.encode()) < 500_000, "Context too broad")
        signature = digest(json.dumps([prompt, text, DEEPSEEK_FLASH, ROUTE.endpoint]).encode())
        target = self.directory / (stage + ".json")
        if target.exists():
            cached = json.loads(target.read_bytes())
            require(cached["signature"] == signature, "Incompatible saved pass")
            return cached["result"]["parsed"]
        require(self.remote, "Missing cached " + stage)
        result = self.runner.extract(stage, instructions=prompt, user_content=text)
        with target.open("x") as out:
            json.dump(dict(signature=signature, result=result), out)
        return result["parsed"]
