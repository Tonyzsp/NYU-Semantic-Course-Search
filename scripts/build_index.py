from __future__ import annotations

import argparse
from pathlib import Path

from course_search.embedding import DEFAULT_MODEL_NAME
from course_search.search_index import build_index


def main() -> None:
    parser = argparse.ArgumentParser(description="Build semantic embedding index from courses JSON.")
    parser.add_argument("--input", default="data/courses_raw.json", help="Input raw courses JSON path.")
    parser.add_argument("--output", default="data/course_index.json", help="Output index JSON path.")
    parser.add_argument("--model", default=DEFAULT_MODEL_NAME, help="Hugging Face/SBERT model name.")
    parser.add_argument("--ef-construction", type=int, default=200, help="HNSW ef_construction.")
    parser.add_argument("--m", type=int, default=16, help="HNSW M parameter.")
    parser.add_argument("--ef-search", type=int, default=64, help="HNSW ef_search.")
    parser.add_argument("--no-progress", action="store_true", help="Disable index build progress output.")
    args = parser.parse_args()

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    stats = build_index(
        raw_courses_path=args.input,
        output_index_path=args.output,
        model_name=args.model,
        ef_construction=args.ef_construction,
        m=args.m,
        ef_search=args.ef_search,
        show_progress=not args.no_progress,
    )
    print(
        f"Indexed {stats['count']} courses with {stats['model_name']} "
        f"(hnsw={stats['hnsw_enabled']}) -> {stats['output_index_path']}"
    )


if __name__ == "__main__":
    main()

