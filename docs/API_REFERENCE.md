# API Reference

## 1. Spring Boot API Gateway (`http://localhost:8080`)

### `GET /api/auth/user`
Returns the currently authenticated Google OAuth2 user profile (`{ email, name, picture }`) or `401 Unauthorized`.

### `GET /api/test/showcode`
Returns all `TestEntity` code review records belonging to the authenticated user.

### `POST /api/test/save`
Submits pasted code for RAG indexing and multi-agent review.
* **Request Body (`application/json`):**
  ```json
  {
    "id": "ANALYSIS_1733000000",
    "code": "String q = \"SELECT * FROM users WHERE id=\" + id;",
    "AdditionalInformation": "fileName: Main.java; agents: Bug Detection, Security Agent"
  }
  ```
* **Response (`200 OK`):**
  ```json
  {
    "code": "...",
    "backend": "nvidia-nim",
    "highlights": [{ "line": 1, "severity": "critical" }],
    "issues": [
      {
        "id": "issue-1",
        "agent": "Security Agent",
        "severity": "critical",
        "line": 1,
        "title": "SQL Injection Vulnerability",
        "description": "...",
        "oldCode": "...",
        "newCode": "..."
      }
    ],
    "metrics": { "security": 1, "bugs": 0, "quality": 0, "improvements": 0 },
    "ragSources": [
      {
        "source": "OWASP-A03-SQLi.md",
        "sourceType": "owasp_rule",
        "score": 0.3814,
        "content": "..."
      }
    ]
  }
  ```

### `POST /api/test/upload`
Accepts a `multipart/form-data` upload (`file`) for `.java`/`.py`/`.js`/`.ts`, `.pdf`, or `.png`/`.jpg` screenshots. Returns the same review JSON plus `fileName` and `sourceType`.

### `POST /api/test/query`
Proxies context-aware follow-up questions to the Python RAG Q&A engine.
* **Request Body:**
  ```json
  {
    "question": "How do I fix the issues in this code?",
    "top_k": 3,
    "code": "...",
    "issues": []
  }
  ```
* **Response:** `{ "status": "Success", "query": "...", "answer": "...", "backend": "nvidia-nim", "matches": [...] }`

---

## 2. Python FastAPI RAG Engine (`http://localhost:8000`)

| Endpoint | Method | Content-Type | Description |
| :--- | :--- | :--- | :--- |
| `/api/ingest` | `POST` | `application/json` | Indexes `ReceiverData` into `LocalVectorStore` and runs 3-tier code review |
| `/api/ingest-file` | `POST` | `multipart/form-data` | Extracts text from Code/PDF/Image, indexes chunks, and runs 3-tier code review |
| `/api/query` | `POST` | `application/json` | Performs cosine similarity search and generates grounded Q&A via NVIDIA NIM / Ollama |
| `/docs` | `GET` | `text/html` | Interactive Swagger UI generated automatically by FastAPI |
