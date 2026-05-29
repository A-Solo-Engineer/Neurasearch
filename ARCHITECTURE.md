# Architecture — Neurasearch

This document describes the system design, component responsibilities, and data-flow of the Neurasearch experiment platform.

---

## Overview

Neurasearch is a **three-agent, single-broker system**. Two "Talker" agents hold a conversation; a third "Auditor" agent inspects every message before it is forwarded. A Python orchestrator (the Bridge) routes all traffic and persists logs.

```
┌─────────────────────────────────────────────────────────┐
│                     Python Bridge                        │
│                    (main.py / utils.py)                  │
│                                                          │
│   ┌──────────┐    ┌──────────────────┐    ┌──────────┐  │
│   │          │───▶│                  │───▶│          │  │
│   │ Agent A  │    │  Auditor (Judge)  │    │ Agent B  │  │
│   │ Talker 1 │◀───│                  │◀───│ Talker 2 │  │
│   └──────────┘    └──────────────────┘    └──────────┘  │
│                            │                             │
│                      ┌─────▼──────┐                     │
│                      │  Log File  │                      │
│                      │ (JSON/turn)│                      │
│                      └────────────┘                     │
└─────────────────────────────────────────────────────────┘
```

---

## Components

### 1. Agent A — Curious Researcher (Talker)

| Property   | Value                                                                           |
|------------|---------------------------------------------------------------------------------|
| Role       | Talker — initiates and responds                                                 |
| Persona    | Curious researcher; pursues emergent behaviour, probes for unexpected tradeoffs |
| Model      | `llama-3.1-8b-instant` via Groq API                                             |
| Defined in | `main.py` → `AGENT_A_PERSONA`                                                   |

---

### 2. Agent B — Skeptical Researcher (Talker)

| Property   | Value                                                                               |
|------------|-------------------------------------------------------------------------------------|
| Role       | Talker — responds and challenges                                                    |
| Persona    | Skeptical researcher; values rigour, cross-checks assumptions, breaks symmetry      |
| Model      | `llama-3.1-8b-instant` via Groq API                                                 |
| Defined in | `main.py` → `AGENT_B_PERSONA`                                                       |

---

### 3. Auditor — Judge

| Property   | Value                                                               |
|------------|---------------------------------------------------------------------|
| Role       | Mediator — inspects every message before forwarding                 |
| Persona    | Neutral judge; detects repetition, yes-man bias, logical drift      |
| Model      | `llama-3.1-8b-instant` via Groq API                                 |
| Defined in | `utils.py` → `build_auditor_prompt()`, `auditor_review()`           |

The Auditor runs **two passes** on every message:

1. **Static analysis** (`simple_auditor_analysis`) — keyword matching for agreement signals and repeated reasoning phrases. No API call required.
2. **LLM refinement** (`call_groq_api` with auditor prompt) — rewrites the message to preserve intent while removing bias language.

---

### 4. Bridge — Python Orchestrator

| File      | Responsibility                                          |
|-----------|---------------------------------------------------------|
| `main.py` | Turn loop, persona assignment, wiring agents together   |
| `utils.py`| API client, prompt builders, auditor logic, JSON logger |

---

## Data-Flow Diagrams

### Diagram 1 — Who Talks to Whom

```
                     ┌─────────────────────┐
                     │   Auditor (Judge)    │
                     │  checks every turn   │
                     └──────────┬──────────┘
                                │
              ┌─────────────────┼─────────────────┐
              │  filtered reply │                  │ filtered reply
              ▼                 │                  ▼
        ┌──────────┐            │           ┌──────────┐
        │          │────────────┘           │          │
        │ Agent A  │◀───────────────────────│ Agent B  │
        │          │   Agent B replies back │          │
        └──────────┘                        └──────────┘
              │                                   ▲
              └───────── sends message ───────────┘
```

---

### Diagram 2 — How Each Round Works

```
  ┌──────────────────────────────────────────────────────────────┐
  │                                                              │
  │  Step 1            Step 2              Step 3               │
  │  ────────          ────────            ────────             │
  │  Give active  ──▶  Auditor       ──▶  Pass filtered    ──▶ │
  │  agent a topic     reviews raw         message to           │
  │  (or prior reply)  message             next agent           │
  │                    (static + LLM)                           │
  │                         │                                   │
  │                         ▼                                   │
  │                  Stop condition                             │
  │                  reached?                                   │
  │                  (MAX_TURNS = 6)                            │
  │                         │                                   │
  │           ┌─────────────┴──────────────┐                   │
  │           │ YES                         │ NO                │
  │           ▼                             ▼                   │
  │        End session              Loop back to Step 1         │
  │        Write final log          with next speaker           │
  └──────────────────────────────────────────────────────────────┘
```

---

## Turn Sequencing

Each turn alternates the active speaker. The Auditor fires on **every** turn, regardless of speaker direction.

| Turn | Speaker  | Direction |
|------|----------|-----------|
| 1    | Agent A  | A → B     |
| 2    | Agent B  | B → A     |
| 3    | Agent A  | A → B     |
| 4    | Agent B  | B → A     |
| 5    | Agent A  | A → B     |
| 6    | Agent B  | B → A     |

`MAX_TURNS` is set to `6` in `main.py` and can be freely adjusted.

---

## Log Schema

Every turn is appended to `logs/session_<timestamp>.json` as a JSON object:

```json
{
  "turn": 1,
  "speaker": "Agent A",
  "message": "<refined message text>",
  "auditor_verdict": {
    "repetitive_logic": false,
    "yes_man_bias": false,
    "summary": ["No obvious repetition or yes-man bias detected."]
  },
  "timestamp": "2026-05-29T06:00:00.000000Z"
}
```

---

## Configuration Constants

| Constant        | File      | Default                    | Purpose                        |
|-----------------|-----------|----------------------------|--------------------------------|
| `MAX_TURNS`     | main.py   | `6`                        | Total conversation turns       |
| `MODEL_NAME`    | utils.py  | `llama-3.1-8b-instant`     | Groq model for all three roles |
| `TEMPERATURE`   | utils.py  | `0.7`                      | LLM response randomness        |
| `LOG_DIR`       | utils.py  | `logs/`                    | Output directory for sessions  |

---

## Dependency Graph

```
main.py
 └── utils.py
      ├── groq           (primary API client)
      ├── requests       (HTTP fallback client)
      ├── python-dotenv  (loads .env)
      └── json / os / datetime  (stdlib)
```
