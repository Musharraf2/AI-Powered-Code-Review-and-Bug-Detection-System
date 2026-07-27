from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from dotenv import load_dotenv
import numpy as np
import pypdf
import io
import os
import json
import re
import math
import hashlib
import base64
import requests

# Load environment configuration from .env
load_dotenv()

app = FastAPI(title="AI-Powered Code Review and Bug Detection RAG Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:8080", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- CONFIGURATION ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VECTOR_STORE_PATH = os.path.join(BASE_DIR, "vector_store.json")

# Primary: NVIDIA NIM API Settings
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")
NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1").rstrip("/")
NVIDIA_MODEL = os.getenv("NVIDIA_FAST_MODEL", os.getenv("NVIDIA_EVAL_MODEL", "nvidia/nemotron-3.5-bolt-e4b"))
NVIDIA_QUESTION_MODEL = os.getenv("NVIDIA_QUESTION_MODEL", NVIDIA_MODEL)
NVIDIA_VISION_MODEL = os.getenv("NVIDIA_VISION_MODEL", "meta/llama-3.2-11b-vision-instruct")

# Fallback: Local Ollama Settings
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:7b")

print(f"[Config] Primary AI: NVIDIA NIM ({NVIDIA_MODEL} via {NVIDIA_BASE_URL})")
print(f"[Config] Fallback AI: Local Ollama ({OLLAMA_MODEL} via {OLLAMA_BASE_URL})")
print("[Config] Vector Store: Local NumPy Cosine-Similarity Engine (WDAC-safe)")


# ==============================================================================
# 1. LOCAL VECTOR STORE & EMBEDDINGS (Zero-DLL, WDAC-Safe, Persistent JSON)
# ==============================================================================
# Why NumPy + Feature Hashing?
# - Converts text/code into a fixed 512-dimensional L2-normalized vector locally
#   in <1ms on CPU, with no external server (Ollama) or blocked native DLLs.
# - Both indexing (saving chunks) and retrieval (searching chunks) use this exact
#   same function so vectors live in the same mathematical space.
VECTOR_DIM = 512


def embed_text_local(text: str) -> List[float]:
    """
    Fast local feature-hashing + character n-gram embedder in pure NumPy.
    Produces an L2-normalized 512-dim dense vector without requiring torch/DLLs.
    """
    vec = np.zeros(VECTOR_DIM, dtype=np.float32)
    tokens = re.findall(r"[a-zA-Z0-9_]+", text.lower())
    if not tokens:
        return vec.tolist()

    # Combine word unigrams, word bigrams, and 3-char subwords for code/identifier matching
    features = list(tokens)
    features.extend(f"{tokens[i]}_{tokens[i+1]}" for i in range(len(tokens) - 1))
    for tok in tokens:
        if len(tok) >= 4:
            for j in range(len(tok) - 2):
                features.append(tok[j:j+3])

    # Signed hashing trick: maps arbitrary tokens into a fixed 512-dim vector
    for feat in features:
        h = int(hashlib.md5(feat.encode("utf-8")).hexdigest(), 16)
        idx = h % VECTOR_DIM
        sign = 1.0 if ((h >> 16) & 1) == 0 else -1.0
        vec[idx] += sign

    # L2-normalize so dot product == cosine similarity
    norm = float(np.linalg.norm(vec))
    if norm > 0:
        vec /= norm
    return vec.tolist()


KNOWLEDGE_BASE_DOCS = [
    Document(
        page_content="OWASP A03 SQL Injection: Never concatenate or interpolate user input directly into SQL strings (e.g., 'SELECT * FROM users WHERE id = ' + input). Always use parameterized queries / PreparedStatement with placeholders (?).",
        metadata={"source_type": "owasp_rule", "filename": "OWASP-A03-SQLi.md", "rule_id": "OWASP-A03"}
    ),
    Document(
        page_content="OWASP A07 Hardcoded Credentials: Never hardcode passwords, API keys, JWT secrets, or tokens in source code. Load secrets from environment variables (System.getenv / os.getenv) or a dedicated secrets manager.",
        metadata={"source_type": "owasp_rule", "filename": "OWASP-A07-Secrets.md", "rule_id": "OWASP-A07"}
    ),
    Document(
        page_content="Null Safety & Bounds Checking: Always validate object references for null (or use Optional / null-conditional checks) and verify array/list bounds before indexing to prevent NullPointerException or IndexOutOfBoundsException.",
        metadata={"source_type": "best_practice", "filename": "Bug-NullSafety.md", "rule_id": "BUG-01"}
    ),
    Document(
        page_content="Resource Management & Leaks: Database connections, file streams, and HTTP responses must be closed deterministically using try-with-resources (Java) or 'with' context managers (Python) to prevent resource exhaustion.",
        metadata={"source_type": "best_practice", "filename": "Quality-Resources.md", "rule_id": "QUAL-01"}
    ),
    Document(
        page_content="Logging Standards: Avoid System.out.println, console.log, or bare print() in production code. Use structured loggers (SLF4J, Python logging) with appropriate log levels (INFO, WARN, ERROR) and never log sensitive PII or secrets.",
        metadata={"source_type": "best_practice", "filename": "Quality-Logging.md", "rule_id": "QUAL-02"}
    ),
    Document(
        page_content="XSS & Input Validation: Sanitize and validate all untrusted user inputs before rendering in HTML/DOM or passing to system commands/eval. Avoid innerHTML, eval(), and shell=True subprocess calls.",
        metadata={"source_type": "owasp_rule", "filename": "OWASP-A03-XSS.md", "rule_id": "OWASP-XSS"}
    ),
]


class LocalVectorStore:
    def __init__(self, path: str = VECTOR_STORE_PATH):
        self.path = path
        self.records: List[dict] = []
        self._load_or_seed()

    def _load_or_seed(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list) and len(data) > 0:
                    self.records = data
                    return
            except Exception as e:
                print(f"[RAG] Rebuilding vector store ({e})...")

        self.records = []
        self.add_documents(KNOWLEDGE_BASE_DOCS)
        print(f"[RAG] Seeded local vector store with {len(KNOWLEDGE_BASE_DOCS)} OWASP/Clean Code rules.")

    def add_documents(self, docs: List[Document]):
        for d in docs:
            self.records.append({
                "content": d.page_content,
                "metadata": d.metadata,
                "embedding": embed_text_local(d.page_content),
            })
        self.save()

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.records, f)

    def similarity_search_with_score(self, query: str, k: int = 3):
        if not self.records:
            return []
        q_vec = np.array(embed_text_local(query), dtype=np.float32)
        mat = np.array([r["embedding"] for r in self.records], dtype=np.float32)
        sims = mat @ q_vec  # cosine similarity in [-1, 1]
        top_indices = np.argsort(sims)[::-1][:k]
        results = []
        for idx in top_indices:
            rec = self.records[int(idx)]
            doc = Document(page_content=rec["content"], metadata=rec["metadata"])
            results.append((doc, float(sims[int(idx)])))
        return results


_vector_store: Optional[LocalVectorStore] = None


def get_vector_store() -> LocalVectorStore:
    global _vector_store
    if _vector_store is None:
        _vector_store = LocalVectorStore()
    return _vector_store


# LLM Review Prompt
system_prompt = (
    "You are a professional senior code reviewer and bug detection assistant.\n"
    "Analyze the provided code carefully and identify ALL bugs, logical errors, compilation warnings, "
    "syntax problems, security vulnerabilities, code quality issues, and potential improvements.\n\n"
    "The code has been formatted with line number prefixes like '1: code line'. Use these line prefixes to identify the correct line numbers.\n\n"
    "You MUST return a JSON object with the following structure:\n"
    "{\n"
    "  \"highlights\": [\n"
    "    { \"line\": 12, \"severity\": \"critical\" }\n"
    "  ],\n"
    "  \"issues\": [\n"
    "    {\n"
    "      \"id\": \"issue-1\",\n"
    "      \"agent\": \"Bug Detection\" | \"Security Agent\" | \"Code Quality\" | \"Improvement Suggestions\",\n"
    "      \"severity\": \"critical\" | \"warning\" | \"info\",\n"
    "      \"line\": 12,\n"
    "      \"title\": \"<short title describing the issue>\",\n"
    "      \"description\": \"<detailed explanation of the bug and how to fix it>\",\n"
    "      \"oldCode\": \"<exact original line or lines with the issue, WITHOUT the line number prefix>\",\n"
    "      \"newCode\": \"<exact suggested replacement line or lines, WITHOUT the line number prefix>\"\n"
    "    }\n"
    "  ],\n"
    "  \"metrics\": {\n"
    "    \"security\": 0,\n"
    "    \"bugs\": 0,\n"
    "    \"quality\": 0,\n"
    "    \"improvements\": 0\n"
    "  }\n"
    "}\n\n"
    "CRITICAL INSTRUCTIONS:\n"
    "1. Do NOT limit your review to just one issue. Find and list ALL valid problems in the code. If there are 3 issues, the 'issues' array must have 3 objects, 'highlights' must have 3 corresponding entries, and the metrics counts must match.\n"
    "2. Line numbers must be 1-based integers, pointing to the exact line number of the code line where the issue is found.\n"
    "3. The 'agent' field must match the category of the issue:\n"
    "   - 'Bug Detection': logical errors, compilation issues, runtime crash risks, bounds checks, index errors.\n"
    "   - 'Security Agent': SQL injection, hardcoded credentials, buffer overflow risks, unsafe configuration.\n"
    "   - 'Code Quality': code smells, console print statements instead of logging, long methods, naming conventions.\n"
    "   - 'Improvement Suggestions': performance bottlenecks, modern syntax alternatives, cleaner loops.\n"
    "4. If [Retrieved Context from Vector Store] is provided, use those rules/patterns to ground your findings.\n"
    "5. Return ONLY the raw JSON object conforming to the schema. Do not include markdown code block formatting (such as ```json) in your response."
)


def extract_and_validate_json(raw_text: str) -> Optional[dict]:
    """Cleans up markdown wrappers or extra characters and parses JSON."""
    if not raw_text:
        return None
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```[a-zA-Z]*\n?", "", cleaned)
        cleaned = re.sub(r"\n?```$", "", cleaned)
        cleaned = cleaned.strip()

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        cleaned = cleaned[start:end + 1]

    try:
        data = json.loads(cleaned)
        if "issues" not in data or not isinstance(data["issues"], list):
            data["issues"] = []
        if "highlights" not in data or not isinstance(data["highlights"], list):
            data["highlights"] = []
        if "metrics" not in data or not isinstance(data["metrics"], dict):
            data["metrics"] = {"security": 0, "bugs": 0, "quality": 0, "improvements": 0}

        for idx, issue in enumerate(data["issues"]):
            if "id" not in issue:
                issue["id"] = f"issue-{idx + 1}"
            if "severity" not in issue or issue["severity"] not in ["critical", "warning", "info"]:
                issue["severity"] = "warning"
            if "line" not in issue or not isinstance(issue["line"], int):
                try:
                    issue["line"] = int(issue.get("line", 1))
                except Exception:
                    issue["line"] = 1

        sec = sum(1 for i in data["issues"] if i.get("agent") == "Security Agent" or "security" in str(i.get("agent", "")).lower())
        bug = sum(1 for i in data["issues"] if i.get("agent") == "Bug Detection" or "bug" in str(i.get("agent", "")).lower())
        qual = sum(1 for i in data["issues"] if i.get("agent") == "Code Quality" or "quality" in str(i.get("agent", "")).lower())
        imp = sum(1 for i in data["issues"] if i.get("agent") == "Improvement Suggestions" or "improvement" in str(i.get("agent", "")).lower() or "opt" in str(i.get("agent", "")).lower())

        if sec > 0 or bug > 0 or qual > 0 or imp > 0:
            data["metrics"]["security"] = sec
            data["metrics"]["bugs"] = bug
            data["metrics"]["quality"] = qual
            data["metrics"]["improvements"] = imp

        return data
    except Exception as e:
        print(f"[JSON Parse Error] Could not parse LLM output: {e}\nRaw text preview: {raw_text[:200]}")
        return None


def call_nvidia_nim(code_prompt: str, model_override: Optional[str] = None, sys_prompt: str = system_prompt, json_mode: bool = True) -> Optional[str]:
    """Primary high-speed GPU inference using NVIDIA NIM API."""
    if not NVIDIA_API_KEY:
        print("[NVIDIA NIM] Skipped: NVIDIA_API_KEY not configured.")
        return None

    model_to_use = model_override or NVIDIA_MODEL
    try:
        print(f"[NVIDIA NIM] Calling model '{model_to_use}'...")
        endpoint = f"{NVIDIA_BASE_URL}/chat/completions"
        headers = {
            "Authorization": f"Bearer {NVIDIA_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": model_to_use,
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": code_prompt}
            ],
            "temperature": 0.1,
            "max_tokens": 2048,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        resp = requests.post(endpoint, headers=headers, json=payload, timeout=30)
        if resp.status_code == 200:
            return resp.json()["choices"][0]["message"]["content"]
        else:
            print(f"[NVIDIA NIM] HTTP {resp.status_code}: {resp.text[:300]}")
    except Exception as e:
        print(f"[NVIDIA NIM] Request failed: {e}")
    return None


def call_ollama(code_prompt: str, sys_prompt: str = system_prompt, json_mode: bool = True) -> Optional[str]:
    """Fallback 1: Local Ollama LLM execution."""
    try:
        print(f"[Ollama Fallback] Calling local model '{OLLAMA_MODEL}'...")
        llm = ChatOllama(
            model=OLLAMA_MODEL,
            base_url=OLLAMA_BASE_URL,
            format="json" if json_mode else "",
            temperature=0.1
        )
        messages = [
            SystemMessage(content=sys_prompt),
            HumanMessage(content=code_prompt)
        ]
        response = llm.invoke(messages)
        return response.content
    except Exception as e:
        print(f"[Ollama Fallback] Request failed: {e}")
    return None


def extract_code_from_image(image_bytes: bytes, content_type: str) -> str:
    """Uses NVIDIA NIM Vision model to extract clean source code from a screenshot."""
    if not NVIDIA_API_KEY:
        raise HTTPException(status_code=503, detail="NVIDIA_API_KEY is required for screenshot code extraction.")

    b64_img = base64.b64encode(image_bytes).decode("utf-8")
    mime = content_type or "image/png"
    data_url = f"data:{mime};base64,{b64_img}"

    vision_candidates = [
        NVIDIA_VISION_MODEL,
        "meta/llama-3.2-11b-vision-instruct",
        "meta/llama-3.2-90b-vision-instruct",
        "qwen/qwen2.5-vl-7b-instruct",
    ]
    seen = set()
    models_to_try = [m for m in vision_candidates if m and not (m in seen or seen.add(m))]

    endpoint = f"{NVIDIA_BASE_URL}/chat/completions"
    headers = {
        "Authorization": f"Bearer {NVIDIA_API_KEY}",
        "Content-Type": "application/json"
    }

    last_error = "No vision model succeeded"
    for model in models_to_try:
        try:
            print(f"[Vision OCR] Trying NVIDIA Vision model '{model}'...")
            payload = {
                "model": model,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Extract ONLY the exact source code visible in this screenshot. Preserve indentation and line breaks. Do NOT add markdown fences (```) or explanations—return only the raw code."
                            },
                            {
                                "type": "image_url",
                                "image_url": {"url": data_url}
                            }
                        ]
                    }
                ],
                "temperature": 0.0,
                "max_tokens": 2048
            }
            resp = requests.post(endpoint, headers=headers, json=payload, timeout=35)
            if resp.status_code == 200:
                extracted = resp.json()["choices"][0]["message"]["content"].strip()
                extracted = re.sub(r"^```[a-zA-Z]*\n?", "", extracted)
                extracted = re.sub(r"\n?```$", "", extracted).strip()
                if extracted:
                    print(f"[Vision OCR] Extracted {len(extracted.splitlines())} lines using '{model}'.")
                    return extracted
            else:
                last_error = f"HTTP {resp.status_code}: {resp.text[:200]}"
                print(f"[Vision OCR] Model '{model}' failed: {last_error}")
        except Exception as e:
            last_error = str(e)
            print(f"[Vision OCR] Model '{model}' error: {e}")

    raise HTTPException(status_code=502, detail=f"Screenshot code extraction failed: {last_error}")


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extracts text page-by-page from a PDF using pure-Python pypdf."""
    try:
        reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
        pages = []
        for idx, page in enumerate(reader.pages):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append(f"// --- Page {idx + 1} ---\n{text}")
        return "\n\n".join(pages)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read PDF: {str(e)}")


def index_and_retrieve_rag(text_to_embed: str, raw_code: str, metadata: dict, top_k: int = 3):
    """Indexes document chunks locally and retrieves top-k relevant RAG sources."""
    rag_sources = []
    rag_context = ""

    try:
        vector_store = get_vector_store()
        query_text = raw_code[:500] if raw_code else text_to_embed[:500]
        similar_docs = vector_store.similarity_search_with_score(query_text, k=top_k + 2)

        for doc, score in similar_docs:
            if doc.metadata.get("provided_id") and doc.metadata.get("provided_id") == metadata.get("provided_id"):
                continue
            rag_sources.append({
                "content": doc.page_content[:300] + ("..." if len(doc.page_content) > 300 else ""),
                "source": doc.metadata.get("filename") or doc.metadata.get("rule_id") or doc.metadata.get("provided_id") or "Knowledge Base",
                "sourceType": doc.metadata.get("source_type", "code_history"),
                "score": round(float(score), 4)
            })
            if len(rag_sources) >= top_k:
                break

        if rag_sources:
            rag_context = "\n---\n".join(f"[{s['source']}] {s['content']}" for s in rag_sources)
            print(f"[RAG] Retrieved {len(rag_sources)} context chunks.")

        doc = Document(page_content=text_to_embed, metadata=metadata)
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        chunks = splitter.split_documents([doc])
        if chunks:
            vector_store.add_documents(chunks)
            print(f"[RAG] Indexed {len(chunks)} new chunk(s) into local vector store.")
    except Exception as e:
        print(f"[RAG] Vector store notice: {e}")

    return rag_context, rag_sources


# ==============================================================================
# 2. MULTI-TIER AI INFERENCE PIPELINE (NVIDIA NIM -> Ollama -> Static Analyzer)
# ==============================================================================
# Tier 1 (Primary): NVIDIA NIM Cloud GPU Inference (fast, high-accuracy JSON).
# Tier 2 (Fallback 1): Local Ollama (offline privacy fallback).
# Tier 3 (Fallback 2): Rule-based Static Analyzer (guarantees zero downtime).
def analyze_code_with_llm(code: str, rag_context: str = "", rag_sources: Optional[list] = None) -> dict:
    lines = code.split("\n")
    numbered_code = "\n".join(f"{i + 1}: {line}" for i, line in enumerate(lines))

    code_prompt = f"Here is the code to review:\n\n{numbered_code}"
    if rag_context:
        code_prompt += f"\n\n[Retrieved Context from Vector Store]:\n{rag_context}\n"

    # 1. Primary: NVIDIA NIM API
    raw_nim = call_nvidia_nim(code_prompt)
    if raw_nim:
        parsed = extract_and_validate_json(raw_nim)
        if parsed:
            print(f"[NVIDIA NIM] Success! Found {len(parsed['issues'])} issues.")
            parsed["code"] = code
            parsed["backend"] = "nvidia-nim"
            parsed["ragSources"] = rag_sources or []
            return parsed

    # 2. Fallback 1: Local Ollama LLM
    raw_ollama = call_ollama(code_prompt)
    if raw_ollama:
        parsed = extract_and_validate_json(raw_ollama)
        if parsed:
            print(f"[Ollama Fallback] Success! Found {len(parsed['issues'])} issues.")
            parsed["code"] = code
            parsed["backend"] = "ollama"
            parsed["ragSources"] = rag_sources or []
            return parsed

    # 3. Fallback 2: Static Rule-based Code Analyzer
    print("[AI Review] Fallback to Static Rule-based Code Analyzer...")
    static_result = analyze_code_statically(code)
    static_result["code"] = code
    static_result["backend"] = "static-analyzer"
    static_result["ragSources"] = rag_sources or []
    return static_result


# --- PYDANTIC MODELS ---
class ReceiverData(BaseModel):
    id: int
    providedId: Optional[str] = "DEFAULT_ID"
    code: str
    additionalInformation: Optional[str] = "No info provided"
    processedText: Optional[str] = ""


class QueryRequest(BaseModel):
    question: str
    top_k: int = 3
    code: Optional[str] = None
    issues: Optional[list] = None


def analyze_code_statically(code: str) -> dict:
    lines = code.split("\n")
    issues = []
    highlights = []

    security_count = 0
    bugs_count = 0
    quality_count = 0
    improvements_count = 0

    for i, line in enumerate(lines):
        line_num = i + 1
        line_lower = line.lower()

        if ("select" in line_lower or "insert" in line_lower or "update" in line_lower or "delete" in line_lower) and \
           ("+" in line_lower or "%" in line_lower or "concat" in line_lower or "{" in line_lower):
            security_count += 1
            issues.append({
                "id": f"sec-{line_num}",
                "agent": "Security Agent",
                "severity": "critical",
                "line": line_num,
                "title": "Potential SQL Injection",
                "description": "Direct string concatenation or formatting inside a SQL query allows potential SQL injection attacks. Use parameterized queries or prepared statements instead.",
                "oldCode": line.strip(),
                "newCode": "// Use prepared statements or query builder instead"
            })
            highlights.append({"line": line_num, "severity": "critical"})

        elif any(secret_key in line_lower for secret_key in ["password =", "passwd =", "secret =", "api_key =", "apikey =", "token ="]) and \
             any(quote in line for quote in ["\"", "'"]):
            security_count += 1
            issues.append({
                "id": f"sec-secret-{line_num}",
                "agent": "Security Agent",
                "severity": "critical",
                "line": line_num,
                "title": "Hardcoded Credential / Secret Key",
                "description": "A hardcoded secret, token, or password was detected in the code source. Load secrets from environment variables.",
                "oldCode": line.strip(),
                "newCode": "String secretKey = System.getenv(\"API_SECRET_KEY\");"
            })
            highlights.append({"line": line_num, "severity": "critical"})

        elif "system.out.print" in line_lower or "console.log" in line_lower or ("print(" in line_lower and "logging" not in line_lower):
            quality_count += 1
            issues.append({
                "id": f"qual-{line_num}",
                "agent": "Code Quality",
                "severity": "warning",
                "line": line_num,
                "title": "Use Loggers Instead of Console Print",
                "description": "Avoid writing direct outputs to stdout/stderr. Use a standard logging framework.",
                "oldCode": line.strip(),
                "newCode": "logger.info(\"Message\");"
            })
            highlights.append({"line": line_num, "severity": "warning"})

        elif "." in line and not any(kw in line_lower for kw in ["if", "return", "new", "import", "package", "class", "public", "private", "protected", "void"]) and \
             any(char.isalnum() for char in line) and \
             ("getname()" in line_lower or "getvalue()" in line_lower or "user." in line_lower or "data." in line_lower):
            bugs_count += 1
            issues.append({
                "id": f"bug-{line_num}",
                "agent": "Bug Detection",
                "severity": "warning",
                "line": line_num,
                "title": "Potential Null Pointer Reference",
                "description": "Accessing properties on an object without verification could lead to a Null Pointer Exception.",
                "oldCode": line.strip(),
                "newCode": "if (object != null) {\n    " + line.strip() + "\n}"
            })
            highlights.append({"line": line_num, "severity": "warning"})

        elif "for (int i =" in line_lower or "for i in range(" in line_lower:
            improvements_count += 1
            issues.append({
                "id": f"imp-{line_num}",
                "agent": "Improvement Suggestions",
                "severity": "info",
                "line": line_num,
                "title": "Use Modern Iterators / Collections Loop",
                "description": "Consider using modern enhanced loops, streams, or list comprehensions.",
                "oldCode": line.strip(),
                "newCode": "// For example, use: list.forEach(item -> process(item));"
            })
            highlights.append({"line": line_num, "severity": "info"})

    if not issues:
        improvements_count += 1
        issues.append({
            "id": "imp-1",
            "agent": "Improvement Suggestions",
            "severity": "info",
            "line": 1,
            "title": "Add Documentation / Docstrings",
            "description": "This file is clean, but could benefit from class/method level documentation.",
            "oldCode": code.split("\n")[0][:60] if code else "",
            "newCode": "/**\n * Description of class/method responsibilities.\n */"
        })
        highlights.append({"line": 1, "severity": "info"})

    return {
        "code": code,
        "highlights": highlights,
        "issues": issues,
        "metrics": {
            "security": security_count,
            "bugs": bugs_count,
            "quality": quality_count,
            "improvements": improvements_count
        }
    }


# ==============================================================================
# 3. FASTAPI ENDPOINTS (Called by Spring Boot on http://localhost:8000)
# ==============================================================================

# --- ENDPOINT 1: DATA INGESTION & RAG CODE REVIEW (JSON from /api/test/save) ---
@app.post("/api/ingest")
async def receive_from_spring(data: ReceiverData):
    """
    1. Receives pasted code + metadata from Spring Boot.
    2. Runs local RAG: retrieves top-k matching OWASP/code rules & indexes this snippet.
    3. Calls NVIDIA NIM (with Ollama/Static fallback) and returns structured JSON issues.
    """
    print(f"\n[E2E Request] Received data from Spring Boot for ID: {data.id} (Provided: {data.providedId})")

    text_to_embed = data.processedText if data.processedText else data.code
    metadata = {
        "original_id": data.id,
        "provided_id": data.providedId,
        "raw_code": data.code,
        "filename": data.providedId,
        "source_type": "code_snippet"
    }

    rag_context, rag_sources = index_and_retrieve_rag(text_to_embed, data.code, metadata)
    return analyze_code_with_llm(data.code, rag_context=rag_context, rag_sources=rag_sources)


# --- ENDPOINT 2: MULTIMODAL FILE UPLOAD (PDF, SCREENSHOT, CODE FILE from /api/test/upload) ---
@app.post("/api/ingest-file")
async def ingest_uploaded_file(
    file: UploadFile = File(...),
    providedId: str = Form("UPLOAD_FILE")
):
    """
    1. Detects file type:
       - PDF -> extracts text page-by-page using pypdf.
       - Image/Screenshot -> extracts clean code using NVIDIA NIM Vision model.
       - Code file -> decodes UTF-8 source text directly.
    2. Indexes extracted chunks locally and retrieves relevant RAG context.
    3. Runs multi-agent AI code review and returns issues + ragSources + extracted code.
    """
    filename = file.filename or "uploaded_file"
    ext = os.path.splitext(filename)[1].lower()
    content_type = (file.content_type or "").lower()
    raw_bytes = await file.read()

    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    print(f"\n[Multimodal RAG] Processing '{filename}' ({content_type}, {len(raw_bytes)} bytes)")

    if ext == ".pdf" or "pdf" in content_type:
        source_type = "pdf"
        extracted_code = extract_text_from_pdf(raw_bytes)
        if not extracted_code.strip():
            raise HTTPException(status_code=400, detail="No readable text found in the PDF.")
    elif ext in [".png", ".jpg", ".jpeg", ".webp", ".bmp"] or content_type.startswith("image/"):
        source_type = "screenshot"
        extracted_code = extract_code_from_image(raw_bytes, content_type)
    else:
        source_type = "code_file"
        try:
            extracted_code = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            extracted_code = raw_bytes.decode("latin-1", errors="replace")

    metadata = {
        "provided_id": providedId,
        "filename": filename,
        "source_type": source_type,
        "raw_code": extracted_code
    }

    rag_context, rag_sources = index_and_retrieve_rag(extracted_code, extracted_code, metadata)
    review = analyze_code_with_llm(extracted_code, rag_context=rag_context, rag_sources=rag_sources)
    review["fileName"] = filename
    review["sourceType"] = source_type
    return review


# --- ENDPOINT 3: CONTEXT-AWARE RAG Q&A (from /api/test/query) ---
@app.post("/api/query")
async def query_vector_store(request: QueryRequest):
    """
    1. Embeds the user's question + current code snippet locally.
    2. Retrieves top-k supporting rules/chunks from the local vector store.
    3. Sends Current Code + Detected Issues + Retrieved RAG Context to NVIDIA NIM
       (with Ollama fallback) to generate a direct, code-specific answer.
    """
    print(f"\n[RAG Q&A] Received question: '{request.question}'")

    try:
        vector_store = get_vector_store()
        search_query = f"{request.question}\n{request.code[:300]}" if request.code else request.question
        matched_docs = vector_store.similarity_search_with_score(search_query, k=request.top_k)

        results = []
        context_blocks = []
        for doc, score in matched_docs:
            source_name = doc.metadata.get("filename") or doc.metadata.get("rule_id") or doc.metadata.get("provided_id") or "Knowledge Base"
            results.append({
                "matched_text": doc.page_content,
                "score": round(float(score), 4),
                "metadata": {
                    "db_id": doc.metadata.get("original_id"),
                    "spring_id": doc.metadata.get("provided_id"),
                    "filename": source_name,
                    "source_type": doc.metadata.get("source_type", "code_history"),
                    "associated_code": doc.metadata.get("raw_code"),
                }
            })
            context_blocks.append(f"[Source: {source_name}]\n{doc.page_content}")

        current_code_section = ""
        if request.code:
            current_code_section = f"Current Code Being Reviewed:\n```\n{request.code}\n```\n\n"
        if request.issues:
            issues_summary = "\n".join(
                f"- Line {iss.get('line', '?')} [{iss.get('severity', 'info')}]: {iss.get('title', '')} — {iss.get('description', '')}"
                for iss in request.issues[:10]
            )
            current_code_section += f"Detected Issues in Current Code:\n{issues_summary}\n\n"

        rag_prompt = (
            f"{current_code_section}"
            f"Supporting Context retrieved from RAG Knowledge Base:\n\n"
            f"{chr(10).join(context_blocks)}\n\n"
            f"User Question: {request.question}\n\n"
            f"Answer the user's question directly about the Current Code Being Reviewed (and how to fix its issues, with corrected code if asked). "
            f"Use the Supporting Context only when relevant, and ignore any unrelated past files."
        )
        qa_sys = "You are a helpful senior software engineer answering questions about the user's current code, bugs, and fixes using RAG context."

        answer = call_nvidia_nim(rag_prompt, model_override=NVIDIA_QUESTION_MODEL, sys_prompt=qa_sys, json_mode=False)
        backend_used = "nvidia-nim"
        if not answer:
            answer = call_ollama(rag_prompt, sys_prompt=qa_sys, json_mode=False)
            backend_used = "ollama"
        if not answer:
            answer = "Retrieved relevant context from local vector store, but no LLM backend was reachable to summarize it."
            backend_used = "retrieval-only"

        return {
            "status": "Success",
            "query": request.question,
            "answer": answer,
            "backend": backend_used,
            "matches": results
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search pipeline error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    print("\n[Server] Starting FastAPI server on http://127.0.0.1:8000 ...")
    uvicorn.run("Spring_Python:app", host="127.0.0.1", port=8000, reload=True)
