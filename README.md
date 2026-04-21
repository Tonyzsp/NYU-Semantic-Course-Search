# NYU Semantic Course Search

Semantic search over NYU bulletin course data: natural-language queries return similar courses by embedding similarity, not only keyword overlap.

**Note on URLs and HTML:** NYU refreshes sites and degree requirements over time. Bulletin URLs, page structure, and field labels can change from year to year. If scraping returns empty or wrong fields, update `DEFAULT_SCRAPE_URL` (or pass `--url`) to a current bulletin path, and adjust selectors in `src/course_search/scraper.py` if the HTML layout changed.

**Do not commit large generated JSON:** `data/courses_raw.json` and especially `data/course_index.json` can be very large (the index often exceeds **GitHub’s 100MB per-file limit**). Keep them local only: they are listed in `.gitignore`. Clone the repo, then run the scrape and `build_index.py` steps below to recreate them. Never `git add` those files for push.

## Embeddings and vector search (HNSW)

- **Embedding model (default):** `sentence-transformers/all-MiniLM-L6-v2` (loaded via [sentence-transformers](https://www.sbert.net/)). It produces **384-dimensional** vectors. Queries and course texts must use the **same** model: the model name is stored in `data/course_index.json`, and the API reloads that model for search.
- **What gets embedded:** each course is turned into one retrieval string from course code, title, description, prerequisites, department, and terms offered (see `src/course_search/embedding.py`).
- **Changing the model:** pass `--model` to `scripts/build_index.py`, then rebuild the index. Example:
  `python scripts/build_index.py --input data/courses_raw.json --output data/course_index.json --model sentence-transformers/all-MiniLM-L6-v2`  
  You must **rebuild the index** after any model change; do not mix an old index with a different model at query time.
- **HNSW (approximate nearest neighbors):** after loading vectors from the index file, the API builds an **[HNSW](https://github.com/nmslib/hnswlib)** graph index (`hnswlib`, **cosine** space) for faster top-`k` search than scanning every course. Default graph settings (tunable in `build_index.py`): `M=16`, `ef_construction=200`, `ef_search=64`.
- **Fallback:** if `hnswlib` is not available, search falls back to a full **dot product** over all embeddings (same cosine similarity when vectors are L2-normalized, as in this pipeline). Slower for very large catalogs.

---

## Setup once

From the repository root:

```powershell
cd <path-to-repo>
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Node.js is only needed for the web UI (`web/`).

---

## Full pipeline (what to run, in order)

### 1. Configure the scrape source (optional)

Copy the example env file and edit the URL if you do not want the default root catalog:

```powershell
Copy-Item .env.example .env
```

In `.env`, set `DEFAULT_SCRAPE_URL` to a **current** bulletin listing you care about, for example:

- `https://bulletins.nyu.edu/courses/` — top-level courses index (default in code if unset)
- `https://bulletins.nyu.edu/courses/csci_ga/` — one subject area (example)

You can skip `.env` and pass the URL on the command line instead (see step 2).

### 2. Scrape courses → `data/courses_raw.json`

Always set `PYTHONPATH` so Python can import `course_search`:

```powershell
$env:PYTHONPATH="src"
python scripts/run_scrape.py
```

This writes **`data/courses_raw.json`** (all arguments optional; uses `DEFAULT_SCRAPE_URL` from `.env` when present).

**Scrape one page only** (useful when testing a specific subject after a bulletin change):

```powershell
$env:PYTHONPATH="src"
python scripts/run_scrape.py --url "https://bulletins.nyu.edu/courses/ds_ua/" --output "data/courses_raw.json"
```

After any successful scrape, inspect the JSON to confirm codes, titles, and descriptions look right.

### 3. Build the search index → `data/course_index.json`

Embeddings are computed from each course’s text; the index file contains vectors plus course records for serving search.

```powershell
$env:PYTHONPATH="src"
python scripts/build_index.py --input "data/courses_raw.json" --output "data/course_index.json"
```

- Progress prints at **10% steps** during encoding. Use `--no-progress` for quiet runs.  
  Embedding model and HNSW behavior are described in **Embeddings and vector search (HNSW)** above.

**You must rebuild the index** whenever `courses_raw.json` changes, or search will use stale data.

### 4. Run the API

```powershell
$env:PYTHONPATH="src"
$env:INDEX_PATH="data/course_index.json"
uvicorn course_search.api:app --reload --host 127.0.0.1 --port 8000
```

- Health: `GET http://127.0.0.1:8000/health`
- Search: `POST http://127.0.0.1:8000/search` with JSON body `{"query":"your text","top_k":10}`

Example (PowerShell):

```powershell
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/search" -ContentType "application/json" -Body '{"query":"machine learning ethics","top_k":5}'
```

### 5. Run the web UI (optional)

Second terminal, from repo root:

```powershell
cd web
npm install
npm run dev
```

Open **`http://localhost:5173`**. The browser calls **`http://127.0.0.1:8000`** unless you set `VITE_API_URL` (copy `web/.env.example` to `web/.env`).

Keep the API running while you use the UI.

---

## Tests

```powershell
$env:PYTHONPATH="src"
pytest -q
```
