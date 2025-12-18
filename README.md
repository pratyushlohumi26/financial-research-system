# Multi-Agent Research Assistant

This repository demonstrates a LangGraph-based multi-agent research assistant that works collaboratively to gather and summarize company information. It features four specialized agents (Clarity, Research, Validator, Synthesis), short-term memory, interrupt handling for unclear queries, and multi-turn conversation support.

## Repository Structure

- **schema.py**: Pydantic models defining the conversation state and message schema.  
- **agents/**: Implementations of each agent and the router:
  - `clarity_agent.py`  
  - `research_agent.py`  
  - `validator_agent.py`  
  - `synthesis_agent.py`  
  - `interrupt_agent.py`  
  - `agent_router.py`  
- **examples/conversation_demo.py**: Scripts showing three scenarios—clear query flow, clarification interrupt, and follow-up question with memory.

## Installation

Requires Python 3.8 or higher. From the project root:

```bash
# (Optional) create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install required packages
pip install pydantic fastapi uvicorn serpapi ollama python-dotenv

# Copy and configure environment variables
cp .env.example .env
```

If you plan to use the SERP API integration, set your API key in the environment:

```bash
SERPAPI_KEY="<your_serpapi_key>"

# Ollama Cloud API key and optional model (default: gpt-oss:120b)
OLLAMA_API_KEY="<your_ollama_api_key>"
OLLAMA_MODEL="gpt-oss:120b"
```

## Usage

### Run the Conversation Demo

```bash
python3 examples/conversation_demo.py
```

This will print three end-to-end scenarios illustrating agent routing, interrupts, and follow‑up handling.

### FastAPI Server & UI

Start the API and serve the simple web UI:

```bash
uvicorn main:app --reload
```

Then open your browser to <http://localhost:8000> to interact with the assistant.

The UI hides long outputs behind expandable toggles:
- **Show research report** to view the LLM-generated report  
- **Show raw search data** (nested) to inspect the SerpAPI JSON fallback

## Assumptions

- Company extraction uses a simple regex heuristic; complex name matching is out of scope.  
- Mock data (in `agents/mock_data.py`) covers only Apple Inc. and Tesla.  
- Memory is limited to a short-term window (last 5 messages) plus per-agent history.

## Beyond Expected Deliverable

- Integrated short-term memory tracking for each agent and a global memory window.  
- Optional SERP API support for live news results (fallback to mock data).  
- Clean package structure with Pydantic validation and clear module boundaries.  
- Placeholder `interrupt_agent.py` encapsulates pause/resume logic for human-in-the-loop.

---

## Sample Conversation

Below is a typical interaction illustrating the multi-agent flow. Once a company name is established, follow‑up queries can omit the name (e.g. “Show research report” or “What about competitors?”) and will continue using the stored context.

**1. Clear query**  
User: Tell me about Apple Inc.  
Clarity Agent: (extracts company name "Apple Inc.")  
Research Agent: [Show research report]  
Validator Agent: Validation result: sufficient. Proceeding to Synthesis Agent.  
Synthesis Agent: Here is a summary of findings for Apple Inc.:  
- Latest news: Launched Vision Pro, expanding services revenue  
- Stock info: Trading at $195, up 45% YTD  
- Key developments: AI integration across product line  

**2. Ambiguous query**  
User: Show me their stock performance.  
Clarity Agent: I didn't catch which company you're asking about. Could you please specify the company name?  
User: Tesla  
Research Agent: [Show research report]  
Validator Agent: Validation result: sufficient. Proceeding to Synthesis Agent.  
Synthesis Agent: Here is a summary of findings for Tesla:  
- Latest news: Cybertruck deliveries ramping up  
- Stock info: Trading at $242, volatile quarter  
- Key developments: FSD v12 rollout, energy storage growth  

**3. Follow-up question**  
User: What about their competitors?  
Clarity Agent: (uses memory to infer "Tesla")  
Research Agent: [Show research report]  
Validator Agent: Validation result: sufficient. Proceeding to Synthesis Agent.  
Synthesis Agent: Here is what I found about Tesla's competitors: ...  

Feel free to open issues or pull requests for improvements or questions.
