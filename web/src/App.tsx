import { useCallback, useState } from "react";
import { searchCourses } from "./api";
import { SearchBar } from "./components/SearchBar";
import { ResultsList } from "./components/ResultsList";
import "./App.css";
import type { CourseResult } from "./api";

export default function App() {
  const [query, setQuery] = useState("");
  const [submittedQuery, setSubmittedQuery] = useState("");
  const [topK, setTopK] = useState(10);
  const [results, setResults] = useState<CourseResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const runSearch = useCallback(async () => {
    const q = query.trim();
    if (!q) return;
    setLoading(true);
    setError(null);
    try {
      const data = await searchCourses(q, topK);
      setSubmittedQuery(data.query);
      setResults(data.results);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Search failed");
      setResults([]);
    } finally {
      setLoading(false);
    }
  }, [query, topK]);

  return (
    <div className="app">
      <header className="app-header">
        <div className="app-header-inner">
          <h1 className="app-brand">NYU Semantic Course Search</h1>
          <p className="app-tagline">
            Find courses by meaning — not only exact keywords. Built for exploration of the NYU catalog.
          </p>
        </div>
      </header>

      <main className="app-main">
        <SearchBar
          value={query}
          onChange={setQuery}
          onSubmit={runSearch}
          disabled={loading}
          topK={topK}
          onTopKChange={setTopK}
        />

        {error ? (
          <div className="app-error" role="alert">
            <strong>Could not search.</strong> {error}
            <p className="app-error-hint">
              Is the API running? Try: <code>uvicorn course_search.api:app --reload</code> with{" "}
              <code>INDEX_PATH</code> set.
            </p>
          </div>
        ) : null}

        <ResultsList results={results} query={submittedQuery || query.trim() || "your query"} />
      </main>

      <footer className="app-footer">
        Semantic search over scraped bulletin data — not an official NYU site.
      </footer>
    </div>
  );
}
