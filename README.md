<div align="center">

# AI-Powered Code Review & Bug Detection System

**Multimodal RAG • Multi-Agent Static & LLM Analysis • Hybrid Local-Vector + Cloud-GPU Architecture**

[![Java](https://img.shields.io/badge/Java-17%2B-ED8B00?style=for-the-badge&logo=openjdk&logoColor=white)](https://openjdk.org/)
[![Spring Boot](https://img.shields.io/badge/Spring%20Boot-4.x-6DB33F?style=for-the-badge&logo=springboot&logoColor=white)](https://spring.io/projects/spring-boot)
[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![NVIDIA NIM](https://img.shields.io/badge/NVIDIA%20NIM-Nemotron-76B900?style=for-the-badge&logo=nvidia&logoColor=white)](https://build.nvidia.com/)

[Features](#-key-features) • [Architecture](#-system-architecture) • [API](#-api-overview) • [Project Structure](#-project-structure) • [Quick Start](#-quick-start)

</div>

---

## Overview

An end-to-end, full-stack developer assistant that combines **Multimodal Retrieval-Augmented Generation (RAG)** with **multi-agent AI code analysis**. Drop in raw source files, **PDF documents**, or **IDE screenshots** to detect security vulnerabilities, logical bugs, and code quality issues—complete with **line-level highlights**, **one-click code fixes**, **RAG source citations**, and **context-aware follow-up Q&A**.

---

## Key Features

| Feature | What It Does |
| :--- | :--- |
| **Multimodal Ingestion** | Accepts pasted code, source files (`.java`, `.py`, `.js`, `.ts`, etc.), **PDFs** (`pypdf`), and **screenshots** (NVIDIA NIM Vision OCR). |
| **Hybrid Local RAG** | Uses a zero-dependency **512-dim NumPy cosine-similarity vector store** pre-seeded with **OWASP Top-10 & Clean Code** rules, indexing every upload in `<1ms`. |
| **3-Tier Resilient AI** | **Primary:** NVIDIA NIM (`nemotron-3.5-bolt-e4b`) $\rightarrow$ **Fallback 1:** Local Ollama (`qwen2.5-coder:7b`) $\rightarrow$ **Fallback 2:** Built-in Static Rule Analyzer. |
| **RAG Transparency** | Displays the exact retrieved rules/snippets and cosine similarity scores alongside every code review. |
| **Context-Aware Q&A** | Ask follow-up questions (*"How do I fix this?"*) grounded in the **current code**, **detected issues**, and **vector store context**. |
| **Secure Gateway & DB** | Spring Boot 4 + Google OAuth2 (env-var configured) with per-user history isolation on **H2** (instant local) or **PostgreSQL** (production). |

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
├── Frontend/                  # React + TypeScript + Tailwind + shadcn/ui
│   └── src/app/components/    # CodeAnalysisPage (Dropzone, Diff, RAG Sources, Q&A)
├── SpringBackend/             # Spring Boot 4.x API Gateway & OAuth2 Security
│   ├── src/main/java/.../Controller/   # /api/test/{save, upload, query, showcode}
│   ├── src/main/java/.../Service/      # Multipart forwarding & DB persistence
│   └── src/main/resources/             # H2 (active) & PostgreSQL (toggleable)
├── LangChain RAG/             # Python FastAPI AI & RAG Microservice
│   ├── Spring_Python.py       # Vector store, PDF/Vision extraction, 3-tier LLM
│   ├── vector_store.json      # Persisted embeddings + OWASP/Clean Code KB
│   └── .env.example           # Environment template (no secrets committed)
└── README.md
```

---

## API Overview

| Service | Endpoint | Method | Description |
| :--- | :--- | :--- | :--- |
| **Spring Boot** | `/api/test/save` | `POST` | Saves pasted code to DB and triggers RAG code review |
| **Spring Boot** | `/api/test/upload` | `POST` | Multipart upload for code files, PDFs, and screenshots |
| **Spring Boot** | `/api/test/query` | `POST` | Proxies context-aware RAG Q&A to Python |
| **Spring Boot** | `/api/test/showcode` | `GET` | Returns user-isolated review history for Dashboard |
| **FastAPI** | `/api/ingest` | `POST` | Indexes code snippet and runs 3-tier RAG review |
| **FastAPI** | `/api/ingest-file` | `POST` | Extracts PDF/Image/File text and runs RAG review |
| **FastAPI** | `/api/query` | `POST` | Cosine similarity search + grounded Q&A |

---

## Quick Start

### Prerequisites
* **Java JDK 17+** • **Python 3.11 – 3.13** • **Node.js 18+** • **NVIDIA NIM API Key**
* *(Optional)* **Ollama** (`ollama pull qwen2.5-coder:7b`) for offline fallback, **PostgreSQL** for production DB

<details>
<summary><strong>1. Start the Python AI & RAG Engine (Port 8000)</strong></summary>

```powershell
cd "LangChain RAG"
python -m venv .venv
.\.venv\Scripts\activate
pip install fastapi uvicorn pydantic langchain-core langchain-text-splitters langchain-ollama python-dotenv requests numpy pypdf python-multipart
```

Copy `.env.example` to `.env` and add your NVIDIA NIM key:
```env
NVIDIA_API_KEY=your_nvidia_api_key_here
NVIDIA_BASE_URL=https://integrate.api.nvidia.com/v1
NVIDIA_FAST_MODEL=nvidia/nemotron-3.5-bolt-e4b
NVIDIA_QUESTION_MODEL=nvidia/nemotron-3.5-bolt-e4b
NVIDIA_VISION_MODEL=meta/llama-3.2-11b-vision-instruct
```

Run the server:
```powershell
python Spring_Python.py
```

</details>

<details>
<summary><strong>2. Start the Spring Boot Backend (Port 8080)</strong></summary>

1. Set `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in your **IntelliJ Run Configuration** (or shell environment), with authorized redirect URI:
   `http://localhost:8080/login/oauth2/code/google`
2. **Embedded H2** runs automatically with zero setup (`http://localhost:8080/h2-console`). To use **PostgreSQL**, uncomment the PostgreSQL block in `SpringBackend/src/main/resources/application.properties`.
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

---

<div align="center">
  <sub>Built with Spring Boot, FastAPI, LangChain, and NVIDIA NIM</sub>
</div>
