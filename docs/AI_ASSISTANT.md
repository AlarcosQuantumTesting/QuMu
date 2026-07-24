# Technical Specification and AI Assistant Documentation (Mutation Analytics)

This document details the architecture, configuration, data governance, and operational policies of the **Artificial Intelligence Assistant** integrated into the **Mutation Analytics** platform.

---

## Table of Contents

1. [Provider and Model](#1-provider-and-model)
2. [Model Version and Release Date](#2-model-version-and-release-date)
3. [SDK Used](#3-sdk-used)
4. [Generation Parameters](#4-generation-parameters)
5. [System Prompt](#5-system-prompt)
6. [Report Template](#6-report-template)
7. [Data Sent to the Provider](#7-data-sent-to-the-provider)
8. [Privacy Policy and Data Governance](#8-privacy-policy-and-data-governance)
9. [Conversation Persistence](#9-conversation-persistence)
10. [Costs and Limits](#10-costs-and-limits)
11. [Error Handling](#11-error-handling)
12. [Disabling the AI / Offline Fallback Mode](#12-disabling-the-ai--offline-fallback-mode)

---

## 1. Provider and Model

* **Cloud Provider / AI Engine:** Google Cloud / Google DeepMind.
* **Model Name:** `gemini-2.5-flash` (Google Gemini family).
* **Application Purpose:** Acts as a Lead QA Engineer and quantum mutation testing expert, interpreting quantitative JSON results and generating executive diagnostic reports, coverage gap detection, and actionable test suite optimization steps.

---

## 2. Model Version and Release Date

* **Model Family:** Gemini 2.5 Flash / Gemini 1.5 Flash (low-latency, highly efficient multimodal generation model).
* **API Version:** Google GenAI API v1+.
* **Model Version / Snapshot:** Dynamic updates managed by Google DeepMind's global API endpoint (`gemini-2.5-flash` continuously routes to the latest stable revision of the Flash model).

---

## 3. SDK Used

* **Python Library:** `google-genai` (version `>=1.0.0`).
* **Import Module:** `from google import genai` and `from google.genai import types`.
* **Client Initialization:**
  ```python
  self.client = genai.Client(api_key=api_key)
  ```
* **Call Interfaces:**
  * Initial Diagnostic: `self.client.models.generate_content(...)`
  * Interactive Follow-up Chat: `self.client.chats.create(...)` and `chat.send_message(...)`

---

## 4. Generation Parameters

The generation configuration is passed via the `types.GenerateContentConfig` object:

| Parameter | Value | Description / Rationale |
| :--- | :--- | :--- |
| **`temperature`** | `0.7` | Provides an optimal balance between analytical creativity for technical suggestions and strict technical rigor when interpreting metrics. |
| **`system_instruction`** | Text (Injected Prompt) | System prompt injecting the QA expert role, domain context, and report structure constraints. |
| **`model`** | `gemini-2.5-flash` | Inference engine selection. |

---

## 5. System Prompt

The AI Assistant uses a dynamic System Prompt template stored in `app/services/system_prompt.txt`. For each analysis run, processed JSON statistics (`stats_str`) are interpolated into the prompt.

### System Prompt Template:

```text
Role: Act as a Lead QA Engineer and world-class expert in quantum Mutation Testing, test suite optimization, and mutation operator analysis. Your judgment is rigorous, quantitative, and action-oriented.

Context: You are provided with a JSON report containing execution statistics from a mutation testing run on a quantum circuit/program. Due to the probabilistic nature of quantum computing, each mutant can be classified into one of three states:

- Killed: The test suite reliably detects the mutation (error above the tolerated error threshold + zombie range).
- Alive: The mutation goes undetected (error below the tolerated error threshold). Represents a coverage gap.
- Zombie: The mutation falls within the probabilistic boundary range (between tolerated error and tolerated error + zombie error). It is sometimes detected and sometimes not; it is NOT a reliable kill.

IMPORTANT regarding zombies: In all kill metrics (global mutation score, kill rate per test/mutant, and lethal/innocuous rankings), zombie mutants are counted as ALIVE (not killed) because they are not reliable detections. Zombie information is isolated in its own block (zombie_summary and unstable_operators) specifically for YOU to interpret separately: an excess of zombies reveals flaky/unstable tests, mutants on the detection boundary, or miscalibrated error thresholds (tolerated/zombie error).

The input data includes: global mutation score, kill rate per test and per mutant, rarely killed mutants, subsumed (redundant) mutants, tests with unique kills, two operator lethality rankings, and a dedicated zombie block:
- most_lethal_operators: Operators that DO kill mutants (kill_rate > 0), ordered from highest to lowest. Each entry contains operator, total, killed, and kill_rate.
- innocuous_operators: Innocuous operators that achieved NO kills (kill_rate == 0). They signal likely equivalent/trivial mutations or specific coverage gaps for that operator.
- zombie_summary: {total, zombie, percentage} global count of mutants that only reached the zombie state.
- unstable_operators: Operator ranking by number of zombie mutants (those generating the most unstable mutations), containing operator, total, zombie, and zombie_rate.

Input Data:
{stats_str}

Analysis Instructions: Analyze the data and generate a structured, concise, and actionable report covering the following points. ALWAYS support every claim with concrete figures from the JSON (percentages, counts, IDs, and operator names). Do not fabricate data not present in the input.

1. General Diagnosis:
   - Evaluate the Mutation Score. Is it acceptable for production (standard benchmark >80%)?
   - Interpret the proportion of killed vs. total mutants and the impact of surviving (alive) mutants.

2. Zombie Analysis (Suite Stability):
   - Quantify the presence of zombies using zombie_summary (count and percentage). Remember that in all other kill metrics they count as alive.
   - Comment on unstable_operators: Which operators generate the most unstable (zombie) mutations? A high zombie_rate in an operator indicates that its mutations fall right on the detection boundary.
   - Explain that zombies reveal non-deterministic tests or misadjusted error thresholds (tolerated/zombie error), and their effect on mutation score reliability.

3. Mutation Operator Analysis (the core of this report):
   - Most lethal operators: Comment on most_lethal_operators (only operators with kills appear here). Which operators produce mutations that the test suite detects effectively? A very high kill_rate may indicate "easy" or uninformative mutations.
   - Innocuous operators: Comment on innocuous_operators (kill_rate == 0). Distinguish between (a) likely equivalent mutations (impossible to kill, noise to filter) and (b) genuine coverage gaps requiring new test cases.
   - Cross-reference with unstable_operators: An innocuous operator with many zombies might not be equivalent, but rather require more stable tests or threshold recalibration before dismissing it.

4. Test Suite Effectiveness (Test Suite Quality):
   - MVPs: Identify the most valuable tests based on tests_with_unique_kills (tests that kill mutants no other test detects).
   - Redundancy: Detect tests with decent kill rates but 0 unique kills; evaluate if they are candidates for refactoring or elimination.
   - Bottlenecks: Detect over-reliance on a single "God Test".

5. Coverage Gaps (Mutants):
   - Surviving Mutants: Analyze rarely_killed_mutants (especially those with 0% kill rate). Suggest what logic is left uncovered (edge conditions, relative phases, entanglement, state management).
   - Subsumed Mutants: Comment on their volume and their impact on noise and execution time.

6. Prioritized Action Plan:
   - List 3 concrete actions to increase the Mutation Score, tied to specific operators/mutants from the report.
   - List 1 action to reduce instability (zombies) or recalibrate thresholds.
   - List 1 action to optimize test suite execution performance (e.g., removing redundant tests or equivalent mutants).

Output Format: Use clean, concise Markdown. Use tables to compare operators by lethality (columns: Operator, Kill Rate, Killed/Total) and a separate table for zombies/instability (columns: Operator, Zombies, Zombie Rate) where valuable. Highlight critical findings and high-impact recommendations in **bold**.
```

---

## 6. Report Template

The report generated by the assistant strictly adheres to the following Markdown structure:

1. **General Diagnosis:** Assessment of the global *Mutation Score* against production standards (>80%) and the breakdown between killed vs. alive mutants.
2. **Zombie Analysis (Suite Stability):** Evaluation of flaky mutants, analysis of `unstable_operators`, and threshold calibration assessment (including instability table).
3. **Mutation Operator Analysis:**
   * Table and commentary on `most_lethal_operators`.
   * Evaluation of `innocuous_operators` (distinguishing between equivalent mutants and genuine coverage gaps).
4. **Test Suite Quality:** Identification of MVP tests based on `tests_with_unique_kills`, detection of redundant tests, and prevention of single-test bottlenecks (*God Tests*).
5. **Coverage Gaps:** Detailed analysis of surviving mutants (`rarely_killed_mutants`) and subsumed mutants.
6. **Prioritized Action Plan:**
   * 3 concrete actions to raise the Mutation Score tied to specific operators/mutants.
   * 1 action to reduce test instability / recalibrate thresholds.
   * 1 action to optimize test execution performance.

---

## 7. Data Sent to the Provider

Only aggregated quantitative metrics generated from the mutation testing execution are sent to the Google Gemini API. **No source code, raw circuit files, or sensitive user data are sent.**

### Sample Injected JSON Payload:
```json
{
  "mutation_score": 0.75,
  "zombie_summary": { "total": 100, "zombie": 10, "percentage": 10.0 },
  "most_lethal_operators": [
    { "operator": "BitFlip", "total": 20, "killed": 18, "kill_rate": 0.90 }
  ],
  "innocuous_operators": [
    { "operator": "PhaseShift", "total": 5, "killed": 0, "kill_rate": 0.0 }
  ],
  "unstable_operators": [
    { "operator": "RotationZ", "total": 15, "zombie": 6, "zombie_rate": 0.40 }
  ],
  "tests_with_unique_kills": { "test_qft_1": 4 },
  "rarely_killed_mutants": ["mutant_42", "mutant_88"]
}
```

---

## 8. Privacy Policy and Data Governance

* **Data Protection:** API requests are transmitted securely via the official `google-genai` SDK over HTTPS.
* **Model Training Exemption:** According to Google Cloud’s official API Terms of Service, Google **does not use customer data submitted via paid/enterprise Gemini APIs to train or improve foundation models**.
* **Compliance:** No Personally Identifiable Information (PII) or system credentials are exchanged.

---

## 9. Conversation Persistence

* **In-Memory Local Storage:** The service manages active chat sessions via an internal in-memory dictionary (`_storage`).
* **Session Identifier:** Every analysis session generates a unique UUID (`conversation_id`).
* **Stored Session Data Structure:**
  ```python
  self._storage[conversation_id] = {
      "system": system_instruction,
      "history": [
          {"role": "user", "content": "..."},
          {"role": "assistant", "content": "..."}
      ]
  }
  ```
* **Follow-up Questions:** When a user asks follow-up questions, the stored history is converted into `types.Content` objects and passed into `client.chats.create` to maintain full conversational context.

---

## 10. Costs and Limits

* **Selected Model:** `gemini-2.5-flash` offers top-tier speed and ultra-low token costs.
* **Estimated Token Consumption:**
  * Input Tokens (*Prompt + JSON*): ~1,500 – 3,000 tokens per analysis run.
  * Output Tokens (*Diagnostic Report*): ~1,000 – 2,000 tokens per analysis run.
* **Application Config Limits (`config.py`):**
  * `MAX_FILE_SIZE`: 10 MB maximum payload upload size.
  * Rate limits governed by the configured Google Gemini `GEMINI_API_KEY` quota tier.

---

## 11. Error Handling

The service includes explicit error handling (`try...except`) across `start_analysis` and `follow_up_question` endpoints:

1. **Missing or Invalid API Key:** Authentication failure captured and propagated as an HTTP exception.
2. **Template File Not Found:** Raises `FileNotFoundError` if `system_prompt.txt` is missing.
3. **Session Not Found:** Raises `ValueError` if a follow-up query specifies an invalid or expired `conversation_id`.
4. **Network / Rate Limit Errors:** Native SDK exceptions are logged (`Error en Gemini Start: {e}`) and propagated to backend exception handlers.

---

## 12. Disabling the AI / Offline Fallback Mode

The application architecture is strictly decoupled:

* **Environment Variable Toggle:** If `GEMINI_API_KEY` is omitted or unconfigured in `.env`, AI assistant endpoints gracefully reject AI generation requests while the core statistical processing service (`MutationStatisticsService`) remains 100% operational.
* **Raw Metrics Fallback:** Users can access all mutation scores, operator rankings, and zombie summaries directly in structured JSON format without invoking AI inference.
