# Source Attribution

RouTure builds on the academic project [Robustez vial de Santiago de Surco y La Molina](https://github.com/joako-baneado/robustez-vial-surco-lamolina), developed for Complex Networks at Universidad Peruana de Ciencias Aplicadas in 2026.

The manuscript in the local source delivery lists these authors:

- Joaquin Alonso Basas Requena
- Juan José Rodríguez Velásquez
- Cesar Joaquin Alvarado Osorio

This records manuscript authorship; it does not assign individual authorship of each source-code file.

## Data

The source road-network and facility snapshot derives from OpenStreetMap. Data © OpenStreetMap contributors, available under the [Open Database License](https://www.openstreetmap.org/copyright). The source manifest records EPSG:32718, a 1,000 m context buffer, and a vehicular network.

Original geographic names, author names, and source identifiers are preserved as source data. New application copy, identifiers, filenames, comments, and documentation are written in English.

## Scientific article

`docs/paper/road-network-vulnerability.pdf` is an English translation of the original 17-page academic paper identified by the project owner. Its source PDF SHA-256 is `67760c0af620dd187f9746435f981db36da8bd00c33034560ce553e0384332ef`. This source matches the original project manuscript, rather than the separately recompiled PDF included with the cleaned code delivery.

The translation retains the original authors, numerical results, equations, references, tables, figures, and study scope. Figure labels and prose are in English; published reference titles, proper names, and historical artifact identifiers remain faithful to their sources. The paper's historical provenance and artifact paths describe the academic delivery, not the reorganized RouTure package. Local authoring sources and extraction/rendering utilities are excluded from Git.

## Migration record

`source-inventory.json` records 71 selected source assets and their hashes. The data import subsequently copied 17 assets under English filenames and records their hashes in `data/dataset.json`. Graph files preserve the original bytes; derived facility tables preserve mapped nodes and snapping distances.

RouTure's directed path, component, fixed-panel efficiency, and physical-segment definitions retain the academic project's algorithms. The implementations were rewritten into English modules and checked against 112 saved closures. The new service adds strict request/result contracts, stable segment IDs, dataset and implementation fingerprints, compatibility checks, bounded caching, endpoint-versus-transit loss diagnostics, and concurrent-isolation tests.

The original application, manuscript, predecessor snapshots, and presentation tooling were not copied into the runtime. Numerical expectations from the original node/segment case tables are retained in `tests/fixtures/legacy-cases.json` for independent regression checks.

No top-level source-code license file was identified in the local delivery. Data-license notices do not establish a license for the application code. No new code license is asserted by this migration. Preserve the original contributors' credit and resolve any new licensing declaration before publication under that license.

Future migration work must record which algorithms, tests, and datasets were retained and which capabilities were added by RouTure. Preserve collaborators' credit when creating the independent repository.
