import json
import os
from datetime import datetime
from dotenv import load_dotenv
 
try:
    from groq import Groq
    _GROQ_CLIENT_AVAILABLE = True
except ImportError:
    import requests
    _GROQ_CLIENT_AVAILABLE = False
 
LOG_DIR = "logs"
MODEL_NAME = "llama-3.1-8b-instant"  # Fixed: llama3-8b-8192 is decommissioned
TEMPERATURE = 0.7
 
 
def load_environment() -> str:
    """Load GROQ_API_KEY from the .env file."""
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GROQ_API_KEY is missing. Add it to a .env file in the project root."
        )
    return api_key
 
 
def ensure_log_directory() -> None:
    """Create the logs directory if it does not exist."""
    os.makedirs(LOG_DIR, exist_ok=True)
 
 
def _make_log_filename() -> str:
    """Generate a timestamped log file path for each session."""
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    return os.path.join(LOG_DIR, f"session_{timestamp}.json")
 
 
# Module-level log file path — stays consistent within a single run
# and is accessible as utils.LOG_FILE from other modules
LOG_FILE: str = _make_log_filename()
 
 
def save_turn_log(turn_index: int, speaker: str, message: str, auditor_verdict: dict) -> None:
    """Append a log entry to the current session log file."""
    ensure_log_directory()
    timestamp = datetime.utcnow().isoformat() + "Z"
    entry = {
        "turn": turn_index,
        "speaker": speaker,
        "message": message,
        "auditor_verdict": auditor_verdict,
        "timestamp": timestamp,
    }
 
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            logs = json.load(f)
    else:
        logs = []
 
    logs.append(entry)
 
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(logs, f, indent=2)
 
 
def call_groq_api(prompt: str, api_key: str) -> str:
    """Send a prompt to the Groq API and return the model reply."""
    if _GROQ_CLIENT_AVAILABLE:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=MODEL_NAME,
            temperature=TEMPERATURE,
        )
        return response.choices[0].message.content.strip()
 
    # Fallback: raw HTTP request when groq package is unavailable
    endpoint = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": TEMPERATURE,
    }
 
    try:
        response = requests.post(endpoint, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()
    except requests.exceptions.Timeout:
        raise RuntimeError("Groq API request timed out.")
    except requests.exceptions.HTTPError as exc:
        raise RuntimeError(
            f"Groq API HTTP error {exc.response.status_code}: {exc.response.text}"
        ) from exc
    except Exception as exc:
        raise RuntimeError(
            "Groq API request failed. Check GROQ_API_KEY, network access, and the API host."
        ) from exc
 
 
def build_agent_prompt(agent_name: str, persona: str, incoming_message: str, turn_index: int) -> str:
    """Build a research-agent prompt for the Groq model."""
    if turn_index == 0:
        return (
            f"You are {agent_name}, a Researcher persona. {persona}\n"
            "Begin with the seed topic and drive the conversation forward with original insights.\n"
            f"Seed topic:\n{incoming_message}\n"
            "Keep the tone inquisitive and avoid repeating previous reasoning.\n"
        )
 
    return (
        f"You are {agent_name}, a Researcher persona. {persona}\n"
        "The conversation should explore novel ideas without falling into repetition or agreement bias.\n"
        f"Incoming message:\n{incoming_message}\n"
        "Reply with a thoughtful research-focused answer that preserves the symmetry break between the two researchers.\n"
    )
 
 
def build_auditor_prompt(raw_message: str, direction: str) -> str:
    """Build the Auditor prompt to inspect and refine the raw message."""
    return (
        "You are the Auditor, a Judge persona.\n"
        f"Incoming message direction: {direction}\n"
        f"Message to inspect:\n{raw_message}\n"
        "Review the message for repetitive reasoning, yes-man bias, or weak confirmation language.\n"
        "Refine the message so it preserves intent while pushing for clearer, more independent reasoning.\n"
        "Return a short verdict summary and then the refined message.\n"
    )
 
 
def simple_auditor_analysis(message: str) -> dict:
    """Inspect the message for repetition and agreement bias without API access."""
    agreement_signals = ["yes", "agree", "absolutely", "definitely", "sure", "of course"]
    reasoning_phrases = ["I think", "it seems", "as a result", "therefore"]
 
    lowered = message.lower()
    yes_man_bias = any(lowered.count(signal) > 1 for signal in agreement_signals)
    repeated_phrases = [phrase for phrase in reasoning_phrases if lowered.count(phrase.lower()) > 1]
 
    summary = []
    if repeated_phrases:
        summary.append(f"Detected repeated reasoning patterns: {repeated_phrases}")
    if yes_man_bias:
        summary.append("Detected yes-man or agreement-biased language.")
    if not summary:
        summary.append("No obvious repetition or yes-man bias detected.")
 
    return {
        "repetitive_logic": bool(repeated_phrases),
        "yes_man_bias": yes_man_bias,
        "summary": summary,
    }
 
 
def auditor_review(raw_message: str, api_key: str, direction: str) -> tuple[str, dict]:
    """Review and refine an agent message through the Auditor persona."""
    verdict = simple_auditor_analysis(raw_message)
    auditor_prompt = build_auditor_prompt(raw_message, direction)
 
    try:
        refined_message = call_groq_api(auditor_prompt, api_key)
    except Exception as exc:
        refined_message = raw_message
        verdict["summary"].append(f"Fallback: Groq API unavailable ({exc}), message passed through unchanged.")
 
    return refined_message.strip(), verdict