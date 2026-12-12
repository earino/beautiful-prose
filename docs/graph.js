"use strict";

const byId = id => document.getElementById(id);
const roles = {
  director: ["Director", "Pass 0", "Reads the original, evidence and any writing sample. Maps the argument, claims and limits before anyone edits.", "In competition it can reserve one unique plain paragraph of up to 2,000 characters."],
  structure: ["Structure", "Passes 1–3", "Works out which idea the reader needs first. Proposes exact replacements across the manuscript and leaves any reserved paragraph intact.", "A script applies the edits. If the paragraph cannot be isolated safely, the contest is skipped. All final checks still run."],
  distill: ["Brief", "Preparation", "Turns the paragraph and nearby text into notes on facts, qualifications and purpose.", "Only the radical editor writes from this brief. It sees the mode and any style sample, without the source paragraph."],
  conservative: ["Conservative", "Parallel draft", "Keeps the author’s phrasing where it works. Removes obstacles to comprehension with small edits.", "One proposed paragraph goes into the shuffle."],
  expressive: ["Expressive", "Parallel draft", "Reads for sound, pauses and emphasis.", "The selector gets the passage without the editor’s name."],
  explanatory: ["Explanatory", "Parallel draft", "Looks for a missing step in the explanation. Can spend a few extra words to help a reader understand.", "The proposal competes with the original on equal terms."],
  narrative: ["Narrative", "Parallel draft", "Looks for a consequence the evidence supports. Tries opening with it and answering the question it raises.", "Available at bold and radical ambition."],
  radical: ["Radical", "Parallel draft", "Builds a new paragraph from the factual brief. The editor has to find its own way into the idea.", "The brief may carry source terms. A fresh start can also introduce a false detail."],
  selector: ["Selector", "Blind choice", "Reads shuffled alternatives alongside the original, with nearby context, mode and any sample. It has no author labels or editor explanations.", "Picks one passage unchanged. The original can win. The selection criteria stay the same at every level."],
  craft: ["Craft", "Passes 4–7", "Works on connections between sentences, precision, rhythm and voice. A script applies the proposed changes.", "In competition this editor keeps the selected passage intact. The final editor may still revise it."],
  final: ["Final edit", "Passes 8–9", "Checks meaning and reads the assembled manuscript as a whole. Makes the last changes before independent review.", "Scripts apply the patch and compute the complete diff. In competition they also shuffle the two whole drafts."],
  fidelity: ["Fidelity", "Fresh verifier", "Rebuilds the claims from the original. Checks the candidate against the evidence and accounts for every diff hunk. It sees no editorial rationale or prior votes.", "Can veto a change in meaning. A scientific error already present in the original is reported separately."],
  integrity: ["Integrity", "Local script", "Checks protected material such as numbers, equations, citations and code. Identical numbers can still describe the wrong group.", "A discrepancy blocks approval. The scientific reviewer must check what the numbers mean."],
  voice: ["Voice", "Fresh verifier", "Compares both drafts with any supplied sample. Looks for invented memories, feelings and opinions or a change in the author’s voice.", "Can reject an edit even when the scientific claims survive."],
  reader: ["Reader", "Blind comparison", "Reads both complete drafts in random order. It knows the mode. It gets no diff, evidence, labels or earlier decisions.", "A script decodes the vote. Preference for the original vetoes the edit. A tie permits the other checks to decide."],
  record: ["Decision", "Local checks", "Records the review, objections and hashes. Missing or inconsistent decisions block release. Every required check must pass.", "On approval the Python driver verifies the record and files, checks any required build and prepares a local copy. No node submits the paper."],
  diff: ["New diff", "Local script", "Applies the repair and compares the entire revised draft with the original. Every changed region receives an ID.", "The scientific reviewer must account for every region, including edits that survived the previous round."],
  blind_pair: ["Shuffle", "Local script", "Places the original and the repaired draft in random order. The reader receives only these drafts and the mode.", "The vote is decoded after the reader replies. A tie is the only valid choice for identical texts."],
  exit: ["Next step", "Loop guard", "", ""],
  repair: ["Repair", "Only on rejection", "Receives the original, candidate and objections. It makes targeted changes. The graph computes a new diff and repeats all checks against the same original.", "All reviewers share a budget of three repairs. If objections remain, the original stays in place. The contest never restarts."]
};

let steps, current;
const narrow = window.matchMedia("(max-width: 639px)");
const panel = document.querySelector(".board aside");

function inspect(id, reveal = true) {
  current = id;
  const [name, type, text, next] = roles[id];
  byId("role").textContent = name;
  byId("step").textContent = type;
  byId("description").textContent = text;
  byId("handoff").textContent = next;
  const index = steps.indexOf(id);
  byId("index").textContent = (index + 1) + " / " + steps.length;
  byId("prev").disabled = index === 0;
  byId("next").disabled = index === steps.length - 1;
  for (const button of byId("flow").querySelectorAll("button")) {
    const selected = button.dataset.node === id;
    button.setAttribute("aria-pressed", String(selected));
    if (selected) {
      // Narrow layouts place the one shared panel between rows without moving focus.
      panel.style.order = Number(button.parentElement.style.order) + 1;
    }
  }
  if (reveal) {
    const node = byId("flow").querySelector('[aria-pressed="true"]').getBoundingClientRect();
    const detail = panel.getBoundingClientRect();
    const top = Math.min(node.top, detail.top) - 12;
    const bottom = Math.max(node.bottom, detail.bottom) + 12;
    if (top < 0 || bottom > innerHeight) {
      window.scrollBy({top: top < 0 || bottom - top > innerHeight ? top : bottom - innerHeight,
                       behavior: "instant"});
    }
  }
}

function render() {
  const competition = byId("topology").value === "competition";
  const level = byId("level").selectedIndex;
  roles.expressive[2] = [
    "Keeps the opening and progression. Adjusts pauses and emphasis.",
    "Reads for sound, pauses and emphasis. Tries a different cadence.",
    "Tries purposeful repetition and a stronger ending without exaggerating the result."
  ][Math.min(level, 2)];
  byId("variation").textContent = competition ? [
    "Restrained keeps the opening and progression in the expressive proposal.",
    "Balanced offers three proposals alongside the original.",
    "Bold adds an editor who starts with the consequence.",
    "Radical adds a factual brief and a fifth editor who writes from it."
  ][level] : "In standard, ambition changes the editing instructions. The roles stay the same.";
  const drafts = ["conservative", "expressive", "explanatory", "narrative", "radical"].slice(0, 3 + Math.max(0, level - 1));
  const rows = [["director"], ["structure"]];
  if (competition) {
    if (level === 3) rows.push(["distill"]);
    rows.push(drafts, ["selector"]);
  }
  const round = Number(byId("round").value);
  const gates = competition ? ["fidelity", "integrity", "voice", "reader"] : ["fidelity", "integrity"];
  rows.push(["craft"], ["final"], gates, ["record"], ["repair"]);
  const initial = rows.flat().filter(name => !["integrity", "record", "repair"].includes(name)).length;
  const extra = competition ? 4 : 2;
  if (round) {
    rows.splice(0,rows.length,["repair"],["diff"]);
    if (competition) rows.push(["blind_pair"]);
    rows.push(gates,["record"],["exit"]);
    roles.exit[2] = "If all checks pass, the Python driver verifies the record and files before releasing the copy.";
    roles.exit[3] = round === 3 ? "Another veto ends the run with REVIEW_REQUIRED. The original stays in place." :
      "Another veto sends the objections to repair " + (round+1) + ". All reviewers share the remaining budget.";
    byId("variation").textContent = "Only the repair agent and fresh reviewers make model calls.";
  }
  steps = rows.flat();
  byId("estimate").textContent = round ? "+" + extra + " executions · " + (initial + round*extra) + " total" :
    initial + " model executions · first round";
  byId("flow").replaceChildren();
  for (const [position, row] of rows.entries()) {
    const group = document.createElement("div");
    group.style.order = position * 2;
    group.className = row.length > 1 ? "fork" : "single";
    if (row[0] === "repair" && !round) {
      group.className = "loop";
      const success = document.createElement("span");
      success.className = "approval";
      success.textContent = "Approved → Python file checks";
      group.append(success);
    }
    for (const id of row) {
      const button = document.createElement("button");
      button.dataset.node = id;
      button.textContent = roles[id][0];
      button.onclick = () => inspect(id);
      group.append(button);
    }
    if (row[0] === "exit") {
      const result = document.createElement("span");
      result.textContent = round === 3 ? "Veto → Hold" : "Veto → Repair " + (round+1);
      group.append(result);
      group.className = "outcome";
    }
    byId("flow").append(group);
  }
  inspect(round ? "repair" : narrow.matches ? "director" : competition ? "reader" : "fidelity", false);
}
byId("topology").onchange = byId("level").onchange = byId("round").onchange = render;
byId("prev").onclick = () => inspect(steps[steps.indexOf(current) - 1]);
byId("next").onclick = () => inspect(steps[steps.indexOf(current) + 1]);
render();
