I'll read the global rules and the draft design first, then review the seven questions against the actual project context.

The draft and house rules are in. Next I’ll inspect the researcher skeleton and the team/sandbox APIs the design depends on, without reading the other reviewers’ answers.

**Verdict: BUILD WITH CHANGES.** The pipeline shape is right. v1 is not safe to code until citation checks, a code-owned test harness, and parse-or-fail JSON are in the design.

## 1. Open questions

**1. Search sources.** OpenAlex + arXiv + Crossref is enough for v1. Skip Semantic Scholar (keyless rate limits are tight [unverified current numbers]). Add PubMed later if the first goals are biomedical. Dedup by DOI. Rebuild OpenAlex abstracts from the inverted index. Treat a missing abstract as missing, and never invent one.

**2. Team output shape.** JSON is the source of truth. Ask for one fenced JSON object per step, parse with `sharedlib.llmjson`, validate a schema, retry once, then fail the step. Keep line forms only inside the team’s own brainstorm ledger. The report can be Markdown for humans plus a `report.json` sidecar that code checks.

**3. Citation checking.** Id-exists plus “numbers carry a citation” is too weak. Also check that a cited number appears in that source’s title or abstract (normalised, small tolerance, same unit as the plan). Flag a miss; do not hard-fail, because abstracts often omit the headline figure. Hard-fail unknown ids and uncited numbers in the state-of-the-art step. Stamp every report: abstract-level review, full papers unread.

**4. Test sub-project.** Constrain it hard. Python 3, standard library only (sandbox has no network, so no pip). Cap files, lines, wall time, CPU, and disk. The researcher writes the harness: same inputs, baseline and candidate, required `metrics.json`. Code applies the plan’s “better” rule and copies those numbers into the report. The team may write the model and later explain the result. It does not grade the win.

**5. dtv8 / brainstorm.** Feature-detect and fall back to debate. `team.latest()` is dtv7 today (dtv7 is RELEASED; dtv8 is not). Requiring dtv8 would block v1 and fight the “newest released team” rule. Debate can still return a ranked JSON list.

**6. Benchmark-study mode.** v2. That is a paper runner. The E1 pipeline already lives in dtv8-pilot. Folding it into Researcher v1 doubles the product. If the paper needs more runs soon, keep using dtv8-pilot.

**7.** See sections 3 and 4.

## 2. Top 3 risks

**1. Honesty of results.** Search is abstracts only, so “best reported PCE = 26% [S3]” can be invented, mis-copied, or taken from a snippet. The team then writes the report.  
**Fix:** code builds the evidence pack, checks ids and numbers as in Q3, copies test numbers from `metrics.json`, and fills a report skeleton. The team writes prose around locked fields. Banner: model result, abstract-level sources, physics left out.

**2. Parsing.** Free-form consensus text will break `plan.json` / `candidates.json` and silently drop fields.  
**Fix:** schema per step, one retry with the parse error, then stop with a partial report. Never guess a missing metric or candidate.

**3. Self-graded, unconstrained tests, plus runaway cost.** Draft step 5 uses team `--build --test`. That puts test running inside the team, against the hard rule. Current `sharedlib.sandbox` has a wall timeout only; it has no CPU or disk cap. A solar-cell “simulation” can be a toy that prints a win, or a job that fills the disk.  
**Fix:** researcher owns the harness and the compare; sandbox wrapper adds CPU and disk limits; default `--max-team-calls` and `--budget-hours`; refuse a sub-project that does not emit the required metrics file.

Also treat abstracts as untrusted text. They can carry instructions into a team that later writes code. Strip control-like lines from the evidence pack, and keep the build brief limited to the chosen candidate plus the harness contract.

## 3. Cut from v1 / missing from v1

**Cut:** benchmark mode; Semantic Scholar; full-text download; requiring brainstorm; PhoneLink as a required send; team `--test`; “own git” as a v1 must-have (a folder plus checkpoint is enough).

**Missing:**
- Source dedup, raw API cache, and a query log (reproducibility).
- Fallback queries taken from the goal if the team’s queries return nothing.
- Novelty check: candidate title/formula against source titles and abstracts; flag likely repeats.
- Default budgets, `--plan-only`, and a dry run on fixture APIs (no live net in unit tests).
- Public MIT interface: team command and notify hook in config. `sharedlib.team.latest()` and PhoneLink are house wiring, not the open-source core.
- OpenAlex contact email in local config, kept out of the repo.
- Clear stop if the sandbox check fails (already the sandbox rule: never run the code unsandboxed).

## 4. Changes required before code

1. JSON schema + parse-or-fail for plan, candidates, and report sidecar.  
2. Citation checks: hard-fail bad ids and uncited numbers; flag numbers absent from the abstract.  
3. Researcher-owned harness, `metrics.json`, code decides win/lose.  
4. Python stdlib sub-project with size caps; researcher runs tests in the sandbox; add CPU and disk limits.  
5. Feature-detect brainstorm; debate fallback.  
6. Benchmark mode out of v1.  
7. Generic team/notify config for the public repo; house adapters stay local.

With those changes, v1 can do one honest loop: plan, search, cite, propose, run a small model comparison, and report what the model did and did not show.
