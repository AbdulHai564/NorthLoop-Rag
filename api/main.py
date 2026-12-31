import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api import chat_router
from slowapi import _rate_limit_exceeded_handler
from api.limiter import limiter
from slowapi.errors import RateLimitExceeded


app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.limiter=limiter
app.add_exception_handler(RateLimitExceeded,_rate_limit_exceeded_handler)


app.include_router(chat_router.router)

@app.get("/health")
def check_health():
    return {"status":"ok"}


