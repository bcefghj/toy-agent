"""
Travel Agent AI - Configuration
Supports MiniMax / OpenAI-compatible LLM backends.
"""
import os
from dotenv import load_dotenv

load_dotenv()

LLM_CONFIG = {
    "api_key": os.getenv("LLM_API_KEY", ""),
    "model_name": os.getenv("LLM_MODEL", "MiniMax-M1"),
    "base_url": os.getenv("LLM_BASE_URL", "https://api.minimax.chat/v1"),
    "temperature": float(os.getenv("LLM_TEMPERATURE", "0.7")),
    "max_tokens": int(os.getenv("LLM_MAX_TOKENS", "4096")),
}

SYSTEM_CONFIG = {
    "log_level": os.getenv("LOG_LEVEL", "INFO"),
    "timeout": int(os.getenv("LLM_TIMEOUT", "120")),
}

RAG_CONFIG = {
    "embedding_model": os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-zh-v1.5"),
    "vector_db_path": os.getenv("VECTOR_DB_PATH", "data/knowledge_base/vector_store"),
    "documents_path": os.getenv("DOCUMENTS_PATH", "data/knowledge_base/documents"),
}

RESILIENCE_CONFIG = {
    "max_retries": 3,
    "retry_base_delay_sec": 1.0,
    "retry_max_delay_sec": 30.0,
    "circuit_failure_threshold": 5,
    "circuit_recovery_timeout_sec": 60.0,
    "circuit_half_open_successes": 2,
    "health_check_timeout_sec": 10.0,
}

WEB_CONFIG = {
    "host": os.getenv("WEB_HOST", "0.0.0.0"),
    "port": int(os.getenv("WEB_PORT", "8000")),
}
