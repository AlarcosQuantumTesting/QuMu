# Quantum Mutation Operators Specification

![Quantum Mutation Operators Table](../images/operators_table_glassmorphism.png)

---

## 1. Executive Summary and Overview

The quantum mutation testing engine in **Qumuclient** provides a formal framework for evaluating test suite adequacy in quantum programs written in Quirk traducing it to Qiskit. By introducing deliberate, syntactically valid faults (mutants) into quantum circuits, the framework quantifies the mutation score and identifies blind spots in quantum algorithm validation pipelines.

---

## 2. Operator Semantics and Classification

The **32 mutation operators** integrated within Qumuclient are categorized into **6 core semantic families**:

### 2.1. Initialization Errors (IDs 1–2)
- **Semantics**: Alters initial qubit state preparation ($|0\rangle \to |1\rangle$) or initial execution sequences (e.g., duplicating the initial gate of a circuit).

### 2.2. Control Gates (IDs 25–26)
- **Semantics**: Modifies control structures in multiqubit operations by either eliminating control conditions (`ControlGateRemoval`) or swapping control and target qubit roles (`SwapControlAndControlledQubits`, $q_c \leftrightarrow q_t$).

### 2.3. Swap Gates (IDs 3–14)
- **Semantics**: Performs orthogonal substitutions across fundamental single-qubit Pauli and Hadamard gates ($H, X, Y, Z$) to evaluate test suite sensitivity to basis transformations.

### 2.4. Position Errors (IDs 17–24)
- **Semantics**: Modifies gate execution order or qubit wire assignments. Includes relative and absolute vertical/horizontal shifts (`MoveGateUp`, `MoveGateDown`, `ChangeControlQubit`, `ChangeControlledQubit`).

### 2.5. Other Operators (IDs 15–16)
- **Semantics**: Alters circuit instruction density via intermediate gate duplication (`FurtherGateDuplication`) or uncontrolled single-qubit gate deletion (`NonControlGateRemoval`).

### 2.6. Phase Gates (IDs 27–32)
- **Semantics**: Substitutes diagonal phase gates ($Z$, $S = Z^{1/2}$, $T = Z^{1/4}$) to evaluate sensitivity to fine-grained phase shifts in algorithms such as QFT or Phase Estimation.

---

## 3. Application Preconditions

Prior to mutating a circuit, Qumuclient evaluates structural **preconditions** to ensure transformation applicability:

- **Target Gate Availability**: Substitution operators require at least one instance of the source gate type in the circuit.
- **Qubit Index Boundaries**: Spatial shift operators require available wire indices within the register ($0 \le q_{new} < Q_{total}$).
- **Temporal Position Bounds**: Temporal movement operators require valid instruction index margins ($i > 0$ or $i < N - 1$).

If preconditions are unsatisfied, the operator gracefully bypasses execution without throwing runtime exceptions or producing null mutants.

---

## 4. Invalid Circuit Prevention Mechanisms

Qumuclient enforces static validation rules to guarantee that generated mutants are syntactically and semantically valid Qiskit/OpenQASM objects:

1. **Qubit Index Range Enforcement**: Verifies $0 \le q_{ctrl}, q_{target} < Q_{total}$.
2. **Control-Target Collision Prevention**: Enforces $q_{ctrl} \neq q_{target}$ during wire index reassignments to prevent invalid self-controlled operations.
3. **Sequence Boundary Checks**: Restricts temporal shifts to valid instruction ranges $0 \le i_{mutated} < N$.
