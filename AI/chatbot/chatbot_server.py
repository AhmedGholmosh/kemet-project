"""
Kemet AI Chatbot — FastAPI REST API
Replaces the Streamlit UI with a single POST /api/chat endpoint
for integration with the React frontend.

Run:  cd ai/chatbot && python chatbot_server.py
  or: cd ai/chatbot && uvicorn chatbot_server:app --host 0.0.0.0 --port 8002 --reload
"""

import sys
from pathlib import Path

# Ensure the chatbot package root is on sys.path
root_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(root_dir))

import time
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.config import Config
from app.services.llm import MiniMaxService, LLMAuthError, LLMServiceError
from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import VectorStore
from app.sql.validator import SQLValidator
from app.services.text_to_sql import TextToSQLService
from app.sql.executor import QueryExecutor
from app.services.response_formatter import ResponseFormatter
from app.services.query_classifier import QueryIntent, classify
from app.services.query_cache import cache_stats
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

# ── FastAPI App ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="Kemet AI Chatbot",
    description="Text-to-SQL RAG chatbot for the Kemet tourism platform",
    version="1.0.0",
)

# ── CORS — allow React dev server ─────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Initialize services (once at startup) ─────────────────────────────────────
llm_service = MiniMaxService()
emb_service = EmbeddingService()
vector_store = VectorStore(emb_service)
sql_validator = SQLValidator()
text_to_sql = TextToSQLService(llm_service, vector_store, sql_validator)
executor = QueryExecutor()
formatter = ResponseFormatter(llm_service)

logger.info("All chatbot services initialized successfully.")


# ── Request / Response models ─────────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    sql: str | None = None


# ── Greeting response ─────────────────────────────────────────────────────────
GREETING_RESPONSE = (
    "Hello! I am **Kemet**, your Egyptian AI Tour Guide. 🐪✨\n\n"
    "I can help you search and explore historical tourist destinations, "
    "events, categories, and ticket prices in Egypt.\n\n"
    "Feel free to ask me questions like:\n"
    "- 🏛️ *'historical places in Luxor'*\n"
    "- 💰 *'places in Cairo under 500 EGP'*\n"
    "- 📅 *'events in Giza'*\n\n"
    "How can I help you plan your journey today?"
)


# ── Main chat endpoint ────────────────────────────────────────────────────────
@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Process a natural language question and return the chatbot response."""
    message = req.message.strip()
    if not message:
        return ChatResponse(response="Please type a question so I can help you! 🐪")

    start_time = time.time()

    try:
        # 1. Check if it's a greeting
        intent = classify(message)
        if intent == QueryIntent.GREETING:
            return ChatResponse(response=GREETING_RESPONSE)

        # 2. Generate SQL (cache → fallback → LLM+RAG)
        sql_query = text_to_sql.generate_sql(message)

        # 3. Execute SQL
        df = executor.execute(sql_query)

        # 4. Format response (LLM → template fallback)
        response_text = formatter.format_response(message, df)

        elapsed = time.time() - start_time
        logger.info(
            f"Chat request completed in {elapsed:.2f}s | cache={cache_stats()}"
        )

        return ChatResponse(
            response=response_text,
            sql=sql_query if Config.DEBUG_SQL else None,
        )

    except ValueError as ve:
        if str(ve) == "NO_INTENT_DETECTED":
            logger.info("No intent detected — returning fallback guidance message.")
            return ChatResponse(
                response=(
                    "I'm currently operating in offline/fallback mode and couldn't "
                    "quite understand your request. 🐪\n\n"
                    "Try asking me simple questions like:\n"
                    "- 🏛️ *'Top places in Cairo'*\n"
                    "- 🏖️ *'Historical sites'*\n"
                    "- 📅 *'Events in Luxor'*\n"
                    "- 💰 *'Places under 200 EGP'*"
                ),
                sql=None,
            )
        logger.warning(f"Validation error: {ve}")
        return ChatResponse(
            response=(
                "I couldn't process that request. "
                "Please ask about tourist places, events, or ticket prices in Egypt! 🐪"
            )
        )
    except (LLMAuthError, LLMServiceError) as e:
        logger.error(f"LLM error: {e}")
        return ChatResponse(
            response=(
                "I'm experiencing a brief connection issue with my AI brain, "
                "but my database search is fully functional! 🐪✨\n\n"
                "Try asking something like:\n"
                "- *'places in Cairo'*\n"
                "- *'events in Luxor'*\n"
                "- *'places under 200 EGP'*"
            )
        )
    except Exception as e:
        logger.error(f"Pipeline error: {e}")
        return ChatResponse(
            response=(
                "I encountered an error processing that request. 🐪\n"
                "Please make sure your question is about tourist places, "
                "events, or ticket prices in Egypt!"
            )
        )


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok", "service": "kemet-chatbot"}


# ── Run directly ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("chatbot_server:app", host="0.0.0.0", port=8002, reload=True)
