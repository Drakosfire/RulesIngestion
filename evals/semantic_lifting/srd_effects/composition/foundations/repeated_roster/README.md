# Install repeated actions with their children

Reopen the reviewed graph and compare all 48 parent rows and 265 child
programs against the worker inputs before projecting the action list.
Both established releases reconstruct byte for byte. Each attempted
substitution of a different creature's child failed, even when both
digests were recomputed. All 313 grants belong to the same 234 owners.

Use the [worker environment](../repeated_worker/README.md) with
MRENGINE=e82777bf19f67eac50a92ca889b7ffa6b36aff6b and DungeonOverMind
7971aeee or later. Build RulesEngine 65ab1e1b with the controls feature.
Use a clean disposable output directory under the approved scratch root.

```sh
set -e
(cd "$E" && CARGO_TARGET_DIR="$NWTARGET" cargo build --offline --locked --features controls --bin attacks)
module=evals.semantic_lifting.srd_effects.composition.foundations.repeated_roster
for seed in 17 93
do
  PYTHONHASHSEED=$seed python3 -B -m "$module.study" "$out/$seed"
  cmp "$F/repeated_roster/summary.json" "$out/$seed/summary.json"
done
cmp "$out/17/owned_attacks.json" "$out/93/owned_attacks.json"
cp -a "$FCR/apps/live_control_server/services/attack_bundle" "$out/bundle"
cp "$out/17/owned_attacks.json" "$out/bundle/"
sha256sum "$out/bundle/owned_attacks.json" | cut -d' ' -f1 > "$out/bundle/owned_attacks.sha256"
python3 -B -m "$module.verify_install" "$NWTARGET/debug/attacks" "$out/bundle"
```

Receipts bc1637dc6bc5338d9fd99bc9 and 508849b67bc950824a1bbe9c.
Installed replay matched the 2,011 single-type, 768 mixed-type and 336
repeated settlements and their negative controls. The stored release
determines which actions are available. Historical subsets need their
own history prefix in the digest. The later release must never extend
an earlier grant silently. Host persistence and live play remain separate.

### Combat service verification

[Host and tests](https://github.com/Drakosfire/DungeonMindBuddy/pull/10603).
With the installed attacks binary in BUDDY_ATTACK_WORKER, run
tests/test_creature_actions.py in Buddy. Every parent pays for a full
sequence of misses. The split and repeat controls assert early finish,
resistance, stale inputs and terminal target exclusion. A hit reduced to
zero by resistance must preserve the preceding impact. Undo restores
the pre-action snapshot once, including temporary HP.

To reproduce the additional all-hit pass, run this from the same Buddy
checkout with the test dependencies and worker. The large target isolates
ordinary settlement from early death. Across 50 delivery modes the
worker applied 117 strikes. Each mode paid once and restored on Undo.

```python
from tests.test_creature_actions import attempt,answer,encounter,c,following
total=hits=0
for card in c.menu()['actors']:
    for action in card['actions']:
        if 'repeat' not in action: continue
        for mode in action['distances']:
            saved=encounter(card)
            saved.draft.entities[1].hp=saved.draft.entities[1].max_hp=1000
            x=attempt(action,mode)
            for i in range(action['repeat']['count']):
                if i:x=following(x)
                x=answer(x,c.resolve(saved,x,None),[18])
                result=c.resolve(saved,x,None)
                while isinstance(result,dict) and result['decision']['kind']=='damage':
                    x=answer(x,result,'average')
                    result=c.resolve(saved,x,None)
                hits+=1
            assert result.last_cast.hits==i+1 and result.last_cast.damage==1000-result.entities[1].hp and len(result.expenditures)==1
            assert c.cast_commit.undo(saved.model_copy(update=dict(revision=2,draft=result)),x.cast).entities==saved.draft.entities
            total+=1
print(total,'delivery modes',hits,'hits')
```

This evidence concerns bounded actions. It does not verify unrelated
traits on the 234 creatures or grant a sequence to an existing saved
creature. The catalog preserves the original quantity assessment. The
installed projection includes the reviewed additions, verified by the
graph, worker and roster digests together.
