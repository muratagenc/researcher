"""The test sub-project: the team writes the MODEL, the researcher owns the HARNESS that runs it.

Contract for the team's code: a file `model.py` with
    def evaluate(params: dict, seed: int) -> float     # the target metric for one configuration
Baseline and candidate are two parameter sets in `params.json` ({"baseline": {...}, "candidate": {...}}) and go
through the SAME evaluate(). The harness (written by this module, not by the team) runs both for several seeds and
writes `metrics.json`; code then decides the verdict (checks.verdict). Python standard library only, size-capped,
and it runs only inside a sandbox without network (no sandbox = no run, never unsandboxed).
"""
from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path
from typing import Callable

MAX_FILES, MAX_BYTES, MAX_LINES = 8, 80_000, 1500
NAME = re.compile(r"^[A-Za-z0-9_]+\.(py|json|md)$")
SEEDS = 5

HARNESS = '''"""Written by the researcher (not by the team): runs model.evaluate on both parameter sets."""
import json, math, sys
sys.path.insert(0, ".")
from model import evaluate
params = json.load(open("params.json"))
out = {"baseline": [], "candidate": [], "errors": []}
for arm in ("baseline", "candidate"):
    for seed in range(%(seeds)d):
        try:
            v = float(evaluate(dict(params[arm]), seed))
            if math.isfinite(v):
                out[arm].append(v)
            else:
                out["errors"].append(f"{arm} seed {seed}: not finite")
        except Exception as e:
            out["errors"].append(f"{arm} seed {seed}: {type(e).__name__}: {e}"[:300])
json.dump(out, open("metrics.json", "w"))
print(json.dumps(out))
'''


def check_files(files: dict) -> list:
    """Problems with the team's files (empty = acceptable)."""
    probs = []
    if "model.py" not in files:
        probs.append("model.py is missing")
    if len(files) > MAX_FILES:
        probs.append(f"too many files ({len(files)} > {MAX_FILES})")
    total = sum(len(str(v).encode()) for v in files.values())
    lines = sum(str(v).count("\n") + 1 for v in files.values())
    if total > MAX_BYTES or lines > MAX_LINES:
        probs.append(f"too large ({total} bytes, {lines} lines; caps {MAX_BYTES} / {MAX_LINES})")
    for name, body in files.items():
        if not NAME.match(name) or name in ("harness.py", "metrics.json", "params.json"):
            probs.append(f"file name not allowed: {name!r}")
            continue
        if name.endswith(".py"):
            try:
                tree = ast.parse(str(body))
            except SyntaxError as e:
                probs.append(f"{name}: syntax error line {e.lineno}")
                continue
            local = {Path(n).stem for n in files if n.endswith(".py")}
            for node in ast.walk(tree):
                mods = []
                if isinstance(node, ast.Import):
                    mods = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                    mods = [node.module.split(".")[0]]
                for m in mods:
                    if m not in sys.stdlib_module_names and m not in local:
                        probs.append(f"{name}: imports {m!r} (only the Python standard library is available)")
                    if m in ("socket", "urllib", "http", "subprocess", "ctypes", "multiprocessing"):
                        probs.append(f"{name}: imports {m!r} (not allowed in a model)")
            if name == "model.py" and not any(isinstance(n, ast.FunctionDef) and n.name == "evaluate"
                                              for n in tree.body):
                probs.append("model.py has no top-level def evaluate(params, seed)")
    return probs


def write(folder: Path, files: dict, params: dict) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    for name, body in files.items():
        (folder / name).write_text(str(body))
    (folder / "params.json").write_text(json.dumps(params, indent=1))
    (folder / "harness.py").write_text(HARNESS % {"seeds": SEEDS})
    return folder


def sandbox_runner() -> Callable | None:
    """sandbox.run(cmd, workdir, network=False, timeout=...) -> (code, out), or None when no sandbox is available.
    Uses the house sandbox (bubblewrap) when present; the open-source core never runs model code without one."""
    try:
        from sharedlib import sandbox                                   # type: ignore
    except ImportError:
        return None
    ok, _ = sandbox.check()
    if not ok:
        return None

    def run(cmd, workdir, timeout):
        r = sandbox.run(cmd, workdir, network=False, timeout=timeout)
        return r.code, r.out
    return run


def run(folder: Path, runner: Callable | None, *, timeout: float = 900, cpu_s: int = 600) -> dict:
    """Run the harness in the sandbox with CPU, file-size and memory limits. Returns the metrics (or errors)."""
    if runner is None:
        return {"baseline": [], "candidate": [], "errors": ["no sandbox available: the model was not run"]}
    limits = f"ulimit -t {cpu_s} -f 200000 -v 4000000; exec python3 harness.py"
    code, out = runner(["bash", "-c", limits], folder, timeout)
    try:
        m = json.loads((folder / "metrics.json").read_text())
    except (OSError, json.JSONDecodeError):
        m = {"baseline": [], "candidate": [], "errors": [f"harness exit {code}: {out[-600:]}"]}
    m["exit_code"] = code
    return m
