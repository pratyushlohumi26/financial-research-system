"""Interrupt Agent: placeholder to handle clarification interrupts."""

from schema import ConversationState


class InterruptAgent:
    """
    Handles interrupt states by pausing processing.
    The clarity_agent already appended a clarification prompt to history.
    """
    def run(self, state: ConversationState) -> ConversationState:
        # Clear next_agent to signal pause for human input
        state.next_agent = None
        return state
