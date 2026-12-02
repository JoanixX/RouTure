"""Inventory an academic source delivery without copying or changing its files."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    """Hash a file in bounded-memory chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_inventory(source: Path) -> dict:
    """Verify raw assets and record inputs relevant to the planned migration."""
    manifest_path = source / "data" / "raw" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    expected_files = manifest["files"]
    if not expected_files:
        raise ValueError("The source raw-data manifest contains no files.")

    raw_root = manifest_path.parent.resolve()
    checks = []
    for name, expected_hash in sorted(expected_files.items()):
        target = (raw_root / name).resolve()
        if not target.is_relative_to(raw_root):
            raise ValueError(f"Raw-data entry escapes the source directory: {name}")
        actual_hash = sha256(target)
        if actual_hash != expected_hash:
            raise ValueError(f"Raw-data hash mismatch: {name}")
        checks.append({"path": f"data/raw/{name}", "sha256": actual_hash})

    selected = set()
    for directory in ("src", "tests", "data/raw", "data/tp_original", ".github"):
        selected.update(
            path for path in (source / directory).rglob("*")
            if path.is_file() and "__pycache__" not in path.parts
        )
    for pattern in ("results/*.csv", "results/*.json"):
        selected.update(source.glob(pattern))
    for name in (
        "app.py", "pyproject.toml", "requirements.txt", "requirements.lock.txt",
        "README.md", "REFERENCIAS_VERIFICADAS.md", "paper/main.tex",
    ):
        path = source / name
        if path.is_file():
            selected.add(path)

    records = [
        {
            "path": path.relative_to(source).as_posix(),
            "size_bytes": path.stat().st_size,
            "sha256": sha256(path),
        }
        for path in sorted(selected, key=lambda item: item.relative_to(source).as_posix())
    ]
    fingerprint = hashlib.sha256(
        json.dumps(records, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return {
        "schema_version": 1,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_repository": "https://github.com/joako-baneado/robustez-vial-surco-lamolina",
        "source_kind": "local_academic_delivery",
        "source_data_license": manifest.get("license"),
        "source_code_license_files": [
            path.name for path in sorted(source.iterdir())
            if path.is_file() and path.name.upper().startswith(("LICENSE", "LICENCE", "COPYING"))
        ],
        "raw_manifest_verified": True,
        "raw_asset_checks": checks,
        "inventory_fingerprint": fingerprint,
        "file_count": len(records),
        "total_bytes": sum(record["size_bytes"] for record in records),
        "files": records,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", type=Path, default=Path("docs/source-inventory.json"))
    args = parser.parse_args()
    inventory = build_inventory(args.source.resolve(strict=True))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_suffix(args.output.suffix + ".tmp")
    temporary.write_text(json.dumps(inventory, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(args.output)
    print(f"Inventoried {inventory['file_count']} source files; verified {len(inventory['raw_asset_checks'])} raw assets.")


if __name__ == "__main__":
    main()
