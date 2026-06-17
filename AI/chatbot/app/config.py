import os
from pathlib import Path
from dotenv import load_dotenv

# ── Environment Loading Order ─────────────────────────────────────────────────
# 1. Root .env   → centralized DB credentials (DB_HOST, DB_PORT, DB_NAME, etc.)
# 2. Local .env  → service-specific keys (MINIMAX_*, FAISS_*, DEBUG_SQL)
#    override=True ensures local keys win when both files define the same var.
_chatbot_dir = Path(__file__).resolve().parent.parent          # ai/chatbot/
_root_dir    = _chatbot_dir.parent.parent                      # kemet-main/kemet-main/

load_dotenv(_root_dir / ".env")
load_dotenv(_chatbot_dir / ".env", override=True)

# ── Build MYSQL_URL from centralized DB_* variables ───────────────────────────
_db_user = os.getenv("DB_USER", "root")
_db_pass = os.getenv("DB_PASSWORD", "123456")
_db_host = os.getenv("DB_HOST", "localhost")
_db_port = os.getenv("DB_PORT", "3306")
_db_name = os.getenv("DB_NAME", "kemet")
_default_mysql_url = f"mysql+pymysql://{_db_user}:{_db_pass}@{_db_host}:{_db_port}/{_db_name}"

class Config:
    MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY")
    MINIMAX_BASE_URL = os.getenv("MINIMAX_BASE_URL", "https://api.minimax.io/v1")
    MINIMAX_MODEL = os.getenv("MINIMAX_MODEL", "MiniMax-M2.7")
    MYSQL_URL = os.getenv("MYSQL_URL", _default_mysql_url)
    FAISS_INDEX_PATH = os.getenv("FAISS_INDEX_PATH", "faiss_index")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")
    DEBUG_SQL = os.getenv("DEBUG_SQL", "True").lower() == "true"
