"""LLM client using Ollama Cloud for chat-based model calls."""
import os

from ollama import Client

# Initialize Ollama client with API key from environment
client = Client(
    host="https://ollama.com",
    headers={"Authorization": "Bearer " + os.environ.get("OLLAMA_API_KEY", "")}
)
