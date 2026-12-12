"""Real Zeroshot control flow with offline typed responses. No provider credentials needed."""

import json
from pathlib import Path
import shutil
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/beautiful-prose/scripts"))
from run import Metrics, VERDICT, WorkerError, native, quality_approved  # noqa: E402
from native_checks import transform  # noqa: E402

OLD = "We measured a delay."
NEW = "We measured one delay."


def scripted(name, p, case):
    if name == "director":
        return dict(
            argument="PRIVATE",
            claims=["delay"],
            issues=[],
            observations=[],
            focus="" if case == "skip" else OLD,
        )
    if name in ("structure", "craft", "final"):
        edits = (
            [dict(path="test.md", old=OLD, new=NEW)]
            if name == "final" and case in ("science", "hold", "partial")
            else []
        )
        return dict(patch=edits)
    if name == "repair":
        if case.startswith("reader"):
            assert "preferred the original" in p["feedback"][0]
        else:
            assert p["feedback"] == ["Restore the source"]
        return dict(
            patch=[]
            if case in ("hold", "reader-hold")
            else [dict(path="test.md", old=NEW, new=OLD)]
        )
    if name == "distill":
        return {"brief": "Observed delay"}
    if name == "radical":
        assert set(p) == {"brief", "sample", "mode"} and OLD not in json.dumps(p)
        return {"radical": "A delay was measured."}
    if name in native.STYLES or name == "narrative":
        return {name: NEW}
    if name == "selector":
        assert set(p) == {"context", "options", "sample", "mode"}
        if case == "radical":
            assert (
                len(p["options"]) == 6
                and OLD in p["options"]
                and "A delay was measured." in p["options"]
            )
            return dict(choice="F", reason="sixth option")
        return dict(
            choice="ABCD"[p["options"].index(OLD if case == "keep" else NEW)],
            reason="private selection",
        )
    if name == "reader":
        assert set(p) == {"left", "right", "mode"}
        preference = "TIE"
        if case.startswith("reader") and p["left"] != p["right"]:
            preference = "LEFT" if p["left"][0]["text"] == OLD else "RIGHT"
        if case == "bad-reader":
            preference = "MAYBE"
        return dict(preference=preference, advice=["Reader note"])
    if name == "voice":
        reject = case == "voice" and p["current"] != p["original"]
        output = dict(voice_objections=["Restore the source"] if reject else [])
    elif name == "fidelity":
        assert set(p) == {"original", "current", "complete_diff", "evidence", "hunk_ids"}
        assert p["original"][0]["text"] == OLD and p["evidence"][0]["text"] == "source"
        reject = case in ("science", "hold") and p["current"] != p["original"]
        output = dict(
            inventory=["delay"],
            checks=[]
            if case == "partial"
            else [dict(id=k, comparison="tested") for k in p["hunk_ids"]],
            objections=["Restore the source"] if reject else [],
            pre_existing=[],
        )
    else:
        raise ValueError(name)
    return dict(
        output=output, signals=dict(verdict="rejected" if reject else "accepted"), diagnostic={}
    )


class Native(unittest.TestCase):
    def spec(self, case, competition=True, mode="academic"):
        args = SimpleNamespace(
            ambition=case if case in ("radical", "bold", "restrained") else "balanced",
            engine="codex",
            reviewer_engine="claude",
            model="test",
            metrics=Metrics(),
            timeout=20,
            node_models={},
            topology="competition" if competition else "standard",
        )
        orig = {"test.md": OLD}
        with patch.object(native, "technique", return_value="test"):
            spec = native.prepare(args, mode, VERDICT, "test", orig, orig, {"e": "source"}, "", {})
        return spec

    def test_ambition_does_not_change_fidelity(self):
        baseline = None
        for level, count in (("balanced", 3), ("restrained", 3), ("bold", 4), ("radical", 5)):
            graph, runtime, _ = self.spec(level)
            nodes = runtime["nodes"]
            self.assertEqual(len(set(nodes) & {*native.STYLES, "narrative", "radical"}), count)
            loop = next(n for n in graph["root"]["children"] if n["kind"] == "loop")
            gates = next(n for n in loop["body"]["children"] if n["kind"] == "par")["branches"]
            if baseline is None:
                baseline = gates
            self.assertEqual(baseline, gates)
            self.assertEqual(loop["maxIterations"], 4)

    def test_radical_graph(self):
        nodes, rounds = self.run_graph("radical")
        self.assertIn("distill", nodes)
        self.assertIn("radical", nodes)
        self.assertEqual(rounds[-1]["verdict"], "APPROVE")

    def test_native_bindings(self):
        graph, runtime, _ = self.spec("keep")
        for name in (
            "director",
            "structure",
            *native.STYLES,
            "selector",
            "craft",
            "final",
            "repair",
            "voice",
            "reader",
            "fidelity",
        ):
            agent = runtime["nodes"][name]
            self.assertEqual(agent["kind"], "agent")
            self.assertEqual(agent["sessionScope"], "execution")
        self.assertEqual(runtime["nodes"]["voice"]["lane"]["harness"], "claude")
        self.assertEqual(runtime["nodes"]["selector"]["lane"]["harness"], "codex")
        loop = next(n for n in graph["root"]["children"] if n["kind"] == "loop")
        self.assertEqual(loop["maxIterations"], 4)
        checks = next(n for n in loop["body"]["children"] if n["kind"] == "par")
        self.assertEqual(
            {n["name"] for n in checks["branches"] if n["kind"] == "verifier"},
            {"voice", "integrity", "fidelity"},
        )
        self.assertEqual(
            set(checks["branches"][0]["input"]["fields"]),
            {"original", "current", "evidence", "complete_diff", "hunk_ids"},
        )

    def test_interruption_stops_native_controller(self):
        spec = self.spec("keep")

        def stream():
            yield b'{"runId":"test-receipt"}'
            raise KeyboardInterrupt

        with (
            patch.object(native.subprocess, "Popen") as start,
            patch.object(native.subprocess, "run") as stop,
        ):
            proc = start.return_value
            proc.poll.return_value = None
            proc.stdout.__iter__.side_effect = stream
            with self.assertRaises(KeyboardInterrupt):
                native.execute(spec, {}, {"rounds": []})
            self.assertEqual(stop.call_args.args[0], ["zeroshot", "force-stop", "test-receipt"])
            proc.kill.assert_called_once()

    def test_coverage_fails_closed(self):
        with self.assertRaises(ValueError):
            transform(
                "record",
                dict(
                    original=[dict(path="x", text=OLD)],
                    current=[dict(path="x", text=NEW)],
                    inventory=["delay"],
                    checks=[],
                    journal="",
                ),
            )

    def run_graph(self, case, competition=True, mode="academic"):
        if not shutil.which("zeroshot"):
            self.skipTest("optional Zeroshot CLI")
        spec = self.spec(case, competition, mode)

        def strip_prompts(value):
            if isinstance(value, dict):
                value.pop("instructions", None)
                for child in value.values():
                    strip_prompts(child)
            elif isinstance(value, list):
                for child in value:
                    strip_prompts(child)

        strip_prompts(spec[0])
        for k, binding in list(spec[1]["nodes"].items()):
            if binding["kind"] == "agent":
                spec[1]["nodes"][k] = dict(
                    kind="script", command=[sys.executable, str(Path(__file__).resolve()), k, case]
                )
        report = {}
        sem = {"rounds": []}
        with tempfile.TemporaryDirectory() as home, patch.dict("os.environ", HOME=home):
            if case in ("partial", "hold", "reader-hold", "bad-reader"):
                with self.assertRaises(WorkerError):
                    native.execute(spec, report, sem)
            else:
                native.execute(spec, report, sem)
        return report["graphs"][0]["nodes"], sem["rounds"]

    def test_reader_repair(self):
        nodes, rounds = self.run_graph("reader")
        self.assertEqual(nodes.count("repair"), 1)
        self.assertEqual([x["quality"]["preferred"] for x in rounds], ["original", "tie"])
        self.assertTrue(all(x["verdict"] == "APPROVE" for x in rounds))
        self.assertFalse(quality_approved(rounds[0]))
        self.assertTrue(quality_approved(rounds[-1]))

    def test_reader_exhaustion(self):
        nodes, rounds = self.run_graph("reader-hold")
        self.assertEqual(nodes.count("repair"), 3)
        self.assertEqual(len(rounds), 4)
        self.assertTrue(all(x["quality"]["verdict"] == "REJECT" for x in rounds))

    def test_invalid_vote_stops_graph(self):
        nodes, rounds = self.run_graph("bad-reader")
        self.assertIn("quality", nodes)
        self.assertFalse(rounds)

    def test_quality_orientation(self):
        for slot in ("LEFT", "RIGHT"):
            for vote in ("LEFT", "RIGHT", "TIE"):
                r = transform(
                    "quality",
                    dict(preference=vote, candidate_slot=slot, advice=["Specific observation"]),
                )
                self.assertEqual(r["signals"]["verdict"] == "accepted", vote in (slot, "TIE"))
        self.assertFalse(quality_approved({}))
        self.assertFalse(
            quality_approved(
                dict(
                    reader=["text"],
                    quality=dict(
                        candidate_slot="LEFT",
                        vote="RIGHT",
                        preferred="candidate",
                        verdict="APPROVE",
                    ),
                )
            )
        )
        with self.assertRaises(ValueError):
            transform("quality", dict(preference="TIE", candidate_slot="LEFT", advice=[]))

    def test_scientific_repair(self):
        nodes, rounds = self.run_graph("science", False)
        self.assertEqual([x["verdict"] for x in rounds], ["REJECT", "APPROVE"])
        self.assertEqual(nodes.count("repair"), 1)
        self.assertEqual(nodes.count("final"), 1)

    def test_voice_repair(self):
        _, rounds = self.run_graph("voice")
        self.assertEqual([x["voice"]["verdict"] for x in rounds], ["REJECT", "APPROVE"])

    def test_exhausted(self):
        nodes, rounds = self.run_graph("hold", False)
        self.assertEqual(len(rounds), 4)
        self.assertEqual(nodes.count("repair"), 3)

    def test_skip(self):
        nodes, _ = self.run_graph("skip")
        self.assertNotIn("selector", nodes)

    def test_blind_original(self):
        nodes, rounds = self.run_graph("keep")
        self.assertIn("selector", nodes)
        self.assertFalse(rounds[0]["checks"])

    def test_partial(self):
        _, rounds = self.run_graph("partial", False)
        self.assertFalse(rounds)

    def test_audit(self):
        nodes, _ = self.run_graph("audit", False, "audit")
        self.assertNotIn("final", nodes)


if __name__ == "__main__":
    print(json.dumps(scripted(sys.argv[1], json.load(sys.stdin), sys.argv[2])))
