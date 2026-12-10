# AI Runtime Setup

**Goal:** Install and operate the local model runtime for the OpportunityAI agent system. All inference stays on this machine.

---

## 1. Install Ollama (Windows)

Preferred: install from the official package.

```powershell
winget install --id Ollama.Ollama -e
```

Alternative (standalone zip, no installer): download `ollama-windows-amd64.zip` from the [latest GitHub release](https://github.com/ollama/ollama/releases/latest), extract it, and start the runtime with the extracted `ollama.exe serve` (or `ollama serve`).

Alternative (when `winget` is unavailable): download `OllamaSetup.exe` from https://ollama.com/download and run it. Verify the Authenticode signature `Valid`, then install silently with `/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP-` (Inno Setup) or `/S` (NSIS). The installer starts Ollama as a background service on `http://127.0.0.1:11434`; if not, run `%LOCALAPPDATA%\Programs\Ollama\ollama.exe serve`.

Verified artifact used for this deployment:

| Field | Value |
|---|---|
| File | `OllamaSetup.exe` |
| Size | 2,027,628,024 bytes (matches server `Content-Length`) |
| Product version | `0.40.21` |
| Authenticode | `Valid`, `CN=Ollama Inc., O=Ollama Inc., L=Toronto, S=Ontario, C=CA` |
| SHA-256 | `613C3D713A2B2E40A24782A96A36748260E147C847D7BE2D38A1666752DB5CD2` |
| Installer engine | Inno Setup |

Verify before installing:

```powershell
Get-AuthenticodeSignature .\OllamaSetup.exe | Select-Object Status
Get-FileHash -Algorithm SHA256 .\OllamaSetup.exe
```

Verify:

```powershell
ollama --version
ollama list
curl http://127.0.0.1:11434/api/tags
```

> The system never contacts a hosted AI service. Ollama itself only downloads model weights when you explicitly `pull`.

---

## 2. Pull models

```powershell
ollama pull qwen2.5:3b-instruct
ollama pull nomic-embed-text
```

Optional alternates:

```powershell
ollama pull llama3.2:3b-instruct
ollama pull phi3.5:mini
```

Disk: ~2.3 GB for the primary pair.

**Verified on 2026-12-10:** both models are pulled on this host (`ollama list` reports `qwen2.5:3b-instruct` and `nomic-embed-text:latest`). If `ollama` is not on your PATH, use `%LOCALAPPDATA%\Programs\Ollama\ollama.exe` for every command above.

---

## 3. Ensure loopback binding

Ollama binds to `127.0.0.1:11434` by default. If you changed it, restore loopback:

```powershell
setx OLLAMA_HOST 127.0.0.1:11434
```

The agent refuses non-loopback model URLs unless `AGENT_ALLOW_REMOTE_MODEL=true` is explicitly set.

---

## 4. Configure the backend

Add to `backend/.env` (development only; do not overwrite existing security settings):

```env
AGENT_ENABLED=true
AGENT_MODEL_PROVIDER=auto
AGENT_MODEL_BASE_URL=http://127.0.0.1:11434
AGENT_MODEL_NAME=qwen2.5:3b-instruct
AGENT_EMBEDDING_MODEL=nomic-embed-text
AGENT_ALLOW_REMOTE_MODEL=false
```

Do **not** change `ENVIRONMENT`, `AI_MOCK_MODE`, or `ALLOW_UNSAFE_HOST_EXECUTION`.

---

## 5. Verify integration

Start the backend:

```powershell
cd D:\Opportunity\backend
venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Check agent health (requires a valid bearer token for a student/college_admin/head_admin):

```powershell
curl -H "Authorization: Bearer <token>" http://127.0.0.1:8000/assistant/health
```

Expected shape: `model` (`provider`, `model`, `model_available`, `fallback_active`, `loopback`), `embedding` (`model`, `backend`, `model_available`), and `knowledge` counts. A correctly installed runtime reports `model_available=true`, `fallback_active=false` and `embedding.backend="ollama"` after the first index/search.

**Cold-start note:** the first request to a model that is not resident can exceed the application's 30 s model timeout (measured ~196 s for the first `qwen2.5:3b-instruct` load on an RTX 2050). Pre-warm both models before live traffic:

```powershell
ollama run qwen2.5:3b-instruct "ready"
curl -X POST http://127.0.0.1:11434/api/embed -H "Content-Type: application/json" -d '{"model":"nomic-embed-text","input":["warm up"]}'
```

Warm generation measured ~12 s from Ollama and ~1.5 s for an in-application turn. Until a model is resident, the assistant deliberately reports `fallback_active=true` and answers from permission-filtered knowledge instead of failing.

Start the frontend:

```powershell
cd D:\Opportunity\frontend
npm run dev
```

Open `/assistant`. The status bar shows the active model or deterministic fallback.

---

## 6. llama.cpp alternative (optional)

If you prefer llama.cpp:

```powershell
# OpenAI-compatible server on loopback
llama-server -m <model>.gguf --host 127.0.0.1 --port 8080
```

Set:

```env
AGENT_MODEL_PROVIDER=llamacpp
AGENT_MODEL_BASE_URL=http://127.0.0.1:8080
```

---

## 7. Deterministic mode (no model)

If Ollama is unavailable, leave `AGENT_MODEL_PROVIDER=auto`. The system:

- detects that no provider is healthy,
- answers from retrieved knowledge and read-only tools,
- marks the response `fallback_active=true`,
- keeps working for explanations, navigation, progress, and curated diagnostics.

No configuration change is required.

---

## 8. Operational checks

| Check | Command |
|---|---|
| Ollama running | `curl http://127.0.0.1:11434/api/tags` |
| Models present | `ollama list` |
| Agent health | `GET /assistant/health` |
| Backend tests | `venv\Scripts\python.exe -m pytest tests -q` |
| Frontend typecheck | `npx tsc --noEmit` |
| Frontend build | `npm run build` |

---

## 9. Security notes

- Inference is local; no prompt or document is transmitted externally.
- Model URLs are loopback-validated.
- Prompt-injection screening and permission-filtered retrieval are always on.
- The model never approves writes; approvals are a separate authenticated action.
- Secrets are redacted from prompts, logs, and audit.

---

## 10. Troubleshooting

| Symptom | Fix |
|---|---|
| `model_available=false` | `ollama pull qwen2.5:3b-instruct`; confirm service on 11434 |
| Slow answers | Reduce `AGENT_MAX_OUTPUT_TOKENS`; ensure GPU layers enabled |
| Out of memory | Use CPU; smaller model; lower context |
| `fallback_active=true` persist | Start Ollama or set provider manually |
| Embeddings show `deterministic` after model install | The index was built earlier; call `POST /assistant/knowledge/reindex` as head admin (a one-time automatic upgrade also runs when the first search detects an Ollama backend) |
| 403 on `/assistant/*` | Role must be student/college_admin/head_admin; HR roles are denied |
| 429 | Per-user agent rate limit; wait or raise `AGENT_RATE_LIMIT_PER_MIN` |
