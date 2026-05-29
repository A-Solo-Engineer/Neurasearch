# Neurasearch

> **Behavioural Research** — Studying autonomous conversation between AI agents.

---

## What is Neurasearch?

Neurasearch is a research platform built to answer a single question:

> *When two AI agents converse without any human intervention — do they behave like humans, or something completely different?*

The system runs an autonomous dialogue loop between two LLM-powered "Talker" agents, mediated by a third "Judge" agent (the Auditor) whose sole job is to detect and suppress conversational drift, repetition, and agreement bias.

---

## Classification

| Field        | Value                                                  |
|--------------|--------------------------------------------------------|
| Type         | Behavioural Research                                   |
| Subject      | AI-to-AI autonomous conversation dynamics              |
| Model family | Llama 3.1 (via Groq API)                               |
| Language     | Python 3.10+                                           |

---

## Core Objectives

- Build a fully autonomous conversation loop between two AI agents.
- Introduce a third "Judge" AI that actively audits every exchange.
- Detect and prevent **repetition**, **logical drift**, and **yes-man bias**.
- Log every turn for post-session behavioural analysis.

---

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/A-Solo-Engineer/Neurasearch

cd Neurasearch

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your Groq API key
#    Create a .env file (see SETUP.md for details)
echo "GROQ_API_KEY=your_key_here" > .env

# 4. Run the experiment
python main.py
```

Session logs are written to `logs/session_<timestamp>.json`.

---

## Repository Structure

```
Neurasearch/
├── main.py          
├── utils.py         
├── requirements.txt  
├── .env               
├── .gitignore         
├── logs/            
├── README.md        
├── ARCHITECTURE.md  
├── RESEARCH_LOG.md  
├── SETUP.md         
└── CONTRIBUTING.md  
```

---

## Key Findings (Summary)

The most persistent problem observed across all test runs was **"Yes-Man" Bias**: both agents converged toward agreement rather than generating independent, productive disagreement. See [RESEARCH_LOG.md](RESEARCH_LOG.md) for the full analysis.

---

## Documentation

| File | Purpose |
|------|---------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design, component roles, data-flow |
| [RESEARCH_LOG.md](RESEARCH_LOG.md) | Experiment log, problems, conclusions |
| [SETUP.md](SETUP.md) | Installation, configuration, running |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Guidelines for contributing and coding standards |

---

## License

AGPLv3
