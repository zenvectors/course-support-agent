import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_documents():
    chunks = []

    for filename in ["rules.md", "courses.md"]:
        text = (DATA_DIR / filename).read_text(encoding="utf-8")

        sections = re.split(r"\n(?=## )", text)

        for section in sections:
            if section.strip():
                chunks.append({
                    "source": filename,
                    "text": section.strip()
                })

    return chunks


DOCUMENTS = load_documents()

vectorizer = TfidfVectorizer(
    analyzer="char_wb",
    ngram_range=(3, 5)
)

document_vectors = vectorizer.fit_transform(
    [doc["text"] for doc in DOCUMENTS]
)


def search_docs(query, top_k=3):
    query_vector = vectorizer.transform([query])

    scores = cosine_similarity(
        query_vector, document_vectors
    )[0]

    indices = scores.argsort()[::-1][:top_k]

    return [
        {
            "source": DOCUMENTS[i]["source"],
            "text": DOCUMENTS[i]["text"],
            "score": round(float(scores[i]), 4)
        }
        for i in indices
        if scores[i] > 0
    ]