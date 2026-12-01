# System Architecture & Design

This document describes the 3-tier full-stack architecture of the **AI-Powered Code Review & Bug Detection System**.

---

## 1. High-Level Component Architecture

| Service | Port | Tech Stack | Responsibility |
| :--- | :--- | :--- | :--- |
| **Frontend** | `5173` | React 18, TypeScript, Vite, Tailwind, shadcn/ui | Code editor, drag-and-drop upload (Code/PDF/Screenshot), diff viewer, RAG Sources panel, Q&A chat, Dashboard & History |
| **API Gateway** | `8080` | Java 17+, Spring Boot 4.x, Spring Security, JPA | Google OAuth2 authentication, user-isolated persistence, multipart & JSON proxying to FastAPI |
| **Database** | Embedded / `5432` | H2 (default) / PostgreSQL | Stores `TestEntity` review logs, raw code, and JSON analysis results per user |
| **AI & RAG Engine** | `8000` | Python 3.13, FastAPI, LangChain, NumPy, `pypdf` | Multimodal extraction, local vector store (`vector_store.json`), NVIDIA NIM / Ollama / Static inference |

---

## 2. Request Sequences

### A. Multimodal File Upload & Review Flow (`/api/test/upload`)
1. User drops a `.pdf`, `.png/.jpg` screenshot, or code file in `CodeAnalysisPage.tsx`.
2. React sends `multipart/form-data` (`file`) with session credentials to `POST http://localhost:8080/api/test/upload`.
3. `TestController.uploadAndAnalyze()` extracts the authenticated user's email (or `"anonymous"`).
4. `TestService.processAndSaveFile()` wraps the file bytes in a `ByteArrayResource` and forwards it to `POST http://localhost:8000/api/ingest-file`.
5. `Spring_Python.py` extracts text (`pypdf` / NVIDIA Vision / UTF-8), runs local RAG retrieval + indexing, calls the 3-tier LLM pipeline, and returns `{ code, highlights, issues, metrics, ragSources, backend, fileName }`.
6. `TestService` saves the `TestEntity` record to H2/PostgreSQL and returns the JSON to React.

### B. Context-Aware RAG Q&A Flow (`/api/test/query`)
1. User types a follow-up question in the **Ask AI** panel.
2. React sends `{ question, top_k: 3, code: result.code, issues: result.issues }` to `POST http://localhost:8080/api/test/query`.
3. Spring Boot forwards the payload to `POST http://localhost:8000/api/query`.
4. Python embeds `question + code[:300]`, retrieves the top-3 matching rules from `LocalVectorStore`, and sends `Current Code + Detected Issues + Supporting Context` to NVIDIA NIM (`NVIDIA_QUESTION_MODEL`).

---

## 3. Database Schema (`TestEntity`)

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | `INT` (PK, Auto-Increment) | Primary database ID |
| `provided_id` | `VARCHAR` | Client/upload identifier (`ANALYSIS_*` or `UPLOAD_*`) |
| `user_email` | `VARCHAR` | Authenticated user's email for history isolation |
| `code_language` | `VARCHAR` | Optional language tag |
| `code` | `TEXT` | Raw source code or uploaded filename marker |
| `additional_information` | `TEXT` | Metadata (filename, enabled agents) |
| `processed_text` | `TEXT` | Formatted document text used for embedding |
| `analysis_result` | `TEXT` | Full JSON response from the AI & RAG engine |

### Switching Between H2 and PostgreSQL
* **H2 (Default):** Active out-of-the-box in `SpringBackend/src/main/resources/application.properties` (`jdbc:h2:mem:code_backend`). Web console available at `http://localhost:8080/h2-console`.
* **PostgreSQL:** Comment out the H2 properties and uncomment the PostgreSQL block in `application.properties`. `DatabaseInitializer.java` automatically detects PostgreSQL and ensures `TEXT` column types.
