import os
from langchain_ollama import ChatOllama, OllamaEmbeddings

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

router_llm = ChatOllama(model="gemma3:27b-cloud", base_url=OLLAMA_HOST)
answer_llm = ChatOllama(model="gemma3:27b-cloud", base_url=OLLAMA_HOST)
embeddings  = OllamaEmbeddings(model="embeddinggemma:latest", base_url=OLLAMA_HOST)
