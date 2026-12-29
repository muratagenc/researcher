"""Honesty checks done by code, never by the team: citations against the sources, novelty, and the test verdict."""
from __future__ import annotations

import re
import statistics

NUM = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)\s*(%|percent|mA|mV|eV|nm|K|V|W)?", re.I)


def _norm(s: str) -> str:
    return " ".join((s or "").lower().split())


def number_in(text: str, value: float, rel_tol: float = 0.005) -> bool:
    """True if `value` appears in `text` as a number (small tolerance for rounding: 26.1 vs 26.10)."""
    for m in NUM.finditer(text or ""):
        try:
            x = float(m.group(1))
        except ValueError:
            continue
        if abs(x - value) <= max(abs(value) * rel_tol, 1e-9):
            return True
    return False


def check_citations(sota: dict, sources: dict) -> dict:
    """sota = the team's state-of-the-art JSON; sources = {sid: Source}. Returns
    {"unknown_ids": [...], "uncited_claims": [...], "not_in_abstract": [...], "baseline_verified": bool, "problems": [...]}.
    Unknown ids and an unverifiable baseline are problems; numbers missing from abstracts are flags."""
    out = {"unknown_ids": [], "uncited_claims": [], "not_in_abstract": [], "baseline_verified": False, "problems": []}
    best = sota.get("best") or {}
    items = [("best", best.get("approach", ""), best.get("sources") or [], best.get("value"), best.get("quote", ""))]
    for i, c in enumerate(sota.get("claims") or []):
        items.append((f"claims[{i}]", c.get("text", ""), c.get("sources") or [], None, ""))
    for where, text, sids, value, quote in items:
        bad = [s for s in sids if s not in sources]
        out["unknown_ids"] += [f"{where}: {s}" for s in bad]
        good = [sources[s] for s in sids if s in sources]
        nums = [float(m.group(1)) for m in NUM.finditer(text)] if value is None else [float(value)]
        if nums and not sids:
            out["uncited_claims"].append(f"{where}: {text[:120]}")
        for x in nums:
            if good and not any(number_in(s.title + " " + s.abstract, x) for s in good):
                out["not_in_abstract"].append(f"{where}: {x:g} not found in {', '.join(sids)}")
        if where == "best":
            quoted = bool(quote) and any(_norm(quote) in _norm(s.abstract + " " + s.title) for s in good)
            in_text = value is not None and any(number_in(s.title + " " + s.abstract, float(value)) for s in good)
            out["baseline_verified"] = bool(good) and (quoted or in_text)
    if out["unknown_ids"]:
        out["problems"].append("cites unknown source ids: " + "; ".join(out["unknown_ids"][:5]))
    if out["uncited_claims"]:
        out["problems"].append("numeric claims without a source: " + "; ".join(out["uncited_claims"][:3]))
    if not out["baseline_verified"]:
        out["problems"].append("the best reported value is not found in (or quoted from) the cited abstracts")
    return out


def novelty(candidate: dict, hits: list, min_terms: int = 2) -> list:
    """Sources (from a fresh search with the candidate's key terms) whose title+abstract contain at least
    `min_terms` of the key terms: possible prior work. Returns [{"sid"/"title"/"url"/"terms"}]."""
    terms = [t.lower() for t in candidate.get("key_terms") or [] if t.strip()]
    found = []
    for s in hits:
        text = (s.title + " " + s.abstract).lower()
        have = [t for t in terms if t in text]
        if len(have) >= min(min_terms, len(terms)) and have:
            found.append({"title": s.title, "url": s.url, "year": s.year, "terms": have})
    return found


def verdict(metrics: dict, *, better: str, reported_baseline: float | None, baseline_verified: bool,
            calib_tol: float = 0.10) -> dict:
    """The test result, decided by code from the harness metrics:
    metrics = {"baseline": [values per seed], "candidate": [values per seed]}.
    - UNCALIBRATED: the model's baseline is not within calib_tol (relative) of the reported best value, or the
      reported value itself could not be verified in the sources;
    - CANDIDATE_BETTER_IN_MODEL: candidate mean beats baseline mean by more than the seed spread of both;
    - NO_EVIDENCE: otherwise."""
    b, c = metrics.get("baseline") or [], metrics.get("candidate") or []
    if not b or not c:
        return {"verdict": "NO_RESULT", "why": "the model produced no values"}
    bm, cm = statistics.mean(b), statistics.mean(c)
    spread = max(statistics.pstdev(b) if len(b) > 1 else 0.0, statistics.pstdev(c) if len(c) > 1 else 0.0)
    out = {"baseline_mean": bm, "candidate_mean": cm, "seed_spread": spread, "reported_baseline": reported_baseline}
    if reported_baseline is None or not baseline_verified:
        return {**out, "verdict": "UNCALIBRATED", "why": "no verified reported baseline to calibrate against"}
    if abs(bm - reported_baseline) > abs(reported_baseline) * calib_tol:
        return {**out, "verdict": "UNCALIBRATED",
                "why": f"model baseline {bm:.4g} is not within {calib_tol:.0%} of the reported {reported_baseline:g}"}
    gain = (cm - bm) if better == "higher" else (bm - cm)
    if gain > 2 * spread and gain > 0:
        return {**out, "verdict": "CANDIDATE_BETTER_IN_MODEL", "gain": gain,
                "why": f"gain {gain:.4g} is larger than twice the seed spread {spread:.4g}"}
    return {**out, "verdict": "NO_EVIDENCE", "gain": gain, "why": "the gain is not larger than the seed spread"}
