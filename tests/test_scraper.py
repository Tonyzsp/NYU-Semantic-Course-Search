from pathlib import Path

from course_search.scraper import _dedupe_records, parse_course_page
from course_search.schemas import CourseRecord


def test_parse_course_page_extracts_required_fields() -> None:
    fixture_path = Path(__file__).parent / "fixtures" / "sample_courses_page.html"
    html = fixture_path.read_text(encoding="utf-8")

    records = parse_course_page(html=html, source_url="https://bulletins.nyu.edu/courses/test")
    assert len(records) == 2

    first = records[0]
    assert first.course_code == "CS-UY 1014"
    assert first.title == "Introduction to Programming (4 credits)"
    assert first.credits == "4"
    assert "Python" in (first.description or "")
    assert first.prerequisites == "None."
    assert first.raw_url == "https://bulletins.nyu.edu/courses/test"


def test_dedupe_records_keeps_first_unique_course() -> None:
    records = [
        CourseRecord("CS-UY 1014", "Intro to Programming", "4", None, None, None, None, "u1"),
        CourseRecord("CS-UY 1014", "Intro to Programming", "4", None, None, None, None, "u2"),
        CourseRecord("DS-UY 2001", "Data Science", "3", None, None, None, None, "u3"),
    ]
    deduped = _dedupe_records(records)
    assert len(deduped) == 2
    assert deduped[0].raw_url == "u1"


def test_parse_course_page_supports_new_bulletin_dom() -> None:
    html = """
    <main id="contentarea">
      <header><h1 class="page-title">Computer Science (CSCI-GA)</h1></header>
      <div class="courseblock">
        <span class="detail-code"><strong>CSCI-GA 1133</strong></span>
        <span class="detail-title"><strong>PAC I</strong></span>
        <span class="detail-hours_html"><strong>(4 Credits)</strong></span>
        <span class="detail-typically_offered"><i>Typically offered Fall</i></span>
        <div class="courseblockextra">An accelerated introduction to computer science.</div>
      </div>
    </main>
    """
    records = parse_course_page(html=html, source_url="https://bulletins.nyu.edu/courses/csci-ga/")
    assert len(records) == 1
    first = records[0]
    assert first.course_code == "CSCI-GA 1133"
    assert first.title == "PAC I"
    assert first.credits == "4"
    assert first.terms_offered == "Fall"
    assert first.department == "Computer Science (CSCI-GA)"
    assert "accelerated introduction" in (first.description or "")


def test_parse_course_page_extracts_detail_prerequisites() -> None:
    html = """
    <div class="courseblock">
      <span class="detail-code"><strong>CSCI-GA 2437</strong></span>
      <span class="detail-title"><strong>Big Data Application Development</strong></span>
      <span class="detail-hours_html"><strong>(3 Credits)</strong></span>
      <div class="courseblockextra">Spark and Hadoop ecosystem.</div>
      <span class="detail-prerequisites">
        <span class="label"><strong>Prerequisites: </strong></span>
        <a>CSCI-GA 2436</a>.
      </span>
    </div>
    """
    records = parse_course_page(html=html, source_url="https://bulletins.nyu.edu/courses/csci-ga/")
    assert len(records) == 1
    assert records[0].prerequisites == "CSCI-GA 2436 ."

