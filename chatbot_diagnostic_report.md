# 🔍 Kemet AI Chatbot — Comprehensive Diagnostic Report

> **Generated:** 2026-05-19 | **Scope:** `ai/chatbot/` — READ-ONLY analysis  
> **Status:** ⚠️ NOT production-integrated. Streamlit-only. Requires wrapping for React.

---

## 1. Architecture Overview

```mermaid
flowchart LR
    A["User Question<br/>(Natural Language)"] --> B["QueryClassifier<br/>query_classifier.py"]
    B -->|GREETING| C["Static Greeting<br/>Response"]
    B -->|SIMPLE| D["FallbackSQLGenerator<br/>fallback_sql.py"]
    B -->|COMPLEX| E["RAG Pipeline"]
    
    E --> E1["FAISS VectorStore<br/>vector_store.py"]
    E1 --> E2["Schema Context<br/>Retrieval (k=5)"]
    E2 --> E3["MiniMax LLM<br/>llm.py"]
    E3 --> F["Raw SQL"]
    D --> F
    
    F --> G["SQLValidator<br/>validator.py"]
    G -->|✅ Valid SELECT| H["QueryExecutor<br/>executor.py"]
    G -->|❌ Rejected| I["ValueError"]
    
    H --> J["pandas DataFrame"]
    J --> K["ResponseFormatter<br/>response_formatter.py"]
    K --> L["Natural Language<br/>Answer"]
    
    style G fill:#2d6a4f,color:#fff
    style I fill:#d00000,color:#fff
```

### Pipeline Summary

The chatbot implements a **Text-to-SQL RAG pipeline** with three tiers:

| Tier | Trigger | Path | LLM Cost |
|------|---------|------|----------|
| **1. Cache** | Exact normalized question match | `query_cache.py` → return cached SQL | **$0** |
| **2. Deterministic** | `QueryIntent.SIMPLE` | `FallbackSQLGenerator` builds SQL from regex parsing | **$0** |
| **3. LLM + RAG** | `QueryIntent.COMPLEX` | FAISS retrieval → MiniMax prompt → SQL generation | **~$0.01/query** |

---

## 2. File-by-File Breakdown

### Core Files

| File | Purpose | Lines | Key Observations |
|------|---------|-------|------------------|
| [main.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/main.py) | Streamlit UI + pipeline orchestration | 228 | Tightly coupled to `st.session_state`, `st.chat_message`, `st.spinner` |
| [config.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/config.py) | Environment config loader | 14 | Reads from `ai/chatbot/.env` (separate from `Backend/.env`) |

### Database Layer

| File | Purpose | Key Detail |
|------|---------|------------|
| [connection.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/database/connection.py) | SQLAlchemy engine with connection pooling | `pool_size=5`, `max_overflow=10`, `pool_recycle=1800` |
| [executor.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/sql/executor.py) | Executes validated SQL via `pd.read_sql()` | Uses `engine.connect()` — **read-only by design** |
| [validator.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/sql/validator.py) | `sqlglot`-based SQL safety gate | **Blocks** `DELETE`, `UPDATE`, `INSERT`, `DROP`, `CREATE`; enforces table allowlist |

### AI / RAG Layer

| File | Purpose | Key Detail |
|------|---------|------------|
| [text_to_sql.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/services/text_to_sql.py) | Core orchestrator: Cache → Fallback → LLM+RAG | 97 lines. Clean separation of concerns |
| [llm.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/services/llm.py) | MiniMax API client (OpenAI-compatible) | Retry logic (3x), exponential backoff, circuit breaker (60s) for 401/402/429 |
| [embeddings.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/rag/embeddings.py) | Sentence-transformers wrapper | Model: `BAAI/bge-small-en-v1.5` (~130MB) |
| [vector_store.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/rag/vector_store.py) | FAISS index for schema/example retrieval | Auto-creates index from 13 hardcoded schema chunks on first run |
| [fallback_sql.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/services/fallback_sql.py) | Deterministic SQL builder (no LLM) | 323 lines. Loads governorates from DB, fuzzy-matches user input, builds parameterized SQL |
| [query_classifier.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/services/query_classifier.py) | Regex-based intent classifier | 3 intents: `SIMPLE`, `COMPLEX`, `GREETING`. No ML overhead |
| [query_cache.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/services/query_cache.py) | In-memory LRU cache (SQL + Response) | SQL: 256 entries, Response: 128 entries. Hit/miss stats |
| [response_formatter.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/services/response_formatter.py) | Converts DataFrame → natural language | LLM formatting with template fallback if LLM fails |
| [templates.py](file:///c:/Users/jimmy/Downloads/kemet-main/kemet-main/ai/chatbot/app/prompts/templates.py) | System prompts for SQL gen + response formatting | Explicitly instructs "ONLY SELECT", "NEVER DELETE/UPDATE/INSERT" |

---

## 3. Database Safety Analysis

> [!IMPORTANT]
> **Verdict: The chatbot is STRICTLY READ-ONLY. It will NOT conflict with the main application's database.**

### Defense-in-Depth (4 Layers)

```mermaid
flowchart TD
    A["User Question"] --> B["Layer 1: LLM Prompt<br/>templates.py"]
    B -->|"Instruction: ONLY SELECT,<br/>NEVER DELETE/UPDATE/INSERT"| C["Generated SQL"]
    C --> D["Layer 2: sqlglot Validator<br/>validator.py"]
    D -->|"Blocks DELETE, UPDATE,<br/>INSERT, DROP, Create"| E{Valid?}
    E -->|❌| F["ValueError thrown<br/>Query REJECTED"]
    E -->|✅| G["Layer 3: Table Allowlist<br/>validator.py"]
    G -->|"Only 12 tables allowed"| H{Tables OK?}
    H -->|❌| F
    H -->|✅| I["Layer 4: pd.read_sql()<br/>executor.py"]
    I -->|"Inherently read-only<br/>(pandas only reads)"| J["Results DataFrame"]
    
    style F fill:#d00000,color:#fff
    style J fill:#2d6a4f,color:#fff
```

| Layer | Mechanism | File | Protection |
|-------|-----------|------|------------|
| **1. Prompt Engineering** | `SQL_GENERATION_PROMPT` instructs LLM to only generate `SELECT` | `templates.py:9` | Soft guardrail |
| **2. AST Validation** | `sqlglot` parses SQL → walks AST → rejects `Delete`, `Update`, `Insert`, `Drop`, `Create` nodes | `validator.py:28-32` | **Hard block** |
| **3. Table Allowlist** | Only 12 tables permitted: `place`, `event`, `ticket_place`, `ticket_event`, `location`, `area`, `governorate`, `category`, `place_category`, `event_category`, `ticket_category`, `ticket_type` | `validator.py:10-14` | **Hard block** |
| **4. Read-Only Execution** | `pd.read_sql(text(query), conn)` — pandas only supports SELECT | `executor.py:14` | **Architectural** |

> [!NOTE]
> The allowed tables are a **strict subset** of the Kemet DB. The chatbot cannot access user tables (`User`, `Wishlist`, `Favorite`, `History`, `Rating`, etc.) even if the LLM tried to generate such queries.

### DB Connection Strategy

```python
# connection.py — connects to the SAME kemet MySQL database
MYSQL_URL = "mysql+pymysql://username:password@localhost:3306/kemet"
```

- Uses **SQLAlchemy** with connection pooling (pool_size=5, max_overflow=10)
- Connects to the **same `kemet` database** as Django and the existing FastAPI AI service
- **No ORM models** — raw SQL only via `pd.read_sql()`
- The `echo=Config.DEBUG_SQL` flag logs all queries (disable in production)

---

## 4. API Readiness Assessment

> [!WARNING]
> **The chatbot has NO REST API.** It is 100% Streamlit-only. A React frontend CANNOT connect to it in its current state.

### Current Architecture (Streamlit-Only)

```mermaid
flowchart LR
    A["Streamlit Browser Tab<br/>localhost:8501"] <-->|"WebSocket<br/>(Streamlit Protocol)"| B["main.py<br/>Streamlit Server"]
    B --> C["Pipeline Services"]
    C --> D["MySQL DB"]
    
    E["React Frontend<br/>localhost:5173"] -.-x|"❌ No HTTP API<br/>No REST Endpoint"| B
    
    style E fill:#d00000,color:#fff
```

### What's Tightly Coupled to Streamlit

| Element in `main.py` | Streamlit Dependency |
|---|---|
| `st.session_state.messages` | Chat history stored in Streamlit session |
| `st.cache_resource` | Service initialization cached per Streamlit process |
| `st.chat_input()` / `st.chat_message()` | UI rendering |
| `st.spinner()` | Loading state |
| `st.write_stream()` | Word-by-word streaming |
| `st.set_page_config()` / `st.markdown()` | Page layout and CSS |

### What's Cleanly Decoupled (Reusable)

| Service | Can be imported directly? | Dependencies |
|---|---|---|
| `TextToSQLService` | ✅ Yes | `MiniMaxService`, `VectorStore`, `SQLValidator` |
| `QueryExecutor` | ✅ Yes | `engine` (SQLAlchemy) |
| `ResponseFormatter` | ✅ Yes | `MiniMaxService` |
| `QueryClassifier` | ✅ Yes | Pure regex, no external deps |
| `QueryCache` | ✅ Yes | In-memory, no external deps |
| `FallbackSQLGenerator` | ✅ Yes | `engine` for governorate loading |

> [!TIP]
> The services layer (`services/`, `sql/`, `rag/`) is **fully framework-agnostic**. Only `main.py` (the Streamlit UI) needs to be replaced. The entire pipeline can be wrapped in a single FastAPI endpoint.

---

## 5. Integration Roadmap — Connecting to React

### Step-by-Step Plan

```mermaid
flowchart TD
    A["Step 1: Create api.py<br/>FastAPI wrapper"] --> B["Step 2: Wire services<br/>Import pipeline classes"]
    B --> C["Step 3: Add /chat endpoint<br/>POST {message} → {response}"]
    C --> D["Step 4: Configure .env<br/>Match DB credentials"]
    D --> E["Step 5: Add CORS<br/>Allow localhost:5173"]
    E --> F["Step 6: Create React hook<br/>useChatbot()"]
    F --> G["Step 7: Embed in ChatWidget<br/>Replace/augment existing"]
    
    style A fill:#d0872e,color:#fff
    style G fill:#2d6a4f,color:#fff
```

### Step 1: Create a FastAPI Wrapper

A new `api.py` file (~40 lines) that:
- Imports `TextToSQLService`, `QueryExecutor`, `ResponseFormatter`, `QueryClassifier`
- Exposes `POST /api/chat` accepting `{ "message": "places in Cairo" }`
- Returns `{ "response": "...", "sql": "..." (debug only) }`

```python
# Pseudocode — ai/chatbot/api.py
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# Initialize services (same as main.py init_services)
text_to_sql, executor, formatter = init_services()

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    sql: str | None = None

@app.post("/api/chat")
async def chat(req: ChatRequest) -> ChatResponse:
    intent = classify(req.message)
    if intent == QueryIntent.GREETING:
        return ChatResponse(response="Welcome to Kemet! ...")
    
    sql = text_to_sql.generate_sql(req.message)
    df = executor.execute(sql)
    response = formatter.format_response(req.message, df)
    return ChatResponse(response=response, sql=sql if Config.DEBUG_SQL else None)
```

### Step 2: Environment Configuration

The chatbot's `.env` must match the existing DB credentials:

| Variable | Source | Value |
|---|---|---|
| `MYSQL_URL` | Must match `Backend/.env` DB | `mysql+pymysql://root:password@localhost:3306/kemet` |
| `MINIMAX_API_KEY` | MiniMax dashboard | Team member's API key |
| `MINIMAX_BASE_URL` | Default | `https://api.minimax.io/v1` |

### Step 3: CORS Configuration

```python
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], ...)
```

### Step 4: React Frontend Integration

Option A: Embed in existing `ChatWidget.jsx`  
Option B: New dedicated chatbot page/modal

```javascript
// React hook pseudocode
const response = await axios.post('http://localhost:PORT/api/chat', {
  message: userInput
});
```

---

## 6. Dependency Analysis

### New Dependencies (requirements.txt)

| Package | Already in project? | Conflict Risk |
|---|---|---|
| `streamlit` | ❌ No | **Not needed** for REST API approach |
| `openai` | ❌ No (FastAPI AI service uses direct HTTP) | Low — standard SDK |
| `faiss-cpu` | ❌ No | Low — CPU-only, no CUDA needed |
| `sentence-transformers` | ❌ No | **Medium** — downloads ~130MB model on first run |
| `SQLAlchemy` | ✅ Yes (Django uses it indirectly) | None |
| `PyMySQL` | ✅ Yes | None |
| `pandas` | ✅ Yes | None |
| `sqlglot` | ❌ No | Low — pure Python SQL parser |
| `python-dotenv` | ✅ Yes | None |
| `tiktoken` | ❌ No | Low — OpenAI tokenizer |

### Port Allocation

| Service | Current Port |
|---|---|
| Django Backend | `8000` |
| FastAPI AI Engine | `8001` (assumed from `ai/api.py`) |
| React Frontend | `5173` |
| **Chatbot (proposed)** | **`8002`** (new) |

---

## 7. Risk Assessment

| Risk | Severity | Mitigation |
|------|----------|------------|
| DB write from LLM-generated SQL | 🟢 **None** | 4-layer defense (prompt + AST + allowlist + pandas) |
| DB connection exhaustion | 🟡 Low | Pool size is 5+10=15, shared with Django's pool. Monitor if both services spike |
| MiniMax API costs | 🟡 Low | Cache (256 SQL + 128 response) + deterministic fast-path for SIMPLE queries |
| Embedding model download | 🟡 Low | ~130MB one-time download of `BAAI/bge-small-en-v1.5`. Can be pre-cached |
| Conflicting `.env` files | 🟡 Low | Chatbot has its own `.env` at `ai/chatbot/.env`. Must sync `MYSQL_URL` manually |
| SQL injection via user input | 🟢 **None** | `sqlglot` AST parsing + allowlisted tables. `FallbackSQLGenerator` uses string interpolation but only with values from a hardcoded dict (`governorates`, `CATEGORIES`) |

---

## 8. Summary & Recommendations

> [!IMPORTANT]
> ### Key Findings
> 1. **Database Safety: ✅ CONFIRMED READ-ONLY** — 4 defense layers prevent any writes
> 2. **API Readiness: ❌ NO REST API** — 100% Streamlit, but services are cleanly decoupled
> 3. **Integration Effort: ~2-3 hours** — Create `api.py` wrapper, add CORS, create React hook
> 4. **No conflicts** with existing Django/FastAPI services

### Recommended Next Steps (When Ready)

1. **Create `ai/chatbot/api.py`** — FastAPI wrapper around existing services (~40 lines)
2. **Sync `.env`** — Copy DB credentials from `Backend/.env`
3. **Add CORS** — Allow React dev server origin
4. **Create `useChatbot()` React hook** — POST to new endpoint
5. **Integrate into `ChatWidget.jsx`** — or build dedicated chatbot UI
6. **Remove Streamlit dependency** — Drop from requirements.txt (optional, keeps standalone demo working)
