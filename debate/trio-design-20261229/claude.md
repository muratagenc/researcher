# Researcher v1: review (Claude)

## 1. The 7 open questions

**Q1. Search sources:** Use OpenAlex and arXiv for v1. OpenAlex already includes Crossref metadata, so Crossref should only be used to resolve a DOI when OpenAlex has no record. Semantic Scholar can be an optional fourth source, off by default, with backoff. Its unauthenticated limits are shared and strict [unverified current numbers]. Deduplicate by DOI, then by normalised title. No other free source is worth the work for v1.

**Q2. Parsing team outputs:** Use JSON only, in exactly one fenced block per step, validated against a small JSON Schema kept in the repo. If validation fails, re-ask once with the error message. If it fails again, the step fails and the run writes a partial report. Line forms would give two parsers and two failure modes, so drop them. Prose outside the block is kept for the report but never parsed.

**Q3. Citation checking:** Existence checks alone are not enough. Add a cheap check: every number with a unit that cites `Sx` must appear in Sx's title or abstract (normalised, small tolerance). If it doesn't, flag it as "not in abstract", but don't block, because abstracts often leave numbers out. The report should show the flag count. This catches most invented figures at almost no cost.

**Q4. Test sub-project constraints:** Constrain it tightly:
- Python only, with a fixed preinstalled set (stdlib, numpy, scipy).
- Under about 1,500 lines.
- A required `results.json` matching a schema: metric, unit, baseline value, candidate value, parameters, seed, and model assumptions.

Code decides who won, not the team:
- **Baseline gate:** the model must first reproduce a known reference number (the cited SOTA, or a textbook limit such as Shockley-Queisser) within a set tolerance. If it can't, the verdict is "inconclusive".
- **Shared parameters:** baseline and candidate must use the same parameter file, and code checks this.
- **Default verdict:** "candidate better in this model" only if the margin is larger than the seed-to-seed spread. Otherwise "no evidence".

**Q5. dtv7 vs dtv8:** Use feature detection and fall back to debate. Record the team version and mode in the run manifest. Waiting for a release blocks the project for no gain.

**Q6. Benchmark-study mode:** Move it to v2, or keep it as a separate small tool. It is a different product: a fixed experiment grid with blind judging, not open-ended research. The E1 pipeline in dtv8-pilot already serves the paper. Merging the two now would double the scope of v1.

**Q7. Cuts and gaps:** See section 3.

## 2. Top 3 risks

**1. Honesty: the team can tilt the experiment toward its own candidate.**
The same team picks the candidate, writes both models, and chooses the parameters. A "win" can come from free parameters or from a weakened baseline.
*Fix:* the baseline-reproduction gate and shared-parameter check from Q4, plus a separate read-only team call that reviews the test design *before* results exist. Report "inconclusive" as a normal, expected outcome, and lead the report with the model's known omissions.

**2. Safety: prompt injection from abstracts, feeding a team that writes and runs code.**
Abstracts are untrusted text, and the same team later runs with `--build --test`. Turning the network off doesn't stop the code from writing outside `subproject/` or reading environment secrets.
*Fix:*
- Wrap the evidence pack as clearly delimited data, and tell the team that instructions inside it are not instructions.
- Let the sandbox write only to `subproject/`, with an empty environment and no home directory mounted.
- The researcher never runs any command taken from team output outside the sandbox.

**3. Reproducibility and runaway cost.**
Search results change daily, and one "team call" may hide many model calls inside it [unverified for dtv7/8]. A build/test loop can also burn the whole budget in step 5.
*Fix:*
- Snapshot raw API responses into the run folder and cache them, so `--resume` and re-runs use the same evidence.
- Write a `manifest.json` with the team version, query strings, timestamps, sandbox limits and the code git hash.
- Give each step its own call and time cap, with step 5 capped hardest.
- Let the budget kill a step mid-way, not only between steps.

## 3. What to cut and what v1 is missing

**Cut from v1:**
- Crossref as a primary source (keep it as a DOI fallback only).
- Semantic Scholar by default.
- Brainstorm-specific handling beyond the fallback.
- Benchmark mode.
- More than one tested candidate: test only the top one, and list the rest.

**Missing from v1:**
- **Novelty check:** search again with each candidate's key terms. If close matches turn up, mark the candidate "possibly known" rather than "NEW". Right now "new" means only "not in our 3-year pack".
- **Run manifest and response cache** (see risk 3).
- **JSON schemas in the repo**, with tests covering malformed team output.
- **Dry-run mode** (plan and search only, no team build) for cheap `proj test` runs and CI.
- **Report confidentiality:** state explicitly what PhoneLink sends, the report only, never raw sources or code.
- **Contact address:** a configurable contact in the User-Agent, defaulting to a project address. The draft already says this; just make it a config value, not a constant in code.

## 4. Verdict

**BUILD WITH CHANGES:**
1. JSON-only outputs with schema validation and one retry.
2. A check that cited numbers appear in the abstract (flag, don't block).
3. A `results.json` schema, the baseline-reproduction gate, a shared-parameter check, and a code-decided verdict where "inconclusive" is the default.
4. A pre-result design review call, separate from the build call.
5. Evidence treated as untrusted, and the sandbox limited to writing in `subproject/` with an empty environment.
6. Per-step budgets, budget kills mid-step, a response cache and `manifest.json`.
7. A novelty re-search before labelling a candidate "new".
8. Feature detection with fallback to debate, and the team version recorded.
9. Benchmark mode moved to v2; Crossref demoted to DOI fallback.

The core idea is sound: the team stays atomic, code copies the numbers, and the sandbox has no network. The main danger is a confident report built on a self-graded simulation. The changes above are mostly about preventing that.
