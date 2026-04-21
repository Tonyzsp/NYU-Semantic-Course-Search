const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

export type CourseResult = {
  course_code: string | null;
  title: string | null;
  credits: string | null;
  description: string | null;
  prerequisites: string | null;
  department: string | null;
  terms_offered: string | null;
  raw_url: string | null;
  score: number;
};

export type SearchResponse = {
  query: string;
  results: CourseResult[];
};

export async function searchCourses(query: string, topK: number): Promise<SearchResponse> {
  const res = await fetch(`${API_URL}/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, top_k: topK }),
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Search failed (${res.status})`);
  }
  return res.json() as Promise<SearchResponse>;
}
