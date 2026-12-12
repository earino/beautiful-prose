"""Pure data transformations for Zeroshot script nodes. No model or workflow control."""

import hashlib
import json
import secrets
import sys
from ambition import labels
from document import Document
from integrity import check_invariants
from project import difference, seal
from workers import apply_edits, strings


def files(source):
    return [dict(path=k, text=v) for k, v in source.items()]


def unpack(items):
    values = {x["path"]: x["text"] for x in items}
    if len(values) != len(items):
        raise ValueError("Duplicate manuscript paths")
    return values


def signal(output, passed):
    return dict(
        output=output, signals=dict(verdict="accepted" if passed else "rejected"), diagnostic={}
    )


def validate(vote, objections):
    if vote != ("rejected" if strings(objections, "objections") else "accepted"):
        raise ValueError("Inconsistent review signal")
    return "APPROVE" if vote == "accepted" else "REJECT"


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def transform(name, p):
    current = unpack(p.get("current", []))
    original = unpack(p.get("original", []))
    focus = p.get("focus", "")
    if name.startswith("apply_"):
        edits = {k: [] for k in current}
        for e in p["patch"]:
            edits[e["path"]].append(dict(old=e["old"], new=e["new"]))
        revised = {k: apply_edits(text, dict(edits=edits[k])) for k, text in current.items()}
        if focus and sum(t.count(focus) for t in revised.values()) != sum(
            t.count(focus) for t in current.values()
        ):
            raise ValueError("Reserved passage changed")
        return dict(current=files(revised))
    if name == "locate":
        ok = (
            0 < len(focus) <= 2000
            and any(
                b.movable and b.text.strip() == focus for b in Document(original).blocks.values()
            )
            and all(sum(t.count(focus) for t in doc.values()) == 1 for doc in (original, current))
        )
        if not ok:
            return signal(dict(focus="", context=""), False)
        text = next(v for v in current.values() if focus in v)
        a, b = text.split(focus)
        return signal(dict(focus=focus, context=a[-800:] + "[PASSAGE]" + b[:800]), True)
    if name == "skip":
        return dict(current=p["current"])
    if name == "shuffle":
        origins = list(p)
        secrets.SystemRandom().shuffle(origins)
        return dict(
            options=strings([p[k] for k in origins], "alternatives"),
            origins=["original" if k == "focus" else k for k in origins],
        )
    if name == "select":
        key = p["choice"]
        letters = labels(len(p["options"]))
        if key not in list(letters):
            raise ValueError("Invalid selector response")
        choice = p["options"][letters.index(key)]
        return dict(
            focus=choice,
            current=files({k: v.replace(focus, choice, 1) for k, v in current.items()}),
        )
    if name == "blind_pair":
        left = secrets.choice((True, False))
        return dict(
            left=p["current" if left else "original"],
            right=p["original" if left else "current"],
            candidate_slot="LEFT" if left else "RIGHT",
        )
    if name == "quality":
        slot, preference = p["candidate_slot"], p["preference"]
        if (
            slot not in ("LEFT", "RIGHT")
            or preference not in ("LEFT", "RIGHT", "TIE")
            or not strings(p["advice"], "reader comparison")
        ):
            raise ValueError("Invalid blind reader vote")
        outcome = (
            "tie" if preference == "TIE" else "candidate" if preference == slot else "original"
        )
        return signal(dict(reader_outcome=outcome), outcome != "original")
    if name == "revision_needed":
        return signal({}, not p["feedback"])
    if name == "integrity":
        problems = check_invariants(original, current)
        return signal(dict(problems=problems), not problems)
    patch, hunks = difference(original, current)
    if name == "diff":
        return dict(complete_diff=patch, hunk_ids=list(hunks))
    if name != "record":
        raise ValueError("Unexpected operation")
    rounds = json.loads(p["journal"] or "[]")
    checks = {x["id"]: x["comparison"] for x in p["checks"]}
    if (
        not strings(p["inventory"], "inventory")
        or set(checks) != set(hunks)
        or len(checks) != len(p["checks"])
    ):
        raise ValueError("Missing or repeated hunk or claim inventory")
    strings(list(checks.values()), "checks")
    record = dict(
        verdict=validate(p["science"], p["objections"]),
        inventory=p["inventory"],
        checks=checks,
        objections=p["objections"],
        pre_existing=strings(p["pre_existing"], "pre_existing"),
        programmatic_discrepancies=p["problems"],
        attempt=len(rounds),
        candidate_sha256=seal({k: sha(v) for k, v in current.items()}),
        diff_sha256=sha(patch),
    )
    validate(p["protected"], p["problems"])
    feedback = p["objections"] + p["problems"] + p.get("voice_objections", [])
    if "authentic" in p:
        vote = transform("quality", p)
        if (
            vote["signals"]["verdict"] != p["readability"]
            or vote["output"]["reader_outcome"] != p["reader_outcome"]
        ):
            raise ValueError("Inconsistent reader result")
        if current == original and p["preference"] != "TIE":
            raise ValueError("Reader distinguished identical texts")
        if p["readability"] == "rejected":
            feedback.append(
                "The reader preferred the original. Candidate was "
                + p["candidate_slot"]
                + ". Restore or repair only the weaker prose without changing meaning. "
                + " ".join(p["advice"])
            )
        record.update(
            quality=dict(
                verdict="APPROVE" if p["readability"] == "accepted" else "REJECT",
                preferred=p["reader_outcome"],
                candidate_slot=p["candidate_slot"],
                vote=p["preference"],
            ),
            voice=dict(
                verdict=validate(p["authentic"], p["voice_objections"]),
                objections=p["voice_objections"],
            ),
            reader=p["advice"],
        )
    rounds.append(record)
    return dict(
        journal=json.dumps(rounds, ensure_ascii=False),
        feedback=feedback,
    )


if __name__ == "__main__":
    result = transform(sys.argv[1], json.load(sys.stdin))
    if len(sys.argv) == 3 and sys.argv[1] == "record":
        from pathlib import Path

        Path(sys.argv[2]).write_text(result["journal"])
    print(json.dumps(result, ensure_ascii=False))
