"""Route conversation state through the appropriate agents based on next_agent."""

from schema import ConversationState
from .clarity_agent import ClarityAgent
from .interrupt_agent import InterruptAgent
from .research_agent import ResearchAgent
from .synthesis_agent import SynthesisAgent
from .validator_agent import ValidatorAgent


AGENTS = {
    "clarity_agent": ClarityAgent(),
    "interrupt": InterruptAgent(),
    "research_agent": ResearchAgent(),
    "synthesis_agent": SynthesisAgent(),
    "validator_agent": ValidatorAgent(),
}


SHORT_TERM_WINDOW = 5

def update_short_term_memory(state: ConversationState, window: int = SHORT_TERM_WINDOW):
    """Keep only the last `window` messages in short-term history memory."""
    state.memory["short_term_history"] = [
        {"role": m.role, "content": m.content}
        for m in state.history[-window:]
    ]


def process_conversation(state: ConversationState) -> ConversationState:
    """
    Drives the conversation by invoking the next_agent on state until
    there is no next_agent or an interrupt is signaled.
    """
    # Seed with clarity_agent if starting fresh
    if state.next_agent is None:
        state.next_agent = "clarity_agent"

    # Loop through agents until no next_agent remains
    while state.next_agent:
        agent = AGENTS.get(state.next_agent)
        if not agent:
            break
        state = agent.run(state)
        # Update short-term memory after each agent execution
        update_short_term_memory(state)
    return state


def resume_conversation(state: ConversationState, user_input: str) -> ConversationState:
    """
    When clarity_agent requests clarification (interrupt), resume the flow
    by appending user's reply and routing back to clarity_agent.
    """
    from schema import Message

    # Append the user's clarification to history
    state.history.append(Message(role="user", content=user_input))
    # Reset interrupt and restart clarity check
    state.next_agent = "clarity_agent"
    # Continue processing
    return process_conversation(state)
