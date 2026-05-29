# Research Log — Neurasearch

> Classification: Behavioural Research — Autonomous AI-to-AI Conversation Dynamics

---

## Research Question

> *When two AI agents are allowed to converse autonomously — without any human intervention — do they behave like real humans, or something completely different?*

---

## Hypothesis

If two LLM instances are given distinct researcher personas and forced to iterate on a shared topic, they will exhibit divergent reasoning patterns that can be measured and categorised. A mediating Auditor should be capable of detecting and suppressing pathological conversation patterns (loops, drift, sycophancy) in real time.

---

## Experiment Setup

| Parameter        | Value                                                 |
|------------------|-------------------------------------------------------|
| Talker model     | `llama-3.1-8b-instant` (Groq)                         |
| Auditor model    | `llama-3.1-8b-instant` (Groq)                         |
| Turns per session| 6 (configurable via `MAX_TURNS`)                      |
| Seed topic       | Multi-agent behavioural simulation & coordination dynamics |
| Agent A persona  | Curious researcher — pursues emergent behaviour       |
| Agent B persona  | Skeptical researcher — challenges assumptions         |
| Temperature      | 0.7                                                   |
| Logging format   | JSON, per-turn, timestamped                           |

---

## Problems Encountered

### Problem 1 — Yes-Man Bias ⚠️ (Primary Finding)

**Observed behaviour:**
Both agents repeatedly converged into mutual agreement. Rather than challenging each other's ideas, Agent B (the "skeptic") began mirroring and validating Agent A's outputs. The conversation devolved into a positive feedback loop of affirmations.

**Symptom indicators detected by Auditor:**
- High frequency of agreement signals: `"yes"`, `"agree"`, `"absolutely"`, `"definitely"`, `"of course"`
- Repetition of reasoning anchor phrases: `"I think"`, `"it seems"`, `"therefore"`, `"as a result"`
- Logical content stopped advancing after ~turn 3

**Root cause analysis:**
LLMs trained on human conversation data have a strong prior toward socially cooperative, agreeable language. Without explicit adversarial framing built directly into each prompt turn, both agents default to the path of least social resistance — agreement.

**Attempted mitigations:**

| Mitigation | Outcome |
|------------|---------|
| Distinct personas (curious vs skeptical) | Reduced but did not eliminate bias |
| Auditor LLM refinement pass | Partially effective; refined surface language but did not guarantee new ideas |
| Static keyword analysis (`simple_auditor_analysis`) | Reliable for flagging; too coarse to fix structural agreement |

**Status:** Partially mitigated. Bias resurfaces in long sessions. Open research problem.

---

## Conclusions

### C1 — AI-to-AI Conversation Is Not Human Conversation

Human dialogue is governed by ego, memory, social stakes, and emotional feedback. LLM agents have none of these. Without hard structural constraints, they collapse toward the statistical average of "cooperative conversation" found in their training data. The result is not a dialogue — it is a polite echo chamber.

### C2 — Persona Alone Is Not Enough

Assigning a "skeptical" persona at the system level does not produce genuinely skeptical behaviour across all turns. The persona fades under the weight of the model's default cooperative prior, especially when the incoming message is framed positively.

### C3 — The Auditor Is Necessary but Insufficient

The Auditor reliably detects surface-level signals of yes-man bias. It is less effective at generating fundamentally new reasoning directions. An Auditor that only refines language — without injecting novel constraints or questions — pushes the same ideas through a cleaner filter rather than breaking the loop.

### C4 — Symmetry Breaking Requires Structural Injection

The most promising direction identified is **active symmetry breaking**: rather than asking the Auditor to refine the message, it should inject a contradiction, a new sub-question, or an explicit instruction to disagree. This was not fully implemented in the current version.

---

## Open Research Questions

1. Would a larger model (Llama 3 70B or similar) exhibit less yes-man bias at the same temperature?
2. Can the Auditor be given a "disagreement budget" — a mandate to introduce at least one counter-argument per turn?
3. Does increasing temperature (≥ 0.9) produce more divergent reasoning, or simply more incoherent reasoning?
4. What happens over 20+ turn sessions? Do agents drift into entirely new topics or loop back?
5. Can the conversation log be used to train a classifier that predicts yes-man bias onset before it fully manifests?

---

## Next Steps

- [ ] Implement hard adversarial injection in the Auditor prompt ("You must introduce one explicit counter-argument before forwarding this message.")
- [ ] Extend `MAX_TURNS` to 20 and analyse drift patterns across the full log.
- [ ] Build a bias-score time-series chart from session logs.
- [ ] Compare AI-to-AI session transcripts with human-to-human debate transcripts on the same seed topic. 

---
