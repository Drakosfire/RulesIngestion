"""Editorial descriptions for exact book anchors. No source prose or actor data."""
from hashlib import sha256

# Original short reminders, not comprehensive rulings or executable instructions.
CARDS = {
    "misty step": (299, "Vanish into silver mist and reappear in a visible, empty space within 30 feet."),
    "summon fey": (326, "Call a Fey spirit into a vacant spot you can see. Choose its mood to shape what happens when it teleports. It fights alongside you and takes its turn immediately after yours."),
    "hunger of hadar": (286, "Open a 20-foot-radius sphere of impenetrable darkness and difficult terrain. Creatures entirely inside are blinded. Starting a turn inside deals 2d6 cold damage. Ending one there risks 2d6 acid damage on a failed Dexterity save."),
    "hex": (285, "Curse a creature. Each time you hit it with an attack roll, deal an extra 1d6 necrotic damage. Choose an ability to give it disadvantage on checks using that ability. If it drops to 0 HP, you can move the curse on a later turn with a bonus action."),
}
GRANTS = {
    "Archfey Spells (Always Prepared)": "This patron spell stays prepared. The normal casting cost still applies unless another feature covers it.",
    "Steps of the Fey": "Cast without a slot a number of times equal to your Charisma modifier (at least once) per long rest. Whenever you cast, you can also grant temporary HP or draw nearby enemies’ attacks toward you.",
    "Misty Escape": "When you take damage, you can use your reaction to teleport. This feature also adds brief invisibility and a burst of psychic damage as options for Steps of the Fey.",
}


def enrich(anchors, book):
    feature_page = book[157].get_text()
    for feature in ("Steps of the Fey", "Misty Escape", "Archfey Spells"):
        if feature not in feature_page:
            raise ValueError("Missing patron feature")
    for name, (page, description) in CARDS.items():
        entry = anchors[sha256(name.encode()).hexdigest()]
        if entry["page"] != page:
            raise ValueError("Unexpected spell page")
        entry["description"] = description
        if name == "hunger of hadar":
            entry["endPage"] = 287
        if name == "misty step":
            entry["grants"] = GRANTS
            entry["grantPage"] = 159
