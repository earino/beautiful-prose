"""Estimate local workload before any provider sees a manuscript."""

import json
import shutil

from metrics import estimate, priced
from workers import PROCEDURE, sections, technique


def workload(args, mode, original, evidence, sample, baseline, reviewer_model):
    chunks = [part for text in original.values() for part in sections(text)]
    body = estimate(json.dumps(original, ensure_ascii=False))
    support = estimate(json.dumps(evidence, ensure_ascii=False))
    voice = estimate(sample)
    rules = estimate(PROCEDURE.read_text())
    plan = [body + support + voice + rules + 300]
    if mode != "audit":
        groups = [["style-editing", "writing-clearly-and-concisely", "humanizer"], []]
        if mode != "light":
            groups.insert(0, ["writing-beats", "writing-shape"])
        for group in groups:
            resources = sum(estimate(technique(key)) for key in group)
            if "writing-clearly-and-concisely" in group:
                resources += estimate(
                    technique("writing-clearly-and-concisely", "elements-of-style.md")
                )
            shared = rules + resources + voice + 1800
            if "style-editing" not in group:
                shared += 2 * body
            plan.extend(shared + estimate(chunk) for chunk in chunks)
        if len(chunks) > 1:
            plan.append(2 * body + rules + 1800)
    # Allow for changed lines in the review packet. Actual diff size is checked later.
    review = 2 * body + support + 1000 + (0 if mode == "audit" else body)
    rates = args.metrics.rates

    def cost(model, payloads):
        overhead = args.context_reserve
        usage = dict(
            input_tokens=sum(payloads) + len(payloads) * overhead,
            output_tokens=1000 * len(payloads),
            cached_input_tokens=0,
            cache_write_tokens=0,
        )
        return priced(model, usage, rates)

    costs = [cost(args.model, plan), cost(reviewer_model, [review])]
    return dict(
        editable_files=len(original),
        words=sum(len(text.split()) for text in original.values()),
        chunks=len(chunks),
        estimated_manuscript_tokens=body,
        estimated_calls=len(plan) + 1,
        estimated_prompt_tokens=sum(plan) + review,
        estimated_peak_editor_tokens=max(plan),
        estimated_review_tokens=review,
        estimated_cost_usd=sum(costs) if None not in costs else None,
        editor_cli=shutil.which(args.engine) is not None,
        reviewer_cli=shutil.which(args.reviewer_engine or args.engine) is not None,
        tex_engine=baseline["engine"],
        sandbox=baseline.get("sandbox"),
        bibliography=baseline.get("bibliography"),
        build_status=baseline["status"],
        build_diagnostics=baseline["diagnostics"],
    )
