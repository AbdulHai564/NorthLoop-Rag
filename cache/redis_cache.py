import redis 
from loguru import logger
from config import *

CACHE_SECONDS=60*60*24


client=redis.Redis.from_url(REDIS_URL,decode_responses=True)

def make_cache_key(question):
    cleaned_question=question.strip().lower()
    return "answer:"+cleaned_question


def get_cached_answer(question):
    key=make_cache_key(question)

    try:
        client.get(key)
    except Exception:
        logger.exception("Unable to grab the key")
        return None 


def save_answer(question,answer):
    key=make_cache_key(question)

    try:
        client.set(question,answer,ex=CACHE_SECONDS)

    except Exception:
        logger.exception("could not save the answer")

        

