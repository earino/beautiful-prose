"""Estimate local workload before any provider sees a manuscript."""

import json
import shutil

from metrics import estimate, priced
from workers import PROCEDURE, sections, technique


def workload(args, mode, original, evidence, sample, baseline, reviewer_model, document):
    chunks = [part for text in original.values() for part in sections(text)]
    body = estimate(json.dumps(original, ensure_ascii=False))
    support = estimate(json.dumps(evidence, ensure_ascii=False))
    voice = estimate(sample)
    rules = estimate(PROCEDURE.read_text())
    plan = [body + support + voice + rules + 300]
    movement = (
        mode not in ("light", "audit")
        and (len(chunks) > 1 or len(document.headings) > 1)
        and sum(block.movable for block in document.blocks.values()) >= 2
    )
    if movement:
        layout = estimate(json.dumps(document.packet(), ensure_ascii=False))
        plan.append(
            layout
            + rules
            + 1800
            + sum(estimate(technique(key)) for key in ("writing-beats", "writing-shape"))
        )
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
            plan.extend(shared + estimate(chunk) * (1 if group else 2) + 400 for chunk in chunks)
        if len(chunks) > 1:
            plan.append(2 * body + rules + 1800)
    # Allow for changed lines in the review packet. Actual diff size is checked later.
    review = 2 * body + support + 1000 + (0 if mode == "audit" else body)
    reviews = [review]
    if getattr(args, "topology", "standard") == "competition":
        # One reserved passage, up to 2,000 characters, also appears in local prompts.
        plan = [size + 2000 for size in plan]
        plan.extend([max(plan) + 2000] * 3 + [voice + 11000])
        reviews.extend([2 * body + voice + 1000] * 2)
    rates = args.metrics.rates

    def cost(model, payloads):
        overhead = 16000
        usage = dict(
            input_tokens=sum(payloads) + len(payloads) * overhead,
            output_tokens=1000 * len(payloads),
            cached_input_tokens=0,
            cache_write_tokens=0,
        )
        return priced(model, usage, rates)

    costs = [cost(args.model, plan), cost(reviewer_model, reviews)]
    editor_remaining = args.metrics.editor_limit - args.metrics.reserve - max(plan)
    review_remaining = args.metrics.review_limit - args.metrics.reserve - max(reviews)
    return dict(
        paragraphs=len(document.blocks),
        section_headings=len(document.headings),
        movement_pass=movement,
        context=dict(
            editor_limit=args.metrics.editor_limit,
            reviewer_limit=args.metrics.review_limit,
            reserve=args.metrics.reserve,
            estimated_editor_headroom=editor_remaining,
            estimated_review_headroom=review_remaining,
            fits_estimate=min(editor_remaining, review_remaining) >= 0,
        ),
        editable_files=len(original),
        words=sum(len(text.split()) for text in original.values()),
        chunks=len(chunks),
        estimated_manuscript_tokens=body,
        estimated_calls=len(plan) + len(reviews),
        estimated_prompt_tokens=sum(plan) + sum(reviews),
        estimated_peak_editor_tokens=max(plan),
        estimated_review_tokens=max(reviews),
        estimated_cost_usd=sum(costs) if None not in costs else None,
        editor_cli=shutil.which(args.engine) is not None,
        reviewer_cli=shutil.which(args.reviewer_engine or args.engine) is not None,
        tex_engine=baseline["engine"],
        sandbox=baseline.get("sandbox"),
        bibliography=baseline.get("bibliography"),
        build_status=baseline["status"],
        build_diagnostics=baseline["diagnostics"],
    )
