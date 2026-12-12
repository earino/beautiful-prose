"""Run the fixture CLI with the real Zeroshot engine and scripted standard agents."""

import json
from pathlib import Path
import sys
from unittest.mock import patch

from fixture import script_agents


def reply(name, packet, case):
    if name == "director":
        return dict(argument="private", claims=["samples"], issues=[], observations=[], focus="")
    if name in ("craft", "repair"):
        old, new = "The original draft counted samples.", "The draft counted samples."
        if name == "repair":
            if case == "reject":
                return dict(patch=[])
            old, new = new, old
        return dict(patch=[dict(path="paper.md", old=old, new=new)])
    if name in ("structure", "final"):
        return dict(patch=[])
    if name != "fidelity" or set(packet) != {
        "original",
        "current",
        "complete_diff",
        "evidence",
        "hunk_ids",
    }:
        raise ValueError(f"Unexpected role or review packet for {name}")
    reject = case in ("reject", "remedy") and packet["original"] != packet["current"]
    return dict(
        output=dict(
            inventory=["The original draft counted samples."],
            checks=[
                dict(id=k, comparison="Same action, actor and evidential scope.")
                for k in packet["hunk_ids"]
            ],
            objections=["Restore the source"] if reject else [],
            pre_existing=[],
        ),
        signals=dict(verdict="rejected" if reject else "accepted"),
        diagnostic={},
    )


def main():
    _, case, driver, *args = sys.argv
    sys.path.insert(0, str(Path(driver).parent))
    import run

    execute = run.native.execute

    def offline(spec, *a, **kw):
        script_agents(spec, Path(__file__), case)
        return execute(spec, *a, **kw)

    with patch.object(run.native, "execute", offline), patch.object(sys, "argv", [driver, *args]):
        return run.main()


if __name__ == "__main__":
    if len(sys.argv) == 3:
        print(json.dumps(reply(sys.argv[1], json.load(sys.stdin), sys.argv[2])))
    else:
        sys.exit(main())
