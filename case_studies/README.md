# Case Studies Configuration and Quantum Mutant Generation Report

This document presents the formal technical specification, configuration parameters, and mutant generation results for the three quantum benchmark circuits analyzed within the **QuMu** framework.

---

## 1. Executive Summary & Overview

The experiments involve three distinct quantum benchmark circuits synthesized using different generation algorithms and operational paradigms. 

| Metric / Parameter | Circuit 1 | Circuit 2 | Circuit 3 |
| :--- | :--- | :--- | :--- |
| **Generation Algorithm** | Grenoble Algorithm | Grover & Rudolph Algorithm | Transition Matrix Generator |
| **Circuit Paradigm** | Oracle-based / Stochastic | Oracle-based / Stochastic | Oracle-free / Deterministic |
| **Total Qubits** | 6 ($q_0..q_5$) | 5 ($q_0..q_4$) | 9 ($q_0..q_8$) |
| **Input Qubits** | 0 (None) | 0 (None) | 4 ($q_0, q_1, q_2, q_3$) |
| **Output Qubits** | 6 ($q_0..q_5$) | 5 ($q_0..q_4$) | 5 ($q_4, q_5, q_6, q_7, q_8$) |
| **Enabled Operators** | All Available | All Available | All Available |
| **Generated Mutants** | 890 | 455 | 1,064 |
| **Circuit Definition** | [Circuit_1.json](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/Circuit_1.json) | [Circuit_2.json](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/Circuit_2.json) | [Circuit_3.json](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/Circuit_3.json) |
| **Mutants Dataset** | [C1_mutants.json](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/C1_mutants.json) | [C2_mutants.json](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/C2_mutants.json) | [C3_mutants.json](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/C3_mutants.json) |
| **Killing Matrix CSV** | [C1_killing_matrix.csv](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/C1_killing_matrix.csv) | [C2_killing_matrix.csv](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/C2_killing_matrix.csv) | [C3_killing_matrix.csv](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/C3_killing_matrix.csv) |

---

## 2. QuMu Data Format Specification

QuMu processes original quantum circuits and exports generated mutants using standardized JSON structures.

### 2.1 Original Circuit JSON Structure (`Circuit_X.json`)

Original circuits are specified using a JSON format compatible with Quirk and extended by QuMu:

```json
{
  "cols": [
    ["H", "H", "H", "H", "H", "H"],
    ["~0"]
  ],
  "gates": [
    {
      "id": "~4RLRL_0",
      "name": "4RLRL_0",
      "matrix": "{{0.7071067,-0.7071067},{0.7071067,0.7071067}}"
    }
  ]
}
```

- `cols` *(array of arrays)*: Represents the column-by-column time steps of the quantum circuit. Each sub-array corresponds to a time slice containing gate symbols positioned on qubit wires (e.g., `"H"` for Hadamard, `"~0"` for custom gate invocation).
- `gates` *(array of objects)*: Defines custom gate definitions (such as synthesized oracle components) with their corresponding unitary matrix representation.

### 2.2 Mutant Execution Results JSON Structure (`CX_mutants.json`)

The generated mutants dataset contains an array of mutant objects. Each element details the applied mutation operator, the exact structural location of the fault, and the classification results returned by the oracle evaluation.

```json
[
  {
    "id": 65127,
    "mutantIndex": 0,
    "operator": {
      "id": 1,
      "name": "ChangeInitialValue",
      "description": "Initialization error that changes the qubit's initial value",
      "enabled": true
    },
    "mutatedRow": 0,
    "mutatedColumn": -1,
    "oracleName": null,
    "mutantResults": [
      {
        "id": 0,
        "result": "Zombie"
      }
    ]
  }
]
```

#### Complete Field Reference Guide

- **`id`** *(integer)*: Global unique numerical identifier assigned to the mutant instance within the QuMu database/execution session.
- **`mutantIndex`** *(integer)*: Zero-based relative index of the mutant in the current generation process.
- **`operator`** *(object)*: Details of the mutation operator responsible for generating the mutant:
  - `id` *(integer)*: Unique identifier of the mutation operator.
  - `name` *(string)*: Technical name of the mutation operator (e.g., `ChangeInitialValue`, `SwapGates`, `AddGate`).
  - `description` *(string)*: Human-readable specification of the artificial fault injected into the quantum circuit.
  - `enabled` *(boolean)*: Status flag indicating whether the operator was enabled during generation.
- **`mutatedRow`** *(integer)*: Zero-indexed qubit wire number ($q_0, q_1, \dots$) where the mutation operator was applied.
- **`mutatedColumn`** *(integer)*: Zero-indexed time-step column where the mutation took place (-1 indicates initialization before column 0).
- **`oracleName`** *(string | null)*: Scoped oracle identifier if the mutation was constrained to a specific sub-circuit region, or `null` if applied globally.
- **`mutantResults`** *(array of objects)*: List of execution evaluations across input test configurations. Each entry contains:
  - `id` *(integer)*: Test case identifier index.
  - `result` *(string)*: Three-valued oracle classification outcome:
    - `"Killed"`: The output distribution of the mutant diverged significantly from the original circuit beyond the statistical significance threshold.
    - `"Zombie"`: The mutant's output fell into the ambiguity region between expected quantum noise and an unambiguous kill threshold.
    - `"Alive"`: The mutant's output distribution was statistically indistinguishable from the original circuit.

---

## 3. Detailed Benchmark Circuit Specifications

### 3.1 Circuit 1: Grenoble Generator

#### Circuit Overview
- **Algorithm**: Grenoble state synthesis algorithm.
- **Circuit Nature**: Oracle-based, stochastic probability distribution.
- **Qubit Count**: 6 qubits ($q_0, q_1, q_2, q_3, q_4, q_5$), defining $2^6 = 64$ output measurement states.

#### Expected Output Frequency Distribution ($\pi$)
The expected probabilities for non-zero output measurement states are detailed below:

| Row Index (Decimal) | State Binary ($q_5 q_4 q_3 q_2 q_1 q_0$) | Expected Frequency ($\pi$) |
| :---: | :---: | :---: |
| 0 | `000000` | 5.00% |
| 7 | `000111` | 5.00% |
| 12 | `001100` | 10.00% |
| 18 | `010010` | 15.00% |
| 25 | `011001` | 5.00% |
| 31 | `011111` | 5.00% |
| 38 | `100110` | 5.00% |
| 46 | `101110` | 25.00% |
| 50 | `110010` | 5.00% |
| 53 | `110101` | 5.00% |
| 56 | `111000` | 5.00% |
| 63 | `111111` | 10.00% |

*Note: The remaining 52 output states have an expected probability of 0.00%.*

#### Mutation Configuration & Results
- **Input Qubits**: 0 input qubits (no input wires defined).
- **Output Qubits**: All 6 qubits ($q_0..q_5$).
- **Mutation Operators**: All mutation operators selected.
- **Mutant Statistics**: Total of 890 mutants generated (628 Killed, 238 Zombie, 24 Alive).

#### Associated Artifacts
- **Circuit Visualization Image**:  
  ![Circuit 1](Circuit_1.png)
- **Files**:
  - Original JSON: [Circuit_1.json](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/Circuit_1.json)
  - SVG Diagram: [Circuit_1.svg](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/Circuit_1.svg)
  - Generated Mutants JSON: [C1_mutants.json](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/C1_mutants.json)
  - Killing Matrix CSV: [C1_killing_matrix.csv](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/C1_killing_matrix.csv)

---

### 3.2 Circuit 2: Grover & Rudolph Generator

#### Circuit Overview
- **Algorithm**: Grover & Rudolph probability state preparation algorithm.
- **Circuit Nature**: Oracle-based, stochastic probability distribution.
- **Qubit Count**: 5 qubits ($q_0, q_1, q_2, q_3, q_4$), defining $2^5 = 32$ output measurement states.

#### Expected Output Frequency Distribution ($\pi$)
The expected probabilities for non-zero output measurement states are detailed below:

| Row Index (Decimal) | State Binary ($q_4 q_3 q_2 q_1 q_0$) | Expected Frequency ($\pi$) |
| :---: | :---: | :---: |
| 0 | `00000` | 10.00% |
| 4 | `00100` | 10.00% |
| 9 | `01001` | 10.00% |
| 13 | `01101` | 10.00% |
| 18 | `10010` | 10.00% |
| 21 | `10101` | 10.00% |
| 23 | `10111` | 10.00% |
| 25 | `11001` | 10.00% |
| 27 | `11011` | 10.00% |
| 29 | `11101` | 10.00% |

*Note: The remaining 22 output states have an expected probability of 0.00%.*

#### Mutation Configuration & Results
- **Input Qubits**: 0 input qubits (no input wires defined).
- **Output Qubits**: All 5 qubits ($q_0..q_4$).
- **Mutation Operators**: All mutation operators selected.
- **Mutant Statistics**: Total of 455 mutants generated (343 Killed, 86 Zombie, 26 Alive).

#### Associated Artifacts
- **Circuit Visualization Image**:  
  ![Circuit 2](Circuit_2.png)
- **Files**:
  - Original JSON: [Circuit_2.json](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/Circuit_2.json)
  - SVG Diagram: [Circuit_2.svg](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/Circuit_2.svg)
  - Generated Mutants JSON: [C2_mutants.json](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/C2_mutants.json)
  - Killing Matrix CSV: [C2_killing_matrix.csv](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/C2_killing_matrix.csv)

---

### 3.3 Circuit 3: Transition Matrix Generator

#### Circuit Overview
- **Algorithm**: Direct Transition Matrix Generator.
- **Circuit Nature**: Oracle-free, deterministic input-to-output state mapping.
- **Qubit Count**: 9 qubits total.
  - **4 Input Qubits**: $q_0, q_1, q_2, q_3$
  - **5 Output Qubits**: $q_4, q_5, q_6, q_7, q_8$

#### Deterministic Transition Matrix Mapping Table
The exact deterministic mapping from input state to expected output state is specified in the truth table below:

| Row Index | Input State ($q_0 q_1 q_2 q_3$) | Expected Output State ($q_4 q_5 q_6 q_7 q_8$) |
| :---: | :---: | :---: |
| 0 | `0 0 0 0` | `1 1 0 0 0` |
| 1 | `0 0 0 1` | `0 0 1 0 0` |
| 2 | `0 0 1 0` | `0 0 0 0 0` |
| 3 | `0 0 1 1` | `0 0 0 1 0` |
| 4 | `0 1 0 0` | `1 0 1 1 0` |
| 5 | `0 1 0 1` | `0 0 0 0 0` |
| 6 | `0 1 1 0` | `0 0 1 1 1` |
| 7 | `0 1 1 1` | `1 0 0 0 1` |
| 8 | `1 0 0 0` | `0 0 0 0 1` |
| 9 | `1 0 0 1` | `0 0 0 0 0` |
| 10 | `1 0 1 0` | `0 1 0 0 0` |
| 11 | `1 0 1 1` | `0 0 0 0 0` |
| 12 | `1 1 0 0` | `1 0 1 0 0` |
| 13 | `1 1 0 1` | `1 1 0 1 0` |
| 14 | `1 1 1 0` | `1 0 0 0 1` |
| 15 | `1 1 1 1` | `1 1 1 0 0` |

#### Mutation Configuration & Results
- **Input Qubits**: First 4 qubits ($q_0, q_1, q_2, q_3$).
- **Output Qubits**: Remaining 5 qubits ($q_4, q_5, q_6, q_7, q_8$).
- **Mutation Operators**: All mutation operators selected.
- **Mutant Statistics**: Total of 1,064 mutants generated and evaluated across 16 test configurations ($2^4 = 16$).

#### Associated Artifacts
- **Circuit Visualization Image**:  
  ![Circuit 3](Circuit_3.png)
- **Files**:
  - Original JSON: [Circuit_3.json](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/Circuit_3.json)
  - SVG Diagram: [Circuit_3.svg](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/Circuit_3.svg)
  - Generated Mutants JSON: [C3_mutants.json](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/C3_mutants.json)
  - Killing Matrix CSV: [C3_killing_matrix.csv](file:///Users/samuel/Documents/Proyectos/QuMu/case_studies/C3_killing_matrix.csv)
