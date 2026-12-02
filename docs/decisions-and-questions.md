# Decisions and Questions

This record separates owner-confirmed constraints from implementation decisions. Technical choices below are the execution defaults; they do not require repeated permission. A material change to budget, public hosting, or analytical claims must be recorded explicitly.

## Owner-confirmed decisions

| Question | Answer | Consequence |
|---|---|---|
| What role is primary? | Data Science; backend is secondary. | Analytical evaluation receives more effort than infrastructure. |
| Should this include AI or ML? | No. Other projects cover those skills. | No model training, LLM feature, or AI positioning. |
| What is the effort envelope? | Approximately 40–60 hours. | A bounded first release; 56-hour target including contingency. |
| What is public? | Streamlit; API reproducible through Docker. | Public API hosting is deferred. |
| What language should be used? | English for everything delivered. Spanish only for discussion. | English code, identifiers, comments, files, UI, documentation, and charts. |
| Is this a fork? | No; a new independent repository. | Preserve source attribution and distinguish new contributions. |
| Which source is authoritative for planning? | The local academic delivery. | Do not infer missing local content from the cleaned GitHub tree. |
| What publishing material belongs in Git? | The final English scientific article PDF; no LaTeX generation, PDF extraction, or presentation tooling. | Publishing sources and intermediate assets remain under ignored `.local/` directories. |
| May the paper change while being translated? | Preserve the original study unless results actually differ. | Translate text and figure labels while retaining authors, numbers, formulas, references, and structure. Document new RouTure experiments separately. |
| How should changes be committed? | One file per commit, with a single-line English message and actual chronological timestamps. | Commit from the first change onward and push completed work as it progresses. |
| How should medium or large changes be published? | Use a new branch and a pull request, then notify the owner. | The foundation is published through a review branch; merging requires the owner's instruction. |

## Product questions and execution answers

**What does the project help someone decide?**

Which intersections deserve closer investigation because their modeled closure disrupts connectivity or routes, and how dependable that ordering is under the tested assumptions. It supports analytical screening; it does not certify an intervention.

**What is new compared with the academic version?**

A declared evaluation universe, explicit comparison of selection methods against measured individual-closure impacts, ranking-stability evidence, a versioned reusable service, and a portfolio-oriented application. A renamed dashboard alone would not satisfy the plan.

**Why keep Surco and La Molina?**

The frozen snapshot and prior methodological work allow deeper evaluation within the effort budget. The combined network is the main study domain; districts provide context and scenario exploration. New cities are a later extension.

**What if an individual closure has little effect?**

Report it. Sparse or zero effects are valid findings. Show counts, tie prevalence, surviving-route detours, and examples. Do not escalate to arbitrary multi-node destruction merely to produce a dramatic chart.

**Does a central node necessarily cause the most disruption?**

No. That is a question to evaluate. Betweenness measures potential shortest-path participation; actual closure consequences depend on alternate routes, endpoints, domain, and metric.

**Will the results rank every intersection?**

Only if the pilot supports an exhaustive run within the machine-time budget. Otherwise the study evaluates a frozen candidate set and consistently labels its scope. The fallback is predetermined in the implementation plan.

**Why no overall criticality score combining every metric?**

The weights would encode an unsupported preference. Relative-efficiency loss is the primary ordering; lost connections, detours, components, and facility reachability remain separately interpretable.

**Is the measured-impact ranking ground truth?**

It is a reference for the specified model, snapshot, OD sample, and candidate universe. It is not observed traffic impact. Alternate panels and boundary checks expose part of that dependence.

**Why not rank all road segments too?**

That adds another experimental universe and comparison problem. Version 1 supports segment simulation, with intersection ranking as the primary study. This keeps the contribution achievable within 40–60 hours.

**How will uncertainty be communicated?**

Through explicit sample definitions, top-K stability across panels, boundary sensitivity, approximation checks, ties, and empirical variation of random selections. Avoid treating dependent OD pairs as independent population evidence.

## Engineering questions and execution answers

**Why FastAPI if Streamlit can call Python directly?**

The reusable service is the architecture's center. FastAPI demonstrates typed HTTP contracts, validation, error handling, and deployment without duplicating scientific logic. Streamlit stays independently deployable.

**Why no PostgreSQL or Redis?**

There is no first-release requirement for persistent shared user state or distributed workers. Versioned artifacts and bounded process caches cover the use case. Introducing a database would consume effort without resolving a demonstrated need.

**What qualifies the backend as robust?**

Correct behavior for invalid and missing inputs, deterministic results, resource isolation, bounded inputs/caches, provenance validation, strict JSON, measured performance, and a container that actually starts and evaluates a scenario.

**Will users launch expensive experiments from the demo?**

No. Research runs offline. The UI exposes precomputed research and bounded single-closure evaluation.

**What happens when a facility metric is unavailable?**

The response contains `null` and a reason. The UI displays an unavailable state rather than inventing a zero. Baseline reachability and mapping quality accompany available facility values.

**What happens if data or configuration changes?**

Version fingerprints change. Incompatible artifacts and cached results are rejected or recomputed. A validation file's existence is not sufficient evidence of compatibility.

**Will old code and Spanish comments be copied unchanged?**

No. Retained behavior is covered by regression checks while new project artifacts are rewritten in English. Preserve original source assets and legally required attribution; document any original-language place names or source text as data, not untranslated application copy.

**What must be confirmed before selecting a code license?**

Authorship and permission to reuse the academic code. Keep OSM data-license notices separate from the new project's code license. Do not assert ownership of collaborators' contributions.

## Items that do not block implementation

- Project name and repository: RouTure, `JoanixX/RouTure`, confirmed by the owner.
- Exact numerical findings and strongest CV bullet: determined by experiments.
- Exact dependency versions: selected and verified during isolated environment setup.
- Exhaustive versus bounded study: selected mechanically by the documented pilot gate.
- Publication account and final Streamlit URL: resolved at release time; never claimed before verification.
- Public API hosting: outside version 1 and unnecessary for its completion.

## Change record

- December 1, 2026: owner selected the 40–60 hour scope, public Streamlit plus Docker API, and English-only project artifacts. Version 1.0 planning documents created. No application code or deployment performed.
- December 1, 2026: owner confirmed the name RouTure and repository `JoanixX/RouTure`. Repository cloned locally; planning documents migrated; source inventory and attribution added. No remote changes published.
- December 1, 2026: initialized the isolated environment, imported verified source data, reproduced the original 13 tests and 112 case calculations, and extracted the domain/service foundation. The legacy OD panels remain explicitly labeled until the new research panels are frozen.
- December 1, 2026: owner excluded LaTeX/PDF/presentation publishing tooling from Git and identified the 17-page original article as the translation source. Added its English PDF with preserved scientific content; all authoring and QA tools remain ignored locally.
