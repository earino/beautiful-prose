#!/usr/bin/env python3
"""Edit manuscript copies and publish only independently approved bytes."""

import argparse
import orchestration as native
from ambition import LEVELS, labels
from native_checks import unpack, sha
from collections import Counter
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import sys
import subprocess
import tempfile
from time import monotonic
from document import Document, DocumentError
from metrics import Metrics, VERSION, load_rates
from plan import workload
from uuid import uuid4

from integrity import check_invariants, compile_project
from project import (
    copy_project,
    difference,
    digest,
    dump,
    editable,
    hash_tree,
    install_in_place,
    project_files,
    read,
    recover,
    seal,
)
from workers import SKILL, WorkerError, apply_edits, call, editorial, strings

ROOT = SKILL.parents[1]
VERDICT = """You have sole veto over scientific fidelity. Independently reconstruct the claims of
the original before examining the final draft. Inspect every material change and unchanged
scientific errors separately. Judge meaning and implications, evidential strength, statistical
interpretation, causality, quantifiers, scope, uncertainty, missing assumptions, methodology,
math, units, attribution and citation support. Inspect evidence where supplied. Distinguish
a method actually used from a method merely defined, proposed or available. If an edit turns a
report of a completed procedure into a description of a formula, veto it unless the final text
elsewhere still explicitly reports that use. Distinguish correctness of the original from
preservation of meaning. A faithful edit may keep a pre-existing
error. Report such errors separately. An uncertain material equivalence is an objection.
Do not score style, improve prose, assume unreported evidence, or see an editor assessment.
Return JSON with verdict APPROVE or REJECT; inventory (array of claim strings reconstructed
from the original); checks (object keyed by EVERY supplied hunk ID, each value a concrete
description of its semantic comparison); objections (array of specific objections, with locations,
empty for approval); pre_existing (array of separate scientific concerns).
Approval means all material changes preserve fidelity; when uncertain reject. Do not rubber stamp."""


def review_model(args):
    if args.reviewer_model:
        return args.reviewer_model
    if not args.reviewer_engine or args.reviewer_engine == args.engine:
        return args.model
    return None


def review(args, original, current, evidence, patch, hunks):
    result = call(
        args.reviewer_engine or args.engine,
        "independent scientific fidelity reviewer",
        VERDICT,
        dict(
            original=original,
            final=current,
            complete_diff=patch,
            hunk_ids=hunks,
            experimental_evidence=evidence,
        ),
        args.timeout,
        review_model(args),
        metrics=getattr(args, "metrics", None),
        phase="independent review",
    )
    if result.get("verdict") not in ("APPROVE", "REJECT"):
        raise WorkerError("Invalid independent verdict")
    for key in ("inventory", "objections", "pre_existing"):
        strings(result.get(key), key)
    checks = result.get("checks")
    if (
        not result["inventory"]
        or not isinstance(checks, dict)
        or set(checks) != set(hunks)
        or any(not isinstance(v, str) or not v.strip() for v in checks.values())
    ):
        raise WorkerError("Incomplete independent claim or change coverage")
    if (result["verdict"] == "APPROVE") != (not result["objections"]):
        raise WorkerError("Independent verdict inconsistent with objections")
    return result


def revise(args, original, current, objections):
    result = call(
        args.engine,
        "remediation editor",
        "Resolve only these objections against the ORIGINAL. Prefer restoring the affected "
        "original wording when uncertain. Keep strong existing prose and notation. Return "
        "JSON with files mapping changed file paths to objects containing edits, each an "
        "exact unique old text from candidate and new replacement. Preserve unrelated edits. "
        "Keep URLs in their original format. No files outside the manuscript.",
        dict(original=original, candidate=current, objections=objections),
        args.timeout,
        args.model,
        metrics=args.metrics,
        phase="remediation",
    )
    files = result.get("files")
    if not isinstance(files, dict) or not files.keys() <= current.keys():
        raise WorkerError("Invalid remediation file list")
    revised = current.copy()
    before = args.metrics.edits.copy()
    for path, operations in files.items():
        try:
            revised[path] = apply_edits(current[path], operations, args.metrics, original[path])
        except WorkerError as exc:
            ops = sum(
                len(item["edits"])
                for item in files.values()
                if isinstance(item, dict) and isinstance(item.get("edits"), list)
            )
            args.metrics.edits = before
            args.metrics.edits.update(proposed=ops, rejected=ops)
            # Discard this batch atomically. The next round starts from the same candidate.
            return current, f"{path}: {exc}. Use a longer, unique excerpt from candidate."
    return revised, None


def load_evidence(paths, snapshot):
    result = {}
    for p in paths:
        p = p.resolve(strict=True)
        if not p.is_file():
            raise ValueError("Provide individual UTF-8 evidence files")
        result[str(p)] = read(p)
    for p in sorted(snapshot.rglob("*")):
        if p.is_file() and (
            p.suffix.lower() == ".bib"
            or (
                p.suffix.lower() in (".csv", ".tsv", ".json", ".md", ".txt")
                and any(
                    s.lower() in ("results", "evidence", "data")
                    for s in p.relative_to(snapshot).parts[:-1]
                )
            )
        ):
            result[p.relative_to(snapshot).as_posix()] = read(p)
    return result


def render(out, report, semantic, compilation):
    dump(out / "semantic-verification.json", semantic)
    dump(out / "compilation.json", compilation)
    lines = [
        f"# Editorial report — {report['status']}",
        "",
        f"Mode: {report['editorial_mode']}",
        f"Editorial ambition: {report['ambition']}",
        f"Text compared with original: {report.get('text_outcome', 'UNVERIFIED')}",
        f"Independent reviews: {len(semantic['rounds'])}",
        f"Compilation: {compilation['status']}",
    ]
    for title, key in [
        ("Editorial observations", "observations"),
        ("Material changes", "material_structural_changes"),
        ("Scientific concerns already in the source", "potential_scientific_issues"),
        ("Outstanding issues", "outstanding_issues"),
    ]:
        lines += ["", "## " + title, ""] + ["- " + s for s in report[key] or ["None recorded."]]
    if "contest" in report:
        contest = report["contest"]
        lines += ["", "## Blind reading", ""]
        if "skipped" in contest:
            lines.append(contest["skipped"])
        else:
            key = contest["choice"]
            lines.append(
                f"Selected {key} ({contest['origins'][key]}) before the final pass. {contest['reason']}"
            )
        if semantic["rounds"]:
            last = semantic["rounds"][-1]
            lines += [
                "",
                "Voice review — " + last["voice"]["verdict"],
                "",
                "## Blind reader comparison",
                "",
            ]
            if "quality" in last:
                vote = last["quality"]
                lines.append(
                    f"Candidate on the {vote['candidate_slot'].lower()}. Reader preference — {vote['preferred']}."
                )
            lines.extend("- " + item for item in last["reader"] or ["None recorded."])
    if "metrics" in report:
        metrics = report["metrics"]
        lines.extend(
            [
                "",
                "## Run measurements",
                "",
                f"Worker calls: {metrics['call_count']}",
                f"Wall time: {metrics['wall_seconds']} seconds",
            ]
        )
        for phase, values in metrics["phases"].items():
            lines.append(f"- {phase}: {values['calls']} calls, {values['seconds']} seconds")
        for key, value in metrics["totals"].items():
            lines.append(f"- {key}: {value if value is not None else 'unavailable'}")
        lines.extend(f"- {key} edits: {value}" for key, value in metrics["edits"].items())
    (out / "editorial-report.md").write_text("\n".join(lines) + "\n")
    report["artifact_sha256"] = {
        name: digest(out / name)
        for name in (
            "editorial-report.md",
            "changes.diff",
            "semantic-verification.json",
            "compilation.json",
        )
    }
    dump(out / "report.json", report)


def quality_approved(record):
    q = record.get("quality", {})
    slot = q.get("candidate_slot")
    return (
        q.get("verdict") == "APPROVE"
        and slot in ("LEFT", "RIGHT")
        and bool(record.get("reader"))
        and (q.get("preferred"), q.get("vote")) in {("tie", "TIE"), ("candidate", slot)}
    )


def verify(out):
    report = json.loads(read(out / "report.json"))
    sem = json.loads(read(out / "semantic-verification.json"))
    if report["status"] != "PASS" or not sem["rounds"]:
        raise ValueError("No final approval")
    for name in (
        "editorial-report.md",
        "semantic-verification.json",
        "compilation.json",
        "changes.diff",
    ):
        if digest(out / name) != report["artifact_sha256"][name]:
            raise ValueError(f"Missing or modified artifact: {name}")
    comp = json.loads(read(out / "compilation.json"))
    if (
        sem["status"] != "PASS"
        or comp["status"] not in ("PASS", "NOT_APPLICABLE")
        or comp["status"] != report["compilation_status"]
    ):
        raise ValueError("Incomplete verification or compilation")
    last = sem["rounds"][-1]
    if report["backend"].get("quality_gate") and not quality_approved(last):
        raise ValueError("Missing or invalid blind reader approval")
    if report["backend"].get("topology") == "competition" and last.get("voice") != {
        "verdict": "APPROVE",
        "objections": [],
    }:
        raise ValueError("Missing voice approval")
    if (
        last.get("verdict") != "APPROVE"
        or last["objections"]
        or last["programmatic_discrepancies"]
        or (out / "in-place-journal.json").exists()
    ):
        raise ValueError("Approval absent or transaction incomplete")
    if (
        report.get("compiled_pdf_sha256")
        and digest(out / "compiled.pdf") != report["compiled_pdf_sha256"]
    ):
        raise ValueError("Compiled PDF differs from verified build")
    approved = hash_tree(out / "manuscript")
    if seal(approved) != last["candidate_sha256"] or approved != report["approved_files"]:
        raise ValueError("Edited project differs from approved content")
    if (
        last["original_sha256"] != seal(report["original_files"])
        or last["original_sha256"] != sem["original_sha256"]
        or digest(out / "changes.diff") != last["diff_sha256"]
    ):
        raise ValueError("Original or diff record mismatch")
    if report.get("whole_project") and project_files(Path(report["project_root"])) != set(
        report["original_files"]
    ):
        raise ValueError("Source project membership has changed since review")
    if not report.get("in_place"):
        for k, want in report["original_files"].items():
            if digest(Path(report["project_root"]) / k) != want:
                raise ValueError(f"Original has changed since review: {k}")
    if report.get("in_place"):
        for k, v in approved.items():
            if digest(Path(report["project_root"]) / k) != v:
                raise ValueError(f"In-place project changed: {k}")
    return True


def accept_native(args, report, sem, result, current, hunks, initial, hashes, patchfile, original):
    mode = report["editorial_mode"]
    contest = args.topology == "competition"
    rounds = sem["rounds"]
    if not 1 <= len(rounds) <= 4:
        raise WorkerError("Invalid native review count")
    for record in rounds:
        record["original_sha256"] = seal(initial)
    last = rounds[-1]
    if (
        last["verdict"] != "APPROVE"
        or last["objections"]
        or not last["inventory"]
        or set(last["checks"]) != set(hunks)
        or last["programmatic_discrepancies"]
        or last["candidate_sha256"] != seal({k: sha(v) for k, v in current.items()})
        or last["diff_sha256"] != digest(patchfile)
        or check_invariants(original, current)
        or (contest and not quality_approved(last))
        or (contest and last.get("voice") != {"verdict": "APPROVE", "objections": []})
    ):
        raise WorkerError("Native decision did not cover these exact bytes")
    last["reviewed_text_sha256"] = last["candidate_sha256"]
    last["candidate_sha256"] = seal(hashes)
    report["observations"] = result["observations"]
    report["potential_scientific_issues"] = list(
        dict.fromkeys(result["issues"] + last["pre_existing"])
    )
    report["semantic_preservation_checks"] = list(last["checks"].values())
    report["material_structural_changes"] = [
        f"Revised {k}. See changes.diff." for k in current if current[k] != original[k]
    ]
    report["passes_completed"] = [i for i in range(10) if mode != "light" or i not in (1, 2, 3)]
    report["passes_skipped"] = (
        [dict(reason="Light mode preserves structure", **{"pass": i}) for i in range(1, 4)]
        if mode == "light"
        else []
    )
    if contest:
        report["contest"] = (
            dict(
                options=dict(zip(labels(len(result["options"])), result["options"])),
                origins=dict(zip(labels(len(result["options"])), result["origins"])),
                choice=result["choice"],
                reason=result["reason"],
            )
            if result["choice"]
            else dict(skipped="No unique eligible paragraph")
        )


def native_metrics(report):
    trace = report["graphs"][0]
    metrics = report["metrics"]
    usage = trace["usage"]
    metrics["call_count"] = sum(k in report["backend"]["agents"] for k in trace["nodes"])
    metrics["edits"] = {}
    metrics["totals"] = dict(
        input_tokens=usage.get("inputTokens"),
        output_tokens=usage.get("outputTokens"),
        cached_input_tokens=usage.get("cacheReadInputTokens"),
        cache_write_tokens=usage.get("cacheCreationInputTokens"),
        cost_usd=None,
    )
    metrics["source"] = "Zeroshot observed agent executions and native usage"


def execute(args):
    args.metrics = Metrics(
        load_rates(args.rates),
        args.context_window,
        args.reviewer_context_window,
        args.context_reserve,
    )
    input_path = args.input.expanduser().resolve(strict=True)
    root = (args.project_root or input_path.parent).expanduser().resolve(strict=True)
    entry = input_path.relative_to(root).as_posix()
    whole = bool(args.project_root or input_path.suffix.lower() == ".tex")
    if not input_path.is_file() or input_path.suffix.lower() not in (
        ".txt",
        ".md",
        ".tex",
    ):
        raise ValueError("Expected Markdown, text or LaTeX entry")
    out = (
        args.out
        or (root.parent if whole else root) / (input_path.stem + "-editorial-" + uuid4().hex[:8])
    ).absolute()
    out = out.resolve()
    if whole and out.is_relative_to(root):
        raise ValueError("Choose an output outside the project root")
    if out.exists():
        raise ValueError("Output already exists; choose a fresh directory")
    if args.in_place and args.mode == "audit":
        raise ValueError("Audit and in-place conflict")
    if not args.dry_run:
        out.mkdir(parents=True, mode=0o700)
    mode = args.mode or (
        "academic"
        if input_path.suffix.lower() == ".tex"
        or re.search(
            r"(?i)\b(abstract|methods|results|research|study|hypothesis|experiment)\b",
            read(input_path),
        )
        else "full"
    )
    report = dict(
        version=VERSION,
        status="FAIL",
        input=str(input_path),
        output=str(out),
        project_root=str(root),
        editorial_mode=mode,
        ambition=args.ambition,
        in_place=args.in_place,
        whole_project=whole,
        passes_completed=[],
        passes_skipped=[],
        material_structural_changes=[],
        potential_scientific_issues=[],
        observations=[],
        semantic_preservation_checks=[],
        compilation_status="NOT_RUN",
        outstanding_issues=[],
        backend={
            "scheduler": args.backend,
            "topology": args.topology,
            "quality_gate": args.topology == "competition",
            "editor": args.engine,
            "editor_model": args.model or "CLI default",
            "reviewer": args.reviewer_engine or args.engine,
            "reviewer_model": review_model(args) or "CLI default",
        },
        implementation_sha256=seal(
            {p.name: digest(p) for p in (SKILL / "scripts").glob("*.py")}
            | {"editorial.md": digest(SKILL / "references/editorial.md")}
        ),
        upstream_versions={},
        original_files={},
        approved_files={},
    )
    sem = dict(status="REVIEW_REQUIRED", rounds=[])
    comp = dict(status="NOT_RUN")
    patchfile = out / "changes.diff"
    if not args.dry_run:
        patchfile.touch()
        render(out, report, sem, comp)
    try:
        if args.backend == "zeroshot":
            report["backend"]["version"] = native.version()
        lock = json.loads(read(ROOT / "upstream-lock.json"))
        for skill in lock["skills"]:
            directory = Path.home() / ".agents/skills" / skill["name"]
            if not (directory / "SKILL.md").is_file():
                raise ValueError("Missing skill " + skill["name"])
            for name, expected in skill["installed_files"]["skills"].items():
                if digest(directory / name) != expected:
                    raise ValueError(
                        "Upstream resource differs from recorded revision: " + str(directory / name)
                    )
            report["upstream_versions"][skill["name"]] = skill["commit"]
        with tempfile.TemporaryDirectory(
            prefix=".staging-", dir=None if args.dry_run else out
        ) as stage:
            base = Path(stage) / "original"
            copy_project(root, entry, base, whole)
            start = monotonic()
            baseline = compile_project(base, entry, args.page_limit)
            args.metrics.timings["baseline_build"] = round(monotonic() - start, 4)
            comp = dict(status=baseline["status"], original=baseline)
            report["compilation_status"] = baseline["status"]
            original = editable(base, entry, list(args.include) + baseline.get("source_files", []))
            initial = hash_tree(base)
            report["original_files"] = initial
            sem["original_sha256"] = seal(initial)
            current = original.copy()
            evidence = load_evidence(args.evidence, base)
            sample = read(args.style_sample) if args.style_sample else ""
            report["evidence_sha256"] = {
                name: hashlib.sha256(text.encode()).hexdigest() for name, text in evidence.items()
            }
            report["style_sample_sha256"] = digest(args.style_sample) if args.style_sample else None
            document = Document(original)
            plan = workload(
                args, mode, original, evidence, sample, baseline, review_model(args), document
            )
            if args.backend == "zeroshot":
                spec = native.prepare(
                    args,
                    mode,
                    VERDICT,
                    review_model(args),
                    original,
                    original,
                    evidence,
                    sample,
                    plan,
                )
                report["backend"].update(
                    editor_model=args.model or native.MODELS[args.engine],
                    reviewer_model=review_model(args)
                    or native.MODELS[args.reviewer_engine or args.engine],
                    agents=plan["native_agents"],
                )
            report["plan"] = plan
            failures = []
            if baseline["status"] not in ("PASS", "NOT_APPLICABLE"):
                failures.append("Baseline compilation: " + " ".join(baseline["diagnostics"]))
            if plan.get("missing_native_clients"):
                failures.append(
                    "Native agent CLI unavailable for " + ", ".join(plan["missing_native_clients"])
                )
            elif not plan["editor_cli"]:
                failures.append(f"{args.engine} CLI unavailable for editor")
            if args.backend == "python" and not plan["reviewer_cli"]:
                failures.append(
                    f"{args.reviewer_engine or args.engine} CLI unavailable for reviewer"
                )
            if not plan["context"]["fits_estimate"]:
                failures.append(
                    "Estimated context budget exceeded. See editor and reviewer headroom in the plan."
                )
            if failures:
                raise WorkerError(" | ".join(failures))
            if args.dry_run:
                if args.backend == "zeroshot":
                    native.execute(spec, report, sem, validate=True, env_auth=args.native_env_auth)
                    if args.export_graph:
                        dest = args.export_graph.expanduser().resolve()
                        if whole and dest.is_relative_to(root):
                            raise WorkerError(
                                "Choose a private export folder outside the manuscript project"
                            )
                        dest.mkdir(mode=0o700)
                        for name, value in zip(("graph.json", "runtime.json", "input.json"), spec):
                            dump(dest / name, value)
                        plan["export"] = str(dest)
                report["status"] = "READY"
                return print_plan(report)
            report["document"] = {
                "paragraphs": document.index(),
                "headings": document.headings,
                "moves": [],
            }
            candidate = Path(stage) / "candidate"
            shutil.copytree(base, candidate)
            if args.backend == "zeroshot":
                result = native.execute(spec, report, sem, env_auth=args.native_env_auth)
                current = unpack(result["current"])
                if current.keys() != original.keys() or (mode == "audit" and original != current):
                    raise WorkerError("Native output changed manuscript membership or audit text")
                patch, hunks = difference(original, current)
                patchfile.write_bytes(patch.encode())
                for name, body in current.items():
                    (candidate / name).write_bytes(body.encode())
                hashes = hash_tree(candidate)
                accept_native(
                    args, report, sem, result, current, hunks, initial, hashes, patchfile, original
                )
            else:
                history = {
                    "plan": plan,
                    "document": document,
                    "moves": report["document"]["moves"],
                    "passes_completed": report["passes_completed"],
                    "passes_skipped": report["passes_skipped"],
                    "changes": [],
                }
                current = editorial(args, original, mode, evidence, sample, history)
                report["observations"] = history["contract"]["observations"]
                report["potential_scientific_issues"] = history["contract"]["issues"]
                report["material_structural_changes"] = history["changes"]
                repairs = 0
                for attempt in range(4):
                    for name, body in current.items():
                        if body != read(candidate / name):
                            (candidate / name).write_bytes(body.encode())
                    hashes = hash_tree(candidate)
                    patch, hunks = difference(original, current)
                    patchfile.write_bytes(patch.encode())
                    problems = check_invariants(original, current)
                    if mode == "audit" and current != original:
                        problems.append("Audit changed the input")
                    decision = review(args, original, current, evidence, patch, hunks)
                    record = dict(
                        decision,
                        attempt=attempt,
                        programmatic_discrepancies=problems,
                        original_sha256=seal(initial),
                        candidate_sha256=seal(hashes),
                        diff_sha256=digest(patchfile),
                    )
                    sem["rounds"].append(record)
                    report["potential_scientific_issues"] = list(
                        dict.fromkeys(
                            report["potential_scientific_issues"] + decision["pre_existing"]
                        )
                    )
                    report["semantic_preservation_checks"] = list(decision["checks"].values())
                    objections = decision["objections"] + problems
                    if not objections:
                        break
                    feedback = []
                    while True:
                        if repairs >= 3:
                            raise WorkerError(
                                "Fidelity hold after three remediation rounds: "
                                + " | ".join(objections + feedback)
                            )
                        repairs += 1
                        record.setdefault("remediations", []).append(
                            dict(round=repairs, reasons=objections + feedback)
                        )
                        current, error = revise(args, original, current, objections + feedback)
                        if not error:
                            break
                        record.setdefault("repair_errors", []).append(error)
                        report["observations"].append("Discarded ambiguous correction. " + error)
                        feedback = [error]
            report["text_outcome"] = "UNCHANGED" if current == original else "EDITED"
            if current == original:
                report["material_structural_changes"] = []
            sem["status"] = "PASS"
            b = baseline
            pdf = Path(stage) / "compiled.pdf"
            start = monotonic()
            c = compile_project(candidate, entry, args.page_limit, output_pdf=pdf)
            args.metrics.timings["candidate_build"] = round(monotonic() - start, 4)
            if set(c.get("source_files", [])) - set(current):
                raise WorkerError(
                    "Build used additional manuscript sources outside the reviewed text"
                )
            comp = dict(status=c["status"], original=b, candidate=c)
            new_warnings = list((Counter(c["warnings"]) - Counter(b["warnings"])).elements())
            if new_warnings:
                comp.update(status="REVIEW_REQUIRED", new_warnings=new_warnings)
            if b["status"] not in ("PASS", "NOT_APPLICABLE") and c["status"] == "PASS":
                comp["status"] = "REVIEW_REQUIRED"
            report["compilation_status"] = comp["status"]
            if comp["status"] not in ("PASS", "NOT_APPLICABLE"):
                raise WorkerError("Compilation requires review. See compilation.json.")
            if hash_tree(candidate) != hashes or hash_tree(base) != initial:
                raise WorkerError("Snapshot changed after review")
            # Verify the original files again immediately before any publication.
            if whole and project_files(root) != set(initial):
                raise WorkerError("Project file membership changed during editing")
            if any(not (root / k).is_file() or digest(root / k) != v for k, v in initial.items()):
                raise WorkerError("Original project changed during editing")
            candidate.rename(out / "manuscript")
            if pdf.is_file():
                pdf.rename(out / "compiled.pdf")
                report["compiled_pdf_sha256"] = digest(out / "compiled.pdf")
            if args.in_place:
                install_in_place(root, out, initial, hashes)
            report["approved_files"] = hashes
            report["status"] = "PASS"
    except (WorkerError, DocumentError, KeyboardInterrupt, TimeoutError) as exc:
        report["status"] = "REVIEW_REQUIRED"
        report["outstanding_issues"].append(str(exc) or "Interrupted")
    except Exception as exc:
        report["status"] = (
            "REVIEW_REQUIRED" if isinstance(exc, subprocess.TimeoutExpired) else "FAIL"
        )
        report["outstanding_issues"].append(str(exc)[:1500])
    if args.dry_run:
        return print_plan(report)
    report["metrics"] = args.metrics.report()
    if report.get("graphs") and "usage" in report["graphs"][0]:
        native_metrics(report)
    report["metrics"]["review_vetoes"] = sum(
        r["verdict"] == "REJECT"
        or r.get("voice", {}).get("verdict") == "REJECT"
        or r.get("quality", {}).get("verdict") == "REJECT"
        for r in sem["rounds"]
    )
    if report["status"] != "PASS":
        if (out / "manuscript").exists():
            shutil.rmtree(out / "manuscript")
        (out / "compiled.pdf").unlink(missing_ok=True)
        completed = set(report["passes_completed"]) | {i["pass"] for i in report["passes_skipped"]}
        report["passes_skipped"].extend(
            {"pass": i, "reason": "Run stopped before pass completed"}
            for i in range(10)
            if i not in completed
        )
    render(out, report, sem, comp)
    if report["status"] == "PASS":
        try:
            verify(out)
        except (ValueError, OSError, KeyError) as exc:
            report["status"] = "FAIL"
            report["outstanding_issues"].append("Final artifact verification failed: " + str(exc))
            render(out, report, sem, comp)
    print(report["status"], out, flush=True)
    return {"PASS": 0, "REVIEW_REQUIRED": 2, "FAIL": 1}[report["status"]]


def print_plan(report):
    result = {
        name: report[name]
        for name in (
            "input",
            "version",
            "editorial_mode",
            "ambition",
            "backend",
            "status",
            "outstanding_issues",
        )
    }
    result.update(report.get("plan", {}))
    print(json.dumps(result, indent=2))
    return {"READY": 0, "REVIEW_REQUIRED": 2, "FAIL": 1}[report["status"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Check local dependencies and print a JSON plan without inference or publishing files",
    )
    parser.add_argument(
        "--rates", type=Path, help="Local model price file (USD per million tokens)"
    )
    parser.add_argument(
        "--context-window",
        type=int,
        default=128000,
        help="Editor context budget in tokens (default 128000)",
    )
    parser.add_argument(
        "--reviewer-context-window", type=int, help="Reviewer budget (defaults to editor budget)"
    )
    parser.add_argument(
        "--context-reserve",
        type=int,
        default=20000,
        help="Reserve tokens for the CLI and reply on every call",
    )
    parser.add_argument("input", type=Path, nargs="?")
    parser.add_argument("--mode", choices=["academic", "full", "essay", "light", "audit"])
    parser.add_argument(
        "--ambition",
        choices=list(LEVELS),
        default="balanced",
        help="Editorial latitude independent of genre and scientific review",
    )
    parser.add_argument("--backend", choices=["python", "zeroshot"], default="python")
    parser.add_argument("--topology", choices=["standard", "competition"], default="standard")
    parser.add_argument(
        "--native-env-auth",
        action="store_true",
        help="Pass ambient provider keys to Zeroshot instead of preferring CLI logins",
    )
    parser.add_argument(
        "--export-graph",
        type=Path,
        help="With --dry-run, write private native graph, runtime and manuscript input to a new directory",
    )
    parser.add_argument("--node-model", action="append", default=[], metavar="NODE=ENGINE:MODEL")
    parser.add_argument("--engine", choices=["codex", "claude"], default="codex")
    parser.add_argument("--reviewer-engine", choices=["codex", "claude"])
    parser.add_argument("--model")
    parser.add_argument("--reviewer-model")
    parser.add_argument("--timeout", type=int, default=600, help="Seconds per fresh worker")
    parser.add_argument("--project-root", type=Path)
    parser.add_argument("--style-sample", type=Path)
    parser.add_argument("--evidence", type=Path, action="append", default=[])
    parser.add_argument(
        "--include",
        action="append",
        default=[],
        help="Additional editable path relative to project root",
    )
    parser.add_argument("--page-limit", type=int)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--in-place", action="store_true")
    parser.add_argument("--non-interactive", action="store_true", help="Default behavior")
    parser.add_argument("--verify", type=Path)
    parser.add_argument("--recover", type=Path)
    args = parser.parse_args()
    if args.export_graph and (args.backend != "zeroshot" or not args.dry_run):
        parser.error("--export-graph requires --backend zeroshot --dry-run")
    args.node_models = {}
    for item in args.node_model:
        node, _, pair = item.partition("=")
        engine, _, model = pair.partition(":")
        if not node or node in args.node_models or engine not in native.MODELS or not model:
            parser.error("Use each --node-model NODE=ENGINE:MODEL once")
        args.node_models[node] = (engine, model)
    if args.backend != "zeroshot" and (
        args.node_models or args.native_env_auth or args.topology == "competition"
    ):
        parser.error("Native options require --backend zeroshot")
    if args.topology == "competition" and args.mode == "audit":
        parser.error("Competition requires an editing mode")
    for key in ("input", "project_root", "out", "style_sample", "verify", "recover", "rates"):
        value = getattr(args, key)
        if value is not None:
            setattr(args, key, value.expanduser())
    args.evidence = [path.expanduser() for path in args.evidence]
    if (
        args.context_window <= 0
        or (args.reviewer_context_window is not None and args.reviewer_context_window <= 0)
        or args.context_reserve < 0
    ):
        parser.error("Context windows must be positive and reserve nonnegative")
    if args.timeout <= 0:
        parser.error("Choose a positive timeout")
    if os.getenv("BEAUTIFUL_PROSE_WORKER"):
        parser.error("Recursive invocation refused")
    if sum(bool(x) for x in (args.input, args.verify, args.recover)) != 1:
        parser.error("Specify one action")
    if args.dry_run and (not args.input or args.in_place):
        parser.error("--dry-run requires a manuscript and excludes --in-place")
    if args.dry_run:
        try:
            return execute(args)
        except (ValueError, OSError) as exc:
            print(json.dumps({"status": "FAIL", "outstanding_issues": [str(exc)]}))
            return 1
    if args.verify:
        verify(args.verify)
        print("PASS: approved hashes verified")
        return 0
    if args.recover:
        recover(args.recover)
        print("Interrupted in-place transaction restored")
        return 0
    # Serialize in-place editors for this root without creating files inside the project.
    if args.in_place:
        root = (args.project_root or args.input.parent).expanduser().resolve()
        fd = os.open(root, os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return execute(args)
        finally:
            os.close(fd)
    return execute(args)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as err:
        print(f"FAIL: {err}", file=sys.stderr)
        sys.exit(1)
