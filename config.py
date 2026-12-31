import os 
from dotenv import load_dotenv


load_dotenv()


GROQ_API_KEY=os.getenv("GROQ_API_KEY")
GEMINI_API_KEY=os.getenv("GEMINI_API_KEY")
PRIMARY_MODEL=os.getenv("PRIMARY_MODEL")
FALLBACK_MODEL=os.getenv("FALLBACK_MODEL")
JINA_API_KEY=os.getenv("JINA_API_KEY")


QDRANT_URL=os.getenv("QDRANT_URL")
QDRANT_API_KEY=os.getenv("QDRANT_API_KEY")
COLLECTION_NAME=os.getenv("COLLECTION_NAME")


DB_URL=os.getenv("DB_URL")
REDIS_URL=os.getenv("REDIS_URL")

COHERE_API_KEY=os.getenv("COHERE_API_KEY")

