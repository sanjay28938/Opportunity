# Local AI Infrastructure

**Scope:** The OpportunityAI agent system runs entirely on the local host. No hosted model API is called. No user data leaves the machine.

---

## 1. Host profile (verified 2026-12-10)

| Item | Value |
|---|---|
| CPU | Intel Core i5-12450H (8C/12T) |
| RAM | 15.6 GB |
| GPU | NVIDIA RTX 2050, 4 GB VRAM |
| Free disk | ~42 GB |
| OS | Windows 11 (bash/win32 environment) |
| Python | 3.13 (backend venv) |
| Ollama | Not installed at verification time |
| Docker/Podman/WSL | Not available |

This host comfortably runs a quantized 3B-parameter generation model on CPU with partial GPU offload, plus a small embedding model.

---

## 2. Runtime topology

```text
FastAPI backend
  └─ app/assistant/llm.py
       ├─ Ollama provider        http://127.0.0.1:11434
       ├─ llama.cpp provider      http://127.0.0.1:8080 (OpenAI-compatible)
       └─ Deterministic fallback  in-process, no network
```

- Providers are probed in order; the first healthy one is used.
- Base URLs are validated to resolve to loopback (`127.0.0.1`, `localhost`, `::1`). A non-loopback URL fails closed unless `AGENT_ALLOW_REMOTE_MODEL=true` is explicitly set (default false).
- A circuit breaker opens after repeated failures and re-probes after a cooldown.
- Timeouts are bounded; output length is capped.
- If no provider is healthy, the orchestrator still answers from verified knowledge and read-only tools and labels the response as deterministic fallback.

---

## 3. Models

| Purpose | Recommended | Size | Alternate |
|---|---|---|---|
| Generation | `qwen2.5:3b-instruct` (Q4_K_M) | ~2.0 GB | `llama3.2:3b-instruct`, `phi3.5:mini` |
| Embeddings | `nomic-embed-text` | ~274 MB | `all-minilm` |

See `MODEL_SELECTION_REPORT.md` for the evaluation rationale.

---

## 4. Isolation and privacy

- The system never calls Gemini, OpenAI, Anthropic, or any remote endpoint for inference.
- The existing `AI_MOCK_MODE=true` Gemini path is untouched and not used by the assistant.
- Retrieved knowledge is local curated content and database rows, filtered by role/tenant before scoring.
- Secrets, tokens, and `.env` values are redacted from prompts, logs, tool args, and audit records.
- The agent state DB (`backend/.runtime/agent_system.db`) is local SQLite.

---

## 5. Failure modes

| Condition | Result |
|---|---|
| Ollama absent | llama.cpp probe, else deterministic fallback |
| Model not pulled | Provider reports model-missing; fallback used; status shown in UI |
| Model slow/timed out | Timeout → circuit breaker → fallback; warning returned |
| Embedding model absent | Deterministic hash embeddings; retrieval still works |
| GPU unavailable | CPU inference |
| Out of memory | Smaller context / CPU; fallback if degraded |

---

## 6. Configuration (environment)

| Variable | Default | Meaning |
|---|---|---|
| `AGENT_ENABLED` | `true` | Master switch |
| `AGENT_MODEL_PROVIDER` | `auto` | `auto`, `ollama`, `llamacpp`, `deterministic` |
| `AGENT_MODEL_BASE_URL` | `http://127.0.0.1:11434` | Loopback only unless override |
| `AGENT_MODEL_NAME` | `qwen2.5:3b-instruct` | Generation model |
| `AGENT_EMBEDDING_MODEL` | `nomic-embed-text` | Embedding model |
| `AGENT_ALLOW_REMOTE_MODEL` | `false` | Explicit remote override (not recommended) |
| `AGENT_REQUEST_TIMEOUT_S` | `30` | Model call timeout |
| `AGENT_MAX_OUTPUT_TOKENS` | `768` | Output cap |
| `AGENT_RATE_LIMIT_PER_MIN` | `20` | Per-user turns/min |
| `AGENT_DB_PATH` | `backend/.runtime/agent_system.db` | Isolated state DB |
| `AGENT_MAX_INPUT_CHARS` | `4000` | Input cap |

Vars are read from the backend settings with safe defaults; they do not alter existing Main settings.

---

## 7. Capacity and expectations

- 3B Q4 on this host: roughly 8–20 tokens/s CPU, faster with GPU offload; sufficient for short explanations, diagnostics, and tool planning.
- Answers are grounded in retrieved content; the model is not trusted as a source of platform facts.
- Long tasks are decomposed into bounded steps; the model never executes writes directly.

---

## 8. Operator steps (summary)

1. Install Ollama (see `AI_RUNTIME_SETUP.md`).
2. `ollama pull qwen2.5:3b-instruct`
3. `ollama pull nomic-embed-text`
4. Ensure Ollama listens on `127.0.0.1:11434`.
5. Start the backend; check `GET /assistant/health` and the UI status bar.
6. If models are missing, the system degrades gracefully to deterministic mode.
