from __future__ import annotations

import argparse
from pathlib import Path

from course_search.config import load_settings
from course_search.scraper import scrape_courses, write_json


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape NYU bulletin courses into JSON.")
    parser.add_argument("--url", help="Override scrape URL. Defaults to DEFAULT_SCRAPE_URL from env.", default=None)
    parser.add_argument("--output", default="data/courses_raw.json", help="Output JSON path.")
    args = parser.parse_args()

    settings = load_settings()
    target_url = args.url or settings.default_scrape_url
    records = scrape_courses(url=target_url, settings=settings)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    write_json(records=records, output_path=str(output_path))
    print(f"Saved {len(records)} courses to {output_path}")


if __name__ == "__main__":
    main()

