# Changelog

All notable changes to clingen-link are documented here.

## [5.0.3] - 2026-12-03

### Fixed

- Route logging `StreamHandler` output to `sys.stderr` instead of `sys.stdout` to prevent corrupting stdio JSON-RPC MCP streams.

## [4.0.19] - 2026-11-11

### Security

- Fleet dependency sweep: authlib 1.9.5 (critical CVE/GHSA family incl. 1.9.0/1.9.1 fixes), dnspython 2.9.2, joserfc 1.8.0, fastmcp / fastmcp-slim 3.4.11 (floor raised to >=3.4.10), opentelemetry-api 1.45.2, filelock 4.2.10, virtualenv 21.15.6; closes Dependabot alerts #24-#62.
- GitHub Actions: setup-python v7.1.0, setup-uv v10.3.2, codeql-action v4.39.1.

## [Unreleased]

## [5.0.4] - 2026-12-03

### Changed

- Adopt `genefoundry-core` v0.2.0: apply read-only SQLite performance PRAGMAs (`query_only`, `temp_store=MEMORY`, `cache_size`, 64 MiB `mmap_size`), build-time `finalize_readonly_db()` (`ANALYZE` + `PRAGMA optimize`), and `DataVersionHeaderMiddleware` (`X-GF-Data-Version`).

## [5.0.2] - 2026-12-03

### Data

- Pin the refreshed immutable snapshot `data-clingen-fe24943e9da0fea2`: validity 3,741,
  dosage 2,057, ERepo 14,052, actionability 183, and CSpec 130 records. Align runtime
  identity, compressed bundle, and expanded-tree pins across application defaults, all
  Compose overlays, release smoke, and configuration docs. Snapshot schema remains 2.0.0.

### Changed

- Performance and hardening: stat-cached `/health` runtime identity checks, FTS subquery
  optimization, lifespan store close, and CI & Docker hardening.

## [5.0.1] - 2026-11-26

### Fixed

- The documented local run starts again. `make dev-data` downloads the pinned data release,
  verifies its digests and materializes it under `data/dev/`; `make dev` then serves it. The
  README no longer tells the reader to serve a raw `clingen-link refresh` snapshot, which the
  server refuses because it has no reviewed identity.

## [5.0.0] - 2026-11-26

### Changed

- **Breaking:** the primary payload key follows Response-Envelope Standard v1: a list result is
  `results` (was `records`, `candidates` or `expert_panels`), with `headline`, `total` and the
  other siblings beside it; a single-record result is one object under `result`.
- **Breaking:** `_meta.data_version` is a string (Response-Envelope Standard v1.2): the tag of
  the snapshot served, or `live` for a live ERepo record. The per-domain freshness rows that
  were under `_meta.data_version` are under `_meta.source_versions`, keyed by domain.

### Added

- Provenance on every successful data result: `_meta.source` (`clingen`), `_meta.data_version`
  and `_meta.retrieved_at` (UTC; the snapshot download time, or the time of the live fetch,
  which a cached live record keeps).
- `_meta.request_id` and `_meta.elapsed_ms` on every result.
- The vendored envelope JSON Schema (genefoundry-envelope v1.2.0) validates every data tool's
  result in the test suite.

### Deprecated

- `_meta.fetched_at`: use `_meta.retrieved_at`. It is removed in the next minor release.

### Removed

- **Breaking:** `response_mode` on `search_genes` and `list_expert_panels`. Both tools ignored
  it and returned the same payload in every mode; the re-vendored behaviour gate rejects that.

## [4.2.2] - 2026-11-21

### Fixed

- A lower-case approved symbol no longer resolves to a different gene (issue #159).
  The gene resolver tried an exact alias before a case-insensitive symbol, and the alias table
  also stores casefolded aliases, so `ar` resolved to FDXR, `agt` to AGXT, `dsc2` to DSC3 and
  `c8orf37` to CFAP418 — `get_gene_dosage(gene_symbol="agt")` returned AGXT's scores. Every
  symbol form is now tried before any alias, in every gene-keyed tool.
- An alias shared by several genes (329 in the current snapshot, e.g. `ALK1` → ACVRL1 / ALK)
  is no longer silently resolved to the alphabetically first gene. Gene-keyed tools return
  `ambiguous_query` naming the candidates; `search_genes` lists them with `resolved_symbol: null`.

## [4.2.1] - 2026-11-21

### Fixed

- `search_dosage(query=…)` no longer returns `success: true` with zero records for a curated
  region (issue #157). A cytoband in `query` (`7q11.23`, `17q12`, `1p36`, `15q13.3-q14`) now
  prefix-matches the cytoband as the `cytoband` filter does; an HGNC id or alias (`HGNC:9118`,
  `ERBB1`) resolves to the approved symbol before the search. Text the snapshot does not index
  (a disease or syndrome name such as `Williams syndrome`) returns `invalid_input` with `field`,
  `allowed_values` and a hint to resolve the name to a MONDO id with `mondo_search_diseases`,
  instead of an empty success. A well-formed gene, ISCA id, MONDO id or cytoband that matches
  nothing is still an honest empty result. The `query` description and examples now name the
  accepted forms.

## [4.2.0] - 2026-11-20

### Fixed

- A gene given as an Ensembl gene id, a RefSeq accession, an NCBI Gene id or a bare
  number is no longer answered `not_found` "has no ClinGen curation… an honest absence"
  (`get_gene_validity(gene_symbol="ENSG00000133703")` said so although KRAS is curated). The
  snapshot holds no such cross-reference, so every gene-keyed tool (`search_genes`,
  `get_gene_summary`, `get_gene_validity`, `get_gene_dosage`, `get_gene_actionability`,
  `search_validity`, `search_actionability`, `get_variant_interpretations`, `list_cspecs`) now
  returns `invalid_input` with `field`, `allowed_values`, `hint`, and a ready-to-send
  `hgnc_resolve_symbol` / `hgnc_resolve_gene_by_xref` call first in `_meta.next_commands`. A bare
  number states that it was read as an NCBI Gene id and offers the `HGNC:n` reading. The absence
  message is kept for a symbol or HGNC id that was understood (Response-Envelope Standard v1 §2b,
  genefoundry-router#343).
- An Ensembl transcript or protein id (`ENST…`, `ENSP…`) in a gene parameter returns the same frame saying the tool
  takes a gene, with no converter call (hgnc_resolve_symbol resolves neither).
- `search_dosage(query=…)` with an Ensembl gene id, RefSeq accession or NCBI Gene id that matches
  nothing returns that frame instead of `success: true` with zero records.
- A disease id from another ontology (`OMIM:`, `ORPHA:`, `DOID:`) in `mondo` / `disease` returns
  the same frame with a `mondo_resolve_disease` call, instead of a bare "does not match the
  required format" or a snapshot `not_found`.
- A schema pattern mismatch now states the accepted pattern and examples in `field_errors`.

### Changed

- `list_cspecs(gene_symbol=…)` accepts an HGNC id like the other gene-keyed tools.
- Gene parameters accept the `HGNC:` prefix in any case (`hgnc:1100`), as the resolver already did.

### Release notes

- Deploy after hgnc-link 2.5.0 (the converter calls rely on it resolving Ensembl gene ids and
  RefSeq accessions).

## [4.1.5] - 2026-11-19

### Data

- Pin the refreshed immutable snapshot `data-clingen-9a97518362a6acda`: validity
  3,736, dosage 2,055, ERepo 13,787, actionability 183, and CSpec 129 records
  (built with the v4.1.4 cspec pagination fix; `data-clingen-29d8ea59e4645c9b`, which
  lost every CSpec row, is not pinned). Align runtime identity, compressed bundle, and
  expanded-tree pins across application defaults, all Compose overlays, release smoke,
  and configuration docs. Snapshot schema remains 2.0.0.

## [4.1.4] - 2026-11-19

### Fixed

- cspec catalog: a 404 on a page after the first now ends the catalog. ClinGen's catalog held
  exactly 250 entries (one full page), so page 2 returned 404 and the refresh shipped 0 cspec rows.
- Refresh shrink guard: `clingen-link refresh --baseline <previous data-release-manifest.json>`
  fails when a domain with rows drops by more than 50% (or to zero); `--allow-shrink` (workflow
  input `allow_shrink`) accepts a real upstream retraction. `data-refresh.yml` passes the pinned
  release's manifest as the baseline.

## [4.1.3] - 2026-11-19

### Fixed

- A gene absent from the ClinGen gene index (a real but uncurated gene, or a typo) no longer
  sends callers into a get_gene_validity <-> search_genes loop (#151): every gene-keyed tool
  now answers "no ClinGen curation" as an honest absence, falls back to
  get_server_capabilities instead of search_genes, and points to HGNC / GenCC / Mondo.
  Guard test asserts no miss routes to another gene-keyed tool.
- `get_variant_interpretation` with a ClinVar VariationID and `refresh=true` no longer fails as
  `upstream_unavailable` (live ERepo has no ClinVar-id selector, so the empty selector failed
  every time); it serves the snapshot record with a notice saying refresh was ignored.

## [4.1.2] - 2026-11-19

- Tool descriptions lead with what each tool returns (D1, Tool-Schema Documentation v1.1).

## [4.1.1] - 2026-11-18

### Security

- An unknown JSON-RPC method name is no longer echoed in the METHOD_NOT_FOUND error `data`
  (MCP SDK 2 reflects it verbatim in both protocol eras); the not-found guard re-raises a
  fixed `-32601` without data, and the log scrub covers the SDK 2 runner/dispatcher lines
  (`mcp.server.runner`) that echo a caller-supplied method.

## [4.1.0] - 2026-11-18

### Changed

- Upgrade FastMCP 3.4 → 4.2.2 and MCP SDK 1.x → 2.x (`fastmcp>=4.2.2,<5.0.0`, `mcp[cli]>=2.3.0,<3.0.0`); supports the 2026-07-28 sessionless protocol era alongside the legacy handshake.
- Not-found reflection guard Layer 3 and the output-validation interceptor ported to the SDK 2 `get_request_handler` / `add_request_handler` API (the `request_handlers` dict is gone); the resource/prompt backstop now raises `MCPError(INVALID_PARAMS)` so callers keep code -32602 instead of SDK 2's bare 0.
- Tool annotations and CallToolResult construction use the SDK 2 snake_case fields.
- New test drives `server/discover` → `tools/list` → `tools/call` over the modern era through the Host/Origin guard.

## [4.0.20] - 2026-11-13

### Changed

- CI: re-pin the reusable container CI/release workflows to genefoundry-router v0.10.17 (`2cd86e3`), picking up the release recovery-path (v0.10.14), validate-config evidence-predicate (v0.10.16), and recovery attestation / GHCR tag-race / partial-rerun fixes (v0.10.17).

## [4.0.18] - 2026-10-20

### Security

- certifi 2026.10.19: drops emSign root CAs whose intermediate CA keys were compromised (critical).

### Changed

- Unify on Python 3.14 (requires-python, tooling, CI single-version matrix, router reusable workflows v0.10.5); cancel superseded PR runs; Dependabot no longer proposes Python minor jumps.

## [4.0.17] - 2026-10-20

### Data

- Pin the refreshed immutable snapshot `data-clingen-f0c047cff56d589b`: validity
  3,707, dosage 2,050, ERepo 13,519, actionability 182, and CSpec 126 records.
  Align runtime identity, compressed bundle, and expanded-tree pins across
  application defaults, all Compose overlays, release smoke, and configuration docs.
  Snapshot schema remains 2.0.0.

## [4.0.16] - 2026-10-20

### Security

- Bump `mcp` 1.28.1 -> 1.30.0 (clears the open Dependabot alert; fix version 1.30.0).

### Changed

- Dependency sweep: `ast-serialize`, `async-lru`, `fastapi`, `librt`, `mypy`, `orjson`,
  `pre-commit`, `pydantic`/`pydantic-core`, `ruff`, `typer`, `typing-extensions`,
  `typing-inspection` bumped to their latest locked versions.
- CI: `astral-sh/setup-uv` v10.3.0, `actions/upload-artifact` v7.0.2,
  `actions/download-artifact` v8.0.2, `github/codeql-action` v4.38.3.
- Reusable container workflows pinned to genefoundry-router v0.10.4.

## [4.0.15] - 2026-10-03

### Fixed

- Treat only HTTP 404 as an absent immutable data tag; validate an existing tag's
  exact source commit and refuse API failures before publication.

- Preserve ClinGen dosage code `-1` as a distinct, searchable programmatic flag
  (will not be evaluated), including when its upstream description is blank.
  The snapshot refresh accepts this documented code while still rejecting unknown codes.

### Data

- Pin the refreshed immutable snapshot `data-clingen-fc7cb06c3b0041a2`: validity
  3,695, dosage 2,045, ERepo 13,278, actionability 181, and CSpec 126 records.
  Align runtime identity, compressed bundle, and expanded-tree pins across
  application defaults, all Compose overlays, release smoke, and configuration docs.
  Snapshot schema remains 2.0.0.

## [4.0.14] - 2026-10-03

- Update PyJWT to 2.15.0, AnyIO to 4.14.2, and virtualenv to 21.7.13.
- Consolidate the open grouped dependency and GitHub Actions updates, including FastAPI, gunicorn, OpenTelemetry, orjson, pre-commit, pytest-mock, Ruff, setup-uv, and CodeQL.
- Refresh the pinned Python 3.14 base image and router v0.9.3 reusable container workflows.


## [4.0.13] - 2026-09-18

- Dependencies: consolidate Dependabot and security updates.
  - Bump `ruff` to >=0.16.8, `mypy` to >=2.3.1, `pydantic` to >=2.13.5, and `typer` to >=0.27.2.
  - Bump `astral-sh/setup-uv` to v10.1.0 (`bec219d24cd3e171d82865faccec33120bb574f4`).
  - Bump `github/codeql-action` to v4.38.0 (`b96794f015dfd88f77b49b1c93e0fa7110f94c63`).
  - Pin reusable workflows `_container-ci.yml` and `_container-release.yml` to genefoundry-router v0.9.1 (`adfc1cffed6530d6453c9dbb40be5f4c5884b8a2`).
  - Add Debian security package upgrade in Dockerfile and configure Dependabot grouping.

## [4.0.12] - 2026-09-02

- Release: same content as 4.0.11, whose `Release validation` run failed on a
  test-only defect (the squash of #97 carried a step lookup that trips on the
  unnamed download-artifact steps); the container release was not approved.
  Test fixed here. No product change.

## [4.0.11] - 2026-09-02

- Release: same content as 4.0.10, whose container release never published —
  the shared release workflow's source-alias push hit a transient GHCR
  `not found` on the manifest, and a re-run cannot recover because the build
  artifact is named by run attempt. No product change; `data-refresh` now
  creates the data tag it verifies (#97).

## [4.0.10] - 2026-09-02

- Data: pin the fresh ClinGen snapshot `data-clingen-83dcb565417a23bd`
  (erepo 13211, validity 3670, dosage 2041, actionability 181, cspec 126) —
  compressed `sha256:d0aca92c…`, expanded-tree `sha256:82aca3f8…`, runtime
  identity `sha256:38ff5ebb…` — in `container-release.json`, the Compose files,
  `.env.docker.example` and the docs. First release published through the
  committed rights notice.
- Data release: replace the per-release, hash-bound `CLINGEN_RIGHTS_RECORD_JSON`
  environment secret with a committed, versioned rights notice in `data/RIGHTS.json`
  (CC BY 4.0, © ClinGen / Clinical Genome Resource, terms reviewed 2026-09-02).
  `clingen_link/etl/rights_notice.py` validates it for presence and exact shape;
  `data-refresh.yml` fails closed on a missing or malformed notice, publishes it verbatim
  in the attested `data-release-manifest.json` (`rights`), and seals its digest as
  `rights_notice_digest`. ClinGen's licence is permissive, so a per-release human legal
  decision bought no safety while making every publish depend on refreshing a secret.
  Removes `clingen_link/etl/rights_record.py` and `tests/unit/test_rights_record.py`.

## [4.0.9] - 2026-09-02

- Release: pin the reusable container workflows to genefoundry-router v0.8.6
  (`3d3cc20477828ddbd8a0c980b5b4f709e2612c02`), which accepts
  `container-release.json` `data.schema_compatibility`.
- Release: declare `data.schema_compatibility: ["2"]` in `container-release.json`,
  matching the bare `meta.snapshot_version` the fleet controller's probe reads —
  the published manifest now carries a non-empty `data_requirements.schema_compatibility`,
  unblocking the controller's data-activation record for this service.

## [4.0.8] - 2026-09-02

- Deploy: make the reference volume's physical name selectable
  (`CLINGEN_REFERENCE_VOLUME`, defaulting to the name Compose already derives) so the fleet
  controller can prepare and verify a candidate volume before switching to it.
- Deploy: `clingen_link` now uses `restart: unless-stopped` instead of `on-failure`, so the
  container returns after a host reboot or a Docker upgrade.
- Release: declare `service.deployed_compose_files` and `service.deployed_seed_binds`
  (`["/seed"]`) in `container-release.json`, and pin the reusable container workflows to
  genefoundry-router v0.8.5 (`31ea81ce…`), whose `validate-deployed-overlay` gate now runs
  on every release.

## [4.0.7] - 2026-09-02

- Deploy: declare the image's numeric uid:gid in docker/docker-compose.npm.yml so the fleet
  controller can deploy the service; a guard test keeps `user` out of the release Compose files.

## [4.0.6] - 2026-08-31

- Re-pinned the Python base image and all CI workflow dependencies to reviewed immutable revisions.

## [4.0.5] - 2026-08-10

### Security

- Redacted exception details from degraded `/health` responses while retaining
  complete diagnostic context in server-only logs, closing CWE-209/CWE-497.

## [4.0.4] - 2026-08-10

Consolidated Dependabot maintenance release. No API or MCP behaviour change.

### Security

- Updated locked `cryptography` to 50.0.0, closing CVE-2026-69247 while
  preserving the existing fail-closed container scan policy.

### Changed

- Updated Uvicorn to 0.52.1, Typer to 0.27.1, FastMCP to the current 3.4.x
  release and Ruff to the current 0.16.x release.
- Re-pinned release provenance attestation to
  `actions/attest-build-provenance` v4.2.2 and updated its workflow contract.

## [4.0.3] - 2026-07-30

### Changed

- CI now tests the interpreter the container actually ships. The `quality` job
  runs as a matrix over Python `3.12` and `3.14`. `3.12` is the declared
  `requires-python` floor and stays tested so the floor is not a false claim;
  `3.14` is what `docker/Dockerfile` ships. Previously the unit and integration
  suites only ever ran on 3.12, so a 3.14-only stdlib or typing regression could
  have reached the published image uncaught. The coverage gate still runs once,
  on the 3.14 leg, so the matrix does not double CI time.

- Removed the repo-root `.python-version` pin (`3.12`). uv resolves the project
  interpreter from `.python-version` **in preference to** the one on `PATH`, so
  with the file present both matrix legs would have silently run on 3.12 and the
  matrix would have been decorative. Interpreter selection now comes from
  `requires-python` plus whatever `actions/setup-python` puts on `PATH`, which is
  how the rest of the fleet already works.

- `requires-python`, ruff `target-version` and mypy `python_version` are
  unchanged at `3.12`. Only the *tested* range widened; the supported floor did
  not move. No runtime behaviour change.

## [4.0.2] - 2026-07-30

### Changed

- Consolidated Dependabot sweep. Runtime and dev dependencies: `fastapi`
  0.139.2 → 0.141.1, `prometheus-client` 0.25.0 → 0.26.0, `ruff` 0.15.22 →
  0.16.0, `pre-commit` 4.6.0 → 4.6.1. GitHub Actions SHA pins:
  `actions/checkout` v7.0.0 → v7.0.1, `actions/setup-python` v6 → v7.0.0,
  `astral-sh/setup-uv` v8.3.2 → v9.0.0. Container base: `python:3.14-slim`
  digest `d3400aa` → `cea0e60`.

- Lint rule selection is now declared with `select` instead of `extend-select`.
  ruff 0.16.0 grew its implicit default rule set from 59 rules to 413, and
  `extend-select` extends that default — so the upgrade would have silently
  enabled ~350 rules this repo never opted into (including ones that flag the
  deliberate control characters in the error-leak-fencing test fixtures). The
  selected rule set is unchanged from what clingen-link has always linted
  against; it is simply now stated absolutely instead of relative to a moving
  upstream default.

### Fixed

- **Two Action pin comments named a tag the pinned SHA is not.** In
  `data-refresh.yml`, `actions/upload-artifact@043fb46d` was annotated `# v4.6.2`
  (the SHA is v7.0.1) and `actions/download-artifact@3e5f45b2` was annotated
  `# v4.3.0` (the SHA is v8.0.1). The pins themselves were already the intended
  releases; only the human-readable tag comments were wrong, which defeats the
  review signal a SHA pin exists to provide. Comments now name the tag each SHA
  actually is.

## [4.0.1] - 2026-07-16

### Fixed

- Pin the v4 application release contract to the published schema-2 ClinGen
  snapshot (`data-clingen-2026-07-16`). This keeps the immutable application
  manifest, compose defaults, and production data-init sidecar on one verified
  data identity.

## [4.0.0] - 2026-07-15

MCP contract-hardening (issue #46). Several changes alter the wire contract, hence the major
bump; the migration notes below say exactly what a caller must change.

### Changed

- Re-vendored the behaviour conformance gate from genefoundry-router `56db958`
  (`docs/conformance/behaviour.py` blob `c69801687`) and live-validated this
  backend against the current behaviour gate.

### Fixed

- **Data releases now refuse a stale rollback target (issue #45).** The privileged publisher
  compares the sealed build manifest's `previous_known_good_digest` with the SHA-256 of the
  most recent immutable data release before it can create a draft. The credential-free build
  remains unchanged, and the pin now names the current public snapshot.

- **`search_dosage(haplo_score="30")` and `="40"` now return their genes** (603 and 393
  respectively) instead of zero rows with `success: true`. The ETL was expanding the ClinGen
  score codes `30`/`40` into their description text *before storing them*, so the snapshot's
  score columns held prose and the documented codes matched nothing. The score is a code
  (`0`-`3`, `30`, `40`, or null) again, with the prose kept in its own description field.
  An unrecognised score code is now a schema-`enum` rejection (`invalid_input`), never a
  silent empty result.
- **`get_gene_dosage(CFTR).haplo_score` is `"30"`, not the sentence "Gene associated with
  autosomal recessive phenotype".** The prose moved to `haplo_interpretation` /
  `haplo_description`; the score field is numeric-code-or-null. **(BREAKING — wire contract.)**
- **Ten filters that silently returned zero rows for an unrecognised value now reject it.**
  Closed vocabularies (dosage codes, `classification`, `moi`, actionability `assertion`, CSpec
  `status`) are declared as `enum`s; identifiers (gene, ISCA region, cytoband, MONDO, expert
  panel, disease, affiliation) are validated against the snapshot and rejected with `not_found`
  naming the parameter. `moi` no longer advertises `"Undetermined"` (the feed stores `"UD"`),
  and validity `classification` now includes the re-review-pending `"No Known Disease
  Relationship*"` so it round-trips as a filter. Every closed enum is proven a superset of the
  snapshot data by a data-derived test. **(BREAKING for callers relying on an out-of-vocabulary
  value returning an empty list.)**
- **`response_mode="minimal"` now returns the records (identifiers only)** instead of an empty
  list with a forged `truncated: {kind: "pagination", to_restore: "page=2"}` block that sent
  agents into an unresolvable retry loop.
- **Every error envelope now carries the MCP protocol flag `isError: true`.** A client
  branching on `isError` previously saw every structured failure as a successful call.
- **`error_code` is the closed enum** (`invalid_input · not_found · ambiguous_query ·
  upstream_unavailable · rate_limited · internal`). `validation_failed`, `internal_error`,
  `snapshot_unavailable` and `output_validation_failed` are mapped onto the canon.
  **(BREAKING — wire contract.)** A missing/unknown argument is `invalid_input` naming the
  tool's accepted parameters, never `not_found`.

### Changed

- **`get_variant_interpretation` takes one required `variant_id`** (a CAID, a ClinVar
  VariationID, or an HGVS expression — detected from the value) in place of the three optional
  `caid` / `hgvs` / `clinvar_variation_id` parameters. **(BREAKING.)**
- **`get_cspec` takes one required `gn_id`**; resolving a spec from a gene, affiliation, or
  status is `list_cspecs`' job. **(BREAKING — `affiliation`/`gene_symbol` no longer accepted.)**
- **`get_cspec_criterion` takes its natural key `(gn_id, code)`** (with `rule_set_id` to
  disambiguate a code a spec defines twice; that case is now `ambiguous_query`, not
  `not_found`). The internal `criteria_id` is no longer an input. **(BREAKING.)**
- **`outputSchema` is suppressed on all 17 tools and `dereference_schemas=False`**, cutting the
  advertised tool surface from **14,536 to 5,704 tokens** (60% was `outputSchema`).
  `structuredContent` is unaffected. (TOOL-SURFACE-BUDGET Standard v1.)
- **Every paginated response carries `_meta.pagination` with `has_more`**, and `search_genes`
  reports the true candidate count so a capped list is never read as the whole set.
- The snapshot schema version is **bumped to 2** and propagated to every deploy pin (both
  compose files, the data-release manifest, derived from `data_contract`): a bundle built under
  the old (prose-in-score) contract is refused at materialization rather than served, and a
  test proves no schema pin can drift from the contract.
- **`_meta.next_commands` affordances are all callable** — the required-selector migration is
  now carried through every chaining site (search hits, the ERepo→CSpec cross-link, the shared
  builders), guarded by a test that validates each against the live tool schema.
- **Output-schema-validation errors carry the envelope in `structuredContent`**, not only the
  text mirror.

### Migration

- Read a dosage score from `haplo_score` / `triplo_score` as a code; read the human-readable
  text from `haplo_interpretation` / `haplo_description`.
- Call `get_variant_interpretation(variant_id=...)`; `get_cspec(gn_id=...)`;
  `get_cspec_criterion(gn_id=..., code=...)`. Resolve a `gn_id` with `list_cspecs`.
- Branch on the closed `error_code` enum and on the MCP `isError` flag.

## [3.0.6] - 2026-07-14

### Fixed

- **The NPM overlay no longer pins the container name NPM resolves as its upstream.**
  nginx-proxy-manager forwards by container name (`proxy_pass http://clingen-link-npm:8000`).
  Without the pin Compose auto-names the container `clingen-link-npm-clingen_link-1`, nginx
  cannot resolve the upstream, and clingen-link.genefoundry.org goes down on the next deploy.
  An unresolvable upstream also makes `nginx -s reload` fail, which blocks NPM configuration
  changes for every other site on the host.

## [3.0.5] - 2026-07-13

### Fixed

- **Signed release evidence now states the data contract this service actually declares.**
  The reusable release workflow hardcoded `--contract data-independent` and a fixed
  `data_requirements: {"mode":"none"}`, so every published manifest claimed the image binds
  to no data at all — while `container-release.json` declares `data-bound` against the
  immutable ClinGen bundle (`data-clingen-2026-07-13`,
  `sha256:e0204a40541e82fb86cf4725a2b5fa9edc5e0eec838ada9564fa8de973c51626`). Because the
  evidence assembler returns early for a data-independent contract, the strongest assertion
  in the chain — that the definition evidence binds to the exact pinned artifact — was
  silently skipped. Re-pinning the container-release standard to
  `86b11f7ed062ed84dfddcbd309e34da88f3dae5b` sources the contract and the exact data
  identity from `container-release.json`, so the manifest states the real binding and the
  assertion runs. The v3.0.4 image and its attestations are sound; only its evidence
  understated the binding, and regenerating that evidence requires this patch re-release.

## [3.0.4] - 2026-07-13

### Changed

- **The production image is now code-only.** The authoritative ClinGen snapshot is no
  longer baked into the image or committed to git. It ships as an immutable, attested
  GitHub data release (`data-clingen-2026-07-13`,
  `sha256:e0204a40541e82fb86cf4725a2b5fa9edc5e0eec838ada9564fa8de973c51626`) built by this
  repository's own ETL. The `clingen-data-init` sidecar verifies the reviewed bundle with
  no network access at all (`network_mode: none`) and atomically selects it into the
  `clingen-reference` volume; the server mounts that volume read-only.
- Adopt the GeneFoundry container-release standard, declaring `clingen-data-init` under
  `service.auxiliary` with its `init` role, `denied` egress, and exact writable and
  read-only mount targets. The sidecar is authorized by its role, not its name: the
  central gate validates every field the role permits.
- Move the reference mount and scratch space to the two paths the hardening policy
  approves: the snapshot volume is `/data` and `TMPDIR` is `/tmp`.
- Give every compose variable a default equal to the reviewed data identity, so
  `docker compose config` renders without a pre-populated environment. Only the attested
  image digest stays a required variable.

### Fixed

- A host started without its materialized snapshot no longer aborts at startup. It is
  **live but not ready**: `/health` answers `503 degraded`, MCP definitions stay servable,
  and every data-bearing tool call fails closed with a `snapshot_unavailable` envelope.
  Previously the process crashed, so a code-only image could never be started standalone.
- A snapshot whose identity does not match the deployment pins now raises the typed
  `SnapshotUnavailableError` rather than a bare `ValueError`, so it maps to the canonical
  fail-closed envelope instead of an internal error.
- The data-release publisher names its repository explicitly (it deliberately has no
  checkout, so `gh` had no remote to infer) and verifies published assets from the
  handoff directory.

## [3.0.2] - 2026-07-11

### Security

Security (defense in depth): close the FastMCP-core not-found reflection
residual (Response-Envelope Standard v1.1 §Error-message sanitation fast-follow).
FastMCP core (and the MCP SDK) reflect the caller's OWN requested tool name,
resource URI, or prompt name back to the caller and to logs BEFORE any
clingen-link middleware runs — echoing any control/zero-width/bidi/NUL code
points the caller embeds. This is a caller self-reflection surface (lower risk
than upstream injection), closed to keep caller input out of the shared log/OTel
sink and out of an agent's tool-result context. Research use only.

A new `mcp/notfound_guard.py` adds the layered fleet-standard guard, wired in the
facade:

- Layer 1 — `NotFoundGuard.on_call_tool` preflights the tool name via `get_tool`;
  an unknown name returns a FIXED, name-free `not_found` envelope (no `_meta.tool`
  echo) before core dispatch.
- Layer 2 — `NotFoundGuard.on_read_resource` re-raises a FIXED, URI-free
  `ResourceError` for any resource not-found/read failure (logs the exception
  class only, never the URI).
- Layer 3 — `install_protocol_error_handler` wraps the raw
  CallTool/ReadResource/GetPrompt request handlers as the outermost layer:
  replaces the unknown-tool *return* path (`Unknown tool: '<name>'`) with the
  fixed envelope and severs the unknown-**prompt** echo (`Unknown prompt:
  '<name>'`) — the only layer covering prompts.
- Layer 5 — `install_validation_log_filter` scrubs FastMCP-core / MCP-SDK
  validation-log records (root + `fastmcp` non-propagating Rich handlers +
  `fastmcp.server.*` / `mcp.server.lowlevel.server`) that would echo the
  caller-supplied name/URI at any level.

All fixed messages are built from constants only (sanitation strips code points
but preserves injection prose). No output-schema or envelope-shape change (PATCH).

Research use only; not clinical decision support.

## [3.0.1] - 2026-07-11

### Security

Security (defense in depth): caller-visible error messages are sanitized of
control/zero-width/bidi/NUL code points; the diagnostics detail, arg-validation
frame (now catches FastMCP's own ValidationError), and output-validation log no
longer expose exception detail/paths/argument names; upstream-influenced
parser/URL text no longer echoed. Research use only.

Detail — caller-visible error/message/diagnostics strings no longer carry
upstream-influenced or caller-influenced free text, and are stripped of the
fence's forbidden control/zero-width/bidi/NUL code points:

- The HTTP base client raises FIXED, status-keyed, body/URL-free messages for
  every non-2xx status, transport fault, and non-JSON parse failure. It no
  longer interpolates the request URL (which on the ERepo SEPIO path carries an
  upstream-supplied `uuid`) or the parser/transport exception text into the
  caller-visible message; the original exception stays on the `from` chain for
  operator tracebacks, and no upstream body is written to any log.
- A new `sanitize_message` primitive (in `mcp/untrusted_content.py`) strips the
  fence's forbidden code points and length-caps caller-visible free-text
  guidance; it backstops the MCP envelope `message`. Surfaces that carry an
  exception's own text, a filesystem path, or a caller-controlled name are given
  FIXED/redacted values instead (code-point stripping alone leaves the prose):
  - `get_diagnostics` snapshot `detail` is now the fixed `"Snapshot unavailable."`
    (previously raw `str(exc)`, which could carry the snapshot filesystem path);
    the exception type is recorded operator-side only.
  - The argument-validation error frame now emits FIXED per-error reasons keyed on
    the validation error type and redacts caller-supplied unexpected-argument
    names. The interceptor also now catches FastMCP 3.x's own
    `fastmcp.exceptions.ValidationError` (walking `__cause__` for the structured
    pydantic errors) — previously it caught only the pydantic type, so FastMCP's
    default arg-validation error reached the caller and echoed the offending
    argument name/value (which `mask_error_details` does not cover).
  - The output-schema-drift log event no longer includes the raw SDK validation
    message (only the tool name + the allow-listed schema field name).

Research use only; not clinical decision support.

## [3.0.0] - 2026-07-11

### BREAKING

Response-Envelope Standard v1.1 untrusted-content fencing. Every externally
sourced ClinGen free-text field now emits the typed `untrusted_text` object
(`kind` / `text` / `provenance` / `raw_sha256`) instead of a bare string, so
hosts and the router treat retrieved prose as opaque data rather than
instructions (defense in depth; research use only, mirrors the ClinGen
disclaimer). Reshaped fields, by tool:

- `get_variant_interpretation` `interpretation.summary`
- `get_variant_interpretations` `records[*].summary` (full/standard modes)
- `get_gene_dosage` / `search_dosage` `records[*].haplo_description` and
  `records[*].triplo_description` (full/standard modes)
- `get_cspec` / `get_cspec_criterion` `record(s).criteria[*].description`
  (and each `criteria[*].strengths[*].description`)
- `get_gene_validity` / `search_validity` `records[*].disease_name`
- `get_gene_summary` `validity[*].disease_name`,
  `dosage[*].haplo_description`, `dosage[*].triplo_description`
- `get_gene_actionability` `records[*].sepio_detail` (with `include_detail=true`):
  the whole live SEPIO assertion document — previously passed through raw and
  unbounded — is now fenced as one opaque `untrusted_text` object (its `docId` and
  every nested prose field live inside the typed `.text`, not as sibling keys).

No fenced field is duplicated in a sibling plain-string field. In particular the
gene-validity `recommended_citation` no longer embeds the raw `disease_name`; it
references the disease by its curated MONDO id instead (the human-readable label
still travels, as typed data, in the fenced `disease_name`). Each fenced field —
including inside array `items` — is declared as the typed `untrusted_text` object
(with the `kind` literal) in the tool's `output_schema`.

A new `clingen_link/mcp/untrusted_content.py` module (copied verbatim from the
fleet's released PubTator reference) provides the fence plus an explicit
`enforce_untrusted_text_limits` guard (2 MiB/object, 8 MiB/response, and a
per-tool object-count ceiling — 10000 for list-bearing tools, 128 for the
single-record `get_variant_interpretation`). Exceeding a ceiling raises a typed
`UntrustedTextLimitError`, surfaced as a distinct `response_too_large` envelope
(never a generic `validation_failed` / `internal_error`), rather than silently
truncating. The fence is the ONLY sanitation applied to the fenced value: `disease_name`
is now carried through the response model verbatim (its former model-level `strip_html`
pass was removed) so `raw_sha256` digests the raw upstream bytes and no prose is
regex-deleted, per the v1.1 rules. Obsolescence is still surfaced as the structured
`disease_obsolete` boolean derived from the raw label. (The offline ETL build still strips
presentational HTML from `disease_name` when assembling the snapshot corpus — a separate
ingest concern, distinct from the MCP output-boundary fence.)

## [2.0.7] - 2026-07-11

### Security

Re-enabled FastMCP 3.4.4 strict Host/Origin (DNS-rebinding) protection with
configurable allowlists. `ALLOWED_HOSTS` / `ALLOWED_ORIGINS` gate incoming
requests at the transport boundary (default loopback); set `ALLOWED_HOSTS` to
the proxied public host when deploying behind a reverse proxy or router
federation, otherwise requests are rejected with a 421.

## [2.0.6] - 2026-07-07

Security: stop the cross-session diagnostics rings from retaining caller free
text. `record_mcp_error` no longer stores the exception message / raw string
(only `tool_name`, `error_code`, and the exception class name), and
`record_schema_drift` no longer stores the raw SDK output-validation message
(only `tool_name` and the parsed schema `error_field`). Both rings are surfaced
verbatim by `get_diagnostics` to any caller, so a raw `str(exc)` or SDK message
could embed another session's query or response values and leak across sessions.
The full detail is still emitted operator-side on structured LOG lines.

## [2.0.5] - 2026-07-05

Harden ClinGen permalink test assertion to exact host match (clears CodeQL
py/incomplete-url-substring-sanitization).

## [2.0.4] - 2026-07-03

Fix a production crash loop (closes #26). `docker/docker-compose.npm.yml` set
`read_only: true` but relied on the base compose to supply the
`/tmp/clingen-link` tmpfs — an inheritance that never happens: the npm overlay
is deployed as a single, self-contained compose file (the GeneFoundry `-link`
fleet standard) under its own service key (`clingen_link`, distinct from the
base's `clingen-link`), so nothing from the base merges in. The result was a
read-only rootfs with no writable temp, and the snapshot `.zst` decompress at
startup (`store/db.py`) crash-looped with `No usable temporary directory`.
Make the npm overlay self-contained: declare the writable `/tmp/clingen-link`
tmpfs and `security_opt: no-new-privileges` directly, and correct the compose
hardening test to enforce the real invariant (the npm overlay MUST carry its
own tmpfs; the prod overlay — same service key, layered — inherits it).

## [2.0.3] - 2026-07-03

Single-source the package version. `clingen_link/__init__.py` now derives
`__version__` from installed distribution metadata
(`importlib.metadata.version("clingen-link")`) instead of a hardcoded literal,
so `pyproject.toml [project].version` is the sole source of truth (bump it and
metadata → `__version__` → `serverInfo` → `/health` all follow). Non-behavioral;
aligns clingen-link with the fleet versioning standard.

## [2.0.2] - 2026-07-03

Advertise the real package version in the MCP `initialize` response. The
`FastMCP(...)` constructor in `clingen_link/mcp/facade.py` had no `version=`
argument, so `serverInfo.version` defaulted to the FastMCP framework version
(`3.4.2`) instead of clingen-link's own version. Pass `version=__version__` so
hosts see `2.0.2`. `/health` was already correct. Non-breaking; the tool
surface and endpoints are unchanged.

## [2.0.1] - 2026-06-29

Adopt the **GeneFoundry Container & Deployment Hardening Standard v1** (closes #13):
pin the base image by digest (`python:3.14-slim@sha256:b877e50…`), add a CI
container scan + SBOM workflow, and never send CORS credentials with a wildcard
origin.

## [2.0.0] - 2026-06-15

Adopt the **GeneFoundry Logging & CLI Standard v1**. This is a **breaking**
release with no deprecation shims (pre-alpha, per the standard's Rule 7). The
MCP tool surface, services, and the `/health` / `/mcp` endpoints are unchanged,
so the `genefoundry-router` gateway is unaffected.

### Changed (BREAKING)

- **CLI: `argparse` → `typer`.** A single `typer` app (`clingen_link/cli.py`)
  replaces the old argparse parser. Commands: `serve`, `config`, `health`,
  `refresh`, `version`. There is no bare-serve — start the server with
  `clingen-link serve …`. `serve` options: `--transport {unified,http}`
  (default `unified`), `--host`, `--port`, `--mcp-path`, `--log-level`,
  `--disable-docs`, `--dev`.
- **Single console script.** `clingen-link = "clingen_link.cli:app"`. The old
  `clingen-link` (`server:main`), `clingen-link-mcp` (`mcp_server:main`), and
  `clingen-link-refresh` (`clingen_link.etl.refresh:main`) entry points are
  removed. The root `server.py` and `mcp_server.py` modules are deleted. The ETL
  is now reachable via `clingen-link refresh` or `python -m clingen_link.etl
  refresh`.
- **stdio removed.** The server is **Streamable HTTP only** (`unified` and its
  `http` alias). The `stdio` transport, its config Literals
  (`CLINGEN_LINK_STDIO_LOG_LEVEL` setting and the stdio transport value),
  `start_stdio_server`, and `STDIOTransportError` are gone. MCP clients connect
  to the `/mcp` HTTP endpoint (directly or via the gateway).
- **Logging: stdlib `logging` → `structlog`.** `clingen_link/logging_config.py`
  follows the fleet canon (`merge_contextvars → add_log_level → TimeStamper(iso)
  → StackInfoRenderer → format_exc_info → static fields service/version`), with a
  JSON renderer in production and a `ConsoleRenderer` in development selected by
  `CLINGEN_LINK_LOG_FORMAT` (default `json`; `--dev` forces `console`).
  Per-request correlation ids are bound via the `asgi-correlation-id`
  middleware and merged into every log event.

### Migration

- Replace `clingen-link --transport unified …` with `clingen-link serve
  --transport unified …`.
- Replace `clingen-link-mcp` (stdio) usage with the HTTP `/mcp` endpoint.
- Replace `clingen-link-refresh …` with `clingen-link refresh …`.
- Set `CLINGEN_LINK_LOG_FORMAT=console` for human-readable dev logs (default is
  JSON); `CLINGEN_LINK_STDIO_LOG_LEVEL` no longer exists.

## [1.0.0] - 2026-06-15

Adopt the **GeneFoundry Tool-Naming Standard v1** so the server composes cleanly
behind [`genefoundry-router`](https://github.com/berntpopp/genefoundry-router)
(tools surface as `clingen_<tool>` at the gateway). This is a **breaking**
release: tool and argument names change with no deprecation aliases, per the
standard's project decision (Rule 7).

### Changed (BREAKING)

- Renamed the discovery tool `get_clingen_diagnostics` → **`get_diagnostics`**.
  The embedded `clingen` source token was redundant under the gateway's
  `clingen_` namespace prefix (it produced `clingen_get_clingen_diagnostics`).
  The gateway-qualified name is now `clingen_get_diagnostics`. The payload,
  behaviour, and the service method are unchanged; update any direct callers of
  the tool name.
- Renamed the gene argument `gene` → **`gene_symbol`** (accepts a symbol or
  `HGNC:<id>`) on every gene-accepting tool: `get_gene_actionability`,
  `search_actionability`, `get_gene_dosage`, `get_gene_validity`,
  `search_validity`, `get_gene_summary`, `get_variant_interpretations`,
  `list_cspecs`, and `get_cspec`. `search_genes` keeps its free-text `query`
  argument.
- Renamed the ERepo list argument `condition` → **`disease`** on
  `get_variant_interpretations` (still accepts disease text or a MONDO id),
  aligning with `disease` used elsewhere in the server.
- `_meta.next_commands` now emit the canonical argument keys (`gene_symbol`,
  `disease`); any consumer that executed these follow-ups verbatim continues to
  work.

### Added

- Tool-name compliance test (`tests/unit/test_tool_names.py`): every registered
  tool must match `^[a-z0-9_]{1,50}$`, start with a canonical verb
  (`get|search|list|resolve|find|compare|compute`), and never embed the
  `clingen` source/self token (the gateway adds the namespace).
- README documents the canonical gateway **namespace token** `clingen` and the
  canonical argument names.

### Fixed

- Reconciled the package version to a single source: `pyproject.toml` and
  `clingen_link.__init__.__version__` are both `1.0.0`, and the FastAPI host
  (`server_manager.py`) now derives its version from `__version__` instead of a
  hard-coded literal.

### Notes

- **Pagination deviation (documented):** search/list tools keep `page` (1-based)
  + `size` (≤100) rather than the fleet's `limit`/`offset`. A `truncated` block
  in `_meta` flags omitted rows. This deviation is documented per the standard's
  pagination clause.
- `serverInfo.name` remains `clingen-link`.

## [0.1.0] - 2026-06-12

- Initial release: MCP server grounding gene/disease/variant questions in
  ClinGen's curated datasets (gene-disease validity, dosage sensitivity, clinical
  actionability, ERepo variant interpretations, and CSpec criteria
  specifications) with a bundled SQLite snapshot, freshness tracking, and a
  refresh CLI.
