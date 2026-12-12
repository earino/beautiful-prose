# Two published abstracts, three readings

[Try the blind comparison](https://earino.github.io/beautiful-prose/). Each complete abstract came from the publisher’s article XML. We extracted the text of the abstract paragraphs, stripping XML markup. The published text and the two adaptations of each article are shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The researchers wrote the original abstracts. The project produced the experimental edits independently. No endorsement is implied.

- © Saho Takagi, Hitomi Chijiiwa, Minori Arahori, Atsuko Saito, Kazuo Fujita and Hika Kuroshima (2021). [Socio-spatial cognition in cats: Mentally mapping owner’s location from voice](https://doi.org/10.1371/journal.pone.0257611). PLOS ONE. [Published abstract](cats/original.txt) · [Single prompt](cats/prompt.txt) · [Beautiful Prose](cats/edited.txt) · [Review](cats/semantic-verification.json) · [Diff](cats/changes.diff)

- © Richard M. Levenson, Elizabeth A. Krupinski, Victor M. Navarro and Edward A. Wasserman (2015). [Pigeons (Columba livia) as Trainable Observers of Pathology and Radiology Breast Cancer Images](https://doi.org/10.1371/journal.pone.0141357). PLOS ONE. [Published abstract](pigeons/original.txt) · [Single prompt](pigeons/prompt.txt) · [Beautiful Prose](pigeons/edited.txt) · [Review](pigeons/semantic-verification.json) · [Diff](pigeons/changes.diff)

## How to repeat the comparison

Both edits used GPT-6.3-astra in Codex CLI 0.177.1. The input was the abstract alone. For the single request, append a blank line and the original text to this prompt.

> Edit this scientific abstract for clarity, flow, elegance and reader interest. Preserve every scientific claim, qualification, scope, number, and technical distinction. Return only the revised abstract.

For the second edit, run the installed driver from this directory, replacing cats with pigeons for the second paper.

    python3 ~/.agents/skills/beautiful-prose/scripts/run.py cats/original.txt --mode academic --model gpt-6.3-astra --reviewer-model gpt-6.3-astra --out fresh-run

The skill used multiple calls, including a separate model session for fidelity review. Only this arm had a veto and remediation stage. This comparison uses different amounts of computation. No paper-specific feedback was supplied. Reports use portable paths. Reruns can vary.

We selected these studies for their accessible subjects and precise experimental distinctions. The reader starts with selected passages and can expand to the full abstracts. It normalizes italics, shuffles versions locally and records no votes. These two examples provide no estimate of reader preference. See the [separate synthetic evaluation](../RESULTS.md) for the model judgments and a missed error.

## Selection and first attempts

We repeated both skill runs from the original abstracts. The comparison displays the reruns. This is a selected demonstration.

- [Cat study](cats/first-attempt/editorial-report.md). The reviewer approved an initial rewrite, but the automated checks flagged extra occurrences of speaker numbers. A proposed correction was ambiguous. The driver restored the original, so the first PASS had an empty diff.
- [Pigeon study](pigeons/first-attempt/semantic-verification.json). The reviewer flagged a loss of emphasis and a potential change of scope. An isolated sentence about memorization could be read as applying to all tasks. The correction step returned malformed JSON. The driver held the candidate for review.
