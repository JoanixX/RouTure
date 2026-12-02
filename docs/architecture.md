# Architecture

## Implemented foundation

```mermaid
flowchart LR
    Source[Frozen source delivery] --> Import[Verified data import]
    Import --> Manifest[Dataset manifest and artifact hashes]
    Manifest --> Repository[SnapshotRepository]
    Repository --> Network[RoadNetwork and ODPanel]
    Network --> Service[ScenarioService]
    Service -. planned .-> UI[Streamlit views]
    Service -. planned .-> API[FastAPI routes]
```

`domain/network.py` owns a deep copy of the directed multigraph. Evaluation creates local closure state and takes the minimum surviving weight among parallel arcs. Closing one physical segment preserves other streets between the same endpoints. Segment IDs derive from canonical physical identity and member arcs rather than list positions.

`domain/panel.py` retains the same initially reachable, nonself OD universe. Removed endpoints remain losses. It reports both lost connections involving closed endpoints and lost connections whose endpoints survive. Detours describe only surviving connections and become unavailable when none remain.

`data/snapshot.py` loads GraphML using NetworkX and Shapely without importing OSMnx, GeoPandas, or Streamlit. It validates declared file hashes, ensures area references belong to the verified set, checks mapped facility nodes, and recomputes each loaded OD baseline. An area's resources are loaded lazily under a lock.

`services/scenarios.py` validates a single node or physical-segment closure, combines connectivity and OD calculations, and returns a strict finite-number response. Missing facility coverage and undefined detours use `null` plus applicable reasons. The engine does not infer observed travel time, congestion, demand, or verified facility access.

## Cache and resource lifecycle

Each repository instance retains loaded area resources. The service keeps at most 128 serialized result entries using a lock-protected LRU cache. Keys include dataset, OD panel, implementation, area, and canonical closure. Returning deserialized cache values prevents one caller from mutating later responses.

Concurrent evaluations build separate closure matrices; they do not remove edges from shared resources. Tests compare four concurrent requests with sequential results. The service does not expose arbitrary graph uploads or client-controlled sample sizes.

## Adapter boundary

The shared request models and result schema live in `services/`. Future UI and API adapters must call the service and preserve its metric definitions. Streamlit will not depend on a separately deployed API. The HTTP layer will translate known errors into documented responses and enforce request-level resource limits.

HTTP routes, public UI, authentication, persistent storage, and distributed processing are not implemented in this foundation. The current Docker image validates the core on Linux; it is not an API deployment.

## Provenance

- `docs/source-inventory.json`: original source inventory and verified source hashes.
- `data/dataset.json`: imported artifact hashes and area/panel bindings.
- `evidence/source-baseline.json`: original test suite and original-result reproduction.
- `tests/fixtures/legacy-cases.json`: frozen expectations for 112 node/segment closures.
- `evidence/windows-tests.xml`: current core/service regression run.
- `requirements.lock.txt`: installed dependency versions used as constraints.

The response's implementation fingerprint hashes the domain, data, and service modules. It is a content fingerprint rather than a claim about an uncreated Git commit. Dataset fingerprints exclude local absolute paths. The current legacy-panel version is explicitly identified; the expanded research panels remain a separate next milestone.
