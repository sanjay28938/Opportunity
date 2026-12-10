# Model Selection Report

**Decision date:** 2026-12-10
**Constraint:** 100% local, free, open-source; no hosted AI; runs on a 15.6 GB RAM / RTX 2050 4 GB host.

---

## 1. Requirements

- Instruction-following for grounded explanations and tool planning.
- Small enough for CPU + 4 GB VRAM, leaving headroom for the OS, FastAPI, and SQLite.
- Permissive license for local use.
- Works with Ollama (GGUF) for easy local operation, with llama.cpp compatibility.
- Separate embedding model for retrieval.

---

## 2. Candidates evaluated

| Model | Params | Quant size | License | Strengths | Weaknesses | Verdict |
|---|---|---|---|---|---|---|
| `qwen2.5:3b-instruct` | 3B | ~2.0 GB | Apache-2.0 | Strong instruction following, multilingual, good structured output, fits CPU/GPU | Not a reasoning heavyweight | **Primary** |
| `llama3.2:3b-instruct` | 3B | ~2.0 GB | Llama 3.2 Community | Solid general chat, good tool-ish behavior | License has usage terms; slightly weaker JSON discipline | Alternate |
| `phi3.5:mini` | 3.8B | ~2.2 GB | MIT | Strong reasoning-per-size, MIT | Occasional verbose output | Alternate |
| `gemma2:2b` | 2B | ~1.6 GB | Gemma Terms | Very fast | Restrictive terms; weaker instruction following | Not preferred |
| `mistral:7b-instruct` | 7B | ~4.1 GB | Apache-2.0 | High quality | Too large for 4 GB VRAM; slow on CPU | Rejected for host |
| `qwen2.5:7b-instruct` | 7B | ~4.4 GB | Apache-2.0 | Better reasoning | Exceeds comfortable VRAM; slow CPU | Rejected for host |

Embeddings:

| Model | Size | License | Verdict |
|---|---|---|---|
| `nomic-embed-text` | ~274 MB | Apache-2.0 | **Primary** |
| `all-minilm` | ~46 MB | Apache-2.0 | Lightweight alternate |
| Deterministic hash embedding | 0 | in-repo | Mandatory fallback |

---

## 3. Selection

- **Generation:** `qwen2.5:3b-instruct` (Q4_K_M).
- **Embeddings:** `nomic-embed-text`.
- **Fallbacks:** `llama3.2:3b-instruct`, `phi3.5:mini`; deterministic embeddings always available.

Rationale: best balance of instruction following, structured-output reliability, memory footprint, and permissive licensing for this hardware. The agent uses the model for language and bounded planning only; platform facts come from retrieval and tools, reducing reliance on raw model knowledge.

---

## 4. Expected performance on this host

| Metric | Estimate |
|---|---|
| Model load | 2–6 s |
| Generation speed | ~8–20 tok/s (CPU), faster with GPU layers |
| Typical answer | 150–500 tokens, 10–40 s worst case |
| Embedding | fast (<100 ms/chunk) |
| Memory | ~3–4 GB for generation + ~0.5 GB embeddings |

Timeouts and the circuit breaker protect UX; deterministic fallback guarantees answers when the model is unavailable.

---

## 5. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Hallucinated platform facts | Ground every fact in retrieval/tools; label suggestions |
| Slow CPU inference | Bounded tokens/timeouts; concise prompts; fallback |
| VRAM pressure | CPU offload; small model; configurable |
| Model unavailable | Deterministic composer + honest status |
| Embedding model missing | Hash embeddings; hybrid keyword scoring |
| License drift | Pin model tags; document licenses; no redistribution of weights |

---

## 6. Non-goals

- No hosted inference.
- No fine-tuning in this release (option documented, not required).
- No model weights vendored into the repo.
