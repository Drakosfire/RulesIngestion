"""Portable, human-readable evidence view from the same verified rows."""

from sheets import label
from verify import ABILITIES

NOTICE = "This work includes material from the System Reference Document 5.2.1 (“SRD 5.2.1”) by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1 is licensed under the Creative Commons Attribution 4.0 International License, available at https://creativecommons.org/licenses/by/4.0/legalcode."


def write(out, sheets, records):
    md = [
        "# The level-one party",
        "",
        "SRD 5.2.1 · fresh characters, 0 XP, proficiency +2, all pools full, no active effects. All are Humanoids. Values use ordinary conditions before situational modifiers. Class and background cash options fund the kits. Each Wizard spellbook comes from the spellcasting feature. All gear quantities are one unless shown.",
        "",
        " · ".join(f"[{s['name']}](#{s['name'].lower()})" for s in sheets),
        "",
    ]
    for s in sheets:
        name = s["name"]
        md.extend(
            [
                f"## {name}",
                "",
                f"**{s['job']} 1 · {s['origin']} · {s['background']} · {s['alignment']}**",
                "",
                f"**HP {s['hp']} · AC {s['ac']} · Initiative {s['initiative']:+} · Speed {s['speed']} ft · Passive Perception {s['passive']}**",
                "",
                f"{'Small' if s['size'] == 'S' else 'Medium'} · 1d{s['die']} recovery die · "
                + (f"Darkvision {s['sight']} ft" if s["sight"] else "Ordinary sight"),
                "",
                "| | STR | DEX | CON | INT | WIS | CHA |",
                "|---|---|---|---|---|---|---|",
            ]
        )
        for title, vals in [
            ("Array", s["base"]),
            ("Score", s["scores"].values()),
            ("Modifier", s["mod"].values()),
            ("Save", s["saves"].values()),
        ]:
            md.append(
                "| "
                + title
                + " | "
                + " | ".join(
                    str(x) if title in ("Array", "Score") else f"{x:+}" for x in vals
                )
                + " |"
            )
        martial, armor = s["training"].split()
        md.extend(
            [
                "",
                f"**Features** · {s['features']} · {s['feat']}",
                "",
                "**Skills** · "
                + ", ".join(
                    label(k)
                    + f" {s['skill_values'][k]:+}"
                    + (" (expertise)" if k in s["expertise"] else "")
                    for k in s["skills"]
                ),
                "",
                "**Training** · Saves in "
                + " and ".join(ABILITIES[k] for k in s["trained_saves"])
                + " · Simple weapons"
                + (
                    ""
                    if martial == "none"
                    else " and "
                    + ("all martial" if martial == "martial" else martial + " martial")
                )
                + " · "
                + {
                    "heavy": "All armor and shields",
                    "medium": "Light and medium armor and shields",
                    "light": "Light armor",
                    "none": "No armor",
                }[armor]
                + " · "
                + ", ".join(s["tools"]),
                "",
                "**Languages** · " + ", ".join(s["languages"]),
                "",
                "**Equipment** · "
                + ", ".join(
                    ("20 " if n == 20 else "") + label(k) for k, n in s["gear"].items()
                )
                + f" · {s['gp']} GP remaining of {s['cash']} · {s['weight']:.2f}/{s['carry']} lb including coins",
                "",
                "**Attacks**",
                "",
            ]
            + ["- " + x for x in s["attacks"]]
            + [""]
        )
        if s["slots"]:
            md.extend(
                [
                    f"**Magic** · {s['slots']} first-level "
                    + ("Pact slot" if s["job"] == "Warlock" else "slots"),
                    "",
                ]
            )
            for g in s["grants"]:
                md.append(
                    f"- {g['source']} · {ABILITIES[g['ability']]} · {g['attack']:+} to hit · DC {g['dc']}"
                )
                for k in ("cantrips", "prepared", "book_only"):
                    if g[k]:
                        md.append(
                            "  - "
                            + label(k).capitalize()
                            + " · "
                            + ", ".join(map(label, g[k]))
                        )
            md.append("")
        md.extend(["**Choices and rules in play**", ""])
        for r in records:
            if (
                r["owner"] == name
                and r["authority"] not in ("all", "cast")
                and not r["screen"]
                and r["route"] not in ("menu", "dash")
                and not r["rule"].startswith(("Class training", "Origin skill"))
            ):
                md.append(f"- {r['rule']} (p. {r['evidence']})")
        md.append("")
    md.extend(["---", "", NOTICE, ""])
    (out / "sheets.md").write_text("\n".join(md))
