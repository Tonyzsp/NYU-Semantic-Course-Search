from __future__ import annotations

DEFAULT_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_embedding_model(model_name: str = DEFAULT_MODEL_NAME):
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(model_name)


def build_retrieval_text(course: dict) -> str:
    parts = [
        f"Course Code: {course.get('course_code') or ''}",
        f"Title: {course.get('title') or ''}",
        f"Description: {course.get('description') or ''}",
        f"Prerequisites: {course.get('prerequisites') or ''}",
        f"Department: {course.get('department') or ''}",
        f"Terms Offered: {course.get('terms_offered') or ''}",
    ]
    return "\n".join(parts)

