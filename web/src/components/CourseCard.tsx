import type { CourseResult } from "../api";
import "./CourseCard.css";

type Props = {
  course: CourseResult;
};

export function CourseCard({ course }: Props) {
  const code = course.course_code ?? "—";
  const title = course.title ?? "Untitled";
  const scorePct = Math.round(course.score * 1000) / 10;

  return (
    <article className="course-card">
      <header className="course-card-header">
        <div className="course-card-code">{code}</div>
        <div className="course-card-score" title="Similarity score">
          {scorePct}%
        </div>
      </header>
      <h2 className="course-card-title">{title}</h2>
      <dl className="course-card-meta">
        {course.credits ? (
          <>
            <dt>Credits</dt>
            <dd>{course.credits}</dd>
          </>
        ) : null}
        {course.department ? (
          <>
            <dt>Department</dt>
            <dd>{course.department}</dd>
          </>
        ) : null}
        {course.terms_offered ? (
          <>
            <dt>Typically offered</dt>
            <dd>{course.terms_offered}</dd>
          </>
        ) : null}
      </dl>
      {course.description ? <p className="course-card-desc">{course.description}</p> : null}
      {course.prerequisites ? (
        <p className="course-card-prereq">
          <strong>Prerequisites:</strong> {course.prerequisites}
        </p>
      ) : null}
      {course.raw_url ? (
        <a className="course-card-link" href={course.raw_url} target="_blank" rel="noreferrer">
          View on bulletin →
        </a>
      ) : null}
    </article>
  );
}
