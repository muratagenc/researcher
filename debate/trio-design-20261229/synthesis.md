# Researcher v1: boss-trio design round, 2026-12-29 (synthesis)

Answers: `claude.md` (Opus, no tools), `grok.md` (grok-4.7, read-only tools), `gemini.md` (gemini-4-carbon-high, no
tools, content inline), each written without seeing the others. **Verdict: BUILD WITH CHANGES (3 of 3).**

## Agreed by all three (adopt)

1. **Sources:** OpenAlex + arXiv. No Semantic Scholar. Crossref is not a primary source (Claude: DOI fallback
   only; Gemini: drop; Grok: keep). Deduplicate by DOI, then normalised title; rebuild OpenAlex abstracts from the
   inverted index; a missing abstract stays missing.
2. **Team output:** one fenced JSON block per step, validated against a schema in the repo; one retry with the
   error; then the step fails and the run writes a partial report. No line forms, no second parser. Prose outside
   the block is kept for the report, never parsed.
3. **Citations:** cited ids must exist; numbers must carry a citation; a cited number that does not appear in that
   source's title/abstract is flagged (not blocked, abstracts often omit figures). Grok: unknown ids and uncited
   numbers fail the state-of-the-art step. Gemini: the chosen baseline number needs a verbatim abstract quote.
   Every report says: abstract-level review, full papers unread.
4. **Code decides the result, never the team:** the sub-project must write a fixed metrics file; baseline and
   candidate go through the SAME evaluate function with the same parameter file; the baseline must first reproduce
   the reported number (or a known limit) within a tolerance, else the verdict is "uncalibrated / inconclusive";
   "candidate better in this model" only if the margin beats the seed spread. Numbers in the report are copied by
   code from the metrics file.
5. **Novelty check:** before calling a candidate NEW, search again with its key terms; close matches mark it
   "possibly known".
6. **Reproducibility:** cache raw API responses in the run folder; `manifest.json` with team version and mode,
   queries, timestamps, sandbox limits, seed, code hash; resume uses the frozen sources.
7. **brainstorm:** feature-detect `--brainstorm`, fall back to debate; record the mode.
8. **Benchmark-study mode (dtv8 paper):** v2 or a separate tool; dtv8-pilot already serves the paper.

## Majority (2 of 3; adopt)

9. **The team stays text-only (Grok, Gemini):** no team `--build --test`. The team writes the sub-project files as
   JSON/text; the researcher writes them to disk and runs them itself in `sharedlib.sandbox` (network off), with a
   capped number of fix retries. (Claude kept the team build but asked for sandbox writes limited to the
   sub-project.) This also honours the hard rule that test running belongs to the researcher.
10. **Untrusted evidence (Claude, Grok):** the evidence pack is delimited data; instructions inside it are not
    instructions; strip control-like lines.
11. **A read-only review call before results (Claude, Gemini):** the test design / code is audited for hardcoded
    boosts and broken physical bounds before it runs.
12. **Per-step budgets that can stop a step mid-way (Claude, Grok);** sandbox needs CPU/disk limits, not only a
    wall timeout (Grok: `sharedlib.sandbox` has a wall timeout only).
13. **Notification is not part of the open-source core (Grok, Gemini):** the core writes REPORT.md and an exit
    status; a notify hook in local config sends it (PhoneLink here, kept out of the repo).

## Single proposals (worth taking)

- Gemini: `HYPOTHESIS_ONLY` exit when the question cannot be tested honestly with a small offline script.
- Gemini: drop retracted works (OpenAlex `is_retracted`).
- Grok/Claude: `--plan-only` / dry-run mode and fixture APIs, so unit tests never touch the network.
- Claude: test only the top candidate in v1; list the rest.
- Gemini: numbered attempt folders instead of a git repo per sub-project.
