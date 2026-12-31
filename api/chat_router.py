from fastapi import APIRouter, HTTPException, Request
from loguru import logger
from pydantic import BaseModel, Field

from cache.redis_cache import get_cached_answer, save_answer
from api.limiter import limiter
from RAG.retrieval import retrieval, reranking, hyrbid_search, rewrite_question


router = APIRouter(prefix="/chat", tags=["chat"])

chat_histories = {}


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    chat_id: str = Field(min_length=1, max_length=100)


@router.post("")
@limiter.limit("5/minute")
def chat(request: Request, body: ChatRequest):
    history = chat_histories.get(body.chat_id, [])

    try:
        question = rewrite_question(body.question, history)
        final_result = get_cached_answer(question)

        if final_result is None:
            combined_ranking = hyrbid_search(question, k=20)
            reranked_results = reranking(combined_ranking, question)
            final_result = retrieval(question, reranked_results)
            save_answer(question, final_result)
        else:
            logger.info("Cache hit")
    except Exception:
        logger.exception("Chat request failed")
        raise HTTPException(status_code=503, detail="Something went wrong, try again shortly")

    history.append({"role": "user", "content": body.question})
    history.append({"role": "assistant", "content": final_result})
    chat_histories[body.chat_id] = history[-6:]

    return {"final_result": final_result}