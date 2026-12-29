### 1. Answers to the 7 Open Questions

1. **Search sources:** **Use OpenAlex + arXiv only; drop Crossref and skip Semantic Scholar.** OpenAlex already indexes Crossref works with abstracts (stored as inverted indexes that code must rebuild [unverified]), whereas Crossref often omits abstracts and keyless Semantic Scholar hits strict shared-IP rate limits [unverified].
2. **Output structure:** **One format only: fenced JSON blocks for `plan`, `sota`, and `candidates`; Markdown with code-injected metric slots for `REPORT.md`.** Supporting two formats doubles parser bugs. Validate flat schemas with Python's `json` module plus at most one automatic repair retry.
3. **Citation checking:** **Verify against abstract text via verbatim quotes.** Checking only valid `S_i` tags lets models attach real IDs to misquoted or memorized numbers. Require each SOTA numeric claim to include an exact substring from `S_i`'s abstract (`quote in abstract`: hard gate for the chosen baseline, `[unverified-in-abstract]` flag elsewhere).
4. **Test sub-project & grading:** **Constrain tightly (Python 3 only, prebuilt sandbox packages like `numpy`/`scipy` [unverified], <=500 LOC, required `results.json`) and decide victory in Researcher code, never via the team.** Pass baseline and candidate configs into the *same* `evaluate(params)` function; code checks improvement using `plan.json`'s metric direction only after `baseline_simulated` matches literature `baseline_reported` within tolerance.
5. **dtv7 vs. dtv8:** **Feature-detect `--brainstorm` [unverified] and fall back to `debate`.** Blocking v1 on dtv8 creates a release bottleneck; fallback honors `team.latest()` today and adopts brainstorm automatically once dtv8 ships.
6. **Benchmark-study mode:** **Defer to v2 (or keep in a separate tool).** Factorial benchmarking shares zero domain logic with literature search or physical simulation, and comparing arms (`dtv7` vs. `dtv8`) requires pinning team versions—violating the hard rule to only call `team.latest()`.
7. **Cut vs. missing:** **Cut** benchmark mode, PhoneLink/the owner delivery, Crossref, dual parsers, and sub-project Git. **Add** a targeted novelty search, simulatability gate, calibration + adversarial code audit, deduplication/retraction checks, and a run manifest (details in Section 3).

---

### 2. Top 3 Risks and Concrete Fixes

1. **Tautological simulations (Honesty of results):**
   When the same team proposes a candidate ("+8% gain from mechanism X") and writes the simulation, models routinely bake that assumption into an algebraic multiplier or `if candidate:` branch—especially since abstracts lack full baseline equations.
   *Fix:* Enforce a **shared-evaluator contract** (`evaluate(config)` runs identical code on `baseline.json` and `candidate.json`), a **calibration gate** (`baseline_simulated` must match Step 3's `baseline_reported` within tolerance, else label the verdict `UNCALIBRATED_TOY_MODEL`), and one read-only **adversarial code-audit** team call checking for hardcoded boosts and violated physical bounds.

2. **`team --build --test` breaks the atomic-team rule (Safety & Cost/runaway):**
   Hard Rule 1 keeps sub-project creation and test execution outside the team, yet Step 5 calls the team with `--build --test`. Internal team builds [unverified] could execute code outside `sharedlib.sandbox` (with network enabled) and burn unbounded internal retries counted as "1 team call."
   *Fix:* Keep all team calls **read-only text-in/text-out**. Researcher writes emitted files, executes `sharedlib.sandbox` itself (network OFF, CPU/RAM/disk/PID limits), caps fix retries at `K=2`, and tracks token/cost usage (if exposed by `sharedlib.team` [unverified]) alongside wall time.

3. **Non-reproducible runs and mixed-version `--resume` (Reproducibility):**
   Live API rankings shift daily, and `team.latest()` changes whenever a new `dtvN` releases—so `--resume` can mix `dtv7` and `dtv8` mid-study.
   *Fix:* Write `manifest.json` at run start pinning the resolved team version, sandbox hash, RNG seed, and SHA-256 of frozen `sources.jsonl`. Fail `--resume` on team-version mismatch, and add `--from-sources <path>` for deterministic offline replay.

---

### 3. What to Cut from v1, and What v1 Is Missing

**Cut from v1:**
- **Benchmark-study mode:** Separate product; conflicts with `team.latest()`.
- **"Sent to the owner by PhoneLink":** Violates MIT generic rules (personal data and external dependency). Emit `REPORT.md` + exit status; notify in an external wrapper script.
- **Crossref search & dual parsers:** Redundant maintenance surface.
- **Sub-project `git init`:** Numbered snapshot folders (`attempt_1/`, `attempt_2/`) inside `runs/<id>/` are simpler.

**Missing from v1:**
- **Targeted novelty search (between Steps 4 and 5):** "Not in `S1..Sn`" only checks ~30 abstracts. Run an automated OpenAlex/arXiv query for the top candidate's specific mechanism before simulating already-published work.
- **Simulatability gate:** Wet-lab, clinical, or heavy-DFT questions cannot be tested honestly by small offline Python scripts; allow a clean `HYPOTHESIS_ONLY` report after Step 4.
- **Deduplication & retraction filter (Step 2):** Merge arXiv preprints with published DOIs to preserve the evidence byte cap, and drop retracted works (`is_retracted` in OpenAlex [unverified]).

---

### 4. Final Verdict

**BUILD WITH CHANGES:**
1. Remove benchmark-study mode and hardcoded the owner/PhoneLink delivery from v1.
2. Remove `--build --test` from team calls; keep the team text-only and handle file creation and sandbox execution inside Researcher.
3. Require verbatim abstract quote verification for SOTA baseline numbers, plus OpenAlex/arXiv deduplication and retraction filtering.
4. Add a post-Step-4 automated novelty check query and a `HYPOTHESIS_ONLY` exit when honest simulation is infeasible.
5. Enforce a shared `evaluate(config)` contract, literature-baseline calibration gate, and read-only adversarial code audit in Step 5.
6. Pin resolved team version, seeds, and frozen sources in `manifest.json`, with feature-detected fallback from `--brainstorm` to `debate`.
