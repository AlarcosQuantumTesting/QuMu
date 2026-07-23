# Changelog

All notable changes to the **QuMu** (Quantum Mutation Testing platform) project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.2.0] - 2026-06-25

### Added
- **Mutant Analytics Microservice (Python/FastAPI)**:
  - **Subsumption Tree Analysis**: Algorithm to detect subsumed/redundant mutants by resolving parent-child containment trees of killing patterns.
  - **Three-Valued Zombie Mutant Classification**: Specialized engine separating clean kills (`Killed`), survival (`Alive`), and probabilistic ambiguity (`Zombie`) due to NISQ noise.
  - **Operator Lethality & Innocuous Rankings**: Classification of mutation operators into *Most Lethal* (highest kill rate) and *Innocuous* (0% kill rate / equivalent mutants).
  - **Unstable Operator Profiling**: Detection of mutation operators producing high zombie rates and flaky test behavior.
  - **Unique Kills & MVP Test Detection**: Identification of critical tests providing sole coverage for specific mutants.
  - **Rarely Killed Mutants Identification**: Filtering and ordering mutants with low kill rates ($\le 5\%$).
  - **AI-Assisted Technical Reporting**: Integration with LLMs (Google GenAI / Gemini) to auto-generate Lead QA diagnostic reports and test suite optimization plans.
- **Oracle Mutation Support**: Added capability to target and mutate quantum oracles within quantum circuits.
- **Execution Engine Enhancements**: Support for mutant cycle duplication and execution without explicit input qubits.

### Changed
- Improved unit testing suite for mutant analysis services.
- Refined session logout security and token invalidation.

### Fixed
- Resolved synchronization issue in `QiskitExec` backend execution engine.
- Fixed budget overflow calculation errors during quantum execution runs.

---

## [1.1.0] - 2026-03-19

### Added
- **Visual Circuit Composer**: Integration of Alarcos Quirk interactive quantum circuit composer.
- **Remote Execution Engine**: Integrated remote execution server support for executing quantum circuits and mutants.
- **IndexedDB Client Caching**: Added client-side IndexedDB storage to minimize memory consumption when handling large mutant suites.

### Changed
- **Batch Processing**: Optimized project saving mechanism using batch persistence and asynchronous project loading.
- **User Feedback**: Added real-time progress feedback messages during mutant generation and saving operations.
- **Code Mapping**: Modified code transmission format for backend mapping.

### Fixed
- Fixed compilation and environment configuration settings for multi-service deployment.

---

## [1.0.0] - 2026-02-12

### Added
- **Mutation Analytics Dashboard**:
  - Visual charts for overall Mutation Score, Kill Rate per Test, and Kill Rate per Mutant.
  - Interactive killing matrix visualization with live execution updates.
- **Dark Mode Support**: Full dark theme support across the front-end dashboard.
- **CSV Export**: Added functionality to export the live killing matrix to CSV format.
- **Route Navigation & Auth Cookies**: Route-based navigation and token storage using shared HTTP cookies.

### Changed
- Prepared backends (`QuMugen`, `QiskitExec`, `Mutant-Analytics`) for production deployment with updated dependency configurations.
- Refined color scheme and visual layout of the sidebar and metrics charts.

### Fixed
- Resolved execution pipeline bugs and refined user authentication flow.

---

## [0.2.0] - 2025-12-24

### Added
- **Test Suite Execution**: Full support for executing complete quantum test suites.
- **Original Circuit Execution**: Added execution of unmutated baseline circuits prior to running mutant batches.
- **Live Killing Matrix**: Dynamic updates to the killing matrix upon execution completion.
- **Confirmation Modals**: Interactive confirmation dialogs for destructive actions.

### Changed
- Refined circuit selection, creation, and visualization components.
- Fixed text box positioning and cleaned up unused components.

### Fixed
- Fixed mutant execution pipeline failures.

---

## [0.1.0] - 2025-07-24

### Added
- **Initial Release**: Core platform architecture setup for QuMu.
- **Front-End Dashboard**: Circuit setup page, operator selection, and mutant configuration views.
- **Code Comparison**: Visual code diff viewer for comparing original vs. mutated quantum circuits.
- **Backend Refactoring**: Introduced `ExecConfig` model for repository configuration (`QuMugen` & `QiskitExec`).
- **User Authentication**: Initial user login and project saving workflow.
