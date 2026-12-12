# What should an editor leave alone?

The joke about boring the reader halfway through the second paragraph lands in the second paragraph. Moving it to the introduction would spoil it. The writer also liked the finished post. We use that version as a reference for this particular voice.

[First draft](original.txt) · [Author-approved version](approved.txt) · [Original edit](initial-changes.diff) · [Fidelity review](initial-semantic-verification.json)

The original light edit changed one paragraph. It explained why a sentence about memorization could mislead readers. During review, a proposed rewrite lost the authors’ assessment of how well the birds performed. The corrected version restored that judgment. The sentence quoted in the post came from a rejected experimental edit of [Levenson et al. (2015)](https://doi.org/10.1371/journal.pone.0141357), shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Repeat edits

We ran the approved post twice in light mode after revising passes 0 and 9. Both runs preserved the opening, the second-paragraph joke, the page-four passage, the quoted examples and the closing line. Both changed wording in the paragraph about the writer’s goal and the explanation of the pigeon study. The author’s reaction applies to the reference version. Whether the repeat edits improve it remains an open question.

[First repeat](repeat-changes.diff) · [Review](repeat-semantic-verification.json) · [Second repeat](live-changes.diff)

From the repository root, after installation, choose a fresh output directory and run the live check with an authenticated Codex CLI.

    python3 evaluation/voice/check.py /tmp/beautiful-prose-voice-check

The script verifies the fresh review and hashes, displays all changes and checks whether the selected passages survived in order. Read the diff to judge any changes outside those passages. These checks cover one writer and one piece.
