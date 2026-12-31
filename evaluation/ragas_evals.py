import asyncio
import csv

from openai import AsyncOpenAI
from ragas.embeddings.base import embedding_factory
from ragas.llms import llm_factory
from ragas.metrics.collections import (
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
    Faithfulness,
)

# ---------- CHANGE THIS PART FOR EACH PROJECT ----------

from config import *
from evaluation.evals import test_cases
from RAG.retrieval import hyrbid_search, reranking, retrieval

JUDGE_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
JUDGE_API_KEY = GEMINI_API_KEY
JUDGE_MODEL = "gemini-3.5-flash-lite" # lite judge, 500/day free quota

EMBEDDING_BASE_URL = "https://api.jina.ai/v1"
EMBEDDING_API_KEY = JINA_API_KEY
EMBEDDING_MODEL = "jina-embeddings-v5-text-nano"


def get_rag_output(question):
    """Run your RAG. Return the answer and a list of context strings."""
    results = hyrbid_search(question, k=20)
    reranked = reranking(results, question)
    answer = retrieval(question, reranked)

    contexts = []

    for child in reranked:
        parent_text = child.metadata["parent_text"]

        if parent_text not in contexts:
            contexts.append(parent_text)

    return answer, contexts


# ---------- THE REST STAYS THE SAME ----------

CASE_LIMIT = 30  # raise to 30 once it works
PAUSE_SECONDS = 20  # helps with free-tier rate limits
OUTPUT_FILE = "ragas_results.csv"

COLUMNS = [
    "question",
    "answer",
    "faithfulness",
    "answer_relevancy",
    "context_precision",
    "context_recall",
]


def build_metrics():
    judge_client = AsyncOpenAI(api_key=JUDGE_API_KEY, base_url=JUDGE_BASE_URL)
    judge = llm_factory(JUDGE_MODEL, client=judge_client, max_tokens=4096)

    embedding_client = AsyncOpenAI(api_key=EMBEDDING_API_KEY, base_url=EMBEDDING_BASE_URL)
    embeddings = embedding_factory("openai", model=EMBEDDING_MODEL, client=embedding_client)

    metrics = {
        "faithfulness": Faithfulness(llm=judge),
        "answer_relevancy": AnswerRelevancy(llm=judge, embeddings=embeddings, strictness=1),
        "context_precision": ContextPrecision(llm=judge),
        "context_recall": ContextRecall(llm=judge),
    }

    return metrics


async def score_case(metrics, question, reference, answer, contexts):
    inputs = {
        "faithfulness": {
            "user_input": question,
            "response": answer,
            "retrieved_contexts": contexts,
        },
        "answer_relevancy": {
            "user_input": question,
            "response": answer,
        },
        "context_precision": {
            "user_input": question,
            "reference": reference,
            "retrieved_contexts": contexts,
        },
        "context_recall": {
            "user_input": question,
            "reference": reference,
            "retrieved_contexts": contexts,
        },
    }

    scores = {}

    for name, metric in metrics.items():
        try:
            result = await metric.ascore(**inputs[name])
            scores[name] = result.value
        except Exception as error:
            print("Could not score", name, "-", error)
            scores[name] = None

    return scores


from pathlib import Path


def load_results():
    rows = []

    if Path(OUTPUT_FILE).exists():
        with open(OUTPUT_FILE, newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                for name in COLUMNS[2:]:
                    if row[name] == "":
                        row[name] = None
                    else:
                        row[name] = float(row[name])

                rows.append(row)

    return rows


def save_results(rows):
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()

        for row in rows:
            writer.writerow(row)


def print_averages(rows):
    for name in COLUMNS[2:]:
        values = []

        for row in rows:
            if row[name] is not None:
                values.append(row[name])

        if len(values) == 0:
            print(name, ": no scores")
        else:
            average = sum(values) / len(values)
            print(name, ":", round(average, 2), "from", len(values), "cases")

async def main():
    metrics = build_metrics()
    selected_cases = test_cases[:CASE_LIMIT]
    rows = load_results()
    done_questions = []

    for row in rows:
        done_questions.append(row["question"])

    for case in selected_cases:
        question = case["question"]
        reference = case["reference"]

        if question in done_questions:
            continue

        print("Testing:", question)

        try:
            answer, contexts = get_rag_output(question)
        except Exception as error:
            print("RAG failed -", error)
            continue

        if len(contexts) == 0:
            print("No context retrieved, skipping")
            continue

        scores = await score_case(metrics, question, reference, answer, contexts)

        row = {"question": question, "answer": answer}
        row.update(scores)
        rows.append(row)

        save_results(rows)  # saved after every case
        await asyncio.sleep(PAUSE_SECONDS)

    print("Cases in results:", len(rows), "of", len(selected_cases))
    print_averages(rows)

if __name__ == "__main__":
    asyncio.run(main())