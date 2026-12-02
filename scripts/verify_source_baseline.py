"""Run source regression tests and verify published individual-closure calculations."""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", type=Path, default=Path("evidence/source-baseline.json"))
    args = parser.parse_args()
    source = args.source.resolve(strict=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    environment = {**os.environ, "PYTHONPATH": str(source / "src"), "PYTHONDONTWRITEBYTECODE": "1"}
    started = time.perf_counter()
    log_path = args.output.with_suffix(".log")
    print("Running source tests; progress is written to the baseline log.", flush=True)
    with log_path.open("w", encoding="utf-8") as log:
        test_run = subprocess.run(
            [sys.executable, "-u", "-B", "-m", "pytest", "-vv", "-p", "no:cacheprovider", "tests"],
            cwd=source, env=environment, stdout=log, stderr=subprocess.STDOUT, timeout=240,
        )
    test_output = log_path.read_text(encoding="utf-8", errors="replace")
    if test_run.returncode:
        raise SystemExit(f"Source tests failed; see {args.output.with_suffix('.log')}")

    sys.dont_write_bytecode = True
    sys.path.insert(0, str(source / "src"))
    import numpy as np
    import osmnx as ox
    import pandas as pd
    from vial.metrics import ODPanel, RoadNetwork

    comparisons = []
    for area in ("conjunta", "surco", "molina"):
        graph = ox.load_graphml(source / "data/raw" / f"{area}.graphml")
        network = RoadNetwork(graph)
        serialized = json.loads((source / "results" / f"od_{area}.json").read_text(encoding="utf-8"))
        baseline = np.array([[np.inf if item is None else item for item in row] for row in serialized["baseline"]])
        recomputed = network.distances(serialized["origins"], serialized["destinations"])
        np.testing.assert_allclose(recomputed, baseline, rtol=1e-10, atol=1e-9)
        panel = ODPanel(serialized["origins"], serialized["destinations"], baseline)
        max_error = 0.0
        count = 0
        for kind in ("node", "edge"):
            frame = pd.read_csv(source / "results" / f"{kind}_cases_{area}.csv")
            for row in frame.to_dict("records"):
                removed = [int(row["node"])] if kind == "node" else []
                closed = json.loads(row["arcs_json"]) if kind == "edge" else []
                values = {
                    **network.components(removed, closed),
                    **panel.evaluate(network.distances(panel.origins, panel.destinations, removed, closed)),
                }
                for metric, actual in values.items():
                    expected = row[metric]
                    np.testing.assert_allclose(actual, expected, rtol=1e-10, atol=1e-9, equal_nan=True)
                    if np.isfinite(actual) and np.isfinite(expected):
                        max_error = max(max_error, abs(actual - expected))
                count += 1
        comparisons.append({"source_area": area, "cases_verified": count, "max_absolute_error": max_error})

    report = {
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "passed": True,
        "test_summary": next(line for line in reversed(test_output.splitlines()) if "passed" in line),
        "relative_tolerance": 1e-10,
        "absolute_tolerance": 1e-9,
        "comparisons": comparisons,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "python_version": sys.version.split()[0],
        "packages": {name: importlib.metadata.version(name) for name in (
            "numpy", "scipy", "networkx", "shapely", "osmnx", "pandas", "streamlit", "pytest",
        )},
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
