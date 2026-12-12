# Editorial report — PASS

Mode: light
Independent reviews: 2
Compilation: PASS

## Editorial observations

- measure.tex sentence 2, 'For a request that was collected, a calculation of the number of eligible days was made using Equation~\eqref{eq:days}': The nominalization 'a calculation ... was made' hides the action. A light revision could read 'For each collected request, the number of eligible days was counted with Equation~\eqref{eq:days}.' This keeps the passive, preserves anonymity and records the calculation as performed. 'For a request' should become 'For each collected request' so it matches the subscript i.
- measure.tex, operational clarity: the sentence after the equation should tell the reader what to count. A suitable wording is: 'I_{it} equals 1 if request i was eligible on day t and 0 otherwise.' This wording is limited to the manuscript's own definition. Defining T_i would complete the instruction, but the editor cannot do that (see issues). It needs a query to the author.
- measure.tex, 'Table~\ref{tab:example} represents an illustration of the calculation': 'represents an illustration of' is empty metadiscourse. Suggested: 'Table~\ref{tab:example} illustrates the calculation.'
- measure.tex, ordering: eq:days appears before I_{it} is defined, so the reader meets an undefined symbol and then its gloss. This is conventional in the field and acceptable in light mode. No relocation is needed.
- tab:example caption, 'The example gives a number of days for the request.': The caption is generic and could be cut without loss. A specific caption tells the reader what the number is, for example: 'Eligible days for one illustrative request, computed with Equation~\eqref{eq:days}.' This draws only on manuscript content and leaves the value 3 unchanged.
- limits.tex sentence 1, 'pertains only to collected requests': This is clear and correctly bounded. Preserve the 'only'.
- limits.tex sentence 2, 'the wait for readers who cancelled': The unit shifts from requests to readers. Consider 'for cancelled requests', which keeps parallel with sentence 1, or confirm with the author that readers is intended. The pronoun 'it' resolves unambiguously to 'the measurement' and needs no change. Keep the qualifier 'On its own', which signals that other data might supply such an estimate.
- Section title vs label: the label is sec:limits but the heading is 'Scope'. This is harmless, and the label should be kept for cross-references.
- Architecture and momentum: the title's 'clocks' (plural) sets up a contrast that the text never delivers, because only one clock is defined. In light mode the architecture stays unchanged. Flag it to the author: a one-sentence orientation, or a conclusion naming the second clock, would make the paper deliver on its title, provided the author supplies the content.
- Voice and rhythm: the prose is plain and free of inflated significance claims. The only stiffness is the nominalizations noted above. Nothing calls for a Humanizer intervention beyond these.
- Preserve exactly: the TODO comment in limits.tex, the \waittime macro, the equation, all labels, \cite{register}, the 'Author: Anonymous' line and the table value 3.

## Material changes

- Sentence 2: replaced the nominalization 'a calculation ... was made' with the verb 'was computed'. The sentence still records the calculation as performed, keeps the passive and anonymity, and keeps the restriction to collected requests ('For each collected request', matching subscript i).
- Sentence after the equation: replaced the empty phrase 'represents an illustration of' with 'illustrates'.
- Table caption: replaced the generic caption with one that names what the number is (eligible days for one example request). The table value and label are unchanged.
- Left unchanged: the definition sentence with \cite{register}, the equation, the \waittime macro, the I_{it} gloss and all labels. No values were added for I_{it} and no definition was supplied for T_i, because both need author input.
- I read the full assembled draft in order against the original and made no further edits in this final light-mode pass.
- The earlier edits keep the original meaning. The computation is still reported as something actually done ('was computed with'), and 'collected requests' still limits its scope. The table caption now says the table shows eligible days for one example request, which matches its single row (Alder, 3).
- The handoff from Measurement to Scope works. Scope refers back to the measurement by label. It restates the restriction to collected requests without repeating the method, and the caveat about cancelled readers is still in the same place.
- All protected items are unchanged: the \waittime macro, eq:days and its notation, the labels sec:measure, sec:limits, eq:days and tab:example, the citation key register, the table value 3, the TODO comment and the anonymous author line.
- Issue for the author (no edit made): the title promises 'clocks', plural, but the paper defines only one, eligible days. There is no conclusion, so the promise is never followed up.
- Issue for the author (no edit made): the paper does not define T_i, the values I_{it} can take, or what counts as an invitation or a collection. A reader needs these to repeat the count.

## Scientific concerns already in the source

- T_i is never defined. A reader cannot tell whether the sum runs from request to collection, from first invitation to collection, or over some fixed window. Without that, W_i cannot be reproduced. This is a methodological gap to raise with the author; the editor should not supply a definition.
- Possible naming mismatch. The macro \waittime (W) suggests a wait time, but eq:days counts eligible days only. The evidence file treats request-to-collection time and eligible time as distinct quantities whose difference is the analytic target. The author should confirm that W is meant to denote eligible time. Otherwise readers may take W_i for the elapsed wait.
- Population boundary differs between evidence and manuscript. The evidence excludes 'open requests' and restricts to adult readers at participating branches in the sampling week, with repeat invitations linkable by request identifier. The Scope section mentions only cancelled readers. Whether open (still-pending) requests and the other sampling restrictions also bound the measurement is unstated. This should be raised with the author, not added by the editor.
- Unit ambiguity for 'Alder'. The table labels Alder a request. The evidence also describes Alder as being 'ranked first ... and seventh', which reads like a branch or unit of comparison. The author should confirm what Alder denotes.
- The relation between 'invitation is active' (C1) and 'request i was eligible on day t' (C4) is implied but not stated. In particular, the text does not say how days with multiple or repeated invitations are counted.
- The reference is explicitly fictional ('Fictional reference for this software test'), and the evidence file is synthetic. Before any real submission the citation must be replaced. The TODO about an archived register remains unresolved.
- sections/measure.tex, Equation (1): The original does not define T_i or specify the starting day of the summation. The observation interval is therefore incomplete.
- sections/measure.tex, line 2: The cited register is fictional. The supplied evidence confirms that the indicator counts eligible calendar days for collected requests, but does not independently establish the active-invitation definition.
- sections/measure.tex leaves T_i and the starting point of the counting interval undefined, which limits reproducibility.
- The supplied synthetic evidence confirms the eligible-day count for collected requests and the Alder example, but does not independently establish the active-invitation definition attributed to the fictional register.

## Outstanding issues

- None recorded.
