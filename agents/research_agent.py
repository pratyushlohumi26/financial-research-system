"""Research Agent: fetch company info via SerpAPI and generate a research report using LLM."""
import os
import json
import serpapi
from schema import ConversationState, Message
from .llm_client import client

# LLM model for generating research report
_MODEL = os.getenv("OLLAMA_MODEL", "gpt-oss:120b")


class ResearchAgent:
    """
    Searches for company information via SerpAPI, uses an LLM to compile
    a research report, then routes to the Validator Agent.
    """
    def run(self, state: ConversationState) -> ConversationState:
        # Determine company name from clarity memory or fallback to history
        company = state.memory.get("company_name") or self._extract_company_name(state)
        # Gather live news results via SerpAPI (requires SERPAPI_KEY env var)
        findings = {"news_results": []}
        if os.getenv("SERPAPI_KEY"):
            client = serpapi.Client(api_key=os.getenv("SERPAPI_KEY"))
            params = {
                "engine": "google",
                "q": f"{company} recent news financials key developments",
                "tbm": "nws",
            }
            # optional: include location if provided
            if os.getenv("SERPAPI_LOCATION"):
                params["location"] = os.getenv("SERPAPI_LOCATION")
            result = client.search(**params)
            findings["news_results"] = result.get("news_results", [])[:5]

        # Generate a text research report via Ollama LLM
        prompt = (
            f"Using the following search results for {company}, write a concise research report "
            f"covering recent news, stock information, and key developments:\n\n{findings}"
        )
        messages = [
            {"role": "system", "content": "You are a research assistant who creates."},
            {"role": "user", "content": prompt},
        ]
        report = ""
        try:
            for part in client.chat(_MODEL, messages=messages, stream=True):
                report += part["message"]["content"]
        except Exception:
            # Fallback to raw JSON output
            report = json.dumps(findings, indent=2)

        state.research_report = report.strip()
        # Log the research report in memory for multi-turn recall
        state.memory.setdefault("research_history", []).append(state.research_report)
        state.history.append(Message(role="research_agent", content=state.research_report))
        state.next_agent = "validator_agent"
        return state

    def _extract_company_name(self, state: ConversationState) -> str:
        # Fallback: find last user or clarity_agent content if no memory entry
        for msg in reversed(state.history):
            if msg.role in ("user", "clarity_agent"):
                return msg.content.strip()
        return ""
