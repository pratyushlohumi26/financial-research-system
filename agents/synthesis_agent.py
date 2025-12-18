"""Synthesis Agent: compile a research report into a coherent summary."""

import os

from schema import ConversationState, Message
from .llm_client import client

# LLM model for synthesis
_MODEL = os.getenv("OLLAMA_MODEL", "gpt-oss:120b")


class SynthesisAgent:
    """
    Constructs a user-friendly summary from research findings
    and ends the agent workflow.
    """
    def run(self, state: ConversationState) -> ConversationState:
        report = state.research_report or ""
        company = state.memory.get("company_name", "the company")

        # Use Ollama LLM to generate a user-friendly summary from the report
        prompt = (
            f"Take this research report on {company} and craft a concise, "
            f"user-friendly summary:\n\n{report}"
        )
        messages = [
            {"role": "system", "content": "You are a synthesis assistant."},
            {"role": "user",   "content": prompt},
        ]
        summary = ""
        try:
            for part in client.chat(_MODEL, messages=messages, stream=True):
                summary += part["message"]["content"]
        except Exception:
            # Fallback to raw report if LLM call fails
            summary = report

        summary = summary.strip()
        state.memory.setdefault("synthesis_history", []).append(summary)
        state.history.append(Message(role="synthesis_agent", content=summary))
        state.next_agent = None
        return state
