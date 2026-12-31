from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from config import *

main_llm = ChatGroq(model=PRIMARY_MODEL, api_key=GROQ_API_KEY)
backup_llm = ChatGoogleGenerativeAI(model=FALLBACK_MODEL, google_api_key=GEMINI_API_KEY)

llm = main_llm.with_fallbacks([backup_llm])