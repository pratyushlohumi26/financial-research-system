"""Validator Agent: assess research completeness and route next steps."""

import os
from schema import ConversationState, Message
from .llm_client import client

# LLM model for validation
_MODEL = os.getenv("OLLAMA_MODEL", "gpt-oss:120b")


class ValidatorAgent:
    """
    Reviews research findings and determines if info is sufficient.
    Sets validation_result to 'sufficient' or 'insufficient', increments attempts,
    and routes either back to research (if insufficient and attempts < 3)
    or forward to synthesis.
    """
    MAX_ATTEMPTS = 3

    def run(self, state: ConversationState) -> ConversationState:
        # Increment attempt counter
        state.attempts += 1

        # LLM-driven validation of the research report (fallback to presence check)
        report = state.research_report or ""
        prompt = (
            f"Review this research report: \"{report}\". "
            "Is the information sufficient to answer the user's query? "
            "Reply exactly with 'sufficient' or 'insufficient'."
        )
        try:
            reply = ""
            for part in client.chat(_MODEL, messages=[
                {"role": "system", "content": "You are a validation assistant."},
                {"role": "user",   "content": prompt},
            ], stream=True):
                reply += part["message"]["content"]
            state.validation_result = "sufficient" if "sufficient" in reply.lower() else "insufficient"
        except Exception:
            state.validation_result = "sufficient" if report else "insufficient"

        # Record validation outcome in memory
        state.memory.setdefault("validation_history", []).append({
            "result": state.validation_result,
            "attempt": state.attempts
        })

        # Decide routing
        if state.validation_result == "insufficient" and state.attempts < self.MAX_ATTEMPTS:
            state.next_agent = "research_agent"
            content = (
                "Validation result: insufficient. "
                "Routing back to Research Agent for more information."
            )
        else:
            state.next_agent = "synthesis_agent"
            content = (
                f"Validation result: {state.validation_result}. "
                "Proceeding to Synthesis Agent."
            )

        # Append validator message
        state.history.append(Message(role="validator_agent", content=content))
        return state
