"""Frozen identity and actor comparison inputs. Never used by compilation."""

import json

REVISION = "2a53acc8fc726cbe9ae3b70019464b90581a302f7b1f27f4665d79d0984b921a"


def reference(bundle):
    return {
        r["id"]: r
        for name in ("attacks", "factory")
        for r in json.loads((bundle / (name + ".json")).read_bytes())["decision"][
            "routes"
        ]
    }


def terms(route):
    (step,) = route["steps"]
    return {k: v for k, v in step.items() if k != "program"}
