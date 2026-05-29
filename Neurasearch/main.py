from __future__ import annotations
 
import utils
 
MAX_TURNS = 6
 
AGENT_A_PERSONA = (
    "A curious researcher who pursues emergent behavior in simulation design, "
    "probing for unexpected tradeoffs and new framing."
)
AGENT_B_PERSONA = (
    "A skeptical researcher who values rigor and cross-checks assumptions, "
    "seeking to break symmetry with alternative hypotheses."
)
 
 
def agent_step(agent_name: str, persona: str, incoming_message: str, api_key: str, turn_index: int) -> str:
    """Generate a single agent response using the Groq API."""
    prompt = utils.build_agent_prompt(agent_name, persona, incoming_message, turn_index)
    return utils.call_groq_api(prompt, api_key).strip()
 
 
def run_conversation_loop(seed_topic: str, api_key: str) -> None:
    """Run the research-agent loop with Auditor intermediation."""
    utils.ensure_log_directory()
 
    current_message = seed_topic
 
    for turn in range(1, MAX_TURNS + 1):
        speaker = "Agent A" if turn % 2 == 1 else "Agent B"
        persona = AGENT_A_PERSONA if turn % 2 == 1 else AGENT_B_PERSONA
        direction = "A->B" if turn % 2 == 1 else "B->A"
 
        raw_reply = agent_step(speaker, persona, current_message, api_key, turn)
        refined_message, verdict = utils.auditor_review(raw_reply, api_key, direction)
        utils.save_turn_log(turn, speaker, raw_reply, verdict)
 
        # Symmetry Break tracking: pass the refined output as the next input
        current_message = refined_message
 
        print(f"Turn {turn} | {speaker}")
        print(refined_message)
        print("--- Auditor verdict:", " ".join(verdict["summary"]))
        print()
 
    print(f"Conversation complete. Logs written to {utils.LOG_FILE}")
 
 
def main() -> None:
    api_key = utils.load_environment()
    seed_topic = (
        "Investigate how a multi-agent behavioral simulation can reveal hidden coordination dynamics "
        "when two research personas are pushed through an adversarial auditor loop."
    )
    run_conversation_loop(seed_topic, api_key)
 
 
if __name__ == "__main__":
    main()