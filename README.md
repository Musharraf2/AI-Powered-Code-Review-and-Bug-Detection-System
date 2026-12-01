<!-- Animated Hero Banner -->
<div align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:10b981,50:059669,100:047857&height=200&section=header&text=AI%20Code%20Reviewer&fontSize=46&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Multimodal%20RAG%20%E2%80%A2%20Multi-Agent%20Bug%20Detection%20%E2%80%A2%20NVIDIA%20NIM&descAlignY=60&descSize=16" width="100%" />
</div>

<!-- Animated Typing Tagline -->
<div align="center">
  <a href="https://github.com/Musharraf2/AI-Powered-Code-Review-and-Bug-Detection-System">
    <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=20&duration=3000&pause=1000&color=10B981&center=true&vCenter=true&width=720&lines=Multimodal+RAG%3A+Code+Files+%2B+PDFs+%2B+Screenshots;3-Tier+AI%3A+NVIDIA+NIM+%E2%86%92+Ollama+%E2%86%92+Static+Analyzer;Local+512-dim+Vector+Store+%2B+OWASP+Knowledge+Base;Spring+Boot+4+%2B+FastAPI+%2B+React+%2B+TypeScript" alt="Typing SVG" />
  </a>
</div>

<br/>

<!-- Repo & Tech Badges -->
<div align="center">

[![GitHub Repo](https://img.shields.io/badge/GitHub-Musharraf2-181717?style=for-the-badge&logo=github)](https://github.com/Musharraf2/AI-Powered-Code-Review-and-Bug-Detection-System)
[![GitHub stars](https://img.shields.io/github/stars/Musharraf2/AI-Powered-Code-Review-and-Bug-Detection-System?style=for-the-badge&color=10b981)](https://github.com/Musharraf2/AI-Powered-Code-Review-and-Bug-Detection-System/stargazers)
[![GitHub last commit](https://img.shields.io/github/last-commit/Musharraf2/AI-Powered-Code-Review-and-Bug-Detection-System?style=for-the-badge&color=059669)](https://github.com/Musharraf2/AI-Powered-Code-Review-and-Bug-Detection-System/commits/main)

<br/>

<!-- Visual Tech Stack Icons -->
<a href="https://skillicons.dev">
  <img src="https://skillicons.dev/icons?i=java,spring,python,fastapi,react,ts,vite,tailwind,postgres&perline=9" />
</a>

<br/><br/>

[Overview](#-overview) • [How RAG Works](#-how-the-rag-pipeline-works) • [Architecture](#-system-architecture) • [Docs](#-project-documentation) • [Quick Start](#-quick-start)

</div>

---

## Project Documentation

Detailed technical documentation is available in the [`docs/`](docs/) directory:

| Document | Contents |
| :--- | :--- |
| [**RAG Pipeline Guide**](docs/RAG_PIPELINE.md) | Multimodal extraction (`pypdf` / Vision OCR), `RecursiveCharacterTextSplitter`, 512-dim NumPy embeddings, OWASP KB, and 3-tier fallback |
| [**System Architecture**](docs/ARCHITECTURE.md) | Component breakdown, request sequences, `TestEntity` database schema, and H2 $\leftrightarrow$ PostgreSQL switching |
| [**API Reference**](docs/API_REFERENCE.md) | Full request/response JSON schemas for Spring Boot (`8080`) and FastAPI (`8000`) |

---

## Overview

An end-to-end, full-stack developer assistant that combines **Multimodal Retrieval-Augmented Generation (RAG)** with **multi-agent AI code analysis**. Drop in raw source files, **PDF documents**, or **IDE screenshots** to detect security vulnerabilities, logical bugs, and code quality issues—complete with **line-level highlights**, **one-click code fixes**, **RAG source citations**, and **context-aware follow-up Q&A**.

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>Multimodal Ingestion</h3>
      <ul>
        <li><b>Code Files &amp; Snippets:</b> <code>.java</code>, <code>.py</code>, <code>.js</code>, <code>.ts</code>, <code>.cpp</code>, <code>.go</code></li>
        <li><b>PDF Documents:</b> Page-by-page extraction via <code>pypdf</code></li>
        <li><b>IDE Screenshots:</b> Vision OCR via NVIDIA NIM Vision</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>Hybrid Local RAG</h3>
      <ul>
        <li><b>Local Vector Store:</b> 512-dim NumPy cosine-similarity engine (<code>&lt;1ms</code>)</li>
        <li><b>OWASP Knowledge Base:</b> Pre-seeded security &amp; clean-code rules</li>
        <li><b>RAG Transparency:</b> Shows exact retrieved chunks &amp; scores in UI</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>3-Tier Resilient AI</h3>
      <ul>
        <li><b>Tier 1 (Primary):</b> NVIDIA NIM (<code>nemotron-3.5-bolt-e4b</code>)</li>
        <li><b>Tier 2 (Fallback):</b> Local Ollama (<code>qwen2.5-coder:7b</code>)</li>
        <li><b>Tier 3 (Always-On):</b> Built-in Static Rule Analyzer</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3>Context-Aware Q&amp;A &amp; Auth</h3>
      <ul>
        <li><b>Interactive Chat:</b> Grounded in current code, issues, and vector store rules</li>
        <li><b>Google OAuth2:</b> Spring Security + env-var secret injection</li>
        <li><b>Dual DB:</b> Embedded H2 (instant) + PostgreSQL (production)</li>
      </ul>
    </td>
  </tr>
</table>

---

## How the RAG Pipeline Works

Instead of sending raw code to an LLM in isolation, this project implements a **5-stage Hybrid RAG pipeline** (local vector indexing & retrieval + cloud GPU reasoning):

```mermaid
flowchart LR
    A["1. Multimodal Input<br/>(Code / PDF / Screenshot)"] --> B["2. Text Extraction<br/>(UTF-8 / pypdf / Vision OCR)"]
    B --> C["3. Chunking<br/>(RecursiveCharacterTextSplitter<br/>1000 chars, 100 overlap)"]
    C --> D["4. Local Embedding<br/>(512-dim L2-Normalized<br/>Feature Hashing + 3-grams)"]
    D --> E[("5. LocalVectorStore<br/>vector_store.json<br/>+ 6 OWASP Rules")]
    E -->|"Cosine Similarity (Top-K=3)"| F["6. Augmented Prompt<br/>(Retrieved Rules + Line-Numbered Code)"]
    F --> G["7. 3-Tier LLM<br/>NVIDIA NIM → Ollama → Static"]
```

### Stage-by-Stage Breakdown

1. **Multimodal Extraction (`Spring_Python.py`)**
   * **Code Files / Pasted Text:** Decoded directly as UTF-8.
   * **PDF Documents:** Parsed page-by-page with `pypdf.PdfReader`, tagging each page (`// --- Page N ---`).
   * **IDE Screenshots (`.png`, `.jpg`, `.webp`):** Base64-encoded and sent to **NVIDIA NIM Vision** (`meta/llama-3.2-11b-vision-instruct`) to extract clean, indented source code.
2. **Document Chunking (`LangChain`)**
   * `RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)` splits documents into `Document` chunks with metadata (`filename`, `source_type`, `provided_id`, `raw_code`).
3. **Local 512-Dim Embeddings (`embed_text_local`)**
   * Converts text/code into an **L2-normalized 512-dimensional vector** using MD5 signed feature hashing over **word unigrams**, **word bigrams**, and **3-character subwords** (ideal for matching code identifiers like `PreparedStatement` or `System.out.println`).
   * Both **indexing** and **querying** use the exact same embedding function so vectors live in the same mathematical space.
4. **Pre-Seeded OWASP Knowledge Base & Cosine Retrieval (`LocalVectorStore`)**
   * Persisted to `LangChain RAG/vector_store.json`. On first boot, it seeds 6 reference rules:
     * `OWASP-A03-SQLi.md` (Parameterized queries vs string concatenation)
     * `OWASP-A07-Secrets.md` (Environment variables vs hardcoded credentials)
     * `Bug-NullSafety.md` (Null & bounds checking)
     * `Quality-Resources.md` (Deterministic resource closing / try-with-resources)
     * `Quality-Logging.md` (Structured loggers vs `System.out.println` / `print()`)
     * `OWASP-A03-XSS.md` (Input sanitization & command injection prevention)
   * Retrieval computes exact **Cosine Similarity** (`mat @ q_vec` in NumPy) to fetch the **top-$k$ (`k=3`)** most relevant rules/chunks and their similarity scores.
5. **Augmented Generation & Context-Aware Q&A**
   * **Code Review (`/api/ingest` & `/api/ingest-file`):** Injects retrieved RAG rules + 1-based line-numbered code into the prompt, returning structured JSON (`highlights`, `issues`, `metrics`, `ragSources`, `backend`).
   * **Follow-up Q&A (`/api/query`):** Combines `Current Code + Detected Issues + Top-K Retrieved RAG Context` so answers directly reference your active code without mixing in unrelated past files.

---

## System Architecture

```mermaid
flowchart TD
    UI["React + Vite Frontend<br/>localhost:5173"] -->|"REST + OAuth2 Session"| GW["Spring Boot API Gateway<br/>localhost:8080"]
    GW -->|"JPA / Hibernate"| DB[("H2 / PostgreSQL")]
    GW -->|"JSON & Multipart Files"| PY["FastAPI RAG Engine<br/>localhost:8000"]
    PY -->|"512-dim Cosine Search"| VS[("Local NumPy Vector Store<br/>+ OWASP Knowledge Base")]
    PY -->|"Primary Inference & Vision OCR"| NIM["NVIDIA NIM Cloud GPU<br/>nemotron-3.5-bolt-e4b"]
    PY -.->|"Fallback 1 (Offline)"| OLL["Local Ollama<br/>qwen2.5-coder:7b"]
    PY -.->|"Fallback 2 (Always-On)"| STAT["Static Rule Analyzer"]
```

---

## Project Structure

```text
AI-Powered Code Review and Bug Detection System/
├── Frontend/                                  # React 18 + TypeScript + Vite + Tailwind + shadcn/ui
│   ├── src/app/components/
│   │   ├── CodeAnalysisPage.tsx               # Drag-and-drop upload, code viewer, RAG Sources, Q&A chat
│   │   ├── DashboardPage.tsx                  # User metrics & recent activity
│   │   ├── HistoryPage.tsx                    # Past code review logs & scores
│   │   └── LoginPage.tsx                      # Google OAuth2 sign-in screen
│   └── package.json
├── SpringBackend/                             # Spring Boot 4.x API Gateway & Security
│   ├── src/main/java/com/codeReviewer/
│   │   ├── AI.java                            # Spring Boot entry point
│   │   ├── DatabaseInitializer.java           # Auto-detects H2 vs PostgreSQL for schema setup
│   │   ├── Controller/
│   │   │   ├── AuthController.java            # /api/auth/user session check
│   │   │   └── TestController.java            # /api/test/{save, upload, query, showcode}
│   │   ├── Service/TestService.java           # Multipart forwarding to FastAPI & DB persistence
│   │   ├── Entity/TestEntity.java             # JPA entity storing code & JSON analysisResult
│   │   ├── Repository/TestRepository.java     # Per-user query (findByUserEmail)
│   │   └── Security/                          # SecurityConfig & OAuth2SuccessHandler
│   └── src/main/resources/
│       └── application.properties             # H2 active + PostgreSQL toggle + OAuth2 env vars
├── LangChain RAG/                             # Python 3.13 FastAPI AI & RAG Microservice
│   ├── Spring_Python.py                       # Multimodal extraction, LocalVectorStore, 3-tier LLM
│   ├── vector_store.json                      # Persisted 512-dim embeddings + OWASP rules
│   └── .env.example                           # Environment template (no secrets committed)
├── docs/                                      # Project documentation suite
│   ├── RAG_PIPELINE.md                        # Deep dive into embeddings, vector store, & 3-tier LLM
│   ├── ARCHITECTURE.md                        # System flows, DB schema, H2/PostgreSQL guide
│   └── API_REFERENCE.md                       # Complete REST API request/response reference
├── .gitignore                                 # Excludes .env, .venv, node_modules, target, dist
└── README.md
```

---

## API Documentation

### Spring Boot Gateway (`http://localhost:8080`)

| Endpoint | Method | Request | Response |
| :--- | :--- | :--- | :--- |
| `/api/auth/user` | `GET` | Session cookie | `{ email, name, picture }` or `401` |
| `/api/test/showcode` | `GET` | Session cookie | List of `TestEntity` records for user |
| `/api/test/save` | `POST` | `{ id, code, AdditionalInformation }` | Review JSON (`issues`, `highlights`, `metrics`, `ragSources`) |
| `/api/test/upload` | `POST` | `multipart/form-data` (`file`) | Extracted code + Review JSON + `ragSources` |
| `/api/test/query` | `POST` | `{ question, top_k, code, issues }` | `{ answer, backend, matches }` |

### Python FastAPI RAG Engine (`http://localhost:8000`)

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/api/ingest` | `POST` | Indexes pasted code snippet, retrieves top-$k$ RAG context, runs 3-tier review |
| `/api/ingest-file` | `POST` | Extracts text from Code/PDF/Screenshot, indexes chunks, runs 3-tier review |
| `/api/query` | `POST` | Cosine similarity search + grounded LLM Q&A over current code & vector store |

---

## Setup & Configuration

### Prerequisites
* **Java JDK 17+** • **Python 3.11 – 3.13** • **Node.js 18+** • **NVIDIA NIM API Key**
* *(Optional)* **Ollama** (`ollama pull qwen2.5-coder:7b`) for offline fallback, **PostgreSQL** for production DB

### Environment Variables

| Component | Variable | Description |
| :--- | :--- | :--- |
| **Python (`.env`)** | `NVIDIA_API_KEY` | Primary NVIDIA NIM API key |
| **Python (`.env`)** | `NVIDIA_FAST_MODEL` | Model for code review (default: `nvidia/nemotron-3.5-bolt-e4b`) |
| **Python (`.env`)** | `NVIDIA_QUESTION_MODEL` | Model for RAG Q&A (default: `nvidia/nemotron-3.5-bolt-e4b`) |
| **Python (`.env`)** | `NVIDIA_VISION_MODEL` | Model for screenshot OCR (default: `meta/llama-3.2-11b-vision-instruct`) |
| **Spring Boot (Env)** | `GOOGLE_CLIENT_ID` | Google OAuth2 Client ID |
| **Spring Boot (Env)** | `GOOGLE_CLIENT_SECRET` | Google OAuth2 Client Secret |

<details>
<summary><strong>1. Start the Python AI & RAG Engine (Port 8000)</strong></summary>

```powershell
cd "LangChain RAG"
python -m venv .venv
.\.venv\Scripts\activate
pip install fastapi uvicorn pydantic langchain-core langchain-text-splitters langchain-ollama python-dotenv requests numpy pypdf python-multipart
```

Copy `LangChain RAG/.env.example` to `LangChain RAG/.env` and add your `NVIDIA_API_KEY`, then run:
```powershell
python Spring_Python.py
```

</details>

<details>
<summary><strong>2. Start the Spring Boot Backend (Port 8080)</strong></summary>

1. Set `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in your **IntelliJ Run Configuration** (or shell environment), with authorized redirect URI:
   `http://localhost:8080/login/oauth2/code/google`
2. **Embedded H2** runs automatically with zero setup (`http://localhost:8080/h2-console`). To switch to **PostgreSQL**, uncomment the PostgreSQL block in `SpringBackend/src/main/resources/application.properties`.
3. Run **`AI.java`** from IntelliJ (or `.\mvnw.cmd spring-boot:run` with JDK 17).

</details>

<details>
<summary><strong>3. Start the React Frontend (Port 5173)</strong></summary>

```powershell
cd Frontend
npm install
npm.cmd run dev
```

Open **`http://localhost:5173`**, sign in, and visit **`/analyze`** to test pasting code, uploading a PDF, or dropping a screenshot!

</details>

<!-- Animated Footer Wave -->
<div align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:10b981,50:059669,100:047857&height=110&section=footer" width="100%" />
</div>
