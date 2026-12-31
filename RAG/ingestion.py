from pathlib import Path
import json
from loguru import logger
from langchain_core.documents import Document
from langchain_qdrant import QdrantVectorStore, FastEmbedSparse, RetrievalMode
from langchain_text_splitters import RecursiveCharacterTextSplitter
from kreuzberg import extract_file_sync, ExtractionConfig
from qdrant_client.models import Modifier
from qdrant_client import QdrantClient
from config import *
from langchain_community.embeddings import JinaEmbeddings


client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)


dense_embedding = JinaEmbeddings(
    model_name="jina-embeddings-v5-text-nano",
    jina_api_key=JINA_API_KEY
)
sparse_embedding = FastEmbedSparse("Qdrant/bm25")

ocr_config = ExtractionConfig(force_ocr=True)

company_dir = Path("northloop_dataset")
manifest = company_dir / "manifest.json"


def get_current():
    manifest_data = json.loads(manifest.read_text(encoding="utf-8"))
    current_files = []  

    for file in manifest_data["files"]:
        if file["status"] == "current":
            current_files.append(file)
        else:
            logger.info("File skipped ({}): {}", file["status"], file["path"])

    return current_files


def extract_text(path: Path) -> str:
    result = extract_file_sync(str(path))
    page_text = (result.content or "").strip()

    if len(page_text) < 50 and path.suffix.lower() == ".pdf":
        result = extract_file_sync(str(path), config=ocr_config)
        page_text = (result.content or "").strip()

    return page_text


def load_docs():
    current_files = get_current()
    docs = []

    for file in current_files:
        try:
            file_path = company_dir / file["path"]
            page_text = extract_text(file_path)

            if not page_text:
                logger.warning("Skipping empty file: {}", file["path"])
                continue

            doc = Document(
                page_content=page_text,
                metadata={
                    "source": file["path"],
                    "topic": file["topic"],
                    "date": file["date"],
                    "status": file["status"],
                },
            )
            docs.append(doc)
        except Exception:
            logger.exception("File failed to load: {}", file["path"])

    return docs


parent_splitter = RecursiveCharacterTextSplitter(chunk_size=2000, chunk_overlap=500)
child_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)


def chunks(docs):
    all_children = []

    for doc in docs:
        source = doc.metadata["source"]
        parent_chunks = parent_splitter.split_documents([doc])

        for idx, parent in enumerate(parent_chunks):
            parent_id = f"{source}#p{idx}"
            children = child_splitter.split_documents([parent])

            for child in children:
                child.metadata["parent_id"] = parent_id
                child.metadata["parent_text"] = parent.page_content
                all_children.append(child)

    return all_children


def ingest(docs):
    children = chunks(docs)

    if not children:
        logger.error("No children are available for ingestion")
        return

    logger.info("Ingesting {} child chunks into '{}'", len(children),COLLECTION_NAME)

    QdrantVectorStore.from_documents(
        documents=children,
        embedding=dense_embedding,
        sparse_embedding=sparse_embedding,
        collection_name=COLLECTION_NAME,
        url=QDRANT_URL,
        api_key=QDRANT_API_KEY,
        retrieval_mode=RetrievalMode.HYBRID,
        vector_name="dense vector",
        sparse_vector_name="sparse vector",
        sparse_vector_params={"modifier": Modifier.IDF},
        force_recreate=True
    )

    result=client.count(collection_name=COLLECTION_NAME,exact=True).count
     
    logger.info("INGESTED CHUNKS COUNT {}",result)




if __name__ == "__main__":
    docs = load_docs()
    logger.info("Loaded {} current documents", len(docs))
    ingest(docs)