# H4 and H5 capability construction

[Registration](https://github.com/Drakosfire/DungeonOverMind/pull/655) ·
[Single catalog](../../../catalog.csv) · [Baseline](../grants/README.md)

Use the prior study's private Gold input, the approved Buddy funding and
standard bundles from 691cbd9 and the same gate dependencies. Use the
catalog from 713e27c as a temporary comparison input.

```sh
git show 713e27c:evals/semantic_lifting/srd_effects/catalog.csv > "$OUT/baseline.csv"
here=evals/semantic_lifting/srd_effects/composition/foundations/capabilities
for i in 17 93; do
  PYTHONHASHSEED=$i python "$here/study.py" "$GOLD" "$BUNDLE" "$OUT/baseline.csv" "$OUT/$i"
done
diff -qr "$OUT/17" "$OUT/93"
```

The overlay adds authorized relationships to existing source nodes. Reopen
the published revision before projecting. Compare each existing account,
predicate and choice including its funding identity against the old artifact.
The earlier grants experiment remains a historical reproduction fixture.
New releases use this constructor. The role of a class table, a feature's
free stock and the selected spell program are independent.

Receipts 91a0e7bec6352d0c0e637372 and 978871651741ba305b6f7e0d
agreed. Five sources, five preserved choices, seven choices in total.
Five missing-edge tests refused construction. This is construction evidence.
It does not certify runtime admission or the held transfer cases.

## Frozen transfer and replay

Freeze RulesIngestion b8aaf55, RulesEngine ca566eb and Buddy 3b7e9c14.
Only the three Gold source declarations in transfer.json change the input.
The compiled release is generated data. Do not copy these cases into the
runtime. Build the controls worker with cargo build --locked --features
controls --bin attacks. Use the original twelve-character audit output,
including characters.json matching ../party/expected.sha256. Use the
preflight environment described by the [grants control](../grants/README.md).

```sh
export PYTHONPATH="$PWD:$OVERMIND/Research/preflight"
for i in 17 93; do
  PYTHONHASHSEED=$i python "$here/study.py" "$GOLD" "$BUNDLE" "$OUT/baseline.csv" "$OUT/t$i" "$here/transfer.json"
done
diff -qr "$OUT/t17" "$OUT/t93"
python "$here/replay.py" "$WORKER" "$BUNDLE" "$OUT/t17/funding.json"
BUDDY_ATTACK_WORKER="$WORKER" PYTHONPATH="$BUDDY:$BUDDY/src:$PYTHONPATH" \
  "$BUDDY/.venv/bin/python" "$here/host_replay.py" "$OUT/t17/funding.json" "$PARTY/characters.json"
```

Receipts e069f1f811c410ebf478a54a and 4cb4fd709bf272d47dc6c3e3
produced identical data. The revised Gold digest was
e63236817a9db68f16e70c43025cc92b38948aa67dd6ca322d4d49edcae9cef2.
The funding release SHA-256 was
953de90bcfc8d44a6e88a865b7cd8778dd29645d200844abf44543c7c8ecdf49.
Eight sources, twelve distinct programs, eighteen compiled alternatives.
The eighteen tested spell payment routes below count actor occurrences.
They include repeated programs and exclude the earlier controls.

| Character | Selection and result |
| --- | --- |
| Ash | Both prices for Hunter’s Mark produce the same maintained effect at level one. |
| Brin | Fire Bolt, Light and Mage Armor from the Wizard list. Two prices for Mage Armor. |
| Lyra, Vesper and Rime | Each selected Guidance, Sacred Flame and Guiding Bolt. Each has two prices for Guiding Bolt. Rime recovers the Pact slot on a short rest, independently of the feat. |
| Kes | A single charge and bonus action fund Dash and temporary HP together. Test taking two, retaining four, and replacing four with two. |
| Rowan, Fern and Tor | Existing Second Wind, Speak with Animals and Rage entry remain available. Full Rage consequences stay manual. |
| Pip, Ember and Mira | No grant in this release. Other actions and ordinary class spellcasting are outside this count. |

The transfer added **12 spell occurrences and one composed ability** to
Ash's control. Seven distinct spells across 13 occurrences. The original
339 spell statuses remain 165 constructed, two partial and 172 held.
These are level-one grants. A grant does not close a whole spell or class.
The catalog retains partial status for Magic Initiate and Favored Enemy.
Other feat choices, class combinations, progression, replacement on level
gain, item ignition and tracking additional damage on an unrelated spell
attack are outside this proof. Host observations include sight, distance,
willingness, skill, physical dice and the target's unarmored Dexterity.
For Light, use an unattended object. For Mage Armor end the source when
armor is donned. The host replay supplies accepted widget-shaped inputs.
It cannot establish live authentication or PDF acceptance.

## Findings that changed the implementation

- Compare the source of the permission with the owner of the payment.
  Filtering all witnesses by account ownership incorrectly removed Fern's
  second witness. Filter only scoped choices and test the dual source.
- A selection is an indexed set. Require its matching ability header, the
  exact list, level, class progression and one funded slot account. Missing,
  duplicated or disputed evidence must not broaden the set.
- The additional dice and base damage share one HP and death transition.
  Two independent allocations could turn the same hit into a second strike
  at zero. Replay both damage types against the original actor.
- The first host trial passed the payment assertions but missed Kes's
  temporary HP lifetime. Review found expiry was lost on a long rest and
  when another effect kept the existing points. The final freeze includes
  both fixes. Rerunning the same overlay passed short rest, long rest,
  replacement and undo. The first trial alone was insufficient evidence.
- The previous catalog update edited rows without preserving them in the
  renderer. Funding observations now survive regeneration. Keep the
  catalog downstream of compilation and use historical inputs by commit.
