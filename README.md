# RouTure

Explore road network vulnerability through geospatial analysis, disruption simulations, and reproducible experiments.

RouTure is a Data Science portfolio project using Surco and La Molina, Lima, as its initial case study. The planned release includes an interactive Streamlit application and a Docker-runnable FastAPI service sharing one analytical engine.

**Status:** the directed network engine, frozen-data loader, and validated scenario service are implemented. Streamlit views, HTTP routes, and the expanded research experiments are still pending. Nothing has been deployed.

## Implementation documents

- [Implementation plan](docs/implementation-plan.md)
- [Decisions and questions](docs/decisions-and-questions.md)
- [Execution backlog](docs/execution-backlog.md)
- [Source attribution](docs/attribution.md)
- [Reproducibility and local setup](docs/reproducibility.md)

The first release targets approximately 40–60 hours of active work. Data Science is the primary focus; backend engineering supports reproducibility and reliable scenario evaluation. All project artifacts are written in English.

## Scientific paper

[Read the scientific paper in English](docs/paper/road-network-vulnerability.pdf).

This is an English translation of the original academic article, preserving its authors, scientific content, numerical results, equations, references, 12 tables, nine figures, and 17-page structure. Text and figure labels are translated; line breaks adapt to English. Historical paths in the appendices refer to the original academic delivery. The paper reports that original study; new RouTure experiments will be documented separately unless the scientific article itself is explicitly revised.

Only the final English PDF is included. LaTeX sources, publishing scripts, PDF extractors, rendering intermediates, and slide-generation assets stay in ignored local directories and are not runtime dependencies.

## Source inventory

The original academic delivery remains outside this repository. Inventory its source assets and verify the raw-data manifest with Python 3.11 or later:

```powershell
python scripts/inventory_source.py --source "<path-to-academic-delivery>"
```

This creates `docs/source-inventory.json` with file sizes and SHA-256 hashes. It does not copy or modify the original files. Personal absolute paths are not saved in the inventory.

The repository now includes 17 hash-verified data artifacts, with a labeled legacy OD panel for regression checks. See `data/dataset.json`. The source delivery remains intact.

## Planned delivery

- A declared evaluation universe and reproducible comparison of intersection criticality methods.
- Sensitivity analysis across origin–destination samples and network boundaries.
- A public Streamlit application for exploration and individual-closure scenarios.
- A validated FastAPI interface reproducible through Docker.

See the implementation plan for scope, acceptance criteria, and deferred features.
