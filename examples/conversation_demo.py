"""
Example conversation scripts demonstrating multi-turn loops, follow-ups, and interrupts.
"""

from schema import ConversationState, Message
from agents.agent_router import process_conversation, resume_conversation


def print_history(state: ConversationState):
    """Print the conversation history to the console."""
    print("\n--- Conversation History ---")
    for msg in state.history:
        print(f"{msg.role}: {msg.content}")
    print("-" * 40 + "\n")


def scenario_clear_query():
    """Scenario 1: Clear company query flows straight through all agents."""
    print("Scenario 1: Clear company query")
    state = ConversationState(conversation_id="conv_clear")
    state.history.append(Message(role="user", content="Tell me about Apple Inc."))
    state = process_conversation(state)
    print_history(state)
    return state


def scenario_ambiguous_then_clarify():
    """Scenario 2: Ambiguous query triggers a clarification interrupt."""
    print("Scenario 2: Ambiguous query triggers clarification")
    state = ConversationState(conversation_id="conv_ambig")
    state.history.append(Message(role="user", content="Give me details on the stock."))
    state = process_conversation(state)
    print_history(state)

    # Simulate user clarification after interrupt
    print("User clarifies the company name:")
    state = resume_conversation(state, "Tesla")
    print_history(state)
    return state


def scenario_follow_up(previous_state: ConversationState):
    """Scenario 3: Follow-up question using memory from a prior conversation."""
    print("Scenario 3: Follow-up question with memory")
    previous_state.history.append(
        Message(role="user", content="What about their competitors?")
    )
    state = process_conversation(previous_state)
    print_history(state)


if __name__ == "__main__":
    # Run all scenarios in sequence
    s1 = scenario_clear_query()
    _ = scenario_ambiguous_then_clarify()
    scenario_follow_up(s1)
