from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class CourseRecord:
    course_code: str | None
    title: str | None
    credits: str | None
    description: str | None
    prerequisites: str | None
    department: str | None
    terms_offered: str | None
    raw_url: str | None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

