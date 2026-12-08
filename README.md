# CodeLens AI

**Ask questions about any public GitHub repository and get answers grounded in its actual code.**

CodeLens AI clones a repository, splits its Python source into function- and class-level chunks using the AST, indexes them, and answers natural-language questions with a hybrid retrieval pipeline (dense vectors + BM25, fused with Reciprocal Rank Fusion, then reranked by a cross-encoder) feeding an LLM.

> **Status:** working prototype for local use. Structural parsing currently supports Python files only. See [Limitations](#limitations).

<!-- TODO: add a screenshot or short demo GIF here, e.g.
![CodeLens AI demo](docs/demo.gif)
-->

## Why this exists

Understanding an unfamiliar repository means jumping between files and tracing calls by hand. Text search finds matching strings but not the surrounding context. CodeLens AI retrieves the relevant code and explains it, so you can ask "how does the Session class handle requests?" instead of grepping.

## How it works

```mermaid
flowchart TD
    A["GitHub repo URL"] --> B["Clone (GitPython)"]
    B --> C["Discover and filter files"]
    C --> D["Parse with Python AST"]
    D --> E["Chunk by function / class"]
    E --> F["Embed (all-MiniLM-L6-v2)"]
    F --> G[("Qdrant vector store")]
    E --> H["BM25 index (in memory)"]
    Q["User question"] --> I["Dense retrieval"]
    Q --> J["BM25 retrieval"]
    G --> I
    H --> J
    I --> K["Reciprocal Rank Fusion"]
    J --> K
    K --> L["Cross-encoder reranking"]
    L --> M["Groq LLM"]
    M --> N["Grounded answer"]
```

## Design decisions

- **AST-based chunking.** Code is split by function and class definitions (with line numbers and imports captured) rather than fixed-size text windows, so each chunk is a meaningful unit of code.
- **Hybrid retrieval.** Dense retrieval finds conceptually related code even when the wording differs. BM25 finds exact identifiers and keywords, and identifier tokenization handles `snake_case` and `camelCase` names. Each covers the other's weak spot.
- **Reciprocal Rank Fusion.** The two retrievers produce scores on different scales, so their *rankings* are merged instead:

  $$RRF(d) = \sum_{r \in R} \frac{1}{k + rank_r(d)}$$

  where $d$ is a chunk, $R$ is the set of result lists, $rank_r(d)$ is the chunk's rank in list $r$, and $k$ is a smoothing constant.
- **Cross-encoder reranking.** A cross-encoder scores each (query, chunk) pair jointly, which is more precise than comparing embeddings. It is applied only to the fused candidate set, and its top results are passed to the LLM.

## Tech stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Code parsing | Python `ast` module |
| Embeddings | Sentence Transformers (`all-MiniLM-L6-v2`) |
| Vector database | Qdrant (persistent, local) |
| Lexical retrieval | BM25 |
| Fusion / reranking | Reciprocal Rank Fusion, Cross-Encoder |
| LLM | Groq API |
| Repo ingestion | GitPython |

## Quick start

**Prerequisites:** Python 3.10+, Node.js and npm, Git, a [Groq API key](https://console.groq.com/).

```bash
git clone https://github.com/Akshat-Rathor/CodeLens-AI.git
cd CodeLens-AI
```

**Backend**

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create `backend/.env` (never commit this file):

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

```bash
python -m uvicorn app.main:app --reload
```

API runs at `http://127.0.0.1:8000`, with interactive docs at `/docs`.

**Frontend** (in a second terminal)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`, paste a public GitHub repo URL, wait for indexing, then ask questions.

## API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| POST | `/repository/analyze` | Clone, parse, chunk, embed and index a repository |
| POST | `/repository/ask` | Ask a question about an indexed repository |

```jsonc
// POST /repository/analyze
{ "repo_url": "https://github.com/psf/requests" }

// POST /repository/ask
{
  "repo_url": "https://github.com/psf/requests",
  "query": "How does the Session class handle HTTP requests?"
}
```

## Example questions

- What is the purpose of the `Session` class?
- Explain the relationship between `Session` and `HTTPAdapter`.
- How are HTTP requests prepared before they are sent?
- How does this repository handle connection errors and timeouts?
- Which functions are responsible for redirect handling?

<!-- TODO: add one real example answer from your own run (question + answer + sources) -->

## Limitations

This is a prototype. Known gaps:

- AST parsing and indexing work for Python files only. File discovery recognizes other extensions, but they are not yet parsed.
- The BM25 index lives in memory and must be rebuilt after a backend restart.
- Re-indexing a repository and cleaning up stale vectors need improvement.
- Exact symbol lookup ("where is `HTTPAdapter.send` defined?") and precise file/line references are not reliable yet.
- Designed for local development and testing, not production deployment.

## Roadmap

- Dedicated exact symbol lookup for classes, methods and functions
- File- and line-level citations in answers
- Support for more programming languages
- Persistent lexical index
- Incremental indexing and update detection
- Call-graph and dependency analysis
- Deployment and production hardening

<details>
<summary>Project structure</summary>

```text
CodeLens-AI/
├── backend/
│   ├── app/
│   │   ├── code_intelligence/   # parser.py (AST analysis)
│   │   ├── ingestion/           # github.py, file_filter.py, chunker.py
│   │   ├── retrieval/           # embeddings, vector_store, bm25, hybrid, reranker
│   │   ├── llm/                 # generator.py (Groq)
│   │   ├── main.py              # FastAPI app
│   │   └── pipeline.py          # end-to-end orchestration
│   └── requirements.txt
├── frontend/
│   ├── src/                     # React + TypeScript UI
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

</details>

## Author

Built by [Akshat Rathor](https://github.com/Akshat-Rathor), B.Tech Computer Science.
