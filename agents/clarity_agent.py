"""Clarity Agent: analyze query for specificity and route accordingly."""
import os
import re

from schema import ConversationState, Message
from .llm_client import client

# LLM model for clarity classification
_MODEL = os.getenv("OLLAMA_MODEL", "gpt-oss:120b")


class ClarityAgent:
    """
    Determines if the user's query mentions a company and routes to research
    or requests clarification.
    """
    # Simple heuristic: capitalized word sequence signals a company name
    COMPANY_PATTERN = re.compile(r"\b[A-Z][a-zA-Z0-9& ]+\b")

    def run(self, state: ConversationState) -> ConversationState:
        # Find the most recent user message
        for msg in reversed(state.history):
            if msg.role == "user":
                query = msg.content.strip()
                break
        else:
            return state

        # Store the user's query in memory for multi-turn context
        state.memory.setdefault("past_queries", []).append(query)

        # If a company is already stored and query doesn't name a new one, treat as clear follow-up
        existing = state.memory.get("company_name")
        if existing and not self.COMPANY_PATTERN.search(query):
            state.clarity_status = "clear"
            state.next_agent = "research_agent"
            return state

        # Use LLM to classify clarity; fallback to regex heuristic on error
        prompt = (
            f"Analyze this user query and determine if it is clear or needs clarification. "
            f"Reply exactly with 'clear' if the query mentions a specific company, "
            f"or 'needs_clarification' if it does not: \"{query}\""
        )
        classification = ""
        try:
            messages = [
                {"role": "system", "content": "You are a clarity assistant."},
                {"role": "user", "content": prompt},
            ]
            for part in client.chat(_MODEL, messages=messages, stream=True):
                classification += part["message"]["content"]
            classification = classification.strip().lower()
            status = "clear" if "clear" in classification else "needs_clarification"
        except Exception:
            status = "clear" if self.COMPANY_PATTERN.search(query) else "needs_clarification"

        state.clarity_status = status
        if status == "clear":
            # Extract company name via regex for downstream use
            match = self.COMPANY_PATTERN.search(query)
            company = match.group(0).strip() if match else query
            state.memory["company_name"] = company
            state.next_agent = "research_agent"
        else:
            clarification = Message(
                role="clarity_agent",
                content="I didn't catch which company you're asking about. Could you please specify the company name?"
            )
            state.history.append(clarification)
            state.next_agent = "interrupt"
        return state
