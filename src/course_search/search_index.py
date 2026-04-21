from __future__ import annotations

import json
from dataclasses import dataclass

import numpy as np

from .embedding import build_retrieval_text, load_embedding_model
try:
    import hnswlib  # type: ignore
except Exception:  # pragma: no cover - optional import fallback
    hnswlib = None


@dataclass
class SearchIndex:
    courses: list[dict]
    embeddings: np.ndarray
    model_name: str
    hnsw_index: object | None = None

    def search_with_vector(self, query_vec: np.ndarray, top_k: int = 10) -> list[dict]:
        if query_vec.ndim != 1:
            raise ValueError("query_vec must be a 1D vector")
        if len(self.courses) == 0:
            return []
        top_k = max(1, min(top_k, len(self.courses)))
        results: list[dict] = []
        if self.hnsw_index is not None:
            labels, distances = self.hnsw_index.knn_query(query_vec.astype(np.float32), k=top_k)
            for idx, dist in zip(labels[0], distances[0]):
                item = dict(self.courses[int(idx)])
                item["score"] = float(1.0 - dist)
                results.append(item)
        else:
            scores = self.embeddings @ query_vec
            best_indices = np.argsort(scores)[::-1][:top_k]
            for idx in best_indices:
                item = dict(self.courses[int(idx)])
                item["score"] = float(scores[int(idx)])
                results.append(item)
        return results

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        query = query.strip()
        if not query:
            return []
        model = load_embedding_model(self.model_name)
        query_vec = model.encode([query], normalize_embeddings=True, convert_to_numpy=True)[0]
        return self.search_with_vector(query_vec=query_vec, top_k=top_k)


def _build_hnsw_index(
    embeddings: np.ndarray,
    ef_construction: int = 200,
    m: int = 16,
    ef_search: int = 64,
) -> object | None:
    if hnswlib is None or embeddings.size == 0:
        return None
    dim = int(embeddings.shape[1])
    index = hnswlib.Index(space="cosine", dim=dim)
    index.init_index(max_elements=int(embeddings.shape[0]), ef_construction=ef_construction, M=m)
    ids = np.arange(embeddings.shape[0], dtype=np.int32)
    index.add_items(embeddings, ids)
    index.set_ef(ef_search)
    return index


def build_index(
    raw_courses_path: str,
    output_index_path: str,
    model_name: str,
    ef_construction: int = 200,
    m: int = 16,
    ef_search: int = 64,
    show_progress: bool = True,
) -> dict:
    if show_progress:
        print(f"[index] loading courses from {raw_courses_path}")
    with open(raw_courses_path, "r", encoding="utf-8") as f:
        courses = json.load(f)
    if not isinstance(courses, list):
        raise ValueError("courses_raw.json must contain a JSON array")

    if show_progress:
        print(f"[index] loaded {len(courses)} courses")
        print(f"[index] loading embedding model: {model_name}")
    model = load_embedding_model(model_name)
    texts = [build_retrieval_text(course) for course in courses]
    batch_size = 256
    if show_progress:
        print("[index] encoding in batches...")
    if not texts:
        embeddings = np.empty((0, 0), dtype=np.float32)
    else:
        all_embeddings: list[np.ndarray] = []
        total = len(texts)
        total_batches = (total + batch_size - 1) // batch_size
        next_progress_mark = 10
        for batch_idx in range(total_batches):
            start = batch_idx * batch_size
            end = min(start + batch_size, total)
            batch_texts = texts[start:end]
            batch_embeddings = model.encode(
                batch_texts,
                normalize_embeddings=True,
                convert_to_numpy=True,
                show_progress_bar=False,
            ).astype(np.float32)
            all_embeddings.append(batch_embeddings)
            if show_progress:
                pct = ((batch_idx + 1) / total_batches) * 100
                while pct >= next_progress_mark:
                    print(f"[index] {next_progress_mark}%")
                    next_progress_mark += 10
        embeddings = np.vstack(all_embeddings)

    payload = {
        "model_name": model_name,
        "courses": courses,
        "embeddings": embeddings.tolist(),
        "hnsw": {
            "enabled": hnswlib is not None,
            "space": "cosine",
            "ef_construction": ef_construction,
            "m": m,
            "ef_search": ef_search,
        },
    }
    if show_progress:
        print(f"[index] writing index to {output_index_path}")
    with open(output_index_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)
    return {
        "count": len(courses),
        "output_index_path": output_index_path,
        "model_name": model_name,
        "hnsw_enabled": hnswlib is not None,
    }


def load_index(index_path: str) -> SearchIndex:
    with open(index_path, "r", encoding="utf-8") as f:
        payload = json.load(f)
    courses = payload["courses"]
    embeddings = np.asarray(payload["embeddings"], dtype=np.float32)
    hnsw_cfg = payload.get("hnsw", {})
    hnsw_index = _build_hnsw_index(
        embeddings=embeddings,
        ef_construction=int(hnsw_cfg.get("ef_construction", 200)),
        m=int(hnsw_cfg.get("m", 16)),
        ef_search=int(hnsw_cfg.get("ef_search", 64)),
    )
    return SearchIndex(courses=courses, embeddings=embeddings, model_name=payload["model_name"], hnsw_index=hnsw_index)

