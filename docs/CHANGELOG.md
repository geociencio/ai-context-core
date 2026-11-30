# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [5.1.1] - 2026-11-29 - Release automation and context integrity

### Added
- **Automated release workflow** `.github/workflows/release.yml`: a tag creates a
  draft GitHub Release; publishing it runs the version guard, Ruff, tests,
  `ai-ctx verify`, build, `twine check`, PyPI Trusted Publishing (OIDC) and
  attaches the wheel/sdist to the release.
- `scripts/check_release_version.py` verifies that the tag, `pyproject.toml`,
  `__init__.py` fallback and `uv.lock` report the same version.

### Fixed
- Project structure rendering no longer shells out to the external `tree`
  binary. The deterministic Python renderer keeps local, CI and golden reports
  identical across platforms.
- `ai-ctx context --check` is now read-only: it no longer regenerates and
  overwrites artifacts before checking. Context manifests record artifact hashes
  for `AI_CONTEXT.md` and `project_context.json`, so `verify`/`--check` detect
  manual edits as well as stale sources, config and embedded docs.

### Changed
- **Agentic framework v1.4.2**: the `.agent/` submodule is pinned to a hardened
  framework with 37 tooling tests, CI, configurable project commands, Python 3.9
  support, and validated QGIS domain-pack templates. `qa-docker` is retained as a
  deprecated alias for `testing-standards`. No package API changes.

## [5.0.1] - 2026-10-10 - Post-Release Cleanup

### Changed
- **Single render path**: `ai-ctx analyze` now runs `compile_context → render_context`
  for every source (builtin and external) instead of a separate legacy engine render.
  All artifacts share one provenance/schema (`ProjectAnalyzer.analyze()` /
  `_generate_outputs()` removed). `ai-ctx analyze --format` is `markdown|json`.
- `pyproject.toml`: description updated to the context-compiler identity;
  Development Status classifier raised to Production/Stable.

### Removed
- Post-v5.0.0 residue: `ContextAggregator` alias + `deprecations.py` (window
  elapsed), `graph_engine` alias, dead `maintenance_group`, the unused
  `MetricsCalculator.halstead_metrics`/`calculate_halstead_metrics`,
  `calculate_project_metrics(extra_data=...)`, unused `get_category` methods and
  the `SummaryGenerator` alias.
- Repository hygiene: orphan `test_project/` fixture, `.ai-context/` prompt and
  root scratch/cruft (`base.json`, `test_analysis.json`, `current_metrics.json`,
  `full_analysis.md`, `report.md`, `test_strategy.py`, `audit_quality.py`,
  `check_docs.py`).

### Fixed
- `sloc_helpers` no longer uses the deprecated `ast.Str` (removed in Python 3.14);
  string docstrings are detected via `ast.Constant`.

## [5.0.0] - 2026-10-09 - Context-Only Contract

### Added
- **Token budget + manifest (F3)**: `ai-ctx context --max-tokens N` caps
  `AI_CONTEXT.md` with deterministic truncation; per-section limits via
  `[context.budget]`. Every render writes `context_manifest.json` with exact
  per-section token deltas, budget and total (`total == header + sum(sections)`),
  plus `_meta` provenance when available. Heuristic `chars/4` estimator.
- **verify / symbols / health (F4)**: `ai-ctx verify` exits 1 on staleness
  (content hash of analyzed inputs recorded in `_meta.content_hash`);
  `ai-ctx context --check` gates CI; `ai-ctx symbols [--grep]` emits versioned
  `symbols.json` (definitions + references with `file:line`); `ai-ctx health`
  reports freshness, tokens, symbol coverage and provenance (no quality gate).

### Changed
- **Context-only contract (v5.0.0)**: `ai-context-core` is now a **context
  compiler** (`source → transform → render → verify`), a consumer of analysis
  rather than an analyzer ([ADR-0008](adr/0008-context-only-contract.md)).
  - New pluggable extraction layer: `ai-ctx context --source auto|external|builtin`
    (external reads `qgis-plugin-analyzer`'s `analysis_results/project_context.json`;
    builtin is the retained internal engine). Hybrid: structure/git/manual-notes
    are always computed by core.
  - `AI_CONTEXT.md` renders only `structure`, `metrics`, `dependencies`, `git`.
  - `PROJECT_SUMMARY` is markdown-only (HTML dashboard dropped).
  - Entry-point detection is limited to the `__main__` guard.

### Removed
- **Commands**: `audit`, `inspect`, `qgis`, `security`, `patterns`, `full-scan`,
  `fix`, `scaffold`, `doctor`, `interactive`, `serve` (capabilities moved to
  `qgis-plugin-analyzer` / `agentic-forge`).
- **Analysis domains**: security (secrets/injection), QGIS compliance/i18n,
  design patterns, anti-patterns, Halstead-as-design-pattern, and the
  `qgis` config profile. QGIS compliance, i18n, security and CC gates are owned
  by `qgis-plugin-analyzer`.
- **Modules**: ~50 visitors/builders and their CLI/dependency modules; `serve`
  HTTP server and `html_builder`.

### Fixed
- **Read-only commands no longer write artifacts**: `stats`, `deps`, `roadmap`
  and `graph` use the side-effect-free `ProjectAnalyzer.collect()` instead of
  `analyze()` (which rewrote `AI_CONTEXT.md`, `project_context.json`,
  `context_manifest.json`, `PROJECT_SUMMARY.md`).
- **Project config is honored everywhere**: the deprecated `ConfigLoader`
  facade (which silently ignored `.ai-context/config.toml` and profiles) was
  removed; all commands use the canonical `load_config(root_path)`.
- **`ai-ctx init` templates**: the workflow/prompt template path pointed at a
  non-existent `cli/templates` directory and copied nothing; it now resolves to
  the packaged `templates/` directory.
- **`ai-ctx compare`** now reads metrics via `metric_keys` and no longer
  references the removed `security_issues` key.

### Changed
- **Divergence cleanup**: single source of truth for module metric aggregates
  (`calculator.summarize_modules` shared by the builtin calculator and the
  external adapter), one unused-imports implementation, one git access path
  (`GitRunner`) and one git renderer (`GitTechBuilder`), and `formatter`
  constants aliased to `metric_keys`.
- **Dead code removed**: legacy `context/manager.py` + `context/components/*`
  (prompt builders, store, extractor — constructed but never used, and it read
  stale artifacts on every analyzer init), unused `constants.py` entries, dead
  `defaults.toml` blocks, and unused `AnalysisResult` helpers.
- **Performance**: the content hash reuses the analysis scan
  (`engine.collect()` → `hash_files`), and the discarded QGIS-metadata parse was
  dropped from the engine.

### Deprecated
- Removed commands are kept as **hidden redirect stubs** for one release
  (invoke the old name to see where the capability moved); they exit 0.
  `REMOVAL_VERSION` is `5.0.0`.

## [4.1.1] - 2026-10-08 - Report Correctness Fixes

### Changed
- **Code-scoped churn**: git churn now excludes paths outside the analysis
  scope (docs, build artifacts, …) and keeps the original git-wide total as an
  "all tracked" reference in `ai-ctx git` and `AI_CONTEXT.md`.
- **QGIS Processing note**: the "No Processing Algorithms found" recommendation
  is now shown only when the plugin imports the Processing framework without
  defining algorithms; plugins with no processing intent no longer get the advice.

### Fixed
- **Analysis cache invalidation**: the cache now stores a `_meta` block
  (`schema`, analyzer `version`, and a config fingerprint) and is discarded when
  any of them changes, so upgrading `ai-ctx` or editing the config can no longer
  replay stale AST results.
- **Real security severity**: `PROJECT_SUMMARY.md` now reports the actual highest
  severity of a module's findings instead of always showing `HIGH`; the AST-only
  path and secret merges both recompute it.
- **Intentional re-exports**: names declared in `__all__` are treated as used, and
  package `__init__.py` files are exempt from unused-import reporting by default
  via `[patterns.unused_imports].ignore_package_reexports`.

## [4.1.0] - 2026-10-08 - Context Map & Debt Prioritization

### Added
- **Import graph & dependency diagram repaired**: imports carrying a
  distribution package prefix and relative imports resolve correctly; the Mermaid
  diagram was rewritten (collision-free node IDs, `class` for every cited node).
  Self-analysis edges grew 28 → 45.
- **Realistic churn & hotspots**: churn now uses `git log --numstat
  --find-renames` grouped per file; `AI_CONTEXT.md` shows a top-5 churned files
  list cross-referenced with hotspots.
- **Anti-pattern severity & allowlist**: magic-number `allowlist`, severity
  ordering, and a `min_severity` cutoff via `[patterns.antipatterns]`.
- **Context-only mode**: new `ai-ctx context` command; `ai-ctx analyze` labels
  its score as heuristic; `ai-ctx audit` remains the sole gate.
- **Configurable `AI_CONTEXT.md` sections**: `[context].sections` toggles which
  sections are rendered.

### Changed
- Unified configuration loading into a single canonical
  `providers.config_loader.load_config` (TOML preferred, YAML legacy fallback);
  `config.loader.ConfigLoader` is now a `DeprecationWarning` facade.
- `sync_metrics.py` now emits the framework-compatible `summary`/`last_session`
  schema expected by `forge metrics validate`.

### Removed
- Dropped the low-value `PROJECT KEYWORDS` section from `AI_CONTEXT.md`.

### Fixed
- `__future__` imports are no longer flagged as unused.

## [4.0.0] - 2026-10-08 - Dead Code Removal & Metric Key Contract

### Removed (Breaking)
- **Dead `CheckerRegistry` chain**: removed `visitors/checker_registry.py`,
  `visitors/security_checker.py`, `visitors/tech_debt_checker.py`, and
  `visitors/debt.py`, plus the `run_analysis` / `find_security_issues` /
  `GenericIssueDetector` / `detect_ast_security_issues` symbols in
  `visitors/issues.py`.
- **Registry surface**: removed the unused `register_visitor`,
  `register_post_processor`, and `get_checker_registry` APIs from
  `analyzer/registry.py`.
- **Facade**: removed the deprecated `analyzer/pattern_base.py` re-export
  (import `ai_context_core.analyzer.visitors.pattern_base.PatternDetector`).

### Changed
- **Secrets scanning**: `secrets_scanner.py` moved from `visitors/` to
  `providers/` (pure detection stays in visitors; file I/O lives in providers).
- **Observer rules**: removed the `# noqa: F401` re-export hop between
  `observer_rules.py` and `observer_signal_rules.py`.
- **Metric key contract**: `stats`, `analyze`, `ai_recommendations`,
  `context_metrics`, and `summary_generator` now read project metrics via
  `metric_keys` constants; complexity aggregation keys are canonicalized in
  `formatter.py`.

### Fixed
- **Anti-patterns surfaced**: anti-pattern detections (God Object, Spaghetti
  Code, Magic Numbers, Dead Code) are now aggregated and rendered in
  `AI_CONTEXT.md` (previously computed but never reported).

## [3.2.0] - 2026-02-08 - Scoped i18n & TOML Standardization

### Added
- **i18n Scoping**: New configuration option `[qgis.i18n]` to filter translation analysis by path (e.g. `gui_only`, `custom`).
- **CLI**: Added `--i18n-scope` flag to `ai-ctx qgis`.
- **TOML Support**: Full migration to TOML for defaults and profiles.

### Changed
- **Configuration Standard**: TOML is now the primary and recommended format for all configurations.
- **License**: Officially moved to **GNU General Public License v3 (GPLv3)**.

### Refactored
- **Architectural Cleanup**: Removed all backward compatibility facade files from the package root.
- **FS Utilities**: Modularized ignore filter and scanner logic.

## [3.1.2] - 2026-02-07 - Architectural Stabilization & Global Localization
### Refactored
- **Analyzer Architecture**: Restructured the analyzer into specialized `visitors`, `builders`, and `providers` packages for better maintainability and scalability.
- **Backward Compatibility**: Implemented facade-based compatibility layer to support legacy imports and ensure 100% test pass rate.

### Added
- **CLI Suite Expansion**:
    - `ai-ctx doctor`: Environmental diagnostics and health checks.
    - `ai-ctx fix`: Auto-remediation for linting and project structure.
    - `ai-ctx graph`: Architecture visualization (Mermaid diagrams).
    - `ai-ctx roadmap`: Technical debt prioritization (Complexity × Churn).
    - `ai-ctx scaffold`: Design pattern code generation.
    - `ai-ctx compare`: Snapshot-based regression tracking.
- **Reporting**: Added `--format json` to `ai-ctx analyze` for structured data extraction.
- **Design Pattern Standardization**: Unified detector hierarchy and improved rule modularization.
- **Component Consolidation**: Merged singleton and observer logic into cohesive rule sets.

### Changed
- **Performance Optimization**: 
    - Incremental analysis using `mtime` and `size` to avoid redundant hashing.
    - Parallel processing task batching to reduce IPC overhead.
    - Optimized `fs_scanner` for large-scale directory traversal.

### Fixed
- **FS Utilities**: Restored missing facade exports in `fs_utils.py`.
- **Linting**: Updated pre-commit configurations and resolved new Ruff rules.

- [x] Test Coverage Boost: Achieved **98%** project-wide test coverage (263 tests), covering all critical modules including `engine`, `fs_utils`, `dependencies`, and `checkers`.
- [x] System Stability: Implemented comprehensive edge case handling for filesystem operations, complexity calculations, and dependency analysis.
- [x] **Documentation Localization Sprint**: Translated and modernized all core technical guides to English, establishing a universal documentation standard (v3.1.2 baseline).
    - **Updated**: `README.md`, `CONFIGURATION.md`, `PATTERNS_DETECTION.md`.
    - **Modernized**: `PROFILES_GUIDE.md`, `QUICK_START.md`, `ARCHITECTURAL_ANALYSIS.md`.
    - **Localized**: `AGENTIC_IMPLEMENTATION_GUIDE.md`, `i18n_improvement_guide.md`, `DEVELOPMENT_LOG.md`.

## [3.1.1] - 2026-02-07 - QGIS Profile & Analysis Fixes

### Refactored
- **Analyzer Architecture**: Restructured the analyzer into specialized `visitors`, `builders`, and `providers` packages for better maintainability and scalability.
- **Backward Compatibility**: Implemented facade-based compatibility layer to support legacy imports and ensure 100% test pass rate.

### Added
- **Integration Tests**: Added `tests/test_qgis_command.py` to verify the full QGIS compliance command flow.

### Fixed
- **QGIS Profile Enforcement**: Fixed critical bug where the `qgis` command failed to load its specialized profile, resulting in a default 0.0 compliance score.
- **Worker Execution**: Resolved `AttributeError` in `fs_utils.py` by correctly exporting `read_file_fast`, fixing silent analysis failures.
- **i18n Heuristics**: Refined translatable string detection to be more resilient to short mock strings in tests.


## [3.1.0] - 2026-02-07 - Quality Excellence & Extreme Fragmentation

### Refactored
- **Analyzer Architecture**: Restructured the analyzer into specialized `visitors`, `builders`, and `providers` packages for better maintainability and scalability.
- **Backward Compatibility**: Implemented facade-based compatibility layer to support legacy imports and ensure 100% test pass rate.

### Added
- **README Update**: Integrated a comprehensive comparison matrix featuring contemporary tools like **Repomix**, **Code2Prompt**, and specialized QGIS checkers.
- **New Modular Components**: 
    - `observer_components/`: Granular logic for Observer pattern detection.
    - `singleton_components/`: Refined rules for Singleton identification.
    - `builder_components/`: Separated graph resolution from path mapping.
    - `i18n_components/`: Specialized string and call handling for QGIS analysis.
    - `import_visitor_components/`: Modularized import extraction and unused detection.
    - `issues_components/`: Fragmented registry and specialized scanners (Secrets, Debt, Optimizations).
    - `ignore_components/`: Separated pattern loading and regex compilation.

### Changed
- **Architectural Excellence (Phase 4)**: Applied extreme fragmentation to reduce all project module complexities to **< 15** (Source directory maximum: 14).
### Quality Metrics
- Achieved record **90.4/100 Quality Score**.
- Achieved **60.6 Average Maintenance Index**.
- **Facade Patterns**: Transformed `imports.py`, `i18n.py`, `singleton.py`, `observer.py`, `issues.py`, `ignore_filter.py`, and `import_visitor.py` into clean facades for modular components.

### Fixed
- **SLOC Accuracy**: Refined SLOC calculation by extracting specialized docstring range detection.
- **Git Analysis Parsing**: Modularized `GitParser` for better maintainability and error handling.

## [3.0.3] - 2026-02-07 - i18n Precision & Heuristic Refinement

### Refactored
- **Analyzer Architecture**: Restructured the analyzer into specialized `visitors`, `builders`, and `providers` packages for better maintainability and scalability.
- **Backward Compatibility**: Implemented facade-based compatibility layer to support legacy imports and ensure 100% test pass rate.

### Added
- **QGIS Compliance Tests**: New unit tests for i18n aggregation and heuristic validation (`tests/test_qgis_compliance.py`).

### Fixed
- **i18n Aggregation**: Now correctly sums both `tr()` and `translate()` calls in QGIS compliance analysis.
- **i18n Heuristics**: 
    - Dramatically reduced false positives in string counting by ignoring logger calls (`debug`, `info`, etc.) and common exceptions (`ValueError`, `TypeError`, etc.).
    - Improved filtering of technical strings like paths, URLs, and pure placeholders (`{}`).
    - Excluded single-character strings from the translatable count.

## [3.0.2] - 2026-02-07 - Python 3.14 Compatibility & Analyzer Logic Fixes

### Refactored
- **Analyzer Architecture**: Restructured the analyzer into specialized `visitors`, `builders`, and `providers` packages for better maintainability and scalability.
- **Backward Compatibility**: Implemented facade-based compatibility layer to support legacy imports and ensure 100% test pass rate.

### Added
- **Python 3.14 Compatibility**: Safely handle the removal of `ast.Str` in Python 3.14 by using `ast.Constant` as a fallback in SLOC calculation.
- **Regression Tests**: Added dedicated tests for AST metrics compatibility on latest Python versions.

### Fixed
- **Complexity Calculation**: Fixed critical logical bug where `try` and `async with` blocks were double-counted in cyclomatic complexity analysis.
- **QGIS i18n Scoring**: 
    - Resolved `KeyError` when analyzing `QCoreApplication.translate` calls.
    - Optimized string counting to exclude docstrings from the total string count, preventing unfair score dilution.
    - Added heuristic to skip obvious internal IDs/keys in string enumeration.
- **Recursive Ignore Filter**: Fixed `IgnoreFilter` failure to detect files inside ignored directories during certain traversal modes; now recursively checks all path segments.
- **Legacy Fallbacks**: Removed redundant `_simple_complexity` fallback in favor of central `ComplexityVisitor`.

## [3.0.1] - 2026-01-30 - QGIS Metadata Patch

### Fixed
- **QGIS Metadata Display**: Resolved critical bug where `ai-ctx qgis` command displayed "N/A" for metadata fields despite valid validation. Field access logic in CLI was corrected to match parsed structure.

## [3.0.0] - 2026-01-30 - CLI Expansion & Enhanced Analysis

### Refactored
- **Analyzer Architecture**: Restructured the analyzer into specialized `visitors`, `builders`, and `providers` packages for better maintainability and scalability.
- **Backward Compatibility**: Implemented facade-based compatibility layer to support legacy imports and ensure 100% test pass rate.

### Added
- **5 New CLI Commands**:
  - `ai-ctx deps`: Dependency analysis (unused imports, cycles, coupling metrics)
  - `ai-ctx git`: Git evolution tracking (hotspots, code churn)
  - `ai-ctx stats`: Quick project statistics with formatted tables
  - `ai-ctx qgis`: QGIS plugin compliance validation
  - `ai-ctx clean`: Cache and artifact cleanup utility
- **Rich Table Formatting**: Terminal output now uses `rich` library for beautiful formatted tables
- **Dependency Analysis Features**:
  - Import graph with cycle detection
  - Unused imports identification across the project
  - Coupling Between Objects (CBO) metrics
  - Graph density and DAG validation
- **Git Evolution Tracking**:
  - Hotspots analysis (most frequently modified files)
  - Code churn metrics (lines added/deleted over time periods)

### Changed
- **README.md**: Completely reorganized with 5 feature subsections and expanded comparison table
- **Feature Documentation**: Added comprehensive documentation for all 14 CLI commands
- **Comparison Table**: Expanded to include 6 tools (repo2txt, code2prompt, aider, radon, pylint) with 13 characteristics
- **CLI Organization**: Commands now grouped into Core, Analysis, Specialized, and CI/CD categories

### Fixed
- **Git Repository Detection**: Fixed `GitAnalyzer.is_repo()` false positives by changing `check=False` to `check=True`
- **Test Robustness**: Improved `test_is_git_repo` using mocking for environment independence

### Breaking Changes
- **Major Version Bump**: Significant CLI expansion warrants v3.0.0
- All existing commands remain backward compatible


## [2.1.3] - 2026-01-30 - SLOC Engine & Metadata Fix

### Refactored
- **Analyzer Architecture**: Restructured the analyzer into specialized `visitors`, `builders`, and `providers` packages for better maintainability and scalability.
- **Backward Compatibility**: Implemented facade-based compatibility layer to support legacy imports and ensure 100% test pass rate.

### Added
- **SLOC Engine**: New `calculate_sloc` function in `ast_metrics` to accurately count code excluding docstrings/comments.
- **Reporting**: Reports now display both "Source Lines (SLOC)" and "Total Physical Lines".

### Fixed
- **QGIS Metadata**: Resolved `configparser` error when `metadata.txt` already contained a `[general]` header (implemented `strict=False`).
- **Security Tests**: Restored `issues.detect_ast_security_issues` alias for backward compatibility with test suites.
- **AI Recommendations**: Standardized result dictionary keys (`category`) to prevent `KeyError` in visualizers.

### Changed
- **Quality Metrics**: `Maintenance Index` now uses SLOC instead of raw line count for better accuracy.
- **Docstring Coverage**: Major documentation push reaching 95% coverage across core analyzer components.

## [2.1.2] - 2026-01-30 - Engine Liquidity & Quality Peak

### Refactored
- **Analyzer Architecture**: Restructured the analyzer into specialized `visitors`, `builders`, and `providers` packages for better maintainability and scalability.
- **Backward Compatibility**: Implemented facade-based compatibility layer to support legacy imports and ensure 100% test pass rate.

### Added
- **aggregator.py**: New module dedicated to project-level results aggregation and post-processing.
- **Compatibility Layers**: Restored legacy API support in `ast_utils`, `issues`, `dependencies`, and `git_analysis` using modern facades.

### Changed
- **Engine Refactoring**: Deep cleanup of `engine.py`, transforming it into a high-level orchestrator.
- **Metrics Alignment**: Synchronized `defaults.toml` weights with `ProjectScorer` implementation.
- **Quality Score**: Reached record 62.3/100 score on the project's own analysis.

### Fixed
- **Stability**: Resolved multiple `AttributeError` and `KeyError` issues caused by module fragmentation.
- **CBO Metrics**: Fixed coupling calculation in `dependencies.py`.

## [2.1.1] - 2026-01-26 - Major Architectural Upgrade & Advanced CLI

### Refactored
- **Analyzer Architecture**: Restructured the analyzer into specialized `visitors`, `builders`, and `providers` packages for better maintainability and scalability.
- **Backward Compatibility**: Implemented facade-based compatibility layer to support legacy imports and ensure 100% test pass rate.

### Added
- **Full Modularization**: Complete refactor of all 18 core modules into class-based, decoupled architectures across 6 phases.
- **Improved Metrics Engine**: Centralized quality logic in `ProjectScorer`.
- **Strategy Prompting**: Multi-model LLM support in `AIContextManager`.
- **Final Modularization**: Deep refactor of `reporting.py` and `patterns.py` into class-based section generators and detectors.
- **Major Refactoring**: Deep refactor of `ast_utils.py`, `dependencies.py`, `fs_utils.py`, and `engine.py` to reduce complexity and improve modularity.
- **HTML Reporting**: New `--format html` option to generate interactive project summaries.
- **Advanced CLI**: Added specialized subcommands: `inspect`, `serve`, `audit`, `patterns`, `security`, and `help-me`.
- **Mermaid Diagrams**: Visual dependency graphs integrated into Markdown and HTML reports.
- **AI Recommendations**: Heuristic engine (`ai_recommendations.py`) for automated quality and maintenance advice.
- **Secret Filtering**: Logic to ignore common placeholders ("change_me", "example") in security scans.
- **Incremental Cache**: Implementation of persistent cache with `--no-cache` support to force re-analysis.
- **Testing Standards**: New agent skill and workflow to standardize testing with Pytest and Docker.
- **Maintenance Index (MI)**: Comprehensive maintainability scoring for modules and project level.
- **Git Analysis**: Native integration to detect Hotspots and monitor Code Churn over time.
- **Design Patterns**: New detection module supporting Singleton, Factory, Observer, Strategy, and Decorator patterns.
- **Advanced Dependencies**: Implemented CBO (Coupling Between Objects) metrics and smart detection of unused imports.
- **Multi-Framework**: Added support for Django (Settings, URLs, Applications), Flask, and FastAPI entry points.
- **Core Analyzer**: New `is_entry_point` detection for QGIS, Click, Flask, and FastAPI apps.
- **Anti-Patterns**: Created detection module for God Objects, Spaghetti Code, Magic Numbers, and Dead Code.
- **Security**: Enhanced AST-based security scanning for asserts and SQL injections.
- **Docker Support**: Multi-stage Dockerfile with development, test, and production images.
- **Docker Compose**: Services for development, testing, and linting.
- **Makefile Targets**: Added `docker-build`, `docker-test`, `docker-lint`, `docker-shell`, `docker-clean`.

### Changed
- **Hotspot Refactoring**: Major refactor of `ast_utils.py`, `engine.py`, and `reporting.py` to reduce complexity.
- **Workflow**: Updated `run-tests` to default to `make docker-test`.
- **Workflows**: Enhanced all session workflows with Agent Actions and validation criteria.
  - `inicia-sesion`: Added context prioritization and Docker support.
  - `cierra-sesion`: Added code formatting, historical archiving, and mandatory session reports.
  - `crea-el-comit`/`create-commit`: Added AI-assisted commit message generation.
- **CLI Commands**: Fixed workflow commands to use correct module path.
- **Code Formatting**: Applied black formatter to entire codebase.

### Documentation
- **README**: Added comprehensive Docker usage section.
- **Session Reports**: Created structured session documentation in `docs/sessions/`.
- **Next Steps**: Implemented historical archiving system for development continuity.
- **Architecture Decision Records (ADR)**: Established ADR process with template and initial records.
- **Improvement Planning**: Comprehensive roadmap for ai-context-core enhancements.

## [2.5.0] - 2026-01-26 - Performance & GIS Edition

### Refactored
- **Analyzer Architecture**: Restructured the analyzer into specialized `visitors`, `builders`, and `providers` packages for better maintainability and scalability.
- **Backward Compatibility**: Implemented facade-based compatibility layer to support legacy imports and ensure 100% test pass rate.

### Added
- **Advanced QGIS Heuristics**: 
    - Full detection of **QGIS Processing Framework** (Algorithms and Providers).
    - **i18n Coverage**: Automated validation of `self.tr()` and `translate()` usage.
    - **Qt6 Transition Audit**: Proactive detection of PyQt5 imports and legacy SIGNAL/SLOT macros to prepare for QGIS 4.
    - **Architecture Notes**: Integration of manual documentation from `.ai-context/architecture_notes.md` into final reports.
- **Strict Metadata Validation**: Rigorous checker for `metadata.txt` adhering to official QGIS.org standards.

### Fixed
- **CLI Robustness**: Fixed a critical `KeyError` in `ai-ctx patterns` and `ai-ctx security` caused by missing heuristic keys in the analyzer results.

## [2.5.2] - 2026-01-26 - Bugfix Real Release

### Fixed
- **KeyError 'class'**: Fixed a critical crash in `SummaryGenerator` and `AICtxGenerator` when processing patterns without a class name. This fix was intended for v2.5.1 but was not correctly included in that release's code.

## [2.5.1] - 2026-01-26 - Failed Release (Bugfix Edition)

### Fixed
- **KeyError 'class'**: (Partial/Incomplete) Initial attempt at fixing the reporting crash. Release was invalid due to missing source code updates.

## [Unreleased]
### Added
- **License Formalization**: Officially consolidated the project license under **GNU General Public License v3 (GPLv3)**.
- **Metric Aggregation**: Added "Total Physical Lines" to project-level metrics and reports (Markdown/HTML) to improve documentation density analysis.
### Refactored
- **Analyzer Architecture**: Restructured the analyzer into specialized `visitors`, `builders`, and `providers` packages for better maintainability and scalability.
- **Facade Elimination**: Removed all backward compatibility facade files from the `analyzer` package root, successfully migrating 266 tests and CLI commands to the modular structure.

### Added
- New `patterns_detectors/` package for modular design pattern detection.
- `ignore_filter.py` module extracted from `fs_utils.py` for better separation of concerns.

### Added
- **Configuration**: Unit tests for config system and full documentation in `docs/CONFIGURATION.md`.
- **CI/CD**: GitHub Actions workflow for automated testing and quality auditing.
- **Workflows**: Optimized local workflows (`inicia-sesion`, `cierra-sesion`) with hybrid Docker/uv support.

### Fixed
- **Engine**: Resolved `KeyError: complexity` in summary generation for errored files.
- **Linting**: Fixed import order and unused variables across `analyzer` modules.
- **Clean Code**: Removed legacy garbage content from `dependencies.py`.

### Refactored
- **Modular Architecture**: Extracted 6 specialized modules from `analyzer` package (`complexity_visitor.py`, `import_visitor.py`, `html_builder.py`, `summary_generator.py`, `pattern_utils.py`, `constants.py`) reducing complexity in `reporting.py` (-267 lines, -30%) and `ast_utils.py` (-200 lines, -44%).
- **Constants Centralization**: Eliminated magic numbers by centralizing 75 configuration constants across 11 categories (complexity, quality, security, QGIS, git, patterns, etc.).
- **Backward Compatibility**: Added wrapper functions in `ast_utils.py` to preserve public API for `calculate_complexity()`, `extract_imports()`, and `detect_unused_imports()`.

### Fixed
- **DecoratorDetector**: Fixed `KeyError 'class'` by standardizing result structure to use `'class'` key consistently across all pattern detectors.

### Optimized
- **FastIgnore Engine**: High-performance file filtering system using compiled Regex (linear speedup).
- **Smart Parallelism**: Dynamic execution engine that chooses between sequential and parallel processing based on codebase size to eliminate IPC overhead.
- **Single-Pass Pattern Detection**: Unified all architectural detectors into a single `ast.NodeVisitor` pass, reducing AST traversal overhead by ~60%.
- **High-Efficiency Cache**: Refactor of `LRUCache` to use `OrderedDict`, achieving consistent $O(1)$ performance for eviction and lookups.



## [1.0.1] - 2026-01-22

### Fixed
- **Configuration**: Fixed missing `defaults.yaml` and templates in installed package by adding `MANIFEST.in` and updating `pyproject.toml`.

## [1.0.0] - 2026-01-11

### Refactored
- **Analyzer Architecture**: Restructured the analyzer into specialized `visitors`, `builders`, and `providers` packages for better maintainability and scalability.
- **Backward Compatibility**: Implemented facade-based compatibility layer to support legacy imports and ensure 100% test pass rate.

### Added
- **Docstrings**: Fully standardized all core modules to Google Style (98.2% coverage).
- **Security**: Added advanced obfuscation and false positive reduction for security scanning.
- **Licensing**: Added GPL-3.0-or-later license and professional PyPI metadata.
- **Tests**: Initial unit test suite for analyzer modules (`ast_utils`, `fs_utils`, `issues`).
- **Docs**: Comprehensive Release Workflow and AI documentation.

### Changed
- **Analyzer Refactoring**: Major modularization of `fs_utils.py`, `ast_utils.py`, and `engine.py`.
- **Localization**: Full translation of CLI, reports, and logs to English.
- **Technical Debt**: Reduced cyclomatic complexity across all core modules.

## [0.1.0] - 2026-01-11

### Refactored
- **Analyzer Architecture**: Restructured the analyzer into specialized `visitors`, `builders`, and `providers` packages for better maintainability and scalability.
- **Backward Compatibility**: Implemented facade-based compatibility layer to support legacy imports and ensure 100% test pass rate.

### Added
- **Core Engine**: Initial release of the modular analysis engine.
- **CLI**: `ai-ctx` command line interface with `init` and `analyze` commands.
- **Profiles**: Support for configurable analysis profiles (Generic, QGIS Plugin).
- **Workflows**: Standardized workflow templates for AI-assisted development (`inicia-sesion`, `crea-el-comit`).
- **AST Analysis**: Static analysis capabilities for metrics, types, and docstrings.
- **Dependency Graph**: Graph-based dependency analysis and cycle detection.
