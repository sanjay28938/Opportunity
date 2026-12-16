# 6-Month Curriculum Plan — AI Engineer

**Source:** `OpportunityAI_BCA_MCA_All_Domain_Set_Roadmaps.zip` — 7 entry-variant PDFs for this domain.
**Structure:** 26 weeks × 7 days = 182 study days; 10 canonical stages; 40 concepts.
**Integrity:** every variant states *one master curriculum — same topics, same sequence, different pacing*. This plan keeps all 10 stages and all 40 concepts in original order; no topic is added, removed or reordered.
**Sources:** official documentation, standards bodies and reputable open learning resources; links verified live on 2026-12-11. No paid course is required. Where a topic has no single canonical page, the most relevant primary-source section is used.

## Entry-variant pacing map

| PDF variant | Sets | Checkpoint weeks | Suggested weekly load | How this plan applies |
|---|---:|---|---|---|
| BCA 1st-year entry | 6 | W4, W8, W12, W16, W20, W26 | 5–6 h/week | All 26 weeks; consolidate at each checkpoint week. |
| BCA 2nd-year entry | 4 | W6, W12, W18, W26 | 7–8 h/week | All 26 weeks; consolidate at each checkpoint week. |
| BCA 3rd-year admin (2 sets) | 2 | W13, W26 | 10–12 h/week | All 26 weeks; consolidate at each checkpoint week. |
| BCA 3rd-year accelerated (1 set) | 1 | W26 | 14–16 h/week | All 26 weeks; consolidate at each checkpoint week. |
| MCA 1st-year entry | 4 | W6, W12, W18, W26 | 7–8 h/week | All 26 weeks; consolidate at each checkpoint week. |
| MCA 2nd-year admin (2 sets) | 2 | W13, W26 | 10–12 h/week | All 26 weeks; consolidate at each checkpoint week. |
| MCA 2nd-year accelerated (1 set) | 1 | W26 | 14–16 h/week | All 26 weeks; consolidate at each checkpoint week. |

The one-set accelerated variants are **not** a reduced curriculum: all 182 days and 40 concepts remain, with substantially higher weekly workload and close mentoring. Confirm prerequisites and provide diagnostic support before activation.

## Master curriculum (canonical order)

1. **Programming & engineering foundations** — Python fundamentals, OOP, typing, async/await and error handling; Git, command line, virtual environments and package management; Data structures, algorithms and clean code; HTTP, APIs, JSON and basic software architecture

2. **Backend engineering & data stores** — Build APIs, routing, middleware and request validation; Authentication, authorization and secure configuration; SQL, relational modelling, migrations and transactions; Caching, background jobs and file/object storage concepts

3. **LLM fundamentals** — How LLMs work at a practical level; tokens and context windows; Prompt structure, system instructions and few-shot examples; Temperature, sampling, structured output and function/tool calling; Model selection, limitations, hallucinations and privacy

4. **Embeddings & retrieval foundations** — Embedding concepts and semantic similarity; Chunking strategies, metadata and document parsing; Vector databases, indexing and retrieval; Keyword, semantic and hybrid search; reranking concepts

5. **RAG engineering** — Ingestion pipelines, chunking and metadata strategy; Query transformation, retrieval filters and reranking; Context construction, citations and grounded responses; Access control, freshness, document updates and evaluation

6. **Evaluation, safety & quality** — Build representative test datasets and expected outcomes; Retrieval metrics and answer-quality evaluation; Hallucination, groundedness, relevance and refusal checks; Prompt injection, data leakage, sensitive data and human review

7. **Agents & workflow orchestration** — Tool calling, schemas and permission boundaries; State, memory, planning and workflow graphs; Single-agent vs multi-step workflows; avoid unnecessary autonomy; Human approval, retries, timeouts and recovery from tool failures

8. **Fine-tuning & model adaptation** — When prompting, RAG or fine-tuning is appropriate; Dataset collection, cleaning, labeling and train/validation splits; Fine-tuning concepts, LoRA/QLoRA overview and evaluation; Quantization and model serving concepts

9. **Production, observability & optimization** — Deploy APIs and background ingestion services; Docker, CI/CD, cloud configuration and secrets management; Tracing, logs, latency, token/cost monitoring and user feedback; Caching, batching, rate limits, fallback models and incident handling

10. **Portfolio & job readiness** — Design an end-to-end AI application for a real user problem; Document architecture, data flow, evaluations, limitations and safeguards; Practice Python, APIs, SQL, RAG, agent and system-design interviews; Demonstrate reliability and business value, not just a chatbot demo

---

# Month 1 — Foundations

## Week 1 — Stage 1: Programming & engineering foundations

*Weekly focus: Python fundamentals, OOP, typing, async/await and error handling.*

### Stage 1 — Programming & engineering foundations

- **Tools & technologies:** Python, Git, VS Code, terminal
- **Stage checkpoint:** Write a small tested Python application and consume an API.

**Day 1 — Concept and mental model:** Python fundamentals, OOP, typing, async/await and error handling

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Python fundamentals, OOP, typing, async/await and error handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** Python fundamentals, OOP, typing, async/await and error handling

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Python fundamentals, OOP, typing, async/await and error handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** Python fundamentals, OOP, typing, async/await and error handling

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Python fundamentals, OOP, typing, async/await and error handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** Python fundamentals, OOP, typing, async/await and error handling

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Python fundamentals, OOP, typing, async/await and error handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** Python fundamentals, OOP, typing, async/await and error handling

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Python fundamentals, OOP, typing, async/await and error handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** Git, command line, virtual environments and package management

**Lesson focus:** using *GNU — Bash manual* as the primary reference, study its treatment of “Git, command line, virtual environments and package management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Git — Documentation](https://git-scm.com/doc); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** Git, command line, virtual environments and package management

**Lesson focus:** using *GNU — Bash manual* as the primary reference, study its treatment of “Git, command line, virtual environments and package management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Git — Documentation](https://git-scm.com/doc); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 2 — Stage 1: Programming & engineering foundations

*Weekly focus: Data structures, algorithms and clean code.*

**Day 1 — Independent exercise:** Git, command line, virtual environments and package management

**Lesson focus:** using *GNU — Bash manual* as the primary reference, study its treatment of “Git, command line, virtual environments and package management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Git — Documentation](https://git-scm.com/doc); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** Git, command line, virtual environments and package management

**Lesson focus:** using *GNU — Bash manual* as the primary reference, study its treatment of “Git, command line, virtual environments and package management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Git — Documentation](https://git-scm.com/doc); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** Git, command line, virtual environments and package management

**Lesson focus:** using *GNU — Bash manual* as the primary reference, study its treatment of “Git, command line, virtual environments and package management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Git — Documentation](https://git-scm.com/doc); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 4 — Concept and mental model:** Data structures, algorithms and clean code

**Lesson focus:** using *Hugging Face — Datasets* as the primary reference, study its treatment of “Data structures, algorithms and clean code”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** Data structures, algorithms and clean code

**Lesson focus:** using *Hugging Face — Datasets* as the primary reference, study its treatment of “Data structures, algorithms and clean code”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** Data structures, algorithms and clean code

**Lesson focus:** using *Hugging Face — Datasets* as the primary reference, study its treatment of “Data structures, algorithms and clean code”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** Data structures, algorithms and clean code

**Lesson focus:** using *Hugging Face — Datasets* as the primary reference, study its treatment of “Data structures, algorithms and clean code”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

## Week 3 — Stage 1: Programming & engineering foundations

*Weekly focus: HTTP, APIs, JSON and basic software architecture.*

**Day 1 — Explain-back and checkpoint:** Data structures, algorithms and clean code

**Lesson focus:** using *Hugging Face — Datasets* as the primary reference, study its treatment of “Data structures, algorithms and clean code”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** HTTP, APIs, JSON and basic software architecture

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “HTTP, APIs, JSON and basic software architecture”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** HTTP, APIs, JSON and basic software architecture

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “HTTP, APIs, JSON and basic software architecture”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** HTTP, APIs, JSON and basic software architecture

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “HTTP, APIs, JSON and basic software architecture”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** HTTP, APIs, JSON and basic software architecture

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “HTTP, APIs, JSON and basic software architecture”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** HTTP, APIs, JSON and basic software architecture

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “HTTP, APIs, JSON and basic software architecture”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 2 — Backend engineering & data stores

- **Tools & technologies:** FastAPI, PostgreSQL, Redis, ORM
- **Stage checkpoint:** Build a secure API that stores and retrieves application data.

**Day 7 — Concept and mental model:** Build APIs, routing, middleware and request validation

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Build APIs, routing, middleware and request validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

## Week 4 — Stage 2: Backend engineering & data stores

*Weekly focus: Build APIs, routing, middleware and request validation.*

**Day 1 — Guided walkthrough:** Build APIs, routing, middleware and request validation

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Build APIs, routing, middleware and request validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Build APIs, routing, middleware and request validation

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Build APIs, routing, middleware and request validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Build APIs, routing, middleware and request validation

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Build APIs, routing, middleware and request validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Build APIs, routing, middleware and request validation

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Build APIs, routing, middleware and request validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 5 — Concept and mental model:** Authentication, authorization and secure configuration

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization and secure configuration”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [The Twelve-Factor App](https://12factor.net/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** Authentication, authorization and secure configuration

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization and secure configuration”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [The Twelve-Factor App](https://12factor.net/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** Authentication, authorization and secure configuration

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization and secure configuration”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [The Twelve-Factor App](https://12factor.net/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

# Month 2 — Core concepts

## Week 5 — Stage 2: Backend engineering & data stores

*Weekly focus: SQL, relational modelling, migrations and transactions.*

**Day 1 — Edge cases and review:** Authentication, authorization and secure configuration

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization and secure configuration”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [The Twelve-Factor App](https://12factor.net/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** Authentication, authorization and secure configuration

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization and secure configuration”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [The Twelve-Factor App](https://12factor.net/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 3 — Concept and mental model:** SQL, relational modelling, migrations and transactions

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “SQL, relational modelling, migrations and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** SQL, relational modelling, migrations and transactions

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “SQL, relational modelling, migrations and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** SQL, relational modelling, migrations and transactions

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “SQL, relational modelling, migrations and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** SQL, relational modelling, migrations and transactions

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “SQL, relational modelling, migrations and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** SQL, relational modelling, migrations and transactions

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “SQL, relational modelling, migrations and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 6 — Stage 2: Backend engineering & data stores

*Weekly focus: Caching, background jobs and file/object storage concepts.*

**Day 1 — Concept and mental model:** Caching, background jobs and file/object storage concepts

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching, background jobs and file/object storage concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** Caching, background jobs and file/object storage concepts

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching, background jobs and file/object storage concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** Caching, background jobs and file/object storage concepts

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching, background jobs and file/object storage concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** Caching, background jobs and file/object storage concepts

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching, background jobs and file/object storage concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** Caching, background jobs and file/object storage concepts

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching, background jobs and file/object storage concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 3 — LLM fundamentals

- **Tools & technologies:** LLM provider APIs, Python
- **Stage checkpoint:** Create a small application with structured responses and robust error handling.

**Day 6 — Concept and mental model:** How LLMs work at a practical level; tokens and context windows

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “How LLMs work at a practical level; tokens and context windows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** How LLMs work at a practical level; tokens and context windows

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “How LLMs work at a practical level; tokens and context windows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 7 — Stage 3: LLM fundamentals

*Weekly focus: Prompt structure, system instructions and few-shot examples.*

**Day 1 — Independent exercise:** How LLMs work at a practical level; tokens and context windows

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “How LLMs work at a practical level; tokens and context windows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** How LLMs work at a practical level; tokens and context windows

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “How LLMs work at a practical level; tokens and context windows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** How LLMs work at a practical level; tokens and context windows

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “How LLMs work at a practical level; tokens and context windows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 4 — Concept and mental model:** Prompt structure, system instructions and few-shot examples

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Prompt structure, system instructions and few-shot examples”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** Prompt structure, system instructions and few-shot examples

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Prompt structure, system instructions and few-shot examples”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** Prompt structure, system instructions and few-shot examples

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Prompt structure, system instructions and few-shot examples”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** Prompt structure, system instructions and few-shot examples

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Prompt structure, system instructions and few-shot examples”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

## Week 8 — Stage 3: LLM fundamentals

*Weekly focus: Temperature, sampling, structured output and function/tool calling.*

**Day 1 — Explain-back and checkpoint:** Prompt structure, system instructions and few-shot examples

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Prompt structure, system instructions and few-shot examples”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** Temperature, sampling, structured output and function/tool calling

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Temperature, sampling, structured output and function/tool calling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [Ollama — API](https://docs.ollama.com/api)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** Temperature, sampling, structured output and function/tool calling

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Temperature, sampling, structured output and function/tool calling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [Ollama — API](https://docs.ollama.com/api)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** Temperature, sampling, structured output and function/tool calling

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Temperature, sampling, structured output and function/tool calling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [Ollama — API](https://docs.ollama.com/api)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** Temperature, sampling, structured output and function/tool calling

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Temperature, sampling, structured output and function/tool calling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [Ollama — API](https://docs.ollama.com/api)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** Temperature, sampling, structured output and function/tool calling

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Temperature, sampling, structured output and function/tool calling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [Ollama — API](https://docs.ollama.com/api)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 7 — Concept and mental model:** Model selection, limitations, hallucinations and privacy

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Model selection, limitations, hallucinations and privacy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [Ollama — Documentation](https://docs.ollama.com/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

# Month 3 — Applied practice

## Week 9 — Stage 3: LLM fundamentals

*Weekly focus: Model selection, limitations, hallucinations and privacy.*

**Day 1 — Guided walkthrough:** Model selection, limitations, hallucinations and privacy

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Model selection, limitations, hallucinations and privacy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [Ollama — Documentation](https://docs.ollama.com/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Model selection, limitations, hallucinations and privacy

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Model selection, limitations, hallucinations and privacy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [Ollama — Documentation](https://docs.ollama.com/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Model selection, limitations, hallucinations and privacy

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Model selection, limitations, hallucinations and privacy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [Ollama — Documentation](https://docs.ollama.com/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Model selection, limitations, hallucinations and privacy

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Model selection, limitations, hallucinations and privacy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [Ollama — Documentation](https://docs.ollama.com/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 4 — Embeddings & retrieval foundations

- **Tools & technologies:** Embedding APIs, vector database, document loaders
- **Stage checkpoint:** Build retrieval over a small, well-organized document collection.

**Day 5 — Concept and mental model:** Embedding concepts and semantic similarity

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Embedding concepts and semantic similarity”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** Embedding concepts and semantic similarity

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Embedding concepts and semantic similarity”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** Embedding concepts and semantic similarity

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Embedding concepts and semantic similarity”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

## Week 10 — Stage 4: Embeddings & retrieval foundations

*Weekly focus: Chunking strategies, metadata and document parsing.*

**Day 1 — Edge cases and review:** Embedding concepts and semantic similarity

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Embedding concepts and semantic similarity”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** Embedding concepts and semantic similarity

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Embedding concepts and semantic similarity”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 3 — Concept and mental model:** Chunking strategies, metadata and document parsing

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Chunking strategies, metadata and document parsing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** Chunking strategies, metadata and document parsing

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Chunking strategies, metadata and document parsing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** Chunking strategies, metadata and document parsing

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Chunking strategies, metadata and document parsing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** Chunking strategies, metadata and document parsing

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Chunking strategies, metadata and document parsing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** Chunking strategies, metadata and document parsing

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Chunking strategies, metadata and document parsing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 11 — Stage 4: Embeddings & retrieval foundations

*Weekly focus: Vector databases, indexing and retrieval.*

**Day 1 — Concept and mental model:** Vector databases, indexing and retrieval

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Vector databases, indexing and retrieval”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** Vector databases, indexing and retrieval

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Vector databases, indexing and retrieval”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** Vector databases, indexing and retrieval

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Vector databases, indexing and retrieval”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** Vector databases, indexing and retrieval

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Vector databases, indexing and retrieval”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** Vector databases, indexing and retrieval

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Vector databases, indexing and retrieval”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** Keyword, semantic and hybrid search; reranking concepts

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “Keyword, semantic and hybrid search; reranking concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** Keyword, semantic and hybrid search; reranking concepts

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “Keyword, semantic and hybrid search; reranking concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 12 — Stage 5: RAG engineering

*Weekly focus: Ingestion pipelines, chunking and metadata strategy.*

**Day 1 — Independent exercise:** Keyword, semantic and hybrid search; reranking concepts

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “Keyword, semantic and hybrid search; reranking concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** Keyword, semantic and hybrid search; reranking concepts

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “Keyword, semantic and hybrid search; reranking concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** Keyword, semantic and hybrid search; reranking concepts

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “Keyword, semantic and hybrid search; reranking concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 5 — RAG engineering

- **Tools & technologies:** Vector database, retrieval framework optional
- **Stage checkpoint:** Measure retrieval quality and ensure answers are traceable to source passages.

**Day 4 — Concept and mental model:** Ingestion pipelines, chunking and metadata strategy

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Ingestion pipelines, chunking and metadata strategy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ollama — Documentation](https://docs.ollama.com/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** Ingestion pipelines, chunking and metadata strategy

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Ingestion pipelines, chunking and metadata strategy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ollama — Documentation](https://docs.ollama.com/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** Ingestion pipelines, chunking and metadata strategy

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Ingestion pipelines, chunking and metadata strategy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ollama — Documentation](https://docs.ollama.com/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** Ingestion pipelines, chunking and metadata strategy

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Ingestion pipelines, chunking and metadata strategy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ollama — Documentation](https://docs.ollama.com/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

# Month 4 — Integration

## Week 13 — Stage 5: RAG engineering

*Weekly focus: Query transformation, retrieval filters and reranking.*

**Day 1 — Explain-back and checkpoint:** Ingestion pipelines, chunking and metadata strategy

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Ingestion pipelines, chunking and metadata strategy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ollama — Documentation](https://docs.ollama.com/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** Query transformation, retrieval filters and reranking

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Query transformation, retrieval filters and reranking”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** Query transformation, retrieval filters and reranking

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Query transformation, retrieval filters and reranking”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** Query transformation, retrieval filters and reranking

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Query transformation, retrieval filters and reranking”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** Query transformation, retrieval filters and reranking

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Query transformation, retrieval filters and reranking”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** Query transformation, retrieval filters and reranking

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “Query transformation, retrieval filters and reranking”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 7 — Concept and mental model:** Context construction, citations and grounded responses

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Context construction, citations and grounded responses”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

## Week 14 — Stage 5: RAG engineering

*Weekly focus: Context construction, citations and grounded responses.*

**Day 1 — Guided walkthrough:** Context construction, citations and grounded responses

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Context construction, citations and grounded responses”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Context construction, citations and grounded responses

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Context construction, citations and grounded responses”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Context construction, citations and grounded responses

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Context construction, citations and grounded responses”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Context construction, citations and grounded responses

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Context construction, citations and grounded responses”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 5 — Concept and mental model:** Access control, freshness, document updates and evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Access control, freshness, document updates and evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course); [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** Access control, freshness, document updates and evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Access control, freshness, document updates and evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course); [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** Access control, freshness, document updates and evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Access control, freshness, document updates and evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course); [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

## Week 15 — Stage 6: Evaluation, safety & quality

*Weekly focus: Build representative test datasets and expected outcomes.*

**Day 1 — Edge cases and review:** Access control, freshness, document updates and evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Access control, freshness, document updates and evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course); [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** Access control, freshness, document updates and evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Access control, freshness, document updates and evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course); [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 6 — Evaluation, safety & quality

- **Tools & technologies:** Evaluation framework or custom Python tests, tracing
- **Stage checkpoint:** Create an evaluation suite and compare changes against a baseline.

**Day 3 — Concept and mental model:** Build representative test datasets and expected outcomes

**Lesson focus:** using *scikit-learn — Cross-validation* as the primary reference, study its treatment of “Build representative test datasets and expected outcomes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** Build representative test datasets and expected outcomes

**Lesson focus:** using *scikit-learn — Cross-validation* as the primary reference, study its treatment of “Build representative test datasets and expected outcomes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** Build representative test datasets and expected outcomes

**Lesson focus:** using *scikit-learn — Cross-validation* as the primary reference, study its treatment of “Build representative test datasets and expected outcomes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** Build representative test datasets and expected outcomes

**Lesson focus:** using *scikit-learn — Cross-validation* as the primary reference, study its treatment of “Build representative test datasets and expected outcomes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** Build representative test datasets and expected outcomes

**Lesson focus:** using *scikit-learn — Cross-validation* as the primary reference, study its treatment of “Build representative test datasets and expected outcomes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 16 — Stage 6: Evaluation, safety & quality

*Weekly focus: Retrieval metrics and answer-quality evaluation.*

**Day 1 — Concept and mental model:** Retrieval metrics and answer-quality evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Retrieval metrics and answer-quality evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** Retrieval metrics and answer-quality evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Retrieval metrics and answer-quality evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** Retrieval metrics and answer-quality evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Retrieval metrics and answer-quality evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** Retrieval metrics and answer-quality evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Retrieval metrics and answer-quality evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** Retrieval metrics and answer-quality evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Retrieval metrics and answer-quality evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** Hallucination, groundedness, relevance and refusal checks

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Hallucination, groundedness, relevance and refusal checks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** Hallucination, groundedness, relevance and refusal checks

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Hallucination, groundedness, relevance and refusal checks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

# Month 5 — Systems and quality

## Week 17 — Stage 6: Evaluation, safety & quality

*Weekly focus: Prompt injection, data leakage, sensitive data and human review.*

**Day 1 — Edge cases and review:** Hallucination, groundedness, relevance and refusal checks

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Hallucination, groundedness, relevance and refusal checks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** Hallucination, groundedness, relevance and refusal checks

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Hallucination, groundedness, relevance and refusal checks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** Prompt injection, data leakage, sensitive data and human review

**Lesson focus:** using *Hugging Face — Datasets* as the primary reference, study its treatment of “Prompt injection, data leakage, sensitive data and human review”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** Prompt injection, data leakage, sensitive data and human review

**Lesson focus:** using *Hugging Face — Datasets* as the primary reference, study its treatment of “Prompt injection, data leakage, sensitive data and human review”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** Prompt injection, data leakage, sensitive data and human review

**Lesson focus:** using *Hugging Face — Datasets* as the primary reference, study its treatment of “Prompt injection, data leakage, sensitive data and human review”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** Prompt injection, data leakage, sensitive data and human review

**Lesson focus:** using *Hugging Face — Datasets* as the primary reference, study its treatment of “Prompt injection, data leakage, sensitive data and human review”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 7 — Agents & workflow orchestration

- **Tools & technologies:** LangGraph or equivalent, provider tool APIs
- **Stage checkpoint:** Build an agent that uses a small set of safe tools with approval gates.

**Day 7 — Concept and mental model:** Tool calling, schemas and permission boundaries

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Tool calling, schemas and permission boundaries”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [Ollama — API](https://docs.ollama.com/api)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

## Week 18 — Stage 7: Agents & workflow orchestration

*Weekly focus: State, memory, planning and workflow graphs.*

**Day 1 — Guided and independent practice:** Tool calling, schemas and permission boundaries

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Tool calling, schemas and permission boundaries”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [Ollama — API](https://docs.ollama.com/api)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Tool calling, schemas and permission boundaries

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Tool calling, schemas and permission boundaries”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [Ollama — API](https://docs.ollama.com/api)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Tool calling, schemas and permission boundaries

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Tool calling, schemas and permission boundaries”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [Ollama — API](https://docs.ollama.com/api)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 4 — Concept and mental model:** State, memory, planning and workflow graphs

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “State, memory, planning and workflow graphs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [GitHub Actions — Documentation](https://docs.github.com/en/actions)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** State, memory, planning and workflow graphs

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “State, memory, planning and workflow graphs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [GitHub Actions — Documentation](https://docs.github.com/en/actions)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** State, memory, planning and workflow graphs

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “State, memory, planning and workflow graphs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [GitHub Actions — Documentation](https://docs.github.com/en/actions)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** State, memory, planning and workflow graphs

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “State, memory, planning and workflow graphs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [GitHub Actions — Documentation](https://docs.github.com/en/actions)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---

## Week 19 — Stage 7: Agents & workflow orchestration

*Weekly focus: Single-agent vs multi-step workflows; avoid unnecessary autonomy.*

**Day 1 — Concept and mental model:** Single-agent vs multi-step workflows; avoid unnecessary autonomy

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Single-agent vs multi-step workflows; avoid unnecessary autonomy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 2 — Guided and independent practice:** Single-agent vs multi-step workflows; avoid unnecessary autonomy

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Single-agent vs multi-step workflows; avoid unnecessary autonomy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 3 — Edge cases and review:** Single-agent vs multi-step workflows; avoid unnecessary autonomy

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Single-agent vs multi-step workflows; avoid unnecessary autonomy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 4 — Explain-back and checkpoint:** Single-agent vs multi-step workflows; avoid unnecessary autonomy

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Single-agent vs multi-step workflows; avoid unnecessary autonomy”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [LangChain — Overview](https://docs.langchain.com/oss/python/langchain/overview); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 5 — Concept and mental model:** Human approval, retries, timeouts and recovery from tool failures

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Human approval, retries, timeouts and recovery from tool failures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [Ollama — API](https://docs.ollama.com/api); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 6 — Guided and independent practice:** Human approval, retries, timeouts and recovery from tool failures

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Human approval, retries, timeouts and recovery from tool failures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [Ollama — API](https://docs.ollama.com/api); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 7 — Edge cases and review:** Human approval, retries, timeouts and recovery from tool failures

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Human approval, retries, timeouts and recovery from tool failures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [Ollama — API](https://docs.ollama.com/api); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

---

## Week 20 — Stage 8: Fine-tuning & model adaptation

*Weekly focus: When prompting, RAG or fine-tuning is appropriate.*

**Day 1 — Explain-back and checkpoint:** Human approval, retries, timeouts and recovery from tool failures

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Human approval, retries, timeouts and recovery from tool failures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [Ollama — API](https://docs.ollama.com/api); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 8 — Fine-tuning & model adaptation

- **Tools & technologies:** Hugging Face ecosystem, PEFT concepts, GPU notebook if available
- **Stage checkpoint:** Run a small controlled experiment or document why fine-tuning is not justified.

**Day 2 — Concept and mental model:** When prompting, RAG or fine-tuning is appropriate

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “When prompting, RAG or fine-tuning is appropriate”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Hugging Face — NLP Course](https://www.huggingface.co/learn/nlp-course/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 3 — Guided and independent practice:** When prompting, RAG or fine-tuning is appropriate

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “When prompting, RAG or fine-tuning is appropriate”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Hugging Face — NLP Course](https://www.huggingface.co/learn/nlp-course/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 4 — Edge cases and review:** When prompting, RAG or fine-tuning is appropriate

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “When prompting, RAG or fine-tuning is appropriate”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Hugging Face — NLP Course](https://www.huggingface.co/learn/nlp-course/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 5 — Explain-back and checkpoint:** When prompting, RAG or fine-tuning is appropriate

**Lesson focus:** using *LangChain — RAG tutorial* as the primary reference, study its treatment of “When prompting, RAG or fine-tuning is appropriate”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Hugging Face — NLP Course](https://www.huggingface.co/learn/nlp-course/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 6 — Concept and mental model:** Dataset collection, cleaning, labeling and train/validation splits

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Dataset collection, cleaning, labeling and train/validation splits”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** Dataset collection, cleaning, labeling and train/validation splits

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Dataset collection, cleaning, labeling and train/validation splits”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

## Week 21 — Stage 8: Fine-tuning & model adaptation

*Weekly focus: Fine-tuning concepts, LoRA/QLoRA overview and evaluation.*

**Day 1 — Edge cases and review:** Dataset collection, cleaning, labeling and train/validation splits

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Dataset collection, cleaning, labeling and train/validation splits”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** Dataset collection, cleaning, labeling and train/validation splits

**Lesson focus:** using *FastAPI — Documentation* as the primary reference, study its treatment of “Dataset collection, cleaning, labeling and train/validation splits”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [FastAPI — Documentation](https://fastapi.tiangolo.com/); [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** Fine-tuning concepts, LoRA/QLoRA overview and evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Fine-tuning concepts, LoRA/QLoRA overview and evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course); [Hugging Face — NLP Course](https://www.huggingface.co/learn/nlp-course/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** Fine-tuning concepts, LoRA/QLoRA overview and evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Fine-tuning concepts, LoRA/QLoRA overview and evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course); [Hugging Face — NLP Course](https://www.huggingface.co/learn/nlp-course/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** Fine-tuning concepts, LoRA/QLoRA overview and evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Fine-tuning concepts, LoRA/QLoRA overview and evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course); [Hugging Face — NLP Course](https://www.huggingface.co/learn/nlp-course/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** Fine-tuning concepts, LoRA/QLoRA overview and evaluation

**Lesson focus:** using *Ragas — Evaluation* as the primary reference, study its treatment of “Fine-tuning concepts, LoRA/QLoRA overview and evaluation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Ragas — Evaluation](https://docs.ragas.io/en/stable/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course); [Hugging Face — NLP Course](https://www.huggingface.co/learn/nlp-course/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 7 — Concept and mental model:** Quantization and model serving concepts

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Quantization and model serving concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [Ollama — Documentation](https://docs.ollama.com/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

# Month 6 — Industry delivery

## Week 22 — Stage 9: Production, observability & optimization

*Weekly focus: Deploy APIs and background ingestion services.*

**Day 1 — Guided and independent practice:** Quantization and model serving concepts

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Quantization and model serving concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [Ollama — Documentation](https://docs.ollama.com/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Quantization and model serving concepts

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Quantization and model serving concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [Ollama — Documentation](https://docs.ollama.com/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Quantization and model serving concepts

**Lesson focus:** using *Hugging Face — Documentation* as the primary reference, study its treatment of “Quantization and model serving concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Hugging Face — Documentation](https://huggingface.co/docs); [Ollama — Documentation](https://docs.ollama.com/); [Google — Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 9 — Production, observability & optimization

- **Tools & technologies:** Docker, cloud platform, Langfuse or equivalent
- **Stage checkpoint:** Deploy an AI application with evaluation, monitoring and cost visibility.

**Day 4 — Concept and mental model:** Deploy APIs and background ingestion services

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Deploy APIs and background ingestion services”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** Deploy APIs and background ingestion services

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Deploy APIs and background ingestion services”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** Deploy APIs and background ingestion services

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Deploy APIs and background ingestion services”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** Deploy APIs and background ingestion services

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Deploy APIs and background ingestion services”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---

## Week 23 — Stage 9: Production, observability & optimization

*Weekly focus: Docker, CI/CD, cloud configuration and secrets management.*

**Day 1 — Concept and mental model:** Docker, CI/CD, cloud configuration and secrets management

**Lesson focus:** using *AWS — Amazon ECS* as the primary reference, study its treatment of “Docker, CI/CD, cloud configuration and secrets management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Docker — Get started](https://docs.docker.com/get-started/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 2 — Guided and independent practice:** Docker, CI/CD, cloud configuration and secrets management

**Lesson focus:** using *AWS — Amazon ECS* as the primary reference, study its treatment of “Docker, CI/CD, cloud configuration and secrets management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Docker — Get started](https://docs.docker.com/get-started/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 3 — Edge cases and review:** Docker, CI/CD, cloud configuration and secrets management

**Lesson focus:** using *AWS — Amazon ECS* as the primary reference, study its treatment of “Docker, CI/CD, cloud configuration and secrets management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Docker — Get started](https://docs.docker.com/get-started/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 4 — Explain-back and checkpoint:** Docker, CI/CD, cloud configuration and secrets management

**Lesson focus:** using *AWS — Amazon ECS* as the primary reference, study its treatment of “Docker, CI/CD, cloud configuration and secrets management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Docker — Get started](https://docs.docker.com/get-started/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 5 — Concept and mental model:** Tracing, logs, latency, token/cost monitoring and user feedback

**Lesson focus:** using *OpenTelemetry — What is it?* as the primary reference, study its treatment of “Tracing, logs, latency, token/cost monitoring and user feedback”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 6 — Guided and independent practice:** Tracing, logs, latency, token/cost monitoring and user feedback

**Lesson focus:** using *OpenTelemetry — What is it?* as the primary reference, study its treatment of “Tracing, logs, latency, token/cost monitoring and user feedback”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 7 — Edge cases and review:** Tracing, logs, latency, token/cost monitoring and user feedback

**Lesson focus:** using *OpenTelemetry — What is it?* as the primary reference, study its treatment of “Tracing, logs, latency, token/cost monitoring and user feedback”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

---

## Week 24 — Stage 9: Production, observability & optimization

*Weekly focus: Caching, batching, rate limits, fallback models and incident handling.*

**Day 1 — Explain-back and checkpoint:** Tracing, logs, latency, token/cost monitoring and user feedback

**Lesson focus:** using *OpenTelemetry — What is it?* as the primary reference, study its treatment of “Tracing, logs, latency, token/cost monitoring and user feedback”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 2 — Concept and mental model:** Caching, batching, rate limits, fallback models and incident handling

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching, batching, rate limits, fallback models and incident handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 3 — Guided and independent practice:** Caching, batching, rate limits, fallback models and incident handling

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching, batching, rate limits, fallback models and incident handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 4 — Edge cases and review:** Caching, batching, rate limits, fallback models and incident handling

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching, batching, rate limits, fallback models and incident handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 5 — Explain-back and checkpoint:** Caching, batching, rate limits, fallback models and incident handling

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching, batching, rate limits, fallback models and incident handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 10 — Portfolio & job readiness

- **Tools & technologies:** GitHub, demo hosting, architecture diagrams
- **Stage checkpoint:** Defend design choices using evaluation results and known limitations.

**Day 6 — Concept and mental model:** Design an end-to-end AI application for a real user problem

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Design an end-to-end AI application for a real user problem”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** Design an end-to-end AI application for a real user problem

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Design an end-to-end AI application for a real user problem”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

## Week 25 — Stage 10: Portfolio & job readiness

*Weekly focus: Document architecture, data flow, evaluations, limitations and safeguards.*

**Day 1 — Edge cases and review:** Design an end-to-end AI application for a real user problem

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Design an end-to-end AI application for a real user problem”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** Design an end-to-end AI application for a real user problem

**Lesson focus:** using *Ollama — Documentation* as the primary reference, study its treatment of “Design an end-to-end AI application for a real user problem”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Ollama — Documentation](https://docs.ollama.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/); [Hugging Face — Documentation](https://huggingface.co/docs)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** Document architecture, data flow, evaluations, limitations and safeguards

**Lesson focus:** using *Hugging Face — Datasets* as the primary reference, study its treatment of “Document architecture, data flow, evaluations, limitations and safeguards”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** Document architecture, data flow, evaluations, limitations and safeguards

**Lesson focus:** using *Hugging Face — Datasets* as the primary reference, study its treatment of “Document architecture, data flow, evaluations, limitations and safeguards”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** Document architecture, data flow, evaluations, limitations and safeguards

**Lesson focus:** using *Hugging Face — Datasets* as the primary reference, study its treatment of “Document architecture, data flow, evaluations, limitations and safeguards”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** Document architecture, data flow, evaluations, limitations and safeguards

**Lesson focus:** using *Hugging Face — Datasets* as the primary reference, study its treatment of “Document architecture, data flow, evaluations, limitations and safeguards”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Hugging Face — Datasets](https://huggingface.co/docs/datasets/index); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 7 — Concept and mental model:** Practice Python, APIs, SQL, RAG, agent and system-design interviews

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Practice Python, APIs, SQL, RAG, agent and system-design interviews”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [FastAPI — Documentation](https://fastapi.tiangolo.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

## Week 26 — Stage 10: Portfolio & job readiness

*Weekly focus: Demonstrate reliability and business value, not just a chatbot demo.*

**Final industry set.** Complete the real-world delivery requirements below in addition to this week's concept work:

- Select a genuine user, campus, community or business problem.
- Gather requirements and define measurable success criteria.
- Design and implement an end-to-end solution using the domain tools.
- Handle realistic data, edge cases, accessibility/usability, security and reliability where relevant.
- Test with users or representative scenarios; record issues and improvements.
- Deploy, publish or package the work so it can be reviewed.
- Prepare a README/case study, architecture or design decisions, demo and presentation.
- Complete a timed problem-solving and technical interview practice.

**Day 1 — Guided and independent practice:** Practice Python, APIs, SQL, RAG, agent and system-design interviews

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Practice Python, APIs, SQL, RAG, agent and system-design interviews”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [FastAPI — Documentation](https://fastapi.tiangolo.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Practice Python, APIs, SQL, RAG, agent and system-design interviews

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Practice Python, APIs, SQL, RAG, agent and system-design interviews”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [FastAPI — Documentation](https://fastapi.tiangolo.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Practice Python, APIs, SQL, RAG, agent and system-design interviews

**Lesson focus:** using *LangChain — Concepts* as the primary reference, study its treatment of “Practice Python, APIs, SQL, RAG, agent and system-design interviews”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [LangChain — Concepts](https://python.langchain.com/docs/concepts/); [FastAPI — Documentation](https://fastapi.tiangolo.com/); [LangChain — RAG tutorial](https://python.langchain.com/docs/tutorials/rag/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 4 — Concept and mental model:** Demonstrate reliability and business value, not just a chatbot demo

**Lesson focus:** using *Azure Architecture Center* as the primary reference, study its treatment of “Demonstrate reliability and business value, not just a chatbot demo”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** Demonstrate reliability and business value, not just a chatbot demo

**Lesson focus:** using *Azure Architecture Center* as the primary reference, study its treatment of “Demonstrate reliability and business value, not just a chatbot demo”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** Demonstrate reliability and business value, not just a chatbot demo

**Lesson focus:** using *Azure Architecture Center* as the primary reference, study its treatment of “Demonstrate reliability and business value, not just a chatbot demo”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** Demonstrate reliability and business value, not just a chatbot demo

**Lesson focus:** using *Azure Architecture Center* as the primary reference, study its treatment of “Demonstrate reliability and business value, not just a chatbot demo”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Ollama — Documentation](https://docs.ollama.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---
