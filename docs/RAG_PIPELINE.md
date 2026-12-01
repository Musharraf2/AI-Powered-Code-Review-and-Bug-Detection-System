# Multimodal RAG Pipeline Documentation

This document explains how the **Retrieval-Augmented Generation (RAG)** and **3-Tier AI Inference** engine works inside [`LangChain RAG/Spring_Python.py`](../LangChain%20RAG/Spring_Python.py).

---

## 1. End-to-End RAG Flow

```mermaid
flowchart TD
    IN["Input: Code File / Pasted Code / PDF / Screenshot"] --> EXT
    subgraph EXT ["Stage 1: Multimodal Extraction"]
        E1["Code / Text → UTF-8 Decode"]
        E2["PDF → pypdf.PdfReader (Page-by-Page)"]
        E3["Screenshot → NVIDIA NIM Vision OCR"]
    end
    EXT --> CHK["Stage 2: LangChain Chunking<br/>RecursiveCharacterTextSplitter (size=1000, overlap=100)"]
    CHK --> EMB["Stage 3: Local 512-dim Embeddings<br/>Feature Hashing (unigrams + bigrams + 3-char subwords)"]
    EMB --> VS[("Stage 4: LocalVectorStore<br/>vector_store.json + 6 OWASP Rules")]
    VS -->|"Cosine Similarity (mat @ q_vec, Top-K=3)"| AUG["Stage 5: Prompt Augmentation<br/>[Retrieved Rules] + [Line-Numbered Code]"]
    AUG --> LLM["Stage 6: 3-Tier Generation<br/>NVIDIA NIM → Ollama → Static Analyzer"]
```

---

## 2. Stage Details

### Stage 1: Multimodal Input Extraction
* **Code Files & Snippets:** Decoded directly as UTF-8 (with `latin-1` fallback).
* **PDF Documents:** Parsed page-by-page using pure-Python `pypdf.PdfReader`, formatting each page as `// --- Page N ---`.
* **Screenshots (`.png`, `.jpg`, `.jpeg`, `.webp`):** Base64-encoded into a data URI and sent to NVIDIA NIM Vision (`meta/llama-3.2-11b-vision-instruct`, with automatic fallback to `llama-3.2-90b-vision-instruct` and `qwen2.5-vl-7b-instruct`) to extract raw, properly indented source code.

### Stage 2: Chunking (`LangChain`)
* Uses `RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)` to split extracted text into `Document` objects.
* Each chunk preserves metadata: `filename`, `source_type` (`code_snippet`, `code_file`, `pdf`, `screenshot`), `provided_id`, and `raw_code`.

### Stage 3: Local 512-Dim Embeddings (`embed_text_local`)
* Instead of relying on an external embedding server or heavy native DLLs, `embed_text_local()` builds a **512-dimensional L2-normalized float32 vector** in pure NumPy in `<1ms`:
  1. Extracts alphanumeric/underscore tokens (`[a-zA-Z0-9_]+`).
  2. Generates **word unigrams**, **word bigrams**, and **3-character subwords** (so partial code identifiers like `PreparedStatement` or `println` match reliably).
  3. Maps each feature via signed MD5 hashing (`idx = h % 512`, `sign = +1 / -1`).
  4. L2-normalizes the vector (`vec / ||vec||`) so **dot product equals cosine similarity**.
* Both **indexing** and **retrieval** use the exact same function, guaranteeing vector-space consistency.

### Stage 4: Pre-Seeded Knowledge Base & Retrieval (`LocalVectorStore`)
* Persisted to `LangChain RAG/vector_store.json`.
* On first startup, `LocalVectorStore` automatically seeds **6 OWASP & Clean Code reference rules**:
  * `OWASP-A03-SQLi.md` — Parameterized queries / `PreparedStatement`
  * `OWASP-A07-Secrets.md` — Environment variables vs hardcoded credentials
  * `Bug-NullSafety.md` — Null & bounds checking
  * `Quality-Resources.md` — Deterministic resource closing (`try-with-resources` / `with`)
  * `Quality-Logging.md` — Structured loggers vs `System.out.println` / `print()`
  * `OWASP-A03-XSS.md` — Input sanitization & command injection prevention
* During review, `similarity_search_with_score(query, k=3)` computes `mat @ q_vec` across all stored vectors and returns the top-3 matches with their cosine similarity scores.

### Stage 5 & 6: 3-Tier Resilient Generation & Context-Aware Q&A
* **Code Review (`/api/ingest` & `/api/ingest-file`):**
  1. **Tier 1 (Primary):** NVIDIA NIM (`nvidia/nemotron-3.5-bolt-e4b`) with `response_format: json_object`.
  2. **Tier 2 (Fallback 1):** Local Ollama (`qwen2.5-coder:7b` via `ChatOllama`).
  3. **Tier 3 (Fallback 2):** Built-in `analyze_code_statically()` rule engine so the service never fails.
* **Context-Aware Q&A (`/api/query`):**
  * Accepts `{ question, top_k, code, issues }`.
  * Searches the vector store using `question + code[:300]`, then injects **Current Code Being Reviewed**, **Detected Issues**, and **Supporting RAG Context** into the prompt so answers stay grounded in the active code on screen.
