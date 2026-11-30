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

[Features](#-key-features) • [Architecture](#-system-architecture) • [API](#-api-overview) • [Project Structure](#-project-structure) • [Quick Start](#-quick-start)

</div>

---

## Overview

An end-to-end, full-stack developer assistant that combines **Multimodal Retrieval-Augmented Generation (RAG)** with **multi-agent AI code analysis**. Drop in raw source files, **PDF documents**, or **IDE screenshots** to detect security vulnerabilities, logical bugs, and code quality issues—complete with **line-level highlights**, **one-click code fixes**, **RAG source citations**, and **context-aware follow-up Q&A**.

---

## Key Features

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
        <li><b>Interactive Chat:</b> Grounded in current code, issues, and FAISS rules</li>
        <li><b>Google OAuth2:</b> Spring Security + env-var secret injection</li>
        <li><b>Dual DB:</b> Embedded H2 (instant) + PostgreSQL (production)</li>
      </ul>
    </td>
  </tr>
</table>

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

<!-- Animated Footer Wave -->
<div align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:10b981,50:059669,100:047857&height=110&section=footer" width="100%" />
</div>
