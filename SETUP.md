# Setup Guide — Neurasearch

Complete installation, configuration, and run instructions.

---

## Prerequisites

| Requirement   | Minimum Version | Notes                              |
|---------------|-----------------|------------------------------------|
| Python        | 3.10+           | Type-hint syntax used throughout   |
| pip           | 23+             | For installing dependencies        |
| Groq API Key  | —               | Free tier available at groq.com    |
| Internet      | —               | All LLM calls go to Groq cloud API |

---

## Step 1 — Clone the Repository

```bash
git clone <your-repo-url>
cd Neurasearch
```

---

## Step 2 — Create a Virtual Environment (Recommended)

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

---

## Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

**Packages installed:**

| Package        | Version   | Purpose                                    |
|----------------|-----------|--------------------------------------------|
| `groq`         | ≥ 0.1.0   | Official Groq Python client (primary path) |
| `requests`     | ≥ 2.31.0  | HTTP fallback if `groq` package is missing |
| `python-dotenv`| ≥ 1.0.0   | Loads `GROQ_API_KEY` from `.env` file      |

---

## Step 4 — Configure Your API Key

1. Go to [https://console.groq.com](https://console.groq.com) and create a free account.
2. Generate an API key from the dashboard.
3. Create a `.env` file in the project root:

```bash
# .env  (never commit this file)
GROQ_API_KEY=your_api_key_here
```

> [!CAUTION]
> **Never commit your `.env` file.** The `.gitignore` already excludes it. Double-check before pushing to any remote repository.

---

## Step 5 — Run the Experiment

```bash
python main.py
```

**Expected terminal output:**

```
Turn 1 | Agent A
<Agent A's refined message>
--- Auditor verdict: No obvious repetition or yes-man bias detected.

Turn 2 | Agent B
<Agent B's refined message>
--- Auditor verdict: Detected yes-man or agreement-biased language.

...

Conversation complete. Logs written to logs/session_20260529_060000.json
```

---

## Configuration

All tunable parameters live in two files.

### `main.py`

```python
MAX_TURNS = 6          # Number of conversation turns to run

AGENT_A_PERSONA = (    # Personality injected into every Agent A prompt
    "A curious researcher who pursues emergent behavior..."
)

AGENT_B_PERSONA = (    # Personality injected into every Agent B prompt
    "A skeptical researcher who values rigour..."
)
```

### `utils.py`

```python
MODEL_NAME  = "llama-3.1-8b-instant"   # Groq model used for all three roles
TEMPERATURE = 0.7                        # LLM randomness (0.0 = deterministic, 1.0 = max)
LOG_DIR     = "logs"                     # Directory where session JSON files are saved
```

---

## Changing the Seed Topic

Edit the `seed_topic` string in `main.py → main()`:

```python
seed_topic = (
    "Your custom starting topic goes here."
)
```

The seed topic is passed to Agent A on Turn 1 only. All subsequent turns use the Auditor-refined output of the previous turn.

---

## Reading Session Logs

Logs are written to `logs/session_<timestamp>.json`. Each file is a JSON array:

```json
[
  {
    "turn": 1,
    "speaker": "Agent A",
    "message": "...",
    "auditor_verdict": {
      "repetitive_logic": false,
      "yes_man_bias": false,
      "summary": ["No obvious repetition or yes-man bias detected."]
    },
    "timestamp": "2026-05-29T06:00:00.000000Z"
  }
]
```

You can open log files in any text editor, or process them programmatically:

```python
import json

with open("logs/session_20260529_060000.json") as f:
    session = json.load(f)

for turn in session:
    print(f"Turn {turn['turn']} | {turn['speaker']}")
    print(turn['auditor_verdict']['summary'])
```

---

## Troubleshooting

| Error | Cause | Fix |
|-------|-------|-----|
| `EnvironmentError: GROQ_API_KEY is missing` | `.env` file not found or key not set | Create `.env` with `GROQ_API_KEY=...` in project root |
| `Groq API HTTP error 401` | Invalid or expired API key | Regenerate key at console.groq.com |
| `Groq API HTTP error 429` | Rate limit exceeded (free tier) | Wait and retry, or upgrade Groq plan |
| `Groq API request timed out` | Network issue or Groq outage | Check internet connection and groqstatus.com |
| `ModuleNotFoundError: groq` | Package not installed | Run `pip install -r requirements.txt` |

---

## Project File Reference

| File             | Role                                                   |
|------------------|--------------------------------------------------------|
| `main.py`        | Entry point — orchestrates the conversation loop       |
| `utils.py`       | All utility functions: API calls, prompts, logs, audit |
| `requirements.txt` | Python package dependencies                          |
| `.env`           | Secret credentials (excluded from git)                 |
| `.gitignore`     | Prevents `.env` and `logs/` from being committed       |
| `logs/`          | Auto-created at first run; stores session JSON files   |
