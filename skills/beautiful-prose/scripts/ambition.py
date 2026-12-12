"""Editorial latitude affects proposals only. Review criteria never depend on this setting."""

from string import ascii_uppercase

LEVELS = {
    "restrained": "Keep the author's syntax and ordering wherever the reader can follow them. Change a passage only to solve a specific obstacle to understanding or rhythm.",
    "balanced": "",
    "bold": "Find the sentence a reader would want to repeat. Try opening with the consequence, the concrete detail or the unresolved question. Compare the cadence and clarity of different approaches before choosing. Reorder when it rewards the reader.",
    "radical": "Reconstruct a passage from its claims, evidence and intended effect before comparing it with the original wording. Explore a different starting point, explanation and cadence. Give the reader an insight worth remembering. Keep the original wherever it works better.",
}


def guidance(args):
    level = getattr(args, "ambition", "balanced")
    if level == "balanced":
        return ""
    return (
        "\nEditorial ambition ("
        + level
        + "). "
        + LEVELS[level]
        + (
            " Ambition governs the alternatives to explore. Preserve meaning, authorial voice, uncertainty, technical detail and all protected content. Never invent facts or experiences. Genre and mode take priority. In light mode stay within sentences and preserve the structure. In audit mode assess only.\n"
        )
    )


def labels(count):
    if not 1 <= count <= len(ascii_uppercase):
        raise ValueError("Invalid contest size")
    return ascii_uppercase[:count]
