# Execution Backlog

Execute in dependency order. A work item is complete only when its evidence exists.

## Current progress

- P01 completed on December 1, 2026: 71 source files inventoried, seven raw-asset hashes verified, manuscript authors recorded, and source-code licensing gap documented. See `source-inventory.json` and `attribution.md`.
- P02 completed: isolated Python 3.11 environment created; core/UI/API/research/development groups installed and dependency consistency checked. Core/development installation and all 30 tests also passed in the Linux validation image. See `../evidence/foundation-validation.json`.
- P03 completed: the original 13 tests passed and all 112 saved closures reproduced with zero reported absolute error in the source baseline check.
- P04 completed: the English domain package is independent of Streamlit and OSMnx. Directed routing, parallel closures, stable segment IDs, and fixed-panel metrics are covered by tests.
- P05 completed: strict scenario inputs/results, verified artifact loading, deterministic fingerprints, bounded caching, unavailable-value handling, and concurrent-isolation tests are implemented. All 112 historical cases also pass through the new service.
- P06 is next: freeze the expanded research configuration and three 96 × 64 panels. The current labeled 48 × 32 legacy panels establish numerical equivalence only.
- HTTP routes, Streamlit views, new research experiments, and deployment have not started. Publication uses one-file commits on a feature branch and a pull request targeting `main`.

| ID | Work item | Depends on | Completion evidence |
|---|---|---|---|
| P01 | Inventory source assets and authorship | None | Source mapping, hashes, attribution record, reuse/license gaps documented |
| P02 | Create isolated Python environment and package groups | P01 | Core, UI, research, and API dependencies install; Linux dependency check |
| P03 | Establish baseline regression results | P02 | Existing full suite rerun; source-panel metrics captured with documented tolerances |
| P04 | Extract network and closure domain | P03 | English package, stable IDs, small-graph reference checks, no Streamlit imports |
| P05 | Implement scenario service and provenance validation | P04 | Typed results, unavailable-value handling, deterministic fingerprints, no baseline mutation |
| P06 | Freeze research configuration and OD panels | P05 | Three serialized panels, masks, seeds, candidate-selection procedure, metric definitions |
| P07 | Run performance pilot and choose evaluation universe | P06 | Hardware/time/memory report, conservative estimate, exhaustive or bounded mode recorded |
| P08 | Implement resumable batch runner | P07 | Atomic outputs, compatibility checks, interrupted-run recovery verified |
| P09 | Run primary and alternate-panel studies | P08 | Complete impact tables for the identical evaluation universe; manifest and checks pass |
| P10 | Evaluate centrality and random baselines | P09 | Top-K comparison tables, tie diagnostics, 30 random selections, clear universe labels |
| P11 | Run boundary and endpoint-loss diagnostics | P09 | Context results for declared top cases; transit/endpoint accounting; map examples |
| P12 | Write analytical findings | P10, P11 | English case study with supported conclusions, limitations, and reproducibility commands |
| P13 | Implement FastAPI adapter | P05 | Schemas, bounded endpoints, structured errors, strict JSON, service/API parity tests |
| P14 | Package and verify Docker service | P13 | Clean image build, startup checks, HTTP evaluation, concurrent-isolation evidence |
| P15 | Build Overview and Criticality views | P10 | English map/table experience, metric explanations, sample and universe disclosure |
| P16 | Build Scenarios and Evidence views | P11, P12, P15 | Node/segment evaluation, three-scenario comparison, JSON/CSV downloads, provenance |
| P17 | Verify UI and runtime budgets | P14, P16 | App tests, real-browser checks, target-search behavior, performance report |
| P18 | Configure CI and clean installation checks | P12, P14, P17 | Checks run on Linux, artifact validation, API smoke test, core/UI/API tests |
| P19 | Prepare GitHub release content | P18 | English README, architecture diagram, case study, contribution attribution, screenshots, walkthrough |
| P20 | Publish and verify Streamlit deployment | P19 | Working URL, cold/warm observations, scenario and download smoke tests |
| P21 | Final portfolio acceptance | P20 | Verified links, measured CV claims, known limitations, first release checklist closed |

## Intended research artifacts

```text
results/<experiment_fingerprint>/
  candidate_universe.csv
  od_panels.json
  node_impacts.csv
  heuristic_comparison.csv
  panel_stability.csv
  boundary_sensitivity.csv
  data_quality.csv
  performance.json
  run_manifest.json
```

Each table carries dataset, domain, panel, and experiment identifiers where applicable. Keep detailed pairwise distances out of the normal public runtime bundle unless required for supported calculations.

## Intended documentation

- `docs/methodology.md`: mathematical definitions, selection rules, scope, and sampling dependence.
- `docs/case-study.md`: actual findings, maps, method comparison, and limitations.
- `docs/architecture.md`: shared engine, two adapters, contracts, resource lifecycle.
- `docs/reproducibility.md`: setup, data verification, study command, environment and runtime expectations.
- `docs/performance.md`: measured hardware, cold/warm behavior, samples, percentiles, and memory.
- `docs/attribution.md`: source project, collaborators, data notices, retained work, and new work.
- `docs/release-checklist.md`: required evidence and unresolved items.

## First implementation session

Start with P01–P03. Preserve the academic delivery, record source hashes, establish an isolated environment, and reproduce the existing tests before changing algorithms. Do not start with visual redesign or a full expensive experiment.

## Scope control

Protect numerical correctness, the primary comparison, provenance, API contracts, and a verified demo. If contingency is consumed, first reduce optional chart count and cosmetic polish. Do not replace failed checks with optimistic documentation or conceal a bounded candidate universe.
