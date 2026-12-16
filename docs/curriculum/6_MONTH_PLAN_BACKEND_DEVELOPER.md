# 6-Month Curriculum Plan — Backend Developer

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

1. **Programming & web foundations** — Choose one primary language and learn syntax, functions, data structures and OOP; Terminal, Git, debugging and environment variables; HTTP/HTTPS, DNS, client-server model and request lifecycle; JSON, cookies, headers, status codes and browser/network basics

2. **Backend language & software design** — Language idioms, modules, packages and dependency management; Error handling, logging, types and asynchronous/concurrent basics; Data structures, complexity and clean code; Layered architecture, separation of concerns and SOLID introduction

3. **HTTP, APIs & server frameworks** — REST resources, methods, status codes and idempotency; Routing, middleware, validation and serialization; Pagination, filtering, sorting, versioning and API documentation; Error contracts, rate limiting and request tracing basics

4. **Database design & persistence** — Relational modelling, keys, constraints and normalization; SQL joins, aggregates, transactions and indexes; ORMs, migrations, connection pooling and query performance; NoSQL/document/key-value concepts and trade-offs

5. **Authentication, authorization & security** — Authentication vs authorization; sessions and token-based approaches; Password hashing, MFA concepts, roles and permissions; Input validation, injection, XSS, CSRF and access-control risks; TLS, secrets, secure headers, dependency updates and audit logs

6. **Caching, async work & integrations** — Caching strategies, invalidation and TTL; Queues, background jobs, retries and dead-letter concepts; Webhooks and third-party API integration; Timeouts, idempotency keys and resilience patterns

7. **Testing & code quality** — Unit, integration, contract and end-to-end testing; Test databases, fixtures, mocks and test data; Static analysis, formatting and code review; Load testing concepts and performance profiling

8. **System design & distributed systems** — Monoliths, modular monoliths and microservices trade-offs; Load balancing, horizontal scaling and stateless services; Consistency, transactions, eventual consistency and failure modes; Service communication, API gateways and distributed tracing

9. **Cloud, DevOps & operations** — Linux process/network basics and deployment environments; Docker images/containers and CI/CD pipelines; Cloud compute, managed databases, object storage and networking; Logs, metrics, alerts, backups, health checks and incident response

10. **Portfolio & hiring readiness** — Build an end-to-end backend with clear domain boundaries; Document API, schema, architecture, setup and trade-offs; Practice SQL, coding, API design, security and system design; Review reliability, accessibility of docs and maintainability

---

# Month 1 — Foundations

## Week 1 — Stage 1: Programming & web foundations

*Weekly focus: Choose one primary language and learn syntax, functions, data structures and OOP.*

### Stage 1 — Programming & web foundations

- **Tools & technologies:** Choose one: JavaScript/TypeScript, Python, Java, Go or C#
- **Stage checkpoint:** Explain a request from client to server and write basic programs.

**Day 1 — Concept and mental model:** Choose one primary language and learn syntax, functions, data structures and OOP

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Choose one primary language and learn syntax, functions, data structures and OOP”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** Choose one primary language and learn syntax, functions, data structures and OOP

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Choose one primary language and learn syntax, functions, data structures and OOP”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** Choose one primary language and learn syntax, functions, data structures and OOP

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Choose one primary language and learn syntax, functions, data structures and OOP”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** Choose one primary language and learn syntax, functions, data structures and OOP

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Choose one primary language and learn syntax, functions, data structures and OOP”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** Choose one primary language and learn syntax, functions, data structures and OOP

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Choose one primary language and learn syntax, functions, data structures and OOP”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** Terminal, Git, debugging and environment variables

**Lesson focus:** using *Git — Documentation* as the primary reference, study its treatment of “Terminal, Git, debugging and environment variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Git — Documentation](https://git-scm.com/doc); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** Terminal, Git, debugging and environment variables

**Lesson focus:** using *Git — Documentation* as the primary reference, study its treatment of “Terminal, Git, debugging and environment variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Git — Documentation](https://git-scm.com/doc); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 2 — Stage 1: Programming & web foundations

*Weekly focus: HTTP/HTTPS, DNS, client-server model and request lifecycle.*

**Day 1 — Independent exercise:** Terminal, Git, debugging and environment variables

**Lesson focus:** using *Git — Documentation* as the primary reference, study its treatment of “Terminal, Git, debugging and environment variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Git — Documentation](https://git-scm.com/doc); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** Terminal, Git, debugging and environment variables

**Lesson focus:** using *Git — Documentation* as the primary reference, study its treatment of “Terminal, Git, debugging and environment variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Git — Documentation](https://git-scm.com/doc); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** Terminal, Git, debugging and environment variables

**Lesson focus:** using *Git — Documentation* as the primary reference, study its treatment of “Terminal, Git, debugging and environment variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Git — Documentation](https://git-scm.com/doc); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 4 — Concept and mental model:** HTTP/HTTPS, DNS, client-server model and request lifecycle

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “HTTP/HTTPS, DNS, client-server model and request lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [Express — Routing](https://expressjs.com/en/guide/routing.html); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** HTTP/HTTPS, DNS, client-server model and request lifecycle

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “HTTP/HTTPS, DNS, client-server model and request lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [Express — Routing](https://expressjs.com/en/guide/routing.html); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** HTTP/HTTPS, DNS, client-server model and request lifecycle

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “HTTP/HTTPS, DNS, client-server model and request lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [Express — Routing](https://expressjs.com/en/guide/routing.html); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** HTTP/HTTPS, DNS, client-server model and request lifecycle

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “HTTP/HTTPS, DNS, client-server model and request lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [Express — Routing](https://expressjs.com/en/guide/routing.html); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

## Week 3 — Stage 1: Programming & web foundations

*Weekly focus: JSON, cookies, headers, status codes and browser/network basics.*

**Day 1 — Explain-back and checkpoint:** HTTP/HTTPS, DNS, client-server model and request lifecycle

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “HTTP/HTTPS, DNS, client-server model and request lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [Express — Routing](https://expressjs.com/en/guide/routing.html); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** JSON, cookies, headers, status codes and browser/network basics

**Lesson focus:** using *Playwright — Documentation* as the primary reference, study its treatment of “JSON, cookies, headers, status codes and browser/network basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Playwright — Documentation](https://playwright.dev/docs/intro); [Selenium — Documentation](https://www.selenium.dev/documentation/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** JSON, cookies, headers, status codes and browser/network basics

**Lesson focus:** using *Playwright — Documentation* as the primary reference, study its treatment of “JSON, cookies, headers, status codes and browser/network basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Playwright — Documentation](https://playwright.dev/docs/intro); [Selenium — Documentation](https://www.selenium.dev/documentation/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** JSON, cookies, headers, status codes and browser/network basics

**Lesson focus:** using *Playwright — Documentation* as the primary reference, study its treatment of “JSON, cookies, headers, status codes and browser/network basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Playwright — Documentation](https://playwright.dev/docs/intro); [Selenium — Documentation](https://www.selenium.dev/documentation/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** JSON, cookies, headers, status codes and browser/network basics

**Lesson focus:** using *Playwright — Documentation* as the primary reference, study its treatment of “JSON, cookies, headers, status codes and browser/network basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Playwright — Documentation](https://playwright.dev/docs/intro); [Selenium — Documentation](https://www.selenium.dev/documentation/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** JSON, cookies, headers, status codes and browser/network basics

**Lesson focus:** using *Playwright — Documentation* as the primary reference, study its treatment of “JSON, cookies, headers, status codes and browser/network basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Playwright — Documentation](https://playwright.dev/docs/intro); [Selenium — Documentation](https://www.selenium.dev/documentation/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 2 — Backend language & software design

- **Tools & technologies:** One language ecosystem, Git
- **Stage checkpoint:** Build a maintainable multi-module program with tests.

**Day 7 — Concept and mental model:** Language idioms, modules, packages and dependency management

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Language idioms, modules, packages and dependency management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

## Week 4 — Stage 2: Backend language & software design

*Weekly focus: Language idioms, modules, packages and dependency management.*

**Day 1 — Guided walkthrough:** Language idioms, modules, packages and dependency management

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Language idioms, modules, packages and dependency management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Language idioms, modules, packages and dependency management

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Language idioms, modules, packages and dependency management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Language idioms, modules, packages and dependency management

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Language idioms, modules, packages and dependency management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Language idioms, modules, packages and dependency management

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Language idioms, modules, packages and dependency management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 5 — Concept and mental model:** Error handling, logging, types and asynchronous/concurrent basics

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Error handling, logging, types and asynchronous/concurrent basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** Error handling, logging, types and asynchronous/concurrent basics

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Error handling, logging, types and asynchronous/concurrent basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** Error handling, logging, types and asynchronous/concurrent basics

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Error handling, logging, types and asynchronous/concurrent basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

# Month 2 — Core concepts

## Week 5 — Stage 2: Backend language & software design

*Weekly focus: Data structures, complexity and clean code.*

**Day 1 — Edge cases and review:** Error handling, logging, types and asynchronous/concurrent basics

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Error handling, logging, types and asynchronous/concurrent basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** Error handling, logging, types and asynchronous/concurrent basics

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Error handling, logging, types and asynchronous/concurrent basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 3 — Concept and mental model:** Data structures, complexity and clean code

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Data structures, complexity and clean code”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** Data structures, complexity and clean code

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Data structures, complexity and clean code”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** Data structures, complexity and clean code

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Data structures, complexity and clean code”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** Data structures, complexity and clean code

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Data structures, complexity and clean code”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** Data structures, complexity and clean code

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Data structures, complexity and clean code”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 6 — Stage 2: Backend language & software design

*Weekly focus: Layered architecture, separation of concerns and SOLID introduction.*

**Day 1 — Concept and mental model:** Layered architecture, separation of concerns and SOLID introduction

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Layered architecture, separation of concerns and SOLID introduction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [The Twelve-Factor App](https://12factor.net/); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** Layered architecture, separation of concerns and SOLID introduction

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Layered architecture, separation of concerns and SOLID introduction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [The Twelve-Factor App](https://12factor.net/); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** Layered architecture, separation of concerns and SOLID introduction

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Layered architecture, separation of concerns and SOLID introduction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [The Twelve-Factor App](https://12factor.net/); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** Layered architecture, separation of concerns and SOLID introduction

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Layered architecture, separation of concerns and SOLID introduction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [The Twelve-Factor App](https://12factor.net/); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** Layered architecture, separation of concerns and SOLID introduction

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Layered architecture, separation of concerns and SOLID introduction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [The Twelve-Factor App](https://12factor.net/); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 3 — HTTP, APIs & server frameworks

- **Tools & technologies:** Express/NestJS, FastAPI/Django, Spring Boot or equivalent; Postman
- **Stage checkpoint:** Build a documented REST API with consistent error responses.

**Day 6 — Concept and mental model:** REST resources, methods, status codes and idempotency

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “REST resources, methods, status codes and idempotency”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** REST resources, methods, status codes and idempotency

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “REST resources, methods, status codes and idempotency”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 7 — Stage 3: HTTP, APIs & server frameworks

*Weekly focus: Routing, middleware, validation and serialization.*

**Day 1 — Independent exercise:** REST resources, methods, status codes and idempotency

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “REST resources, methods, status codes and idempotency”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** REST resources, methods, status codes and idempotency

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “REST resources, methods, status codes and idempotency”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** REST resources, methods, status codes and idempotency

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “REST resources, methods, status codes and idempotency”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 4 — Concept and mental model:** Routing, middleware, validation and serialization

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Routing, middleware, validation and serialization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** Routing, middleware, validation and serialization

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Routing, middleware, validation and serialization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** Routing, middleware, validation and serialization

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Routing, middleware, validation and serialization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** Routing, middleware, validation and serialization

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Routing, middleware, validation and serialization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

## Week 8 — Stage 3: HTTP, APIs & server frameworks

*Weekly focus: Pagination, filtering, sorting, versioning and API documentation.*

**Day 1 — Explain-back and checkpoint:** Routing, middleware, validation and serialization

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Routing, middleware, validation and serialization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** Pagination, filtering, sorting, versioning and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Pagination, filtering, sorting, versioning and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JSON](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** Pagination, filtering, sorting, versioning and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Pagination, filtering, sorting, versioning and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JSON](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** Pagination, filtering, sorting, versioning and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Pagination, filtering, sorting, versioning and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JSON](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** Pagination, filtering, sorting, versioning and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Pagination, filtering, sorting, versioning and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JSON](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** Pagination, filtering, sorting, versioning and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Pagination, filtering, sorting, versioning and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JSON](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 7 — Concept and mental model:** Error contracts, rate limiting and request tracing basics

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “Error contracts, rate limiting and request tracing basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

# Month 3 — Applied practice

## Week 9 — Stage 3: HTTP, APIs & server frameworks

*Weekly focus: Error contracts, rate limiting and request tracing basics.*

**Day 1 — Guided walkthrough:** Error contracts, rate limiting and request tracing basics

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “Error contracts, rate limiting and request tracing basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Error contracts, rate limiting and request tracing basics

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “Error contracts, rate limiting and request tracing basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Error contracts, rate limiting and request tracing basics

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “Error contracts, rate limiting and request tracing basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Error contracts, rate limiting and request tracing basics

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “Error contracts, rate limiting and request tracing basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 4 — Database design & persistence

- **Tools & technologies:** PostgreSQL, SQL, ORM; Redis introduction
- **Stage checkpoint:** Design a schema and demonstrate transaction-safe operations.

**Day 5 — Concept and mental model:** Relational modelling, keys, constraints and normalization

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational modelling, keys, constraints and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** Relational modelling, keys, constraints and normalization

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational modelling, keys, constraints and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** Relational modelling, keys, constraints and normalization

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational modelling, keys, constraints and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

## Week 10 — Stage 4: Database design & persistence

*Weekly focus: SQL joins, aggregates, transactions and indexes.*

**Day 1 — Edge cases and review:** Relational modelling, keys, constraints and normalization

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational modelling, keys, constraints and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** Relational modelling, keys, constraints and normalization

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational modelling, keys, constraints and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 3 — Concept and mental model:** SQL joins, aggregates, transactions and indexes

**Lesson focus:** using *DuckDB — Documentation* as the primary reference, study its treatment of “SQL joins, aggregates, transactions and indexes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [DuckDB — Documentation](https://duckdb.org/docs/stable/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** SQL joins, aggregates, transactions and indexes

**Lesson focus:** using *DuckDB — Documentation* as the primary reference, study its treatment of “SQL joins, aggregates, transactions and indexes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [DuckDB — Documentation](https://duckdb.org/docs/stable/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** SQL joins, aggregates, transactions and indexes

**Lesson focus:** using *DuckDB — Documentation* as the primary reference, study its treatment of “SQL joins, aggregates, transactions and indexes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [DuckDB — Documentation](https://duckdb.org/docs/stable/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** SQL joins, aggregates, transactions and indexes

**Lesson focus:** using *DuckDB — Documentation* as the primary reference, study its treatment of “SQL joins, aggregates, transactions and indexes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [DuckDB — Documentation](https://duckdb.org/docs/stable/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** SQL joins, aggregates, transactions and indexes

**Lesson focus:** using *DuckDB — Documentation* as the primary reference, study its treatment of “SQL joins, aggregates, transactions and indexes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [DuckDB — Documentation](https://duckdb.org/docs/stable/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 11 — Stage 4: Database design & persistence

*Weekly focus: ORMs, migrations, connection pooling and query performance.*

**Day 1 — Concept and mental model:** ORMs, migrations, connection pooling and query performance

**Lesson focus:** using *DuckDB — Documentation* as the primary reference, study its treatment of “ORMs, migrations, connection pooling and query performance”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [DuckDB — Documentation](https://duckdb.org/docs/stable/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** ORMs, migrations, connection pooling and query performance

**Lesson focus:** using *DuckDB — Documentation* as the primary reference, study its treatment of “ORMs, migrations, connection pooling and query performance”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [DuckDB — Documentation](https://duckdb.org/docs/stable/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** ORMs, migrations, connection pooling and query performance

**Lesson focus:** using *DuckDB — Documentation* as the primary reference, study its treatment of “ORMs, migrations, connection pooling and query performance”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [DuckDB — Documentation](https://duckdb.org/docs/stable/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** ORMs, migrations, connection pooling and query performance

**Lesson focus:** using *DuckDB — Documentation* as the primary reference, study its treatment of “ORMs, migrations, connection pooling and query performance”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [DuckDB — Documentation](https://duckdb.org/docs/stable/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** ORMs, migrations, connection pooling and query performance

**Lesson focus:** using *DuckDB — Documentation* as the primary reference, study its treatment of “ORMs, migrations, connection pooling and query performance”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [DuckDB — Documentation](https://duckdb.org/docs/stable/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** NoSQL/document/key-value concepts and trade-offs

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “NoSQL/document/key-value concepts and trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** NoSQL/document/key-value concepts and trade-offs

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “NoSQL/document/key-value concepts and trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 12 — Stage 5: Authentication, authorization & security

*Weekly focus: Authentication vs authorization; sessions and token-based approaches.*

**Day 1 — Independent exercise:** NoSQL/document/key-value concepts and trade-offs

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “NoSQL/document/key-value concepts and trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** NoSQL/document/key-value concepts and trade-offs

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “NoSQL/document/key-value concepts and trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** NoSQL/document/key-value concepts and trade-offs

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “NoSQL/document/key-value concepts and trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 5 — Authentication, authorization & security

- **Tools & technologies:** Framework security tools, OWASP guidance
- **Stage checkpoint:** Prove authorization on the server for protected resources.

**Day 4 — Concept and mental model:** Authentication vs authorization; sessions and token-based approaches

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication vs authorization; sessions and token-based approaches”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** Authentication vs authorization; sessions and token-based approaches

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication vs authorization; sessions and token-based approaches”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** Authentication vs authorization; sessions and token-based approaches

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication vs authorization; sessions and token-based approaches”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** Authentication vs authorization; sessions and token-based approaches

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication vs authorization; sessions and token-based approaches”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

# Month 4 — Integration

## Week 13 — Stage 5: Authentication, authorization & security

*Weekly focus: Password hashing, MFA concepts, roles and permissions.*

**Day 1 — Explain-back and checkpoint:** Authentication vs authorization; sessions and token-based approaches

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication vs authorization; sessions and token-based approaches”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** Password hashing, MFA concepts, roles and permissions

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Password hashing, MFA concepts, roles and permissions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** Password hashing, MFA concepts, roles and permissions

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Password hashing, MFA concepts, roles and permissions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** Password hashing, MFA concepts, roles and permissions

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Password hashing, MFA concepts, roles and permissions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** Password hashing, MFA concepts, roles and permissions

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Password hashing, MFA concepts, roles and permissions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** Password hashing, MFA concepts, roles and permissions

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Password hashing, MFA concepts, roles and permissions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 7 — Concept and mental model:** Input validation, injection, XSS, CSRF and access-control risks

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Input validation, injection, XSS, CSRF and access-control risks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

## Week 14 — Stage 5: Authentication, authorization & security

*Weekly focus: Input validation, injection, XSS, CSRF and access-control risks.*

**Day 1 — Guided walkthrough:** Input validation, injection, XSS, CSRF and access-control risks

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Input validation, injection, XSS, CSRF and access-control risks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Input validation, injection, XSS, CSRF and access-control risks

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Input validation, injection, XSS, CSRF and access-control risks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Input validation, injection, XSS, CSRF and access-control risks

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Input validation, injection, XSS, CSRF and access-control risks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Input validation, injection, XSS, CSRF and access-control risks

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Input validation, injection, XSS, CSRF and access-control risks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 5 — Concept and mental model:** TLS, secrets, secure headers, dependency updates and audit logs

**Lesson focus:** using *The Twelve-Factor App* as the primary reference, study its treatment of “TLS, secrets, secure headers, dependency updates and audit logs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [The Twelve-Factor App](https://12factor.net/); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** TLS, secrets, secure headers, dependency updates and audit logs

**Lesson focus:** using *The Twelve-Factor App* as the primary reference, study its treatment of “TLS, secrets, secure headers, dependency updates and audit logs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [The Twelve-Factor App](https://12factor.net/); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** TLS, secrets, secure headers, dependency updates and audit logs

**Lesson focus:** using *The Twelve-Factor App* as the primary reference, study its treatment of “TLS, secrets, secure headers, dependency updates and audit logs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [The Twelve-Factor App](https://12factor.net/); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

## Week 15 — Stage 6: Caching, async work & integrations

*Weekly focus: Caching strategies, invalidation and TTL.*

**Day 1 — Edge cases and review:** TLS, secrets, secure headers, dependency updates and audit logs

**Lesson focus:** using *The Twelve-Factor App* as the primary reference, study its treatment of “TLS, secrets, secure headers, dependency updates and audit logs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [The Twelve-Factor App](https://12factor.net/); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** TLS, secrets, secure headers, dependency updates and audit logs

**Lesson focus:** using *The Twelve-Factor App* as the primary reference, study its treatment of “TLS, secrets, secure headers, dependency updates and audit logs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [The Twelve-Factor App](https://12factor.net/); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 6 — Caching, async work & integrations

- **Tools & technologies:** Redis, message queue such as RabbitMQ/Kafka (concepts first)
- **Stage checkpoint:** Handle a background task safely with retries and observable status.

**Day 3 — Concept and mental model:** Caching strategies, invalidation and TTL

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching strategies, invalidation and TTL”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** Caching strategies, invalidation and TTL

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching strategies, invalidation and TTL”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** Caching strategies, invalidation and TTL

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching strategies, invalidation and TTL”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** Caching strategies, invalidation and TTL

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching strategies, invalidation and TTL”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** Caching strategies, invalidation and TTL

**Lesson focus:** using *Redis — Documentation* as the primary reference, study its treatment of “Caching strategies, invalidation and TTL”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Redis — Documentation](https://redis.io/docs/latest/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 16 — Stage 6: Caching, async work & integrations

*Weekly focus: Queues, background jobs, retries and dead-letter concepts.*

**Day 1 — Concept and mental model:** Queues, background jobs, retries and dead-letter concepts

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Queues, background jobs, retries and dead-letter concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** Queues, background jobs, retries and dead-letter concepts

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Queues, background jobs, retries and dead-letter concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** Queues, background jobs, retries and dead-letter concepts

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Queues, background jobs, retries and dead-letter concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** Queues, background jobs, retries and dead-letter concepts

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Queues, background jobs, retries and dead-letter concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** Queues, background jobs, retries and dead-letter concepts

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Queues, background jobs, retries and dead-letter concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** Webhooks and third-party API integration

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Webhooks and third-party API integration”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** Webhooks and third-party API integration

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Webhooks and third-party API integration”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

# Month 5 — Systems and quality

## Week 17 — Stage 6: Caching, async work & integrations

*Weekly focus: Timeouts, idempotency keys and resilience patterns.*

**Day 1 — Edge cases and review:** Webhooks and third-party API integration

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Webhooks and third-party API integration”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** Webhooks and third-party API integration

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Webhooks and third-party API integration”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** Timeouts, idempotency keys and resilience patterns

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Timeouts, idempotency keys and resilience patterns”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** Timeouts, idempotency keys and resilience patterns

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Timeouts, idempotency keys and resilience patterns”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** Timeouts, idempotency keys and resilience patterns

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Timeouts, idempotency keys and resilience patterns”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** Timeouts, idempotency keys and resilience patterns

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Timeouts, idempotency keys and resilience patterns”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 7 — Testing & code quality

- **Tools & technologies:** pytest/JUnit/Jest, Postman, test tooling
- **Stage checkpoint:** Automate tests for business logic, permissions and API behavior.

**Day 7 — Concept and mental model:** Unit, integration, contract and end-to-end testing

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Unit, integration, contract and end-to-end testing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

## Week 18 — Stage 7: Testing & code quality

*Weekly focus: Test databases, fixtures, mocks and test data.*

**Day 1 — Guided and independent practice:** Unit, integration, contract and end-to-end testing

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Unit, integration, contract and end-to-end testing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Unit, integration, contract and end-to-end testing

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Unit, integration, contract and end-to-end testing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Unit, integration, contract and end-to-end testing

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Unit, integration, contract and end-to-end testing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 4 — Concept and mental model:** Test databases, fixtures, mocks and test data

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Test databases, fixtures, mocks and test data”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** Test databases, fixtures, mocks and test data

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Test databases, fixtures, mocks and test data”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** Test databases, fixtures, mocks and test data

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Test databases, fixtures, mocks and test data”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** Test databases, fixtures, mocks and test data

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Test databases, fixtures, mocks and test data”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---

## Week 19 — Stage 7: Testing & code quality

*Weekly focus: Static analysis, formatting and code review.*

**Day 1 — Concept and mental model:** Static analysis, formatting and code review

**Lesson focus:** using *GitHub — GitHub flow* as the primary reference, study its treatment of “Static analysis, formatting and code review”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 2 — Guided and independent practice:** Static analysis, formatting and code review

**Lesson focus:** using *GitHub — GitHub flow* as the primary reference, study its treatment of “Static analysis, formatting and code review”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 3 — Edge cases and review:** Static analysis, formatting and code review

**Lesson focus:** using *GitHub — GitHub flow* as the primary reference, study its treatment of “Static analysis, formatting and code review”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 4 — Explain-back and checkpoint:** Static analysis, formatting and code review

**Lesson focus:** using *GitHub — GitHub flow* as the primary reference, study its treatment of “Static analysis, formatting and code review”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 5 — Concept and mental model:** Load testing concepts and performance profiling

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Load testing concepts and performance profiling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Jest — Getting started](https://jestjs.io/docs/getting-started); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 6 — Guided and independent practice:** Load testing concepts and performance profiling

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Load testing concepts and performance profiling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Jest — Getting started](https://jestjs.io/docs/getting-started); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 7 — Edge cases and review:** Load testing concepts and performance profiling

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Load testing concepts and performance profiling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Jest — Getting started](https://jestjs.io/docs/getting-started); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

---

## Week 20 — Stage 8: System design & distributed systems

*Weekly focus: Monoliths, modular monoliths and microservices trade-offs.*

**Day 1 — Explain-back and checkpoint:** Load testing concepts and performance profiling

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Load testing concepts and performance profiling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Jest — Getting started](https://jestjs.io/docs/getting-started); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 8 — System design & distributed systems

- **Tools & technologies:** Architecture diagrams, Docker, Redis, queue tools
- **Stage checkpoint:** Design a system and explain bottlenecks and failure handling.

**Day 2 — Concept and mental model:** Monoliths, modular monoliths and microservices trade-offs

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Monoliths, modular monoliths and microservices trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 3 — Guided and independent practice:** Monoliths, modular monoliths and microservices trade-offs

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Monoliths, modular monoliths and microservices trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 4 — Edge cases and review:** Monoliths, modular monoliths and microservices trade-offs

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Monoliths, modular monoliths and microservices trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 5 — Explain-back and checkpoint:** Monoliths, modular monoliths and microservices trade-offs

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Monoliths, modular monoliths and microservices trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 6 — Concept and mental model:** Load balancing, horizontal scaling and stateless services

**Lesson focus:** using *Kubernetes — Concepts* as the primary reference, study its treatment of “Load balancing, horizontal scaling and stateless services”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Kubernetes — Concepts](https://kubernetes.io/docs/concepts/overview/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** Load balancing, horizontal scaling and stateless services

**Lesson focus:** using *Kubernetes — Concepts* as the primary reference, study its treatment of “Load balancing, horizontal scaling and stateless services”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Kubernetes — Concepts](https://kubernetes.io/docs/concepts/overview/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

## Week 21 — Stage 8: System design & distributed systems

*Weekly focus: Consistency, transactions, eventual consistency and failure modes.*

**Day 1 — Edge cases and review:** Load balancing, horizontal scaling and stateless services

**Lesson focus:** using *Kubernetes — Concepts* as the primary reference, study its treatment of “Load balancing, horizontal scaling and stateless services”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Kubernetes — Concepts](https://kubernetes.io/docs/concepts/overview/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** Load balancing, horizontal scaling and stateless services

**Lesson focus:** using *Kubernetes — Concepts* as the primary reference, study its treatment of “Load balancing, horizontal scaling and stateless services”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Kubernetes — Concepts](https://kubernetes.io/docs/concepts/overview/); [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** Consistency, transactions, eventual consistency and failure modes

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Consistency, transactions, eventual consistency and failure modes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** Consistency, transactions, eventual consistency and failure modes

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Consistency, transactions, eventual consistency and failure modes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** Consistency, transactions, eventual consistency and failure modes

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Consistency, transactions, eventual consistency and failure modes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** Consistency, transactions, eventual consistency and failure modes

**Lesson focus:** using *Node.js — Learn* as the primary reference, study its treatment of “Consistency, transactions, eventual consistency and failure modes”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Node.js — Learn](https://nodejs.org/en/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 7 — Concept and mental model:** Service communication, API gateways and distributed tracing

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Service communication, API gateways and distributed tracing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JSON](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

# Month 6 — Industry delivery

## Week 22 — Stage 9: Cloud, DevOps & operations

*Weekly focus: Linux process/network basics and deployment environments.*

**Day 1 — Guided and independent practice:** Service communication, API gateways and distributed tracing

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Service communication, API gateways and distributed tracing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JSON](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Service communication, API gateways and distributed tracing

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Service communication, API gateways and distributed tracing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JSON](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Service communication, API gateways and distributed tracing

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Service communication, API gateways and distributed tracing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JSON](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 9 — Cloud, DevOps & operations

- **Tools & technologies:** Docker, GitHub Actions, one cloud provider
- **Stage checkpoint:** Deploy an API and demonstrate monitoring and recovery basics.

**Day 4 — Concept and mental model:** Linux process/network basics and deployment environments

**Lesson focus:** using *The Twelve-Factor App* as the primary reference, study its treatment of “Linux process/network basics and deployment environments”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [The Twelve-Factor App](https://12factor.net/); [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Docker — Get started](https://docs.docker.com/get-started/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** Linux process/network basics and deployment environments

**Lesson focus:** using *The Twelve-Factor App* as the primary reference, study its treatment of “Linux process/network basics and deployment environments”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [The Twelve-Factor App](https://12factor.net/); [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Docker — Get started](https://docs.docker.com/get-started/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** Linux process/network basics and deployment environments

**Lesson focus:** using *The Twelve-Factor App* as the primary reference, study its treatment of “Linux process/network basics and deployment environments”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [The Twelve-Factor App](https://12factor.net/); [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Docker — Get started](https://docs.docker.com/get-started/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** Linux process/network basics and deployment environments

**Lesson focus:** using *The Twelve-Factor App* as the primary reference, study its treatment of “Linux process/network basics and deployment environments”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [The Twelve-Factor App](https://12factor.net/); [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Docker — Get started](https://docs.docker.com/get-started/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---

## Week 23 — Stage 9: Cloud, DevOps & operations

*Weekly focus: Docker images/containers and CI/CD pipelines.*

**Day 1 — Concept and mental model:** Docker images/containers and CI/CD pipelines

**Lesson focus:** using *Docker — Get started* as the primary reference, study its treatment of “Docker images/containers and CI/CD pipelines”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Docker — Get started](https://docs.docker.com/get-started/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 2 — Guided and independent practice:** Docker images/containers and CI/CD pipelines

**Lesson focus:** using *Docker — Get started* as the primary reference, study its treatment of “Docker images/containers and CI/CD pipelines”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Docker — Get started](https://docs.docker.com/get-started/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 3 — Edge cases and review:** Docker images/containers and CI/CD pipelines

**Lesson focus:** using *Docker — Get started* as the primary reference, study its treatment of “Docker images/containers and CI/CD pipelines”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Docker — Get started](https://docs.docker.com/get-started/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 4 — Explain-back and checkpoint:** Docker images/containers and CI/CD pipelines

**Lesson focus:** using *Docker — Get started* as the primary reference, study its treatment of “Docker images/containers and CI/CD pipelines”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Docker — Get started](https://docs.docker.com/get-started/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 5 — Concept and mental model:** Cloud compute, managed databases, object storage and networking

**Lesson focus:** using *AWS — Amazon ECS* as the primary reference, study its treatment of “Cloud compute, managed databases, object storage and networking”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 6 — Guided and independent practice:** Cloud compute, managed databases, object storage and networking

**Lesson focus:** using *AWS — Amazon ECS* as the primary reference, study its treatment of “Cloud compute, managed databases, object storage and networking”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 7 — Edge cases and review:** Cloud compute, managed databases, object storage and networking

**Lesson focus:** using *AWS — Amazon ECS* as the primary reference, study its treatment of “Cloud compute, managed databases, object storage and networking”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

---

## Week 24 — Stage 9: Cloud, DevOps & operations

*Weekly focus: Logs, metrics, alerts, backups, health checks and incident response.*

**Day 1 — Explain-back and checkpoint:** Cloud compute, managed databases, object storage and networking

**Lesson focus:** using *AWS — Amazon ECS* as the primary reference, study its treatment of “Cloud compute, managed databases, object storage and networking”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 2 — Concept and mental model:** Logs, metrics, alerts, backups, health checks and incident response

**Lesson focus:** using *OpenTelemetry — What is it?* as the primary reference, study its treatment of “Logs, metrics, alerts, backups, health checks and incident response”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/); [The Twelve-Factor App](https://12factor.net/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 3 — Guided and independent practice:** Logs, metrics, alerts, backups, health checks and incident response

**Lesson focus:** using *OpenTelemetry — What is it?* as the primary reference, study its treatment of “Logs, metrics, alerts, backups, health checks and incident response”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/); [The Twelve-Factor App](https://12factor.net/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 4 — Edge cases and review:** Logs, metrics, alerts, backups, health checks and incident response

**Lesson focus:** using *OpenTelemetry — What is it?* as the primary reference, study its treatment of “Logs, metrics, alerts, backups, health checks and incident response”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/); [The Twelve-Factor App](https://12factor.net/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 5 — Explain-back and checkpoint:** Logs, metrics, alerts, backups, health checks and incident response

**Lesson focus:** using *OpenTelemetry — What is it?* as the primary reference, study its treatment of “Logs, metrics, alerts, backups, health checks and incident response”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/); [The Twelve-Factor App](https://12factor.net/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 10 — Portfolio & hiring readiness

- **Tools & technologies:** GitHub, OpenAPI, portfolio
- **Stage checkpoint:** Explain design choices, test strategy, security and operational behavior.

**Day 6 — Concept and mental model:** Build an end-to-end backend with clear domain boundaries

**Lesson focus:** using *Docker — Multi-stage builds* as the primary reference, study its treatment of “Build an end-to-end backend with clear domain boundaries”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** Build an end-to-end backend with clear domain boundaries

**Lesson focus:** using *Docker — Multi-stage builds* as the primary reference, study its treatment of “Build an end-to-end backend with clear domain boundaries”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

## Week 25 — Stage 10: Portfolio & hiring readiness

*Weekly focus: Document API, schema, architecture, setup and trade-offs.*

**Day 1 — Edge cases and review:** Build an end-to-end backend with clear domain boundaries

**Lesson focus:** using *Docker — Multi-stage builds* as the primary reference, study its treatment of “Build an end-to-end backend with clear domain boundaries”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** Build an end-to-end backend with clear domain boundaries

**Lesson focus:** using *Docker — Multi-stage builds* as the primary reference, study its treatment of “Build an end-to-end backend with clear domain boundaries”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** Document API, schema, architecture, setup and trade-offs

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Document API, schema, architecture, setup and trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [The Twelve-Factor App](https://12factor.net/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** Document API, schema, architecture, setup and trade-offs

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Document API, schema, architecture, setup and trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [The Twelve-Factor App](https://12factor.net/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** Document API, schema, architecture, setup and trade-offs

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Document API, schema, architecture, setup and trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [The Twelve-Factor App](https://12factor.net/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** Document API, schema, architecture, setup and trade-offs

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Document API, schema, architecture, setup and trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [The Twelve-Factor App](https://12factor.net/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 7 — Concept and mental model:** Practice SQL, coding, API design, security and system design

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Practice SQL, coding, API design, security and system design”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Express — Routing](https://expressjs.com/en/guide/routing.html); [DuckDB — Documentation](https://duckdb.org/docs/stable/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

## Week 26 — Stage 10: Portfolio & hiring readiness

*Weekly focus: Review reliability, accessibility of docs and maintainability.*

**Final industry set.** Complete the real-world delivery requirements below in addition to this week's concept work:

- Select a genuine user, campus, community or business problem.
- Gather requirements and define measurable success criteria.
- Design and implement an end-to-end solution using the domain tools.
- Handle realistic data, edge cases, accessibility/usability, security and reliability where relevant.
- Test with users or representative scenarios; record issues and improvements.
- Deploy, publish or package the work so it can be reviewed.
- Prepare a README/case study, architecture or design decisions, demo and presentation.
- Complete a timed problem-solving and technical interview practice.

**Day 1 — Guided and independent practice:** Practice SQL, coding, API design, security and system design

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Practice SQL, coding, API design, security and system design”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Express — Routing](https://expressjs.com/en/guide/routing.html); [DuckDB — Documentation](https://duckdb.org/docs/stable/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Practice SQL, coding, API design, security and system design

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Practice SQL, coding, API design, security and system design”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Express — Routing](https://expressjs.com/en/guide/routing.html); [DuckDB — Documentation](https://duckdb.org/docs/stable/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Practice SQL, coding, API design, security and system design

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Practice SQL, coding, API design, security and system design”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Express — Routing](https://expressjs.com/en/guide/routing.html); [DuckDB — Documentation](https://duckdb.org/docs/stable/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 4 — Concept and mental model:** Review reliability, accessibility of docs and maintainability

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Review reliability, accessibility of docs and maintainability”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** Review reliability, accessibility of docs and maintainability

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Review reliability, accessibility of docs and maintainability”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** Review reliability, accessibility of docs and maintainability

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Review reliability, accessibility of docs and maintainability”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** Review reliability, accessibility of docs and maintainability

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Review reliability, accessibility of docs and maintainability”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---
