import type { CourseResult } from "../api";
import { CourseCard } from "./CourseCard";
import "./ResultsList.css";

type Props = {
  results: CourseResult[];
  query: string;
};

export function ResultsList({ results, query }: Props) {
  if (results.length === 0) {
    return (
      <div className="results-empty">
        <p>No results yet. Try a natural language query above.</p>
        <p className="results-empty-hint">
          Example: “introductory data science with ethics” or “algorithms and graphs”.
        </p>
      </div>
    );
  }

  return (
    <section className="results-list" aria-label={`Results for ${query}`}>
      <h2 className="results-list-heading">
        {results.length} result{results.length === 1 ? "" : "s"} for “{query}”
      </h2>
      <ul className="results-list-grid">
        {results.map((course, i) => (
          <li key={`${course.course_code ?? "x"}-${course.title ?? i}-${i}`}>
            <CourseCard course={course} />
          </li>
        ))}
      </ul>
    </section>
  );
}
