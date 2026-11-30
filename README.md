<!-- Futuristic System HUD Banner -->
<div align="center">
  <img src="assets/hero-hud.svg" alt="AI Code Reviewer System HUD" width="100%" />
</div>

<!-- Animated Typing Telemetry -->
<div align="center">
  <a href="https://github.com/Musharraf2/AI-Powered-Code-Review-and-Bug-Detection-System">
    <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=18&duration=2800&pause=900&color=10B981&center=true&vCenter=true&width=720&lines=%3E+INGESTING+CODE%2C+PDFs+%26+IDE+SCREENSHOTS...;%3E+INDEXING+512-DIM+LOCAL+VECTOR+STORE+%2B+OWASP+KB...;%3E+ROUTING+INFERENCE%3A+NVIDIA+NIM+%E2%86%92+OLLAMA+%E2%86%92+STATIC...;%3E+SYSTEM+READY+%E2%80%A2+CONTEXT-AWARE+RAG+Q%26A+ONLINE" alt="System Telemetry" />
  </a>
</div>

<!-- Control Surface / Portal Navigation -->
<div align="center">

[![System Status](https://img.shields.io/badge/STATUS-ONLINE-10b981?style=for-the-badge&logo=statuspage&logoColor=white)](#-system-architecture)
[![RAG Lab](https://img.shields.io/badge/MODULE-RAG%20ENGINE-06b6d4?style=for-the-badge&logo=python&logoColor=white)](#-system-modules)
[![Spring Gateway](https://img.shields.io/badge/MODULE-API%20GATEWAY-6DB33F?style=for-the-badge&logo=springboot&logoColor=white)](#-api-overview)
[![React UI](https://img.shields.io/badge/MODULE-REACT%20UI-61DAFB?style=for-the-badge&logo=react&logoColor=black)](#-project-structure)
[![Quick Start](https://img.shields.io/badge/LAUNCH-QUICK%20START-f59e0b?style=for-the-badge&logo=rocket&logoColor=white)](#-quick-start)

</div>

<div align="center">
  <img src="assets/divider.svg" width="100%" />
</div>

## System Briefing

An end-to-end, full-stack developer intelligence platform built around **Multimodal Retrieval-Augmented Generation (RAG)** and **multi-agent code analysis**. Drop in raw source files, **PDF documents**, or **IDE screenshots** to detect security vulnerabilities, logical bugs, and code quality issues—complete with **line-level highlights**, **one-click code fixes**, **RAG source citations**, and **context-aware follow-up Q&A**.

<div align="center">
  <a href="https://skillicons.dev">
    <img src="https://skillicons.dev/icons?i=java,spring,python,fastapi,react,ts,vite,tailwind,postgres&perline=9" />
  </a>
</div>

<div align="center">
  <img src="assets/divider.svg" width="100%" />
</div>

## System Modules

<table>
  <tr>
    <td width="50%" valign="top">
      <h3><code>[01]</code> Multimodal Ingestion Lab</h3>
      <ul>
        <li><b>Source Files &amp; Snippets:</b> <code>.java</code>, <code>.py</code>, <code>.js</code>, <code>.ts</code>, <code>.cpp</code>, <code>.go</code></li>
        <li><b>PDF Documents:</b> Page-by-page extraction via <code>pypdf</code></li>
        <li><b>IDE Screenshots:</b> Vision-to-Code OCR via NVIDIA NIM Vision</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3><code>[02]</code> Local Vector Engine</h3>
      <ul>
        <li><b>Zero-DLL Embeddings:</b> 512-dim NumPy cosine-similarity store (<code>&lt;1ms</code>)</li>
        <li><b>OWASP Knowledge Base:</b> Pre-seeded security &amp; clean-code rules</li>
        <li><b>Full Transparency:</b> Surfaces retrieved chunks &amp; scores in UI</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3><code>[03]</code> 3-Tier Inference Core</h3>
      <ul>
        <li><b>Primary:</b> NVIDIA NIM Cloud GPU (<code>nemotron-3.5-bolt-e4b</code>)</li>
        <li><b>Fallback 1:</b> Local Ollama (<code>qwen2.5-coder:7b</code>)</li>
        <li><b>Fallback 2:</b> Built-in Static Rule Analyzer (100% uptime)</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h3><code>[04]</code> Context-Aware Q&amp;A &amp; Auth</h3>
      <ul>
        <li><b>Grounded Chat:</b> Answers using current code, issues, &amp; RAG rules</li>
        <li><b>Google OAuth2:</b> Spring Security + env-var credential injection</li>
        <li><b>Dual Storage:</b> Embedded H2 (instant) + PostgreSQL (production)</li>
      </ul>
    </td>
  </tr>
</table>

<div align="center">
  <img src="assets/divider.svg" width="100%" />
</div>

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

<div align="center">
  <img src="assets/divider.svg" width="100%" />
</div>

## Project Structure

```text
AI-Powered Code Review and Bug Detection System/
├── assets/                    # Custom animated HUD & divider SVGs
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

| Service | Endpoint | Method | Purpose |
| :--- | :--- | :--- | :--- |
| **Spring Boot** | `/api/test/save` | `POST` | Saves pasted code to DB & triggers RAG code review |
| **Spring Boot** | `/api/test/upload` | `POST` | Multipart upload for code files, PDFs, & screenshots |
| **Spring Boot** | `/api/test/query` | `POST` | Proxies context-aware RAG Q&A to Python |
| **Spring Boot** | `/api/test/showcode` | `GET` | Returns user-isolated review history for Dashboard |
| **FastAPI** | `/api/ingest` | `POST` | Indexes snippet & runs 3-tier RAG review |
| **FastAPI** | `/api/ingest-file` | `POST` | Extracts PDF/Image/File text & runs RAG review |
| **FastAPI** | `/api/query` | `POST` | Cosine similarity search + grounded Q&A |

---

## Quick Start

> **Prerequisites:** Java JDK `17+` • Python `3.11–3.13` • Node.js `18+` • NVIDIA NIM API Key  
> *(Optional: Ollama `qwen2.5-coder:7b` for offline fallback, PostgreSQL for production DB)*

<details>
<summary><strong>[01] Launch Python AI & RAG Engine (Port 8000)</strong></summary>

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
<summary><strong>[02] Launch Spring Boot Gateway (Port 8080)</strong></summary>

1. Set `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in your **IntelliJ Run Configuration** (or shell environment), with authorized redirect URI:
   `http://localhost:8080/login/oauth2/code/google`
2. **Embedded H2** runs automatically with zero setup (`http://localhost:8080/h2-console`). To switch to **PostgreSQL**, uncomment the PostgreSQL block in `SpringBackend/src/main/resources/application.properties`.
3. Run **`AI.java`** from IntelliJ (or `.\mvnw.cmd spring-boot:run` with JDK 17).

</details>

<details>
<summary><strong>[03] Launch React Frontend (Port 5173)</strong></summary>

```powershell
cd Frontend
npm install
npm.cmd run dev
```

Open **`http://localhost:5173`**, sign in, and visit **`/analyze`** to test pasting code, uploading a PDF, or dropping a screenshot!

</details>

<div align="center">
  <img src="assets/divider.svg" width="100%" />
  <br/>
  <sub><b>AI CODE REVIEWER SYSTEM</b> • Built by <a href="https://github.com/Musharraf2">Musharraf</a></sub>
</div>
