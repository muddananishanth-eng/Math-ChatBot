# Math Chatbot (Backend + Frontend)

**Purpose:** A small chatbot web app demonstrating a FastAPI backend integrated with LLM workflows (question validation and refinement), simple similarity retrieval using sentence-transformers (with TF-IDF fallback), and a React frontend that calls the backend.

## Repo layout
- `backend/` — FastAPI app and LLM-related utilities
  - `app/main.py` — FastAPI entrypoints (`/ask`, `/reset/<id>`)
  - `app/models.py` — Pydantic models and conversation state
  - `utils/validator.py` — Question validation (LLM + heuristics)
  - `utils/refiner.py` — Question refinement (LLM + fallback)
  - `utils/similarity_checker.py` — Embeddings + similarity / TF-IDF fallback (optional FAISS)
  - `config/settings.py` — Environment-driven settings (OPENAI_API_KEY, OPENAI_MODEL)
  - `requirements.txt` — Python dependencies

- `frontend/` — React UI (Vite)
  - `src/components/AskForm.jsx` — sample UI posting to `/ask`

## Quick run (local) — Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Environment Variables (`backend/.env`)
```
OPENAI_API_KEY=your-key
OPENAI_MODEL=gpt-5
VECTORSTORE=faiss   # optional (requires faiss-cpu)
```

### Run server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Run — Frontend

```bash
cd frontend
npm install
npm run dev
```

Make sure backend is running on `http://localhost:8000`, or set:

```
VITE_API_BASE=http://localhost:8000
```

## Endpoints

### POST /ask
Payload:
```json
{
  "message": "Solve x^2 + 4x + 4 = 0",
  "conversation_id": "optional"
}
```

### POST /reset/{conversation_id}
Resets the session.

## Interview Notes
- LLM integration via LangChain `ChatOpenAI` (if installed).
- Model name comes from `config/settings.py` (default: GPT-5).
- Similarity uses sentence-transformers; FAISS optional.
- Conversation workflow: VALIDATING → REFINING → CHECKING_SIMILARITY → COMPLETE.

