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
