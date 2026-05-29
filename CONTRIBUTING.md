# Contributing to Neurasearch

Thank you for your interest in contributing to Neurasearch! This project explores autonomous AI-to-AI dialogue dynamics, and we welcome contributions that improve the reliability, analysis, and depth of the simulations.

---

## Code of Conduct

Please maintain a collaborative, respectful, and scientific environment. We focus on objective behavioral analysis, robust system architecture, and shared learning.

---

## How to Contribute

### 1. Reporting Issues or Requesting Features
- Search the open issues first to make sure your point hasn't been addressed.
- When filing an issue, describe the bug or feature, steps to reproduce, and any relevant logs from `logs/`.

### 2. Proposing Changes
- Fork the repository.
- Create a feature branch: `git checkout -b feature/your-feature-name`.
- Write clean, type-hinted Python code matching the existing style.
- Document any architectural modifications in `ARCHITECTURE.md` or findings in `RESEARCH_LOG.md`.
- Submit a Pull Request (PR) describing the purpose of the changes.

---

## Coding Standards

- **Python Version**: Write compatible code for Python 3.10+.
- **Type Hints**: Use type hints (e.g., `def step(message: str) -> str:`) for all new functions.
- **Dependencies**: Keep external dependencies minimal. Standard library modules should be preferred.
- **Safety**: Do **NOT** commit any `.env` files, API keys, or active credentials.

---

## Areas We Welcome Contributions

We are actively seeking improvements in the following domains:

- **Adversarial Auditor Prompts**: Improving `utils.py → build_auditor_prompt()` to break the "Yes-Man" bias.
- **Additional Models**: Adding configurable support for other model endpoints or open weights via custom API layers.
- **Metrics & Visualization**: Scripts to analyze the generated session logs (`logs/*.json`) and plot lexical diversity or semantic drift over time.
- **Interactive UI**: A simple web viewer or dashboard to load and step through conversation logs interactively.
