import numpy as np

from course_search.embedding import build_retrieval_text
from course_search.search_index import SearchIndex


def test_build_retrieval_text_contains_key_fields() -> None:
    course = {
        "course_code": "DS-UA 301",
        "title": "Advanced Topics in Data Science",
        "description": "Covers deep learning and time series.",
        "prerequisites": "DS-UA 112",
        "department": "Data Science",
        "terms_offered": "Fall and Spring",
    }
    text = build_retrieval_text(course)
    assert "DS-UA 301" in text
    assert "deep learning" in text
    assert "DS-UA 112" in text


def test_search_with_vector_returns_top_match() -> None:
    courses = [
        {"course_code": "A", "title": "Alpha"},
        {"course_code": "B", "title": "Beta"},
    ]
    embeddings = np.asarray([[1.0, 0.0], [0.0, 1.0]], dtype=np.float32)
    index = SearchIndex(courses=courses, embeddings=embeddings, model_name="dummy")
    results = index.search_with_vector(np.asarray([0.9, 0.1], dtype=np.float32), top_k=1)
    assert results[0]["course_code"] == "A"


def test_search_with_vector_fallback_scores_descending() -> None:
    courses = [
        {"course_code": "A", "title": "Alpha"},
        {"course_code": "B", "title": "Beta"},
        {"course_code": "C", "title": "Gamma"},
    ]
    embeddings = np.asarray([[1.0, 0.0], [0.3, 0.7], [0.0, 1.0]], dtype=np.float32)
    index = SearchIndex(courses=courses, embeddings=embeddings, model_name="dummy", hnsw_index=None)
    results = index.search_with_vector(np.asarray([1.0, 0.0], dtype=np.float32), top_k=3)
    assert [item["course_code"] for item in results] == ["A", "B", "C"]

