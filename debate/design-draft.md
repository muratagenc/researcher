# Researcher v1: draft design (for the boss-trio round)

Draft by Claude, 2026-12-29, for review by Claude, Grok and Gemini before any code. the owner (2026-12-27 23:14): a
self-managing research orchestrator. Example goal: "highest-performance solar cell material / chemical / physical
structure". It must (1) search the latest and ongoing research online, (2) have the team propose a NEW candidate from
that evidence, (3) create a SUB-PROJECT that tests the idea (simulation or calculation code), and (4) report.
the owner 2026-12-28: it should also run the dtv8 comparison examples for the dtv8 paper.

Hard rules:
- The debate team stays atomic (one job: debate and find the best answer). Search, sub-project creation and test
  running belong to the researcher, never inside the team.
- The researcher calls the newest RELEASED team through `sharedlib.team.latest()`; never a hard-coded dtvN.
- Open source (MIT), generic: no model or vendor names in the logic, no personal data in the repo.
- House rules: own folder, no dependency on other projects, shared code goes into sharedlib, `proj test` before done.
- No team = stop (sharedlib.team NO_TEAM exit 3): never answer with local models alone.

## Pipeline (one "study" = one goal)

`python3 -m researcher run "<goal>" [--budget-hours H] [--max-team-calls N]` creates `runs/<stamp>-<slug>/`:

1. **Plan** (team, debate, read-only, 1 round): turn the goal into a measurable target (metric, unit, what
   "better" means), 3-6 search queries, and what a test sub-project could compute. Output parsed into `plan.json`.
2. **Search** (code, no model): free scholarly APIs without keys: OpenAlex (works, sorted by date and citations),
   arXiv (newest preprints), Crossref (metadata). Keep the last N years (default 3) plus the most cited older works.
   Each source gets an id `S1..Sn` with title, authors, year, venue, DOI/URL, abstract. Saved as `sources.jsonl` and
   rendered as an evidence pack (byte cap). Full texts are not downloaded in v1 (licences, size).
3. **State of the art** (team, debate, read-only): from the evidence pack only, what is the best reported result
   and by which approach; every claim must cite source ids. Code checks that cited ids exist (unknown ids are
   flagged; uncited numbers are flagged).
4. **Candidates** (team, brainstorm if the team supports `--brainstorm`, else debate): propose NEW candidates
   that the sources do not already report, each with the mechanism, expected gain, and how to test it cheaply.
   Ranked list kept in `candidates.json`.
5. **Test sub-project** (team, debate with `--build --test`): for the top candidate, the team writes a small
   simulation/calculation project in `runs/<id>/subproject/` (own git, own tests) that compares the candidate with
   the best reported baseline under the same model. Tests and the experiment run in `sharedlib.sandbox` with the
   network OFF. Limits: wall time, CPU time, disk.
6. **Report** (team writes, code checks): `REPORT.md` with goal, sources (with links), state of the art,
   candidates, the test design, the numbers the sub-project produced (copied by code from its output file, not
   typed by a model), limitations, and what a real lab test would need. Sent to the owner by PhoneLink.

Every step writes a checkpoint; `run --resume <run>` continues after a crash. Team calls and wall time are counted
against the budget; when it runs out the study stops cleanly with a partial report.

## Safety and honesty
- Simulation results are labelled as model results, never as physical facts. The report says which physics the
  model leaves out.
- No paid services, no accounts, no API keys in v1. Polite API use (OpenAlex "polite pool" needs an e-mail in the
  User-Agent: use a generic project contact, not a personal address).
- Sub-project code runs only in the sandbox; the researcher never installs packages system-wide.

## The dtv8 paper task (second use case)
A "benchmark study" mode: given a study spec (tasks, arms, runs per cell), the researcher runs the team on each
cell, judges blind, analyses and writes a report: the E1 pipeline from dtv8-pilot, generalised. v1 or v2?

## Open questions for the design round
1. Search sources: OpenAlex + arXiv + Crossref enough for v1? Semantic Scholar (rate limits)? Anything else free?
2. How should the team's outputs be structured so code can parse them reliably (plan, candidates, report)? JSON
   blocks, line forms like brainstorm's, or both?
3. Citation checking: is "cited ids exist + numbers carry a citation" enough, or must code check that a cited
   number actually appears in that source's abstract?
4. Test sub-project: how much should the researcher constrain it (language, size, required output file with
   metrics), and how is "the candidate beat the baseline" decided without the team grading its own work?
5. dtv8 is not RELEASED yet, so `team.latest()` is dtv7 (no brainstorm mode). Use feature detection and fall back
   to debate, or require dtv8 released before Researcher v1 runs?
6. Benchmark-study mode for the dtv8 paper: in v1, or a v2 item?
7. What is missing, and what should be cut from v1?
