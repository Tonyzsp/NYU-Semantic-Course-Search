from __future__ import annotations

import json
import re
from typing import Iterable
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup
from bs4.element import Tag

from .config import Settings
from .schemas import CourseRecord

_WS_RE = re.compile(r"\s+")


def _norm(text: str | None) -> str | None:
    if text is None:
        return None
    cleaned = _WS_RE.sub(" ", text).strip()
    return cleaned or None


def _extract_code_and_title(raw_text: str | None) -> tuple[str | None, str | None]:
    text = _norm(raw_text)
    if not text:
        return None, None
    parts = [part.strip() for part in text.split(":", maxsplit=1)]
    if len(parts) == 2:
        return _norm(parts[0]), _norm(parts[1])
    return None, text


def _extract_courseblocks(soup: BeautifulSoup) -> Iterable[Tag]:
    for block in soup.select(".courseblock"):
        if isinstance(block, Tag):
            yield block


def parse_course_page(html: str, source_url: str) -> list[CourseRecord]:
    soup = BeautifulSoup(html, "html.parser")
    records: list[CourseRecord] = []
    page_title = _norm(soup.select_one(".page-title").get_text(" ", strip=True) if soup.select_one(".page-title") else None)

    for block in _extract_courseblocks(soup):
        title_node = block.select_one(".courseblocktitle, .detail-title")
        code_node = block.select_one(".detail-code")
        credits_node = block.select_one(".detail-hours_html")
        desc_node = block.select_one(".courseblockdesc")
        extra_node = block.select_one(".courseblockextra")
        offered_node = block.select_one(".detail-typically_offered")
        prereq_node = block.select_one(".detail-prerequisites")

        code_text = _norm(code_node.get_text(" ", strip=True) if code_node else None)
        title_text = _norm(title_node.get_text(" ", strip=True) if title_node else None)
        if code_text and title_text:
            course_code, title = code_text, title_text
        else:
            course_code, title = _extract_code_and_title(title_node.get_text(" ", strip=True) if title_node else None)
        credits = None
        credits_raw = _norm(credits_node.get_text(" ", strip=True) if credits_node else None)
        if credits_raw:
            credit_match = re.search(r"(\d+(\.\d+)?)\s*credit", credits_raw, flags=re.I)
            if credit_match:
                credits = credit_match.group(1)
        elif title_node:
            credit_match = re.search(r"(\d+(\.\d+)?)\s*credit", title_node.get_text(" ", strip=True), flags=re.I)
            if credit_match:
                credits = credit_match.group(1)

        description = _norm(desc_node.get_text(" ", strip=True) if desc_node else None) or _norm(
            extra_node.get_text(" ", strip=True) if extra_node else None
        )
        extra = _norm(extra_node.get_text(" ", strip=True) if extra_node else None)
        terms_offered = _norm(offered_node.get_text(" ", strip=True) if offered_node else None)
        if terms_offered:
            terms_offered = re.sub(r"^Typically offered\s*", "", terms_offered, flags=re.I)

        prerequisites = None
        if prereq_node:
            prereq_text = _norm(prereq_node.get_text(" ", strip=True))
            if prereq_text:
                prerequisites = _norm(re.sub(r"^Prerequisites?:\s*", "", prereq_text, flags=re.I))
        elif extra:
            pre_match = re.search(r"Prerequisite[s]?:\s*(.*?)(?:Corequisite[s]?:|$)", extra, flags=re.I)
            if pre_match:
                prerequisites = _norm(pre_match.group(1))

        records.append(
            CourseRecord(
                course_code=course_code,
                title=title,
                credits=credits,
                description=description,
                prerequisites=prerequisites,
                department=page_title,
                terms_offered=terms_offered,
                raw_url=source_url,
            )
        )
    return records


def _dedupe_records(records: list[CourseRecord]) -> list[CourseRecord]:
    unique: list[CourseRecord] = []
    seen_keys: set[tuple[str | None, str | None]] = set()
    for record in records:
        key = (_norm(record.course_code), _norm(record.title))
        if key in seen_keys:
            continue
        seen_keys.add(key)
        unique.append(record)
    return unique


def fetch_html(url: str, settings: Settings) -> str:
    with httpx.Client(timeout=settings.request_timeout_seconds, follow_redirects=True) as client:
        response = client.get(url)
        response.raise_for_status()
        return response.text


def scrape_courses(url: str, settings: Settings) -> list[CourseRecord]:
    html = fetch_html(url=url, settings=settings)
    records = parse_course_page(html=html, source_url=url)
    if records:
        return records

    soup = BeautifulSoup(html, "html.parser")
    detail_links = []
    for link in soup.select("a[href]"):
        href = link.get("href")
        if not href:
            continue
        absolute = urljoin(url, href)
        if "/courses/" in absolute and absolute.rstrip("/") != url.rstrip("/"):
            detail_links.append(absolute)

    unique_links = list(dict.fromkeys(detail_links))
    all_records: list[CourseRecord] = []
    total = len(unique_links)
    for index, detail_url in enumerate(unique_links, start=1):
        if index == 1 or index % 25 == 0 or index == total:
            print(f"[scrape] fetching {index}/{total}: {detail_url}")
        detail_html = fetch_html(url=detail_url, settings=settings)
        all_records.extend(parse_course_page(html=detail_html, source_url=detail_url))
    return _dedupe_records(all_records)


def write_json(records: list[CourseRecord], output_path: str) -> None:
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump([r.to_dict() for r in records], f, ensure_ascii=False, indent=2)

