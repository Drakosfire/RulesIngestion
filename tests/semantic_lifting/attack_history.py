"""Remove only the latest offline notes for replay of older catalog checkpoints."""


def before_sequences(rows):
    for row in rows.values():
        notes = row["related_capability"]
        if notes.startswith("sequence screen "):
            notes = ""
        row["related_capability"] = notes.partition(" | impact clues / ")[0]
    return rows
