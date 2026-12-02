"""Import verified source data under English artifact names; leave the delivery intact."""

from __future__ import annotations

import argparse
import csv
import json
import shutil
from pathlib import Path

from inventory_source import build_inventory
from routure.data.snapshot import file_hash


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    args = parser.parse_args()
    source = args.source.resolve(strict=True)
    inventory = build_inventory(source)
    root = Path(__file__).resolve().parents[1]
    target = root / "data"
    if (target / "dataset.json").exists():
        raise SystemExit("A dataset already exists; use an explicit versioned migration instead of overwriting it.")
    (target / "raw").mkdir(parents=True, exist_ok=True)
    (target / "processed").mkdir(exist_ok=True)
    files = {}

    def record(path):
        files[path.relative_to(root).as_posix()] = file_hash(path)

    for name in ("boundaries.geojson", "pois.geojson", "queries.json", "manifest.json"):
        destination = target / "raw" / ("source-manifest.json" if name == "manifest.json" else name)
        shutil.copyfile(source / "data/raw" / name, destination)
        record(destination)
    areas = {}
    for area_id, original in (("combined", "conjunta"), ("surco", "surco"), ("la_molina", "molina")):
        graph = target / "raw" / f"{area_id}.graphml"
        shutil.copyfile(source / "data/raw" / f"{original}.graphml", graph)
        record(graph)
        panel = target / "processed" / f"legacy-od-{area_id}.json"
        shutil.copyfile(source / "results" / f"od_{original}.json", panel)
        record(panel)
        facilities = target / "processed" / f"facilities-{area_id}.json"
        with (source / "results" / f"pois_{original}.csv").open(encoding="utf-8-sig", newline="") as stream:
            records = [
                {"kind": row["amenity"], "node_id": str(row["nearest_node"]),
                 "name": row.get("name") or None, "snap_distance_m": float(row["snap_distance_m"])}
                for row in csv.DictReader(stream)
            ]
        facilities.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        record(facilities)
        centrality = target / "processed" / f"centrality-{area_id}.csv"
        shutil.copyfile(source / "results" / f"centrality_{original}.csv", centrality)
        record(centrality)
        areas[area_id] = {
            "graph_path": graph.relative_to(root).as_posix(),
            "panel_path": panel.relative_to(root).as_posix(),
            "panel_version": "legacy-seed42-48x32",
            "facilities_path": facilities.relative_to(root).as_posix(),
            "centrality_path": centrality.relative_to(root).as_posix(),
        }
    context = target / "raw/context.graphml"
    shutil.copyfile(source / "data/raw/context.graphml", context)
    record(context)
    manifest = {
        "schema_version": 1,
        "dataset_version": "osm-lima-20261128",
        "source_repository": inventory["source_repository"],
        "source_inventory_fingerprint": inventory["inventory_fingerprint"],
        "license": inventory["source_data_license"],
        "crs": "EPSG:32718",
        "context_graph_path": context.relative_to(root).as_posix(),
        "areas": areas,
        "files": dict(sorted(files.items())),
    }
    temporary = target / "dataset.json.tmp"
    temporary.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    temporary.replace(target / "dataset.json")
    print(f"Imported {len(files)} verified artifacts for {len(areas)} areas.")


if __name__ == "__main__":
    main()
