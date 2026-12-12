#!/usr/bin/env python3
"""Exercise the actual CLI and filesystem with scripted model responses.

The CLI stand-in runs in a separate process for each call. These cases test
veto handling, byte seals, backups and incomplete runs, not editorial quality.
"""

import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from fixture import bundle, install

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/beautiful-prose/scripts/run.py"
ORIGINAL = "The original draft counted samples.\n"
EDIT = "The draft counted samples.\n"
SECRET = "editor-rationale-marker"


def review_reply(case, packet):
    reject = case == "reject" or (case == "remedy" and packet["final"]["paper.md"] != ORIGINAL)
    if case == "missing-coverage":
        packet["hunk_ids"] = {}
    return {
        "verdict": "REJECT" if reject else "APPROVE",
        "inventory": ["The original draft counted samples."],
        "checks": {key: "Same action, actor and evidential scope." for key in packet["hunk_ids"]},
        "objections": ["paper.md: restore the original wording before approval."] if reject else [],
        "pre_existing": [],
    }


def remediation_reply(packet):
    if os.environ["BP_TEST_CASE"] in ("repair-link", "always-ambiguous"):
        if os.environ["BP_TEST_CASE"] == "repair-link" and any(
            "unique excerpt" in issue for issue in packet["objections"]
        ):
            edit = {"old": "[project](https://example.org/)", "new": "https://example.org/"}
        else:
            edit = {"old": "nonexistent passage", "new": "https://example.org/"}
        return {"files": {"paper.md": {"edits": [edit]}}}
    # Simulate an editor which does not resolve a specific objection.
    if os.environ["BP_TEST_CASE"] in ("remedy", "voice"):
        return {"files": {"paper.md": {"edits": [{"old": EDIT.strip(), "new": ORIGINAL.strip()}]}}}
    return {"files": {}}


def fake_codex():
    args = sys.argv[1:]
    prompt = sys.stdin.read()
    role = prompt.split(". Return one JSON", 1)[0].split("You are the ", 1)[1]
    packet = json.loads(prompt.split("\nINPUT PACKET\n", 1)[1])
    case = os.environ["BP_TEST_CASE"]
    trace = Path(os.environ["BP_TEST_TRACE"])
    with trace.open("a") as f:
        print(
            json.dumps({"role": role, "prompt": prompt, "packet": packet, "pid": os.getpid()}),
            file=f,
        )
    if role == "document editor":
        data = {
            "map": SECRET * 12000 if case == "oversized" else SECRET,
            "claims": ["The draft counted samples."],
            "issues": [],
            "observations": [SECRET],
        }
        data["focus"] = "" if case == "no-focus" else ORIGINAL.strip()
    elif role in ("conservative editor", "expressive editor", "explanatory editor"):
        data = {"text": EDIT.strip()}
    elif role == "blind reader":
        desired = ORIGINAL if case == "keep" else EDIT
        data = {
            "choice": next(k for k, v in packet["options"].items() if v == desired.strip()),
            "reason": "More direct.",
        }
    elif role == "voice reviewer":
        reject = case in ("voice", "voice-hold") and packet["final"]["paper.md"] != ORIGINAL
        data = {
            "verdict": "REJECT" if reject else "APPROVE",
            "objections": ["Restore the original."] if reject else [],
        }
    elif role == "reader advisor":
        data = {"observations": ["Advisory only."]}
    elif role == "document architect":
        blocks = [
            block for group in packet["document"].values() for block in group if block["movable"]
        ]
        data = {
            "moves": [
                {
                    "id": blocks[-1]["id"],
                    "anchor": blocks[0]["id"],
                    "position": "before",
                    "reason": SECRET,
                }
            ]
        }
        if case == "bad-move":
            data["moves"][0]["id"] = "not-a-real-paragraph"
    elif role == "document reader":
        data = {"files": {path: {"edits": []} for path in packet["assembled"]}, "changes": []}
    elif role == "section editor":
        edits = (
            [{"old": ORIGINAL.strip(), "new": EDIT.strip()}]
            if ORIGINAL.strip() in packet["chunk"] and not packet.get("reserved") and case != "keep"
            else []
        )
        if edits and case == "invariant":
            edits[0]["new"] = "The draft counted 7 samples."
        if edits and case in ("repair-link", "always-ambiguous", "changed-url"):
            replacement = (
                "https://example.net/"
                if case == "changed-url"
                else "[project](https://example.org/)"
            )
            edits.append({"old": "https://example.org/", "new": replacement})
        data = {"edits": edits, "changes": [SECRET] if edits else []}
    elif "review" in role:
        if case == "truncated":
            Path(args[args.index("-o") + 1]).write_text('{"verdict":')
            return
        if case == "offline":
            sys.exit(12)
        if case == "interrupt":
            time.sleep(120)
        if case == "source-change":
            Path(os.environ["BP_TEST_INPUT"]).write_text("Concurrent author revision.\n")
        data = review_reply(case, packet)
    else:
        data = remediation_reply(packet)
    Path(args[args.index("-o") + 1]).write_text(json.dumps(data))


class Gate(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.home = self.base / "home"
        checkout = self.base / "checkout"
        bundle(checkout)
        install(checkout, self.home)
        self.script = checkout / "skills/beautiful-prose/scripts/run.py"
        self.project = self.base / "source"
        self.project.mkdir()
        self.input = self.project / "paper.md"
        self.input.write_text(ORIGINAL)
        self.output = self.base / "run"
        self.fake_dir = self.base / "bin"
        self.fake_dir.mkdir()
        fake = self.fake_dir / "codex"
        fake.write_text(Path(__file__).read_text())
        shutil.copyfile(ROOT / "tests/fixture.py", self.fake_dir / "fixture.py")
        fake.chmod(0o700)
        self.trace = self.base / "calls.jsonl"

    def env(self, case):
        return dict(
            os.environ,
            HOME=str(self.home),
            PATH=str(self.fake_dir) + os.pathsep + os.environ.get("PATH", ""),
            BP_TEST_CASE=case,
            BP_TEST_TRACE=str(self.trace),
            BP_TEST_INPUT=str(self.input),
        )

    def command(self):
        return [
            sys.executable,
            str(self.script),
            str(self.input),
            "--mode",
            "light",
            "--out",
            str(self.output),
        ]

    def run_case(self, case, *extra_args):
        run = subprocess.run(
            self.command() + list(extra_args),
            env=self.env(case),
            capture_output=True,
            text=True,
            timeout=35,
        )
        self.assertTrue((self.output / "report.json").is_file(), run.stdout + run.stderr)
        return run, json.loads((self.output / "report.json").read_text())

    def calls(self):
        if not self.trace.exists():
            return []
        return [json.loads(line) for line in self.trace.read_text().splitlines()]

    def verify(self):
        return subprocess.run(
            [sys.executable, str(self.script), "--verify", str(self.output)],
            env=self.env("verify"),
            capture_output=True,
            text=True,
            timeout=10,
        )

    def test_backend_missing(self):
        fake = self.fake_dir / "zeroshot"
        fake.write_text("#!/bin/sh\necho wrong-cli\n")
        fake.chmod(0o700)
        run, report = self.run_case("keep", "--backend", "zeroshot")
        self.assertEqual(run.returncode, 2)
        self.assertFalse(self.calls())
        self.assertIn("Zeroshot", str(report["outstanding_issues"]))

    def test_incomplete_graph(self):
        fake = self.fake_dir / "zeroshot"
        fake.write_text("#!/bin/sh\necho zeroshot 17.8.0\n")
        fake.chmod(0o700)
        run, report = self.run_case("keep", "--backend", "zeroshot")
        self.assertEqual(run.returncode, 2)
        self.assertFalse(self.calls())
        self.assertIn("director", str(report["outstanding_issues"]))

    @unittest.skipUnless(shutil.which("zeroshot"), "optional Zeroshot CLI")
    def test_standard_graph(self):
        run, report = self.run_case("remedy", "--backend", "zeroshot")
        self.assertEqual(run.returncode, 0, report["outstanding_issues"])
        self.assertEqual(len(report["graphs"]), 4)
        self.assertEqual(report["graphs"][0]["steps"], ["director", "craft", "final"])

    @unittest.skipUnless(shutil.which("zeroshot"), "optional Zeroshot CLI")
    def test_voice_graph(self):
        run, report = self.run_case("voice", "--backend", "zeroshot", "--topology", "competition")
        self.assertEqual(run.returncode, 0, report["outstanding_issues"])
        rounds = json.loads((self.output / "semantic-verification.json").read_text())["rounds"]
        self.assertEqual([x["voice"]["verdict"] for x in rounds], ["REJECT", "APPROVE"])
        self.assertEqual(report["text_outcome"], "UNCHANGED")
        self.assertEqual(len(set(x["pid"] for x in self.calls())), len(self.calls()))
        for req in self.calls():
            if req["role"] == "blind reader":
                self.assertEqual(set(req["packet"]["options"]), set("ABCD"))
                for marker in (
                    SECRET,
                    "conservative",
                    "expressive",
                    "explanatory",
                    "original",
                    "origins",
                ):
                    self.assertNotIn(
                        marker,
                        json.dumps(req["packet"])
                        if marker != "original"
                        else json.dumps(list(req["packet"])),
                    )
                self.assertNotIn(SECRET, req["prompt"])
            if "reviewer" in req["role"]:
                self.assertNotIn(SECRET, req["prompt"])
                self.assertNotIn("More direct.", req["prompt"])

    @unittest.skipUnless(shutil.which("zeroshot"), "optional Zeroshot CLI")
    def test_original_can_win(self):
        run, report = self.run_case(
            "keep", "--backend", "zeroshot", "--topology", "competition", "--mode", "academic"
        )
        self.assertEqual(run.returncode, 0, report["outstanding_issues"])
        contest = report["contest"]
        self.assertEqual(contest["origins"][contest["choice"]], "original")
        self.assertEqual(report["text_outcome"], "UNCHANGED")
        self.assertEqual(report["plan"]["estimated_calls"], report["metrics"]["call_count"])

    @unittest.skipUnless(shutil.which("zeroshot"), "optional Zeroshot CLI")
    def test_voice_hold(self):
        run, report = self.run_case(
            "voice-hold", "--backend", "zeroshot", "--topology", "competition", "--in-place"
        )
        self.assertEqual(run.returncode, 2, report["outstanding_issues"])
        self.assertEqual(self.input.read_text(), ORIGINAL)
        self.assertFalse((self.output / "manuscript").exists())
        rounds = json.loads((self.output / "semantic-verification.json").read_text())["rounds"]
        self.assertEqual(len(rounds), 4)
        self.assertTrue(
            all(r["verdict"] == "APPROVE" and r["voice"]["verdict"] == "REJECT" for r in rounds)
        )

    @unittest.skipUnless(shutil.which("zeroshot"), "optional Zeroshot CLI")
    def test_no_focus(self):
        run, report = self.run_case(
            "no-focus", "--backend", "zeroshot", "--topology", "competition"
        )
        self.assertEqual(run.returncode, 0, report["outstanding_issues"])
        self.assertIn("skipped", report["contest"])
        self.assertNotIn("blind reader", [r["role"] for r in self.calls()])

    def test_competition_needs_explicit_backend(self):
        run = subprocess.run(
            self.command() + ["--topology", "competition"],
            env=self.env("keep"),
            capture_output=True,
        )
        self.assertEqual(run.returncode, 2)
        self.assertFalse(self.calls())

    def test_link_repair_keeps_other_edits_and_rechecks_final_text(self):
        self.input.write_text(ORIGINAL + "https://example.org/\n")
        run, report = self.run_case("repair-link")
        self.assertEqual(run.returncode, 0, report)
        self.assertEqual(report["text_outcome"], "EDITED")
        expected = EDIT + "https://example.org/\n"
        self.assertEqual((self.output / "manuscript/paper.md").read_text(), expected)
        reviews = [call["packet"] for call in self.calls() if "review" in call["role"]]
        self.assertEqual(len(reviews), 2)
        self.assertEqual(reviews[-1]["final"]["paper.md"], expected)
        self.assertEqual(self.verify().returncode, 0)

    def test_ambiguous_corrections_exhaust_budget_without_rollback_pass(self):
        source = ORIGINAL + "https://example.org/\n"
        self.input.write_text(source)
        run, report = self.run_case("always-ambiguous", "--in-place")
        self.assertEqual(report["status"], "REVIEW_REQUIRED", report)
        self.assertEqual(len([c for c in self.calls() if c["role"] == "remediation editor"]), 3)
        self.assertEqual(self.input.read_text(), source)
        self.assertFalse((self.output / "manuscript").exists())

    def test_changed_bare_url_requires_review(self):
        self.input.write_text(ORIGINAL + "https://example.org/\n")
        run, report = self.run_case("changed-url")
        self.assertEqual(report["status"], "REVIEW_REQUIRED", report)
        self.assertIn("bare URL", str(report["outstanding_issues"]))

    def test_reviewer_unavailable_blocks_publication(self):
        run, report = self.run_case("offline", "--in-place")
        self.assertEqual(report["status"], "REVIEW_REQUIRED", report)
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(self.input.read_text(), ORIGINAL)
        self.assertNotEqual(self.verify().returncode, 0)

    def test_reviewer_sees_original_diff_evidence_only(self):
        ev = self.base / "observations.txt"
        ev.write_text("Primary evidence is the original sample register.")
        run, report = self.run_case("accept", "--evidence", str(ev))
        self.assertEqual(report["status"], "PASS", report)
        self.assertEqual(run.returncode, 0)
        reviewers = [r for r in self.calls() if "review" in r["role"]]
        self.assertEqual(len(reviewers), 1)
        p = reviewers[0]["prompt"]
        for expected in [
            ORIGINAL.strip(),
            EDIT.strip(),
            "-" + ORIGINAL.strip(),
            "+" + EDIT.strip(),
            "original sample register",
        ]:
            self.assertIn(expected, p)
        self.assertNotIn(SECRET, p)
        self.assertEqual(len({r["pid"] for r in self.calls()}), len(self.calls()))
        self.assertEqual(self.input.read_text(), ORIGINAL)
        self.assertEqual((self.output / "manuscript/paper.md").read_text(), EDIT)

    def test_nonapproval_cannot_modify_in_place(self):
        run, report = self.run_case("reject", "--in-place")
        self.assertEqual(report["status"], "REVIEW_REQUIRED", report)
        self.assertEqual(self.input.read_text(), ORIGINAL)
        rejects = [r for r in self.calls() if "review" in r["role"]]
        self.assertEqual(len(rejects), 4)
        for r in rejects:
            self.assertIn(ORIGINAL.strip(), r["prompt"])
            self.assertNotIn(SECRET, r["prompt"])
        self.assertNotEqual(self.verify().returncode, 0)

    def test_incomplete_reviewer_coverage_holds(self):
        run, report = self.run_case("missing-coverage")
        self.assertEqual(report["status"], "REVIEW_REQUIRED", report)
        self.assertFalse((self.output / "manuscript").exists())

    def test_programmatic_discrepancy_blocks_even_approved_edits(self):
        run, report = self.run_case("invariant", "--in-place")
        self.assertEqual(report["status"], "REVIEW_REQUIRED", report)
        self.assertEqual(self.input.read_text(), ORIGINAL)
        record = json.loads((self.output / "semantic-verification.json").read_text())
        self.assertEqual(len(record["rounds"]), 4)
        self.assertTrue(
            all(
                r["verdict"] == "APPROVE" and r["programmatic_discrepancies"]
                for r in record["rounds"]
            )
        )

    def test_repair_is_compared_to_original(self):
        run, report = self.run_case("remedy")
        self.assertEqual(report["text_outcome"], "UNCHANGED")
        self.assertEqual(report["metrics"]["edits"]["restored"], 1)
        self.assertEqual(report["metrics"]["review_vetoes"], 1)
        self.assertEqual(report["status"], "PASS", report)
        reviews = [r for r in self.calls() if "review" in r["role"]]
        self.assertEqual(len(reviews), 2)
        self.assertEqual(reviews[0]["packet"]["original"], reviews[1]["packet"]["original"])
        self.assertEqual(reviews[1]["packet"]["final"], reviews[0]["packet"]["original"])
        self.assertEqual((self.output / "manuscript/paper.md").read_text(), ORIGINAL)

    def test_concurrent_author_change_is_preserved(self):
        run, report = self.run_case("source-change", "--in-place")
        self.assertEqual(report["status"], "REVIEW_REQUIRED", report)
        self.assertEqual(self.input.read_text(), "Concurrent author revision.\n")
        self.assertFalse((self.output / "manuscript").exists())

    def test_in_place_backup_and_hash(self):
        run, report = self.run_case("accept", "--in-place")
        self.assertEqual(report["status"], "PASS", report)
        self.assertEqual(self.input.read_text(), EDIT)
        self.assertEqual((self.output / "backup/paper.md").read_text(), ORIGINAL)
        self.assertEqual(self.verify().returncode, 0)
        self.input.write_text(ORIGINAL)
        self.assertNotEqual(self.verify().returncode, 0)

    def test_published_bytes_cannot_change(self):
        run, report = self.run_case("accept")
        self.assertEqual(report["status"], "PASS", report)
        self.assertEqual(self.verify().returncode, 0)
        edited = self.output / "manuscript/paper.md"
        edited.write_text("New text after approval.\n")
        self.assertNotEqual(self.verify().returncode, 0)
        edited.unlink()
        self.assertNotEqual(self.verify().returncode, 0)

    def test_missing_verification_artifact(self):
        run, report = self.run_case("accept")
        self.assertEqual(report["status"], "PASS", report)
        for name in (
            "changes.diff",
            "semantic-verification.json",
            "report.json",
            "compilation.json",
            "editorial-report.md",
        ):
            artifact = self.output / name
            saved = artifact.read_bytes()
            artifact.unlink()
            with self.subTest(name=name):
                self.assertNotEqual(self.verify().returncode, 0)
            artifact.write_bytes(saved)

    def test_killed_mid_in_place_commit_recovers_both_files(self):
        # Abrupt termination after one durable replacement exercises the journal
        # rather than normal exception cleanup. The input is a disposable fixture.
        import textwrap

        helper = textwrap.dedent("""
            import os, sys
            from pathlib import Path
            sys.path.insert(0,sys.argv[1])
            import project
            root,out=map(Path,sys.argv[2:])
            candidate=out/'manuscript'
            candidate.mkdir(parents=True)
            for name in ('a.md','b.md'):
                (root/name).write_text('Before '+name)
                (candidate/name).write_text('After '+name)
            keys=('a.md','b.md')
            initial={k:project.digest(root/k) for k in keys}
            approved={k:project.digest(candidate/k) for k in keys}
            write=project.atomic
            def stop_after_first(path,*args):
                write(path,*args)
                if path == root/'a.md': os._exit(73)
            project.atomic=stop_after_first
            project.install_in_place(root,out,initial,approved)
        """)
        trial = subprocess.run(
            [sys.executable, "-c", helper, str(SCRIPT.parent), str(self.project), str(self.output)]
        )
        self.assertEqual(trial.returncode, 73)
        self.assertEqual((self.project / "a.md").read_text(), "After a.md")
        self.assertEqual((self.project / "b.md").read_text(), "Before b.md")
        self.assertTrue((self.output / "in-place-journal.json").is_file())
        repair = subprocess.run(
            [sys.executable, str(self.script), "--recover", str(self.output)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(repair.returncode, 0, repair.stderr)
        for name in ("a.md", "b.md"):
            self.assertEqual((self.project / name).read_text(), "Before " + name)
        self.assertFalse((self.output / "in-place-journal.json").exists())

    def test_move_over_chunk_boundary_with_full_review(self):
        text = (
            "# Opening\n\nAnchor.\n\n"
            + "\n\n".join(f"Observation {i}." + ("x" * 160) for i in range(230))
            + "\n\n# Tail\n\nPrerequisite.\n"
        )
        self.input.write_text(text)
        run, report = self.run_case("accept", "--mode", "academic")
        self.assertEqual(run.returncode, 0, report["outstanding_issues"])
        self.assertGreater(report["plan"]["chunks"], 2)
        self.assertEqual(len(report["document"]["moves"]), 1)
        trace = self.calls()
        reader = next(item for item in trace if item["role"] == "document reader")
        final = trace[-1]["packet"]
        self.assertEqual(reader["packet"]["assembled"], final["final"])
        self.assertEqual(final["original"]["paper.md"], text)
        self.assertTrue(
            final["final"]["paper.md"].startswith("# Opening\n\nPrerequisite.\n\nAnchor.")
        )
        self.assertIn("+Prerequisite.", final["complete_diff"])
        self.assertNotIn(SECRET, trace[-1]["prompt"])
        for request in trace:
            if request["role"] == "section editor":
                self.assertNotIn("original_manuscript", request["packet"])
                self.assertNotIn("revision_at_start_of_pass", request["packet"])
        self.assertEqual(self.verify().returncode, 0)

    def test_cross_file_move_is_verified(self):
        self.input.write_text("# Start\n\nFirst.\n")
        other = self.project / "end.md"
        other.write_text("# Results\n\nSecond.\n\nEarlier.\n")
        run, report = self.run_case(
            "accept", "--project-root", str(self.project), "--include", "end.md", "--mode", "essay"
        )
        self.assertEqual(run.returncode, 0, report["outstanding_issues"])
        output = self.output / "manuscript"
        self.assertEqual((output / "paper.md").read_text(), "# Start\n\nEarlier.\n\nFirst.\n")
        self.assertEqual((output / "end.md").read_text(), "# Results\n\nSecond.\n")
        self.assertEqual(self.verify().returncode, 0)

    def test_unknown_move_holds(self):
        source = "# A\n\nIntro.\n\n# B\n\nEnd."
        self.input.write_text(source)
        run, report = self.run_case("bad-move", "--mode", "full", "--in-place")
        self.assertEqual(run.returncode, 2)
        self.assertEqual(source, self.input.read_text())
        self.assertIn("movement plan", report["outstanding_issues"][0])

    def test_over_budget_never_calls_worker(self):
        self.input.write_text("A long manuscript.\n\n" * 5000)
        run, report = self.run_case("accept", "--reviewer-context-window", "32768")
        self.assertEqual(run.returncode, 2)
        self.assertLess(report["plan"]["context"]["estimated_review_headroom"], 0)
        self.assertEqual(self.calls(), [])
        self.assertFalse((self.output / "manuscript").exists())

    def test_actual_packet_rechecked_when_map_exceeds_plan(self):
        run, report = self.run_case("oversized", "--context-window", "65000")
        self.assertEqual(run.returncode, 2)
        self.assertTrue(report["plan"]["context"]["fits_estimate"])
        self.assertEqual(len(self.calls()), 1)
        self.assertEqual(report["metrics"]["call_count"], 1)
        self.assertEqual(report["metrics"]["calls"][-1]["status"], "blocked")

    def test_light_and_audit_have_no_moves(self):
        self.input.write_text("# A\n\nIntro.\n\n# B\n\nEnd.")
        for mode in ("light", "audit"):
            self.output = self.base / mode
            run, report = self.run_case("accept", "--mode", mode)
            self.assertEqual(run.returncode, 0, report)
            self.assertFalse(report["plan"]["movement_pass"])
            self.assertEqual(report["document"]["moves"], [])
        self.assertFalse(any(c["role"] == "document architect" for c in self.calls()))

    def test_tilde_input_and_output(self):
        path = self.home / "text.MD"
        path.write_text(ORIGINAL)
        run = subprocess.run(
            [
                sys.executable,
                self.script,
                "~/text.MD",
                "--in-place",
                "--out",
                "~/out",
                "--mode",
                "light",
            ],
            env=self.env("accept"),
            capture_output=True,
            text=True,
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(path.read_text(), EDIT)
        self.assertEqual((self.home / "out/backup/text.MD").read_text(), ORIGINAL)

    def test_plan_never_calls_models_or_writes_outputs(self):
        rates = self.base / "rates.json"
        rates.write_text('{"tiny":{"input":1,"output":2}}')
        trial = subprocess.run(
            self.command() + ["--dry-run", "--rates", str(rates), "--model", "tiny"],
            env=self.env("accept"),
            capture_output=True,
            text=True,
            check=True,
        )
        plan = json.loads(trial.stdout)
        self.assertEqual(plan["status"], "READY")
        self.assertGreater(plan["estimated_cost_usd"], 0)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.calls(), [])
        run, report = self.run_case("accept")
        metrics = report["metrics"]
        self.assertEqual(metrics["call_count"], plan["estimated_calls"])
        self.assertEqual(metrics["call_count"], len(self.calls()))
        self.assertEqual(metrics["edits"]["applied"], 1)
        self.assertIsNone(metrics["totals"]["input_tokens"])
        self.assertNotIn(SECRET, json.dumps(metrics))
        self.assertEqual(metrics["phases"]["independent review"]["calls"], 1)

    def test_failing_dry_run_is_machine_readable(self):
        self.input = self.project / "missing.tex"
        self.input.write_text("A fragment.")
        trial = subprocess.run(
            self.command() + ["--dry-run"], env=self.env("accept"), capture_output=True, text=True
        )
        self.assertEqual(trial.returncode, 2)
        self.assertEqual(json.loads(trial.stdout)["build_status"], "REVIEW_REQUIRED")
        self.assertEqual(self.calls(), [])
        self.assertFalse(self.output.exists())

    def test_missing_tex_before_inference(self):
        self.input = self.project / "paper.TEX"
        self.input.write_text("% !TEX program = imaginarytex\n" + r"\documentclass{article}")
        run, report = self.run_case("accept")
        self.assertEqual(run.returncode, 2, report)
        self.assertEqual(self.calls(), [])
        self.assertIn("imaginarytex", str(report["outstanding_issues"]))

    def test_truncated_review_and_timeout(self):
        for case in ["truncated", "interrupt"]:
            with self.subTest(case=case):
                self.output = self.base / case
                run, report = self.run_case(case, "--timeout", "1", "--in-place")
                self.assertEqual(run.returncode, 2, report)
                self.assertEqual(self.input.read_text(), ORIGINAL)
                self.assertFalse((self.output / "manuscript").exists())

    def test_competing_in_place_writer(self):
        import fcntl

        fd = os.open(self.project, os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            run = subprocess.run(
                self.command() + ["--in-place"],
                env=self.env("accept"),
                capture_output=True,
                timeout=10,
            )
            self.assertNotEqual(run.returncode, 0)
            self.assertFalse(self.output.exists())
            self.assertEqual(self.input.read_text(), ORIGINAL)
        finally:
            os.close(fd)

    @unittest.skipUnless(shutil.which("zeroshot"), "optional Zeroshot CLI")
    def test_interrupt_parallel_review(self):
        self.interrupt_review(["--backend", "zeroshot", "--topology", "competition"])

    def test_interruption_preserves_original(self):
        self.interrupt_review([])

    def interrupt_review(self, options):
        with subprocess.Popen(
            self.command() + ["--in-place"] + options,
            env=self.env("interrupt"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        ) as p:
            try:
                end = time.monotonic() + 15
                while time.monotonic() < end:
                    if any("review" in r["role"] for r in self.calls()):
                        break
                    if p.poll() is not None:
                        self.fail("Runner exited before reviewer: " + str(p.communicate()))
                    time.sleep(0.05)
                else:
                    self.fail("Reviewer was not reached")
                p.send_signal(signal.SIGINT)
                p.communicate(timeout=10)
                self.assertNotEqual(p.returncode, 0)
            finally:
                if p.poll() is None:
                    p.kill()
                    p.wait()
        self.assertEqual(self.input.read_text(), ORIGINAL)
        self.assertNotEqual(self.verify().returncode, 0)


if __name__ == "__main__":
    if Path(sys.argv[0]).name == "codex":
        fake_codex()
    else:
        unittest.main()
