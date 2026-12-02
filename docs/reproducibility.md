# Reproducibility

## Current implementation

RouTure currently provides the directed network engine, a validated scenario service, a verified frozen source snapshot, and regression tests. Streamlit views, HTTP routes, the expanded research protocol, and public deployment are still pending.

The runtime uses a labeled legacy OD panel to establish numerical equivalence with the academic delivery. Its 48 origins and 32 destinations must not be confused with the planned three 96 × 64 research panels. The response includes `panel_version` and its content fingerprint.

## Windows setup

Use Python 3.11 from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -c requirements.lock.txt -e ".[ui,api,research,dev]"
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check src scripts tests
```

`requirements.lock.txt` records resolved versions. Install the relevant package extras under those constraints instead of installing every pinned distribution directly: some transitive dependencies are platform-specific. A source install builds the project package for the target platform.

## Linux validation

The validation image installs the core and development groups from source and uses the same version constraints:

```bash
docker build -f Dockerfile.validation -t routure-validation:local .
docker run --rm routure-validation:local
```

This is a test image, not the planned API container. It does not expose a port. The workflow in `.github/workflows/core-checks.yml` additionally defines Windows and Linux core checks for future pushes; a local workflow file is not evidence that hosted CI has run.

## Scenario evaluation from Python

```python
from pathlib import Path

from routure.data import SnapshotRepository
from routure.services import ScenarioRequest, ScenarioService

repository = SnapshotRepository(Path("."))
service = ScenarioService(repository)
node_id = str(repository.area("combined").network.nodes[0])
request = ScenarioRequest.model_validate({
    "dataset_version": repository.dataset_version,
    "area_id": "combined",
    "closure": {"kind": "node", "target_id": node_id},
})
result = service.evaluate(request)
print(result["metrics"])
```

For a physical segment, use an ID from `repository.area(area_id).network.segments` and set `kind` to `segment`. Segment identifiers are stable for the same graph and are qualified by dataset version in the scenario request.

The repository checks all declared asset hashes, required area references, and OD baseline compatibility before returning an area's resources. Each response identifies its dataset, panel, implementation, and closure. Unknown targets are rejected and unavailable numerical values use `None`/JSON `null`.

## Recheck the original delivery

These commands require the original local delivery and the research/UI/development dependency groups:

```powershell
.\.venv\Scripts\python.exe -B scripts/inventory_source.py --source "<source-delivery>"
.\.venv\Scripts\python.exe -u -B scripts/verify_source_baseline.py --source "<source-delivery>"
```

The second command runs the original 13 tests and recomputes all 112 saved node/segment cases against their original CSV results. It disables bytecode writes and the pytest cache in the source directory. It writes its report in `evidence/source-baseline.json`.

On restricted Windows environments, Streamlit's AppTest may stall while Python creates its internal asyncio socket pair. Run this local test with socket access enabled; no public application server is required. The diagnostic and successful recheck are recorded in the implementation evidence.

## Regression evidence

The foundation check passed all 30 RouTure tests on Windows and in the Linux validation image. The original source suite separately passed all 13 tests. See `evidence/foundation-validation.json` and `evidence/source-baseline.json` for the recorded results. The Linux run disabled network access and used a read-only image filesystem with a temporary writable directory.

`tests/fixtures/legacy-cases.json` preserves numerical expectations from the original case tables. The integration test evaluates all 112 cases through the new service, including physical-segment ID resolution, with relative tolerance `1e-10` and absolute tolerance `1e-9`. Other tests cover directed routes, parallel alternatives, endpoint-loss accounting, malformed input, provenance failures, cache isolation, and concurrent requests.

No fresh OSM download is required for these checks. A new source snapshot requires a distinct versioned migration rather than overwriting `data/dataset.json` in place.

`.gitattributes` disables line-ending conversion for `data/**` so frozen artifact hashes remain valid on Windows and Linux checkouts.
