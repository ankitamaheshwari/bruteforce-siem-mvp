import os
from dotenv import load_dotenv
load_dotenv()

class Settings:
    kafka_bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    kafka_topic = os.getenv("KAFKA_TOPIC", "edr_threats")
    kafka_group_id = os.getenv("KAFKA_GROUP_ID", "bruteforce-ai-consumer")
    kafka_auto_offset_reset = os.getenv("KAFKA_AUTO_OFFSET_RESET", "earliest")
    database_path = os.getenv("DATABASE_PATH", "./siem.db")
    classifier_mode = os.getenv("CLASSIFIER_MODE", "rules").lower()
    classifier_model_path = os.getenv("CLASSIFIER_MODEL_PATH", "./models/deberta-bruteforce")
    classifier_threshold = float(os.getenv("CLASSIFIER_THRESHOLD", "0.70"))
    openai_api_key = os.getenv("OPENAI_API_KEY", "")
    openai_model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333")
    qdrant_collection = os.getenv("QDRANT_COLLECTION", "security_playbooks")
    embedding_model_path = os.getenv("EMBEDDING_MODEL_PATH", "")
    embedding_model_name = os.getenv("EMBEDDING_MODEL_NAME", "BAAI/bge-small-en-v1.5")
    rag_top_k = int(os.getenv("RAG_TOP_K", "4"))
    sentinel_update_url = os.getenv("SENTINEL_UPDATE_URL", "")
    sentinel_bearer_token = os.getenv("SENTINEL_BEARER_TOKEN", "")
settings = Settings()
