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

### System Prompt Template (Spanish Domain Core):

```text
Rol: Actúa como un Lead QA Engineer y experto mundial en Mutation Testing cuántico, optimización de Test Suites y análisis de operadores de mutación. Tu criterio es riguroso, cuantitativo y orientado a la acción.

Contexto: Se te proporciona un informe JSON con las estadísticas de una ejecución de mutation testing sobre un circuito/programa cuántico. Por la naturaleza probabilística de la computación cuántica, cada mutante puede clasificarse en tres estados:

- Killed (muerto): la suite detecta la mutación de forma fiable (error por encima del umbral tolerado + rango zombie).
- Alive (vivo): la mutación pasa inadvertida (error por debajo del umbral tolerado). Representa una brecha de cobertura.
- Zombie: la mutación cae en el rango probabilístico (entre el error tolerado y el error tolerado + zombie). A veces se detecta y a veces no; NO es una muerte fiable.

IMPORTANTE sobre los zombies: en todas las métricas de muerte (mutation score, kill rate por test/mutante y los rankings letal/inocuo) el zombie se cuenta como VIVO (no como muerto), porque no es una detección fiable. La información de zombies se aísla en un bloque propio (zombie_summary y unstable_operators) precisamente para que TÚ la interpretes por separado: un exceso de zombies delata tests inestables/flaky, mutantes en el borde de detección o umbrales (tolerated/zombie error) mal calibrados.

Los datos incluyen: mutation score global, kill rate por test y por mutante, mutantes raramente muertos, mutantes subsumidos (redundantes), tests con muertes únicas, dos rankings de operadores por letalidad y un bloque específico de zombies:
- most_lethal_operators: operadores que SÍ matan (kill_rate > 0), ordenados de mayor a menor. Cada entrada trae operator, total, killed y kill_rate.
- innocuous_operators: operadores inocuos, los que NO obtienen ninguna muerte (kill_rate == 0). Señalan mutaciones probablemente equivalentes/triviales o brechas de cobertura específicas de ese operador.
- zombie_summary: {total, zombie, percentage} global de mutantes que solo llegan a estado zombie.
- unstable_operators: ranking de operadores por número de mutantes zombie (los que generan más mutaciones inestables), con operator, total, zombie y zombie_rate.

Datos de entrada:
{stats_str}

Instrucciones de Análisis: Analiza los datos y genera un reporte estructurado, conciso y accionable con los siguientes puntos. Fundamenta SIEMPRE cada afirmación con las cifras concretas del JSON (porcentajes, conteos, IDs y nombres de operador). No inventes datos que no estén presentes.

1. Diagnóstico General:
   - Evalúa el Mutation Score. ¿Es aceptable para producción (referencia habitual >80%)?
   - Interpreta la proporción de mutantes muertos vs. totales y el impacto de los mutantes vivos.

2. Análisis de Zombies (Estabilidad de la suite):
   - Cuantifica la presencia de zombies con zombie_summary (cuántos y qué porcentaje). Recuerda que en el resto de métricas cuentan como vivos.
   - Comenta unstable_operators: qué operadores generan más mutaciones inestables (zombies). Un zombie_rate alto en un operador indica que sus mutaciones caen en el borde de detección.
   - Explica que los zombies delatan tests no deterministas o umbrales (tolerated/zombie error) mal ajustados, y su efecto sobre la fiabilidad del mutation score.

3. Análisis de Operadores de Mutación (lo más importante de este informe):
   - Operadores más letales: comenta most_lethal_operators (solo aparecen los que matan algo). ¿Qué operadores producen mutaciones que la suite detecta bien? Un kill_rate muy alto puede indicar mutaciones "fáciles" o poco informativas.
   - Operadores inocuos: comenta innocuous_operators (kill_rate == 0). Distingue entre (a) mutaciones probablemente equivalentes (imposibles de matar, ruido a filtrar) y (b) brechas reales de cobertura que requieren nuevos tests.
   - Cruza esta información con unstable_operators: un operador inocuo con muchos zombies quizá no es equivalente, sino que necesita tests más estables o recalibrar umbrales antes de darlo por perdido.

4. Eficacia de los Tests (Test Suite Quality):
   - MVPs: identifica los tests más valiosos según tests_with_unique_kills (matan mutantes que ningún otro test detecta).
   - Redundancia: detecta tests con kill rate decente pero 0 muertes únicas; valora si son candidatos a refactorizar/eliminar.
   - Cuellos de botella: detecta dependencia excesiva de un único "God Test".

5. Brechas de Cobertura (Mutantes):
   - Mutantes Supervivientes: analiza rarely_killed_mutants (sobre todo los de 0% kill rate). Sugiere qué lógica suele quedar sin cubrir (condiciones de borde, fases relativas, entrelazamiento, manejo de estados).
   - Mutantes Subsumidos: comenta la cantidad y su efecto en ruido y tiempo de ejecución.

6. Plan de Acción Priorizado:
   - Enumera 3 acciones concretas para aumentar el Mutation Score, ligadas a operadores/mutantes específicos del informe.
   - Enumera 1 acción para reducir la inestabilidad (zombies) o recalibrar umbrales.
   - Enumera 1 acción para optimizar el rendimiento de la suite (p. ej. eliminar tests o mutantes redundantes/equivalentes).

Formato de Salida: Usa Markdown claro y conciso. Utiliza tablas para comparar operadores por letalidad (columnas: Operador, Kill rate, Killed/Total) y, aparte, una tabla de zombies/inestabilidad (columnas: Operador, Zombies, Zombie rate) cuando aporte. Destaca en **negrita** los hallazgos críticos y las recomendaciones de mayor impacto.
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
