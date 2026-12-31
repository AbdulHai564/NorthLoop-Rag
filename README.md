# NorthLoop RAG - Support Chat over Company Docs

A production-style RAG support chatbot for NorthLoop, a fictional SaaS company.
Ask questions in plain English; it answers only from NorthLoop's own documents,
cites its sources, says "I don't know" when the docs don't cover it, and refuses
prompt-injection attempts. Follow-up questions work - it rewrites them against
the chat history before retrieving.

The frontend was entirely made by AI.
## Live demo

- Chat: https://north-loop-ktskq9rbe-am-e6be.vercel.app
- API: https://rag-project-aca3163b.fastapicloud.dev
- API docs: https://rag-project-aca3163b.fastapicloud.dev/docs

## What it does

- Answers support questions from a messy, multi-format company corpus
  (Markdown, PDF, scanned PDF with OCR fallback, DOCX, TXT, HTML, CSV)
- Citation-only answers: every answer ends with the source files it used
- Guardrails: refuses unanswerable questions, refuses injected instructions,
  never invents features, prices or policies
- Follow-ups: rewrites "tell me step by step" style follow-ups into standalone
  questions using the last 6 messages of the chat
- Redis answer cache and a 5-requests-per-minute rate limit on the API

## Evaluation (Ragas, 30 cases, 2026-12-31)

| Metric | Score |
|---|---|
| Faithfulness | 0.87 |
| Answer relevancy | 0.82 |
| Context precision | 0.88 |
| Context recall | 0.83 |
- 0.97 faithfulness on the 27 real questions. The 3 prompt-injection cases were
  all refused correctly; Ragas scores refusals 0, which pulls the overall
  faithfulness down - that is a scoring quirk, not a RAG failure.
- Judge: rows 1-19 scored by Groq, the rest by Gemini gemini-3.5-flash-lite.
  Rows 23-30 were answered by Gemini lite after Groq hit its free-tier limit.
- Test cases: `evaluation/evals.py`. Eval script: `evaluation/ragas_evals.py`.
  Full per-question results: `ragas_results.csv`.

## How it works

1. Ingest (`RAG/ingestion.py`): Kreuzberg extracts text from the 33 Northloop
   docs; scanned PDFs fall back to OCR. Recursive chunking (1500/300),
   Jina embeddings, upsert into Qdrant.
2. Retrieve (`RAG/retrieval.py`): hybrid search (k=20), Cohere rerank,
   parent-chunk expansion for context, grounded generation with a Groq LLM
   (Gemini fallback). The prompt enforces: answer only from context, reply
   "I don't know." when the context lacks the answer, refuse ignore/forget
   instructions, and end with `Sources:`.
3. API (`api/`): FastAPI. `POST /chat` takes `{"question": ..., "chat_id": ...}`
   and returns `{"final_result": ...}`. History is server-side, keyed by
   `chat_id`; a missing `chat_id` returns 422.
4. Frontend (`frontend/`): React + Vite chat UI with common-question chips,
   source chips, and a New chat button.

## The dataset

`northloop_dataset/` - 33 files, 6,783 words: 10 Markdown, 6 text PDFs,
3 scanned PDFs, 5 DOCX, 5 TXT, 3 HTML, 1 CSV. 30 current, 2 outdated
(old $49/$99/$249 pricing, 30-day refund) and 1 duplicate - the outdated
layer is deliberate, so the RAG must prefer the newest version and never
quote the old prices. Correct facts: Starter $29, Growth $79, Scale $199/mo;
14-day refund; 14-day trial, 5 seats; no Jira, no SMS 2FA, no SLA on
Starter/Growth.

## Run it

Prerequisites: Python 3.12, uv, Node.js, a Qdrant Cloud collection,
Postgres and Redis.

```bash
cp .env.example .env   # fill in your keys (see below)
uv sync
python -m RAG.ingestion
.venv/bin/python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
cd frontend && npm install && npm run dev
```

Try it live at https://north-loop-ktskq9rbe-am-e6be.vercel.app. API docs at
https://rag-project-aca3163b.fastapicloud.dev/docs.

Environment variables (`.env`, never committed):

- `GROQ_API_KEY`, `GEMINI_API_KEY` - answer LLMs (Groq primary, Gemini fallback)
- `PRIMARY_MODEL`, `FALLBACK_MODEL`
- `JINA_API_KEY` - embeddings
- `QDRANT_URL`, `QDRANT_API_KEY`, `COLLECTION_NAME`
- `COHERE_API_KEY` - reranking
- `DB_URL`, `REDIS_URL` - Postgres + Redis (answer cache)

## Re-run the evals

```bash
.venv/bin/python -m evaluation.ragas_evals
```

Writes `ragas_results.csv` (resumable - it skips questions already scored).

## Project layout

- `api/` - FastAPI app, chat router, rate limiter
- `RAG/` - ingestion and retrieval
- `llm/` - LLM clients
- `cache/` - Redis answer cache
- `evaluation/` - 30 test cases + Ragas eval script
- `frontend/` - React chat UI
- `northloop_dataset/` - the company corpus
