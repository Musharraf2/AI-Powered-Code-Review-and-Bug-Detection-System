# AI-Powered Code Review & Bug Detection System

An end-to-end, full-stack developer assistant powered by **Multimodal Retrieval-Augmented Generation (RAG)**, **NVIDIA NIM GPU Inference**, and a **3-Tier Resilient AI Pipeline**. Upload raw code, **PDFs**, or **IDE screenshots** to get multi-agent bug detection, security auditing, RAG-grounded explanations, and interactive Q&A.

---

## Key Engineering Highlights

* **Multimodal Input Pipeline**: Analyze pasted code, source files (`.java`, `.py`, `.js`, `.ts`, etc.), **PDF documents** (`pypdf` page-by-page extraction), and **code screenshots** (NVIDIA NIM Vision OCR).
* **Hybrid RAG Architecture (Local Vectors + Cloud Reasoning)**:
  * **Local Vector Store (`vector_store.json`)**: Pure-NumPy 512-dimensional feature-hashing + n-gram cosine-similarity engine—indexes documents in `<1ms` locally with zero external DB or heavy native dependencies.
  * **Pre-Seeded OWASP & Clean Code Knowledge Base**: Automatically seeds reference rules (`OWASP-A03-SQLi`, `OWASP-A07-Secrets`, `Bug-NullSafety`, `Quality-Resources`, `Quality-Logging`, `OWASP-XSS`) and surfaces the exact retrieved sources + similarity scores in the UI.
* **3-Tier Fault-Tolerant AI Pipeline**:
  1. **Primary:** **NVIDIA NIM API** (`nvidia/nemotron-3.5-bolt-e4b`) for high-speed structured JSON code analysis.
  2. **Fallback 1:** **Local Ollama** (`qwen2.5-coder:7b`) for offline/private inference.
  3. **Fallback 2:** **Static Rule-Based Analyzer** so the API never fails even if all external LLMs are unreachable.
* **Context-Aware RAG Q&A**: Ask follow-up questions about the active code/PDF and get answers grounded in the current code, detected issues, and retrieved RAG rules.
* **Enterprise-Ready Java Gateway**: Spring Boot 4.x with Google OAuth2 authentication, per-user history isolation, and seamless **H2 (zero-setup)** / **PostgreSQL (production)** database switching.

---

## System Architecture

```mermaid
flowchart TD
    UI["React + Vite Frontend (localhost:5173)"] -->|"REST + OAuth2 Cookies"| GW["Spring Boot API Gateway (localhost:8080)"]
    GW -->|"JPA / Hibernate"| DB[("H2 / PostgreSQL DB")]
    GW -->|"JSON & Multipart Upload"| PY["FastAPI RAG Engine (localhost:8000)"]
    PY -->|"Local 512-dim Cosine Search"| VS[("Local NumPy Vector Store + OWASP KB")]
    PY -->|"Primary Inference & Vision OCR"| NIM["NVIDIA NIM API (nemotron-3.5-bolt-e4b)"]
    PY -.->|"Fallback 1 (Offline)"| OLL["Local Ollama (qwen2.5-coder:7b)"]
    PY -.->|"Fallback 2 (Always-On)"| STAT["Static Rule Analyzer"]
```

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, shadcn/ui, Radix UI, Lucide Icons |
| **API Gateway & Auth** | Java 17+, Spring Boot 4.x, Spring Security (Google OAuth2 Client), Spring Data JPA |
| **Database** | Embedded H2 (default, zero-config + Web Console) / PostgreSQL (production toggle) |
| **AI & RAG Engine** | Python 3.13, FastAPI, LangChain Text Splitters, NumPy Vector Store, `pypdf`, NVIDIA NIM, Ollama |

---

## API Overview

| Service | Endpoint | Method | Purpose |
| :--- | :--- | :--- | :--- |
| **Spring Boot** | `/api/test/save` | `POST` | Saves pasted code to DB & triggers RAG review |
| **Spring Boot** | `/api/test/upload` | `POST` | Multipart upload for Code files, PDFs, & Screenshots |
| **Spring Boot** | `/api/test/query` | `POST` | Proxies context-aware RAG Q&A to Python |
| **Spring Boot** | `/api/test/showcode` | `GET` | Fetches user-isolated review history |
| **FastAPI RAG** | `/api/ingest` | `POST` | Indexes snippet + runs 3-tier RAG code review |
| **FastAPI RAG** | `/api/ingest-file` | `POST` | Extracts PDF/Image/File text + runs RAG review |
| **FastAPI RAG** | `/api/query` | `POST` | Similarity search + grounded LLM Q&A |

---

## Quick Start & Setup

### Prerequisites
* **Java JDK 17+** (for Spring Boot)
* **Python 3.11 – 3.13** (for FastAPI RAG engine)
* **Node.js 18+** (for React Vite frontend)
* **NVIDIA NIM API Key** (for primary inference & screenshot OCR)
* *(Optional)* **Ollama** (`ollama pull qwen2.5-coder:7b`) for offline fallback, **PostgreSQL** for production DB

---

### 1. Python AI & RAG Backend (`LangChain RAG/`)

```powershell
cd "LangChain RAG"
python -m venv .venv
.\.venv\Scripts\activate
pip install fastapi uvicorn pydantic langchain-core langchain-text-splitters langchain-ollama python-dotenv requests numpy pypdf python-multipart
```

Create a `.env` file in `LangChain RAG/` (see [`.env.example`](LangChain%20RAG/.env.example)):
```env
NVIDIA_API_KEY=your_nvidia_api_key_here
NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
NVIDIA_FAST_MODEL=nvidia/nemotron-3.5-bolt-e4b
NVIDIA_QUESTION_MODEL=nvidia/nemotron-3.5-bolt-e4b
NVIDIA_VISION_MODEL=meta/llama-3.2-11b-vision-instruct
```

Start the FastAPI server on port `8000`:
```powershell
python Spring_Python.py
```

---

### 2. Spring Boot Backend (`SpringBackend/`)

1. **Google OAuth2 Credentials** (keep secrets out of `application.properties` via environment variables):
   * Set `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in your IntelliJ Run Configuration (or shell environment), with authorized redirect URI:
     `http://localhost:8080/login/oauth2/code/google`
2. **Database**:
   * **H2** is active by default (no external DB needed; H2 Web Console available at `http://localhost:8080/h2-console`).
   * To switch to **PostgreSQL**, uncomment the PostgreSQL block in `SpringBackend/src/main/resources/application.properties`.
3. Run **`AI.java`** from IntelliJ (or `.\mvnw.cmd spring-boot:run` with JDK 17) on port `8080`.

---

### 3. Frontend (`Frontend/`)

```powershell
cd Frontend
npm install
npm.cmd run dev
```

Open **`http://localhost:5173`** in your browser, sign in, and head to **Code Review** (`/analyze`) to test pasting code, uploading a PDF, or dropping a screenshot!
