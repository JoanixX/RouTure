# RouTure Implementation Plan

Version 1.0 · December 1, 2026

This plan defines a first portfolio release centered on Data Science, supported by a small, robust backend. It turns the existing academic road-network analysis into an evaluated criticality study and an interactive scenario tool. Implementation is scoped to approximately 40–60 hours of active work. Machine execution and deployment-provider waiting time are separate.

## 1. Agreed constraints

- Data Science is the primary positioning; backend engineering is secondary.
- AI and ML are outside this project.
- Streamlit will be publicly deployed. FastAPI will run locally through Docker; a public API is deferred.
- Everything delivered by the project is in English: filenames, code, comments, tests, charts, UI, documentation, and release materials.
- The new GitHub repository will be independent, not a fork. The source project and contributors will receive explicit attribution.
- The original academic delivery is an input, not the implementation destination. Its files must remain intact.
- The final English scientific paper belongs in `docs/paper/road-network-vulnerability.pdf`. LaTeX sources, PDF extractors, document/presentation generators, and intermediate renders remain in ignored local directories. Preserve the original article's scientific content unless an explicit scientific revision is required; new RouTure experiments are documented separately.
- The project name is RouTure and the GitHub repository is `JoanixX/RouTure`.

Source delivery, relative to the shared workspace:

`Evaluaciones/TF/ENTREGA_PARA_SUBIR_20261130/CODIGO_TF_GITHUB`

## 2. Product and analytical question

**Main question:** Which intersections cause the greatest structural disruption when closed, how well do simple centrality-based rules identify them, and how stable are these priorities under changes to sampled trips and network boundaries?

The intended user is an analyst exploring infrastructure vulnerability. The application helps them inspect candidates and compare modeled consequences. It does not prescribe construction or emergency operations.

The portfolio story is a complete chain: source data → quality audit → reproducible experiments → comparison of methods → uncertainty and limitations → usable product → tested service.

### First-release capabilities

1. Explore the combined Surco–La Molina network and its individual districts.
2. View a precomputed intersection criticality study for the combined network.
3. Compare degree, approximate betweenness, and random selection against measured disruption over a declared evaluation universe.
4. Inspect sensitivity to alternative origin–destination panels and external routes.
5. Simulate closure of one intersection or one physical road segment in any of the three areas.
6. Compare up to three independently evaluated scenarios side by side.
7. Export scenario JSON and study tables with provenance.
8. Reproduce the service with Docker and the study with a documented offline command.

Scenario comparison means independent closures against the same baseline. Simultaneous closures, multi-step recovery, and optimization of interventions are deferred.

### Explicit exclusions

No new-city downloader in the public UI, real-time traffic, travel-time prediction, demand estimation, hazard probabilities, population-served estimates, intervention cost optimization, accounts, shared scenario history, database server, queue system, Kubernetes, or generative AI. The first release does not claim a global ranking of physical road segments.

## 3. Existing evidence and reuse

The local delivery includes a combined graph with 6,696 nodes and 15,500 directed edges, two district graphs, a context graph with an external buffer, frozen OD panels, centralities, experiments, tests, a Streamlit prototype, and source manifests. The raw directory is approximately 34 MB before any new packaging.

Reuse the validated graph representation, directed shortest paths, fixed-denominator metrics, physical-segment grouping, source snapshot, and useful tests. Refactor their interfaces without silently changing their definitions.

The current individual-case analysis selects the ten highest-betweenness nodes and neighboring segments. It is a candidate study, not an exhaustive ranking. Existing combined-network cases have modeled relative-efficiency losses ranging from about 0.006% to 15.96% on their original OD panel. These are historical case-study values, not expected future results.

Keep the academic manuscript and predecessor snapshots as references. Do not carry presentation scripts, course-rubric logic, generated slides, or LaTeX tooling into the runtime package.

## 4. Scientific protocol

### 4.1 Network and intervention definitions

- Primary study domain: combined network. Districts remain available for exploration and individual scenarios.
- Directed distance costs in meters; retain components and distinct parallel streets.
- Intersection closure removes the node's incident connections. A physical-segment closure removes only the matching reciprocal arcs, preserving parallel alternatives.
- Evaluate single-node and single-segment interventions separately. Never mix them into one ranking.
- Use the frozen snapshot for version 1. Acquiring a different snapshot creates a different dataset version.

### 4.2 Origin–destination panels

- Use three prespecified panels, each with 96 uniformly sampled origins and 64 uniformly sampled destinations; seeds 42, 2026, and 2027.
- Sample without replacement within each origin or destination list. Lists may overlap; exclude self-pairs and pairs unreachable in the undamaged baseline.
- Freeze and export all IDs, baseline distances, validity masks, and initially reachable pair counts.
- Use seed 42 as the primary panel. The two others assess sensitivity; do not choose the panel after viewing results.
- Alternative panels are independent sampling realizations, not disjoint test sets and not evidence of temporal or geographical generalization.
- Retain removed endpoints in the denominator as loss. Report separately how many lost connections involve a closed endpoint and how many have surviving endpoints.
- OD pairs share origins and destinations. Do not treat them as independent observations to manufacture narrow confidence intervals.
- Retain the existing 48 × 32 panel only for regression checks against the academic delivery.

### 4.3 Evaluation universe and runtime gate

Begin with a pilot of 50 deterministically selected nodes spanning degree and betweenness strata. Measure wall time and peak process memory for all three panels and the complete metric path. Record hardware and environment. Use a conservative 1.5 multiplier on the projected total runtime.

If projected evaluation of every combined-network node across all three panels is at most four machine-hours, run the exhaustive study. Otherwise use the union of:

- top 100 nodes by physical degree;
- top 100 nodes by the frozen approximate-betweenness score;
- 200 uniformly sampled nodes from the full graph, seed 73.

Deduplicate and sort this set; its size is at most 400. Export candidate membership and inclusion reasons before calculating impacts. The two validation panels must use the same universe.

In the bounded mode, all ranking labels and conclusions must say “among evaluated candidates.” Baseline comparisons within this universe are descriptive and influenced by candidate construction. Random performance within it is not a citywide estimate. Report the uniformly sampled subgroup separately as an exploratory diagnostic.

If even this bounded evaluation is projected above four hours, stop the batch before spending that budget, profile the bottleneck, and revise the computation strategy. Do not silently reduce the protocol or substitute old results.

### 4.4 Metrics and method comparison

Primary impact: `efficiency_loss = 1 - efficiency_ratio`, using the original fixed-panel inverse-distance definition. This is structural efficiency, not the percentage increase in travel distance.

Secondary metrics:

- fraction and count of originally reachable OD connections lost;
- relative-detour median and p90 among pairs that remain reachable, alongside the survivor count;
- largest strong-component fraction relative to the original node count;
- potential reachability to mapped hospitals and police facilities, with origin count and baseline coverage.

Facility results are supplementary because OSM tags and nearest-node association do not verify entrances, operations, or service capacity. Audit snapping distances and flag mappings beyond 100 m. Show absolute counts as well as percentages.

Compare three selection rules within the declared universe: physical degree, approximate weighted betweenness, and uniform random selection. Existing betweenness may be reused only after graph-hash, parameter, seed, and node-ID compatibility checks.

Use `K = 20` as the headline review budget, and `K = 10` and `K = 50` as secondary checks. Compare selected sets against the top-K measured impacts for the same panel and universe:

- top-K overlap and precision;
- mean and median individual-closure impact of selected nodes;
- ratio of the selected impacts' sum to the reference top-K impacts' sum, when that denominator is positive;
- Spearman correlation with tie handling, reported only when defined.

The summed individual impacts are a ranking diagnostic. They are not the impact of simultaneously closing or protecting that set. A panel's reference ordering is computed from modeled impact and is not external ground truth. Resolve ordering ties by node ID and report the number of ties around K. For 30 seeded random top-K selections, show empirical variability without describing it as a confidence interval on real-world risk.

For each method, retain its selection rule and evaluate it under every panel. Also measure overlap between panel-specific impact top-K sets. Include endpoint-loss diagnostics so a sampled origin's removal is not mistaken for an entirely transit-driven bottleneck.

### 4.5 Boundary sensitivity

Evaluate the same set of top 20 primary-impact nodes using the context graph and all three panels. Retain each panel's core-domain valid OD mask; compute a context baseline on exactly those pairs. Compare both absolute reachability and impact relative to each domain's own baseline.

This checks the consequences of permitting external routes for those cases. It does not establish the ranking of all nodes under the context graph. Include the candidate IDs and domain definitions in the exported results.

### 4.6 Results required regardless of outcome

Publish the data-quality audit, heuristic comparison, panel stability, boundary sensitivity, representative maps, execution manifest, and limitations. Report a weak centrality baseline or unstable ranking if observed. No required conclusion favors either district or method.

## 5. Architecture

```text
Frozen source snapshot
        |
        v
Offline research pipeline ---> Versioned tables and map artifacts
        |                                  |
        v                                  v
Shared domain engine <--- Application service ---> Streamlit
                                  |
                                  v
                              FastAPI
```

Streamlit calls the application service directly. FastAPI is a second adapter over that service. The public demo does not depend on a separately hosted API. Equality between adapters is tested.

Planned structure:

```text
app.py
src/routure/
  domain/          # Network representation, closures, metrics, result types
  services/        # Scenario validation and evaluation orchestration
  data/            # Snapshot loading, manifest checks, artifact repositories
  research/        # Protocol, batch experiments, summaries, benchmarks
  api/             # FastAPI routes, schemas, exception mapping, lifespan
  ui/              # Streamlit views, maps, English labels
data/raw/          # Frozen source assets and attribution
data/processed/    # Versioned application assets
results/           # Study outputs and execution manifests
configs/study.toml
tests/
docs/
Dockerfile
pyproject.toml
requirements.txt
```

Use Python 3.11 initially to match the source. Separate core, application, API, research, and development dependency groups. Resolve a fresh compatible environment and prove installation on Linux; do not copy the historical lockfile without checking it. Keep OSM acquisition and notebook tooling outside the runtime path where practical.

## 6. Service and API contract

The service receives a dataset version, area ID, closure kind, and an existing target ID. It chooses a fixed server-controlled OD panel. Clients cannot upload graphs, change file paths, choose arbitrary panel sizes, or launch research batches.

Planned routes:

| Route | Purpose |
|---|---|
| `GET /health` | Lightweight process health |
| `GET /ready` | Dataset and required artifact readiness |
| `GET /v1/datasets` | Available versions, areas, attribution, and provenance |
| `GET /v1/areas/{area_id}/targets` | Searchable, paginated node or segment catalog; maximum page size 100 |
| `GET /v1/areas/{area_id}/criticality` | Precomputed results, evaluation-universe label, bounded pagination |
| `POST /v1/scenarios/evaluate` | Evaluate one supported closure against its baseline |

Example request:

```json
{
  "dataset_version": "<published-version>",
  "area_id": "combined",
  "closure": {"kind": "node", "target_id": "<node-id>"}
}
```

Use strings for external OSM and segment identifiers. Generate stable physical-segment IDs from canonical endpoints, OSM identity, and normalized geometry, qualified by dataset version; never expose a list position as a persistent ID.

Results include scenario fingerprint, dataset/panel/config versions, canonical closure, baseline and scenario metrics, lost-pair diagnostics, counts, warnings, and calculation duration. Represent unavailable numerical values as JSON `null` with a reason; never emit `NaN` or infinity.

Use explicit request/response schemas and strict validation. Return structured errors with a machine-readable code, message, and request ID: 422 for invalid inputs, 404 for unknown versions/areas/targets, 503 for unavailable or incompatible artifacts. Do not return stack traces to clients.

## 7. Backend robustness and performance

- No database is needed for version 1: scenarios are deterministic and exportable; history is session-local and bounded to three entries.
- Load validated resources once per process. Keep cached graph and panel objects read-only; every closure uses local masks or isolated derived state.
- Bound evaluation caches to 128 entries per process and include dataset, panel, config, and canonical closure in the key.
- The API starts with one worker because each worker duplicates graph memory. Add workers only after measuring the cost.
- Compute-bound evaluation uses a synchronous route with a bounded execution limiter. A timeout response alone must not be treated as proof that underlying computation stopped.
- Test simultaneous distinct scenarios for cross-request mutation and numerical consistency. A publicly hosted API would require a separate abuse-control and capacity review.
- Log request ID, scenario fingerprint, duration, cache status, and failure code. Record startup validation failures clearly.

Performance targets, to be measured rather than advertised as achieved:

| Measurement | First-release target |
|---|---|
| Warm single-closure evaluation | p95 ≤ 2 s over 50 distinct scenarios on the documented reference machine |
| Public single-closure interaction | ≤ 5 s on a documented 10-scenario smoke sample after warmup |
| Public initial load | ≤ 20 s on a documented warm-service sample; report cold starts separately |
| Runtime peak process memory | ≤ 750 MiB on the reference setup; also verify actual hosting feasibility |
| Isolation | Four concurrent API requests agree with sequential results |

These are engineering budgets, not hosting-provider limits or service guarantees. If a target fails, profile matrix reconstruction, repeated shortest paths, map payloads, and eager loading first. Reduce duplication or precompute supported cases before adding infrastructure. Any unresolved target must be reported in the release notes rather than hidden.

## 8. Application experience

The first screen explains the question, geography, snapshot, and one verified finding. A reviewer should reach a meaningful result within a short walkthrough.

Views:

1. **Overview:** question, network scale, study coverage, principal result, and link to the method.
2. **Criticality:** map and table of evaluated intersections, filters, metric definitions, and clear candidate-universe labeling.
3. **Scenarios:** choose an area and node or segment, calculate impact, compare up to three independent scenarios, and export JSON.
4. **Evidence:** baseline comparison, panel and boundary sensitivity, quality audit, reproducibility instructions, and limitations.

Map interactions and text search must both support target selection. Use explicit legends, units, counts, and accessible colors. Undefined results display as “Unavailable” with the reason. Distinguish lost connections from longer surviving routes. Do not rely on a basemap token for showing the network geometry; provide usable attribution and a geometry-only fallback.

All views reuse service results rather than reimplementing formulas. Reset stale selections when area or dataset changes.

## 9. Provenance and reproducibility

Create source, processed-artifact, and run manifests. Include source origin and hashes, graph/domain identity, parameters, seeds, OD IDs, code revision or source digest, dependency fingerprint, artifact schema, and output hashes.

Build a stable experiment fingerprint from canonical content and parameters. Record timestamps separately so timestamps do not invalidate equivalent runs. Reuse outputs only if compatibility checks succeed; reject stale or partial output directories.

Write batch output atomically and record completed experiments for safe resumption. Distinguish exact structural checks from numerical comparisons with documented tolerances. A CSV file's byte ordering is not the only validity criterion.

Preserve OpenStreetMap attribution and data-license information. Document the academic origin, collaborators, retained code, and new contributions. Verify authority and license coverage before selecting a license for reused code; a new repository does not remove prior authorship.

## 10. Validation and acceptance

### Core correctness

Retain existing tests for direction, minimum-cost parallel edges, removed endpoints, fixed denominators, reciprocal segment closure, missing facilities, components, and directed closeness. Add comparisons to a straightforward NetworkX implementation on small directed multigraphs, closure-order invariance, unchanged baseline resources, and endpoint/transit loss accounting.

### Data and research

Check positive finite lengths, CRS, source hashes, valid target IDs, OD masks, schema compatibility, candidate-set reproducibility, and repeatable summaries. Test metric ranges and monotonic behavior for nested damage. Assert the gate's chosen universe and its label are carried into exported tables and UI.

### Service and API

Test malformed IDs, wrong-area targets, missing data, unsupported closure kinds, strict JSON serialization, deterministic fingerprints, pagination bounds, schema contracts, concurrent isolation, and equality of direct service and HTTP responses apart from timing/request metadata.

### UI and delivery

Test area switching, node and segment evaluation, empty states, scenario comparison, and downloadable content. Verify maps, selection, legends, and narrow layouts in a real browser. Build and start the API container; verify health, readiness, and one evaluation through HTTP. Install and run the demo from a clean Linux environment before deployment.

The earlier local check produced 11 passing metric/traceability tests and one missing-Shapely failure; OSMnx was absent from that interpreter. This is a baseline environment observation, not a successful full-system validation. Re-run the complete suite in the new project's isolated environment.

### Release completion

The release requires: reproducible study outputs, reviewed interpretations, passing required checks, tested Docker API, verified Streamlit URL, readable English documentation, source attribution, screenshots, a short walkthrough script, and CV bullets supported by measured results. Never invent business impact, user adoption, or performance improvements.

## 11. Effort and execution order

| Stage | Active hours | Exit condition |
|---|---:|---|
| 0. Baseline, environment, and source inventory | 4 | Isolated install, hashes, source attribution inventory, existing checks understood |
| 1. Core and service extraction | 7 | UI-independent engine, typed inputs/results, regression checks pass |
| 2. Protocol and runtime pilot | 5 | Frozen panels/candidates, benchmark, evaluation mode selected |
| 3. Experiments and interpretation | 10 | Comparisons and sensitivity outputs reproduce; conclusions reviewed |
| 4. API and container | 6 | Contracts, errors, isolation checks, Docker smoke test pass |
| 5. Streamlit application | 10 | Four views, scenario comparison, exports, browser checks pass |
| 6. Release verification and portfolio materials | 6 | Clean build, deployment, English README, screenshots, measured claims |
| Contingency | 8 | Dependency, performance, or deployment fixes |
| **Total target** | **56** | Within the agreed 40–60 hour scope |

These are planning estimates, not a delivery promise. Track actual effort at each stage. Reuse the existing UI selectively to protect the budget. Reduce decorative polish and optional charts before reducing correctness, provenance, or the primary analytical comparison.

No unrelated feature enters version 1 without identifying what leaves the 60-hour scope. If installation or benchmarks reveal a material feasibility issue, record it and revise this plan explicitly.

## 12. Technical references

- [Streamlit resource caching](https://docs.streamlit.io/develop/api-reference/caching-and-state/st.cache_resource): global cached resources are shared and must be safe for concurrent use.
- [Streamlit Community Cloud dependencies](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies): dependency declaration and Linux deployment environment.
- [FastAPI in Docker](https://fastapi.tiangolo.com/deployment/docker/): container packaging and process deployment guidance.

Consulted December 1, 2026. Select exact package versions during implementation after compatibility checks.
