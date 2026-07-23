<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/qumu_logo.png" width="50%">
    <img src="images/qumu_logo.png" width="50%" alt="QuMu Logo">
  </picture>
</p>

# QuMu: A Configurable Tool for Quantum Mutation Testing with AI-Assisted Analytics

![Java Version](https://img.shields.io/badge/java-JDK%2021-orange.svg)
![Spring Boot](https://img.shields.io/badge/spring%20boot-4.0.2-brightgreen.svg)
![Angular Version](https://img.shields.io/badge/angular-14-red.svg)
![Python Version](https://img.shields.io/badge/python-3.14%2B-blue.svg)
![FastAPI](https://img.shields.io/badge/fastapi-0.100%2B-009688.svg)
![Qiskit](https://img.shields.io/badge/quantum-Qiskit-purple.svg)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)

**QuMu** is a comprehensive, configurable, and auditable web-based platform for **Quantum Mutation Testing (QMT)**. It bridges the gap between quantum circuit design, automated mutant generation, execution on quantum simulators/hardware, statistical mutation analysis (including subsumption and zombie mutants), and interactive natural-language AI assistance.

QuMu is composed of four main decoupled services:

1. **Angular Front-End**: Interactive web dashboard featuring a visual circuit composer (Quirk), operator selection, live killing matrix, statistics visualizer, and conversational AI chat.
2. **QuMugen Back-End**: Java/Spring Boot engine for automated quantum mutant generation, supporting 32 mutation operators and rectangular region-based scoping (qubit rows and time-slice columns).
3. **QiskitExec Back-End**: Java/Spring Boot engine orchestrating mutant execution and applying a three-valued threshold oracle (`killed`, `zombie`, `alive`) to handle probabilistic NISQ outputs.
4. **Mutant-Analytics Back-End**: Python/FastAPI service computing rich statistical metrics (subsumption analysis, unique kills, rarely killed mutants, zombie summaries) and leveraging Large Language Models (LLMs) to generate technical reports and power an interactive AI assistant.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/architecture.png" width="80%">
    <img src="images/architecture.png" width="80%" alt="QuMu Architecture">
  </picture>
</p>

---

## Overview

Quantum Mutation Testing assesses the fault-detection capability of quantum test suites. However, traditional QMT tools only report a binary mutation score, suffer from mutant explosion, and lack mechanisms to handle the inherent noise and probabilistic nature of quantum program execution.

QuMu addresses these challenges by offering:
- **Scoped Mutation**: Bounding mutation to specific qubit rows and column time slices to isolate logical oracles.
- **Zombie Mutant Classification**: Introducing a three-valued classification model to quantify probabilistic ambiguity between noise-tolerant thresholds and absolute kills.
- **Auditable & Rich Analytics**: Live killing matrix, subsumption trees, unique kill detection, and rarely killed mutant identification.
- **AI-Assisted Interpretation**: An integrated LLM assistant that explains execution results and provides actionable recommendations to strengthen test suites.

---

## Main Features

### 1. Circuit Definition & Scoped Mutant Generation (`QuMugen`)
- **Visual Circuit Composer**: Embedded Quirk simulator for real-time circuit creation and validation, supporting JSON and Qiskit imports.
- **32 Mutation Operators**: Grouped into 6 families:
  - *Initialization Errors*: Alter initial qubit values or duplicate initial gates.
  - *Control Gates*: Swap control/controlled qubits, modify control conditions.
  - *Swap Gates*: Replace gates with distinct quantum operations.
  - *Position Errors*: Move gates up/down adjacent or across all lines.
  - *Phase Gates*: Adjust rotation angles ($\pi/2$, $\pi/4$, etc.).
  - *Other Operators*: Non-control gate removal, gate duplication.
- **Region-Based Scoping**: Delimit mutation to a sub-grid of qubits (rows) and time steps (columns) to target specific oracle components.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/workflow.png" width="85%">
    <img src="images/workflow.png" width="85%" alt="QuMu Workflow">
  </picture>
</p>

### 2. Execution & Robust Oracle Classification (`QiskitExec`)
- **Execution Strategies**: Supports *All Against All* (full input space enumeration) and *TestSuites* (targeted test suite execution).
- **Three-Valued Threshold Oracle**: Evaluates mutant error $mutantError$ via normalized L1 distance between reference and mutant measurement probability distributions:
  $$\text{mutantError} = \frac{\sum_i |\text{Freq}_{\text{CUT}}(i) - \text{Freq}_{\text{mutant}}(i)|}{2 \sum_i \text{Freq}_{\text{CUT}}(i)}$$
- **Verdict Rules**:
  - $\text{Killed}$: $\text{mutantError} \ge \text{toleratedError} + \text{zombieError}$
  - $\text{Zombie}$: $\text{toleratedError} \le \text{mutantError} < \text{toleratedError} + \text{zombieError}$
  - $\text{Alive}$: $\text{mutantError} < \text{toleratedError}$

### 3. Advanced Statistical Analytics & AI Chat (`Mutant-Analytics`)
- **Rich Metrics Dashboard**: Computes mutation score, kill rates per test/mutant, lethal vs. innocuous operators, rarely killed mutants, subsumed mutants, and unique kills.
- **Interactive AI Assistant**: Queries an LLM with the consolidated mutation cycle context to generate technical Markdown reports and answer natural-language questions (e.g., *"Why did mutant X survive?"*, *"Which test input kills mutant Y?"*).

---

## Software Architecture & Components

| Service | Technology Stack | Description |
| :--- | :--- | :--- |
| **Front-End** | Angular 14, TypeScript, RxJS, Glassmorphism CSS | Web user interface, visual composer, killing matrix, and AI chat. |
| **QuMugen** | Java 21, Spring Boot 4, Apache Maven | Quantum circuit parser and mutant generation engine. |
| **QiskitExec** | Java 21, Spring Boot 4, Qiskit Runner | Execution orchestrator and threshold oracle classification engine. |
| **Mutant-Analytics** | Python 3.14+, FastAPI, Uvicorn, LangChain / OpenAI API | Statistical analysis backend and LLM conversational reporting. |

---

## Installation & Setup

### Prerequisites
- **Java**: JDK 21+
- **Build Tool**: Apache Maven 3.8+
- **Node.js**: v18+ & Angular CLI 14 (`npm install -g @angular/cli@14`)
- **Python**: Python 3.10+ (recommended 3.14)
- **Qiskit**: Python environment with `qiskit` installed

---

### 1. Setting Up the Back-End Services

#### A. QuMugen (Mutant Engine)
```bash
cd QuMu_Backends/qumugen
mvn clean package
java -jar target/qumugen.war
```
*Runs by default on port `8080`.*

#### B. QiskitExec (Execution Engine)
```bash
cd QuMu_Backends/qiskitexec
mvn clean package
java -jar target/qiskitexec.war
```
*Runs by default on port `8081`.*

#### C. Mutant-Analytics (Analytics & AI Engine)
```bash
cd QuMu_Backends/mutant_analytics
pip install -r requirements.txt
export OPENAI_API_KEY="your_openai_api_key"
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
*Runs on port `8000`.*

---

### 2. Setting Up the Front-End (Angular)

```bash
cd QuMu_Frontend
npm install
ng serve --open
```
*Access the application at `http://localhost:4200`.*

---

## Usage Workflow

1. **Import/Design Circuit**: Load a quantum circuit via JSON/Qiskit or build it interactively in the Quirk editor.
2. **Configure Scope & Operators**: Select input/output qubits, define rows/columns for scoped mutation, and pick desired mutation operators.
3. **Inspect Mutants**: Review generated structural diffs, JSON payloads, and auto-generated Qiskit code.
4. **Configure & Launch Execution**: Set target back-end/simulator, `toleratedError`, and `zombieError` thresholds.
5. **Monitor Live Matrix**: Track real-time progress as cell colors update for `killed`, `zombie`, or `alive` verdicts. Export matrix as CSV.
6. **Analyze Results & Consult AI**: Explore mutation scores, subsumption trees, and ask the AI assistant for guidance on improving test suite coverage.

---

## Experimental Case Studies & Analytics

QuMu has been evaluated on three representative quantum circuits generated via **QuCo**:
1. **Circuit 1 (Grenoble)**: 6-qubit stochastic circuit with a single dominant output peak (890 mutants).
2. **Circuit 2 (Grover-Rudolph)**: 5-qubit stochastic circuit with a uniform distribution (455 mutants).
3. **Circuit 3 (Matrix)**: 8-qubit deterministic oracle-free circuit with explicit input-output mapping (1064 mutants).

### Summary of Experimental Results

| Metric | Circuit 1 (Stochastic, 1-Peak) | Circuit 2 (Stochastic, Uniform) | Circuit 3 (Deterministic) |
| :--- | :---: | :---: | :---: |
| **Qubits / Type** | 6 qubits / Stochastic | 5 qubits / Stochastic | 8 qubits / Deterministic |
| **Mutants Generated** | 890 | 455 | 1064 |
| **Mutation Score** | 70.56% | 75.38% | 92.76% |
| **Killed Mutants** | 628 (70.56%) | 343 (75.38%) | 987 (92.76%) |
| **Zombie Mutants** | 238 (26.74%) | 86 (18.90%) | 0 (0.00%) |
| **Alive Mutants** | 24 (2.70%) | 26 (5.71%) | 77 (7.24%) |
| **Most Lethal Operator** | `MoveGateUpAll` | `MoveGateUpAll` | `ControlGateRemoval` |
| **Least Effective Operator** | `ChangeInitialValue` | `ChangeInitialValue`, `X_Y` | `ChangeInitialValue` |

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/analytics_results.png" width="75%">
    <img src="images/analytics_results.png" width="75%" alt="Analytics Results Comparison">
  </picture>
</p>

*Key Finding*: Deterministic circuits exhibit a 0% zombie rate, whereas stochastic circuits show zombie rates up to 26.74%, highlighting the necessity of three-valued oracle classification in NISQ testing.

---

## License

QuMu is open-source software licensed under the [GPL-3.0 License](LICENSE).

---

## Collaborators & Research Group

Developed by the **Alarcos Research Group** at **Universidad de Castilla-La Mancha (UCLM)**, Spain.

<div align="center">
  <img src="images/logo_uclm.png" width="30%" alt="Universidad de Castilla-La Mancha"/>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="images/logo_alarcos.png" width="30%" alt="Alarcos Research Group"/>
</div>
