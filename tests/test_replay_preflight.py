import os
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import replay_native_evidence as runner


class NativeAdmission(unittest.TestCase):
    def built(self):
        item = dict(path=[], headings=[], held=False, page=1, printed=1,
                    text="Example", kind="text")
        index = dict(source="fixture", items={"item": item},
                     tables={"grid": dict(entries=[1], headers=[[0]])})
        loc = runner.bind(index, 1, dict(key="item", quote="Example"))
        return index, {a: {"id": dict(citations=[loc])} for a in "ABCD"}, {}

    def test_bad_binding_and_empty_arm(self):
        index, results, _ = self.built()
        results["A"]["id"]["citations"][0]["sha256"] = "wrong"
        with self.assertRaisesRegex(ValueError, "Citation mismatch"):
            runner.measure(index, results)
        index, results, _ = self.built()
        results["D"] = {}
        with self.assertRaisesRegex(ValueError, "No bound records"):
            runner.measure(index, results)

    def test_missing_policy_fails_closed(self):
        with patch.dict(os.environ, {"DUNGEON_RESEARCH_ROOT": ""}):
            with self.assertRaisesRegex(ValueError, "DUNGEON_RESEARCH_ROOT"):
                runner.main(["missing", "--plan", "missing", "--evidence", "missing", "--check"])

    @unittest.skipUnless(os.getenv("DUNGEON_RESEARCH_ROOT"), "requires shared OverMind checkout")
    def test_native_only_requires_explicit_ablation_before_execution(self):
        gate = runner.policy()
        record = gate.load(gate.ROOT / "catalog.json")["native-evidence"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = root / "plan"
            evidence = root / "evidence"
            evidence.write_text("receipt")
            record["evidence_sha256"] = gate.digest(evidence)
            for name in ("pins", "paired"):
                (root / (name + ".json")).write_text(name)
            record["freeze"].update(inputs=gate.digest(root / "pins.json"),
                                    evaluation=gate.digest(root / "paired.json"))
            (root / "catalog.json").write_text(json.dumps({"native-evidence": record}))
            args = [tmp, "--plan", str(plan), "--evidence", str(evidence)]

            def use(name, **overrides):
                template = Path(runner.__file__).parent / "research" / (name + ".json")
                data = gate.load(template)
                data.update(evidence_sha256=record["evidence_sha256"],
                            freeze=record["freeze"], **overrides)
                plan.write_text(json.dumps(data))

            with patch.object(runner, "policy", return_value=gate), \
                    patch.object(gate, "ROOT", root), \
                    patch.object(runner, "run") as build, patch.object(runner, "check_manifest"), \
                    patch.object(runner, "replay") as replay:
                use("native-4f", repeat_reason="new deployment")
                runner.main(args + ["--check"])
                build.assert_not_called()
                built = self.built()
                build.return_value = built
                with self.assertRaisesRegex(ValueError, "recovered_paths"):
                    runner.main([tmp, "result", *args[1:]])
                built[0]["items"]["item"]["headings"] = ["title"]
                built[0]["items"]["title"] = dict(path=[], headings=[], text="Title")
                runner.main([tmp, "result", *args[1:]])
                replay.assert_called_once()
                self.assertIs(replay.call_args.args[1], built[0])
                replay.reset_mock()
                with self.assertRaisesRegex(ValueError, "structure"):
                    runner.main([tmp, "result", *args[1:], "--native-only"])
                use("native-only")
                with self.assertRaisesRegex(ValueError, "Existing experiment"):
                    runner.main(args + ["--check", "--native-only"])
                use("native-only", repeat_reason="new deployment")
                runner.main(args + ["--check", "--native-only"])
                with self.assertRaisesRegex(ValueError, "Unexpected recovered paths"):
                    runner.main([tmp, "result", *args[1:], "--native-only"])
                build.return_value = self.built()
                build.return_value[0]["tables"] = {}
                with self.assertRaisesRegex(ValueError, "grids"):
                    runner.main([tmp, "result", *args[1:], "--native-only"])
                replay.assert_not_called()
                build.return_value = self.built()
                runner.main([tmp, "result", *args[1:], "--native-only"])
                self.assertTrue(replay.call_args.args[0].native_only)
                self.assertEqual(replay.call_count, 1)
