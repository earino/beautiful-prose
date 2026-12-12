"""One blind contest per draft. A vote never authorizes publication."""

from secrets import SystemRandom
from integrity import check_invariants
from workers import WorkerError, call, strings

STYLES = {
    "conservative": "Make the smallest worthwhile change. Keep the author's phrasing.",
    "expressive": "Open with the most interesting finding. Change the order of the ideas if it helps. Let the implications emerge without hype.",
    "explanatory": "Lead with a concrete subject. Unpack the mechanism step by step, explaining why the result follows without adding new facts.",
}


def choose(args, graph, history, active, ask, guide, refs, sample, mode):
    focus = history["contract"].get("focus")
    if not isinstance(focus, str):
        raise WorkerError("Missing director selection")
    matches = [
        (path, i)
        for path, chunks in active.items()
        for i, text in enumerate(chunks)
        if focus and focus in text
    ]
    if len(matches) != 1 or active[matches[0][0]][matches[0][1]].count(focus) != 1:
        history["contest"] = {"skipped": "No unique director passage survived structural edits"}
        graph.parallel({name: lambda: None for name in STYLES})
        graph.start("selection")
        return ""
    path, index = matches[0]
    chunk = active[path][index]
    offset = chunk.index(focus)
    context = dict(
        before=chunk[max(0, offset - 800) : offset],
        after=chunk[offset + len(focus) :][:800],
        mode=mode,
        style_sample=sample,
    )

    def candidate(name):
        response = ask(
            name + " editor",
            guide
            + "\nPerform passes 4–7 on the passage alone. Ignore interactive upstream workflows. "
            + STYLES[name]
            + " Preserve all claims, qualifiers, numbers, references and markup. Return JSON with only text (the complete replacement string, unchanged if excellent).",
            dict(
                context,
                passage=focus,
                technique_references=refs,
                claims=history["contract"]["claims"],
            ),
        )
        text = response.get("text")
        if not isinstance(text, str) or not text.strip():
            raise WorkerError("Empty contest entry")
        return text

    entries = graph.parallel({name: lambda name=name: candidate(name) for name in STYLES})
    graph.start("selection")
    entries["original"] = focus
    labels = list(entries)
    SystemRandom().shuffle(labels)
    options = {chr(65 + i): entries[name] for i, name in enumerate(labels)}
    result = ask(
        "blind reader",
        "Select one passage for this context. Prefer faithful, clear, engaging writing in the author's voice. Do not combine or edit entries. Return choice (one letter) and reason (a short specific comparison).",
        dict(context, options=options),
    )
    key = result.get("choice")
    reason = result.get("reason")
    if (
        not isinstance(key, str)
        or key not in options
        or not isinstance(reason, str)
        or not reason.strip()
    ):
        raise WorkerError("Invalid blind selection")
    chosen = options[key]
    history["contest"] = dict(
        options=options, origins=dict(zip(options, labels)), choice=key, reason=reason
    )
    if chosen != focus:
        active[path][index] = chunk.replace(focus, chosen, 1)
        history["changes"].append("Blind selection in " + path + ". " + reason)
        for k in ("proposed", "applied"):
            args.metrics.edits[k] += 1
    return chosen


def assess(args, graph, science, original, current, sample, model, contest):
    def judge(role, instruction):
        return call(
            args.reviewer_engine or args.engine,
            role,
            instruction,
            dict(original=original, final=current, style_sample=sample),
            args.timeout,
            model,
            metrics=args.metrics,
            phase="independent review",
        )

    def voice():
        result = judge(
            "voice reviewer",
            "Veto invented experiences, opinions, emotions or material distortion of the author's voice. Return verdict APPROVE or REJECT and objections (array of specific strings, empty iff approved).",
        )
        objections = strings(result.get("objections"), "voice objections")
        if result.get("verdict") != ("REJECT" if objections else "APPROVE"):
            raise WorkerError("Inconsistent voice verdict")
        return dict(verdict=result["verdict"], objections=objections)

    def reader():
        result = judge(
            "reader advisor",
            "Assess clarity, interest and continuity. Return observations (array of brief strings). Your role is advisory only.",
        )
        return strings(result.get("observations"), "reader observations")

    jobs = {"fidelity": science, "integrity": lambda: check_invariants(original, current)}
    if contest:
        jobs.update(voice=voice, reader=reader)
    if graph.enabled:
        return graph.parallel(jobs)
    problems = jobs["integrity"]()
    return dict(integrity=problems, fidelity=science())
