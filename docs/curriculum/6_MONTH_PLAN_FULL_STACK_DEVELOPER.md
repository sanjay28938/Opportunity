# 6-Month Curriculum Plan — Full-Stack Developer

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

1. **Computer, web & developer foundations** — How the internet works: clients, servers, DNS, HTTP/HTTPS and browsers; Files, folders, paths, extensions, terminal basics and environment variables; How websites are structured; request/response lifecycle; Developer workflow: editor, browser DevTools, documentation and debugging

2. **HTML, CSS & responsive interfaces** — Semantic HTML, forms, accessibility basics and document structure; CSS selectors, box model, positioning, Flexbox and Grid; Responsive design, media queries, typography, spacing and reusable styles; Browser rendering, accessibility checks and basic SEO

3. **JavaScript programming** — Variables, types, operators, conditions, loops and functions; Arrays, objects, scope, closures and modules; DOM manipulation, events, forms and browser storage; Promises, async/await, fetch, JSON and error handling

4. **Frontend framework & application architecture** — Components, props, state, events and component composition; Routing, forms, validation and reusable UI patterns; API integration, loading/error/empty states and authentication flows; State management principles, performance basics and accessibility

5. **Backend programming & API design** — Server-side fundamentals, routing, middleware and request lifecycle; REST conventions, HTTP methods, status codes and validation; Authentication, authorization, sessions, tokens and password hashing; Error handling, logging, file uploads and API documentation

6. **Databases & data modelling** — Relational concepts, tables, keys, relationships and normalization; SQL: SELECT, JOIN, GROUP BY, indexes and transactions; Schema design, migrations, constraints and query optimization basics; Document databases and when a NoSQL model is appropriate

7. **Full-stack integration & security** — Connect frontend, backend and database end-to-end; Authentication lifecycle, authorization checks and secure session handling; Input validation, output encoding, CORS, rate limiting and secrets management; Common web risks: injection, XSS, CSRF, broken access control and dependency risks

8. **Testing, quality & collaboration** — Unit, integration and end-to-end testing concepts; Test API routes, UI components, forms and critical user journeys; Git branches, pull requests, code reviews and issue tracking; Linting, formatting, debugging and readable documentation

9. **Deployment, DevOps & observability** — Builds, environment configuration and production vs development; Deploy frontend, backend and database; domains, HTTPS and DNS; Docker fundamentals, CI/CD pipeline concepts and database backups; Logs, monitoring, uptime, performance and rollback basics

10. **Portfolio, system design & job readiness** — System design basics: scalability, caching, queues and trade-offs; Performance, accessibility, SEO and maintainability review; Write a strong README, screenshots, demo, architecture and project decisions; Resume, GitHub profile, interview practice, debugging and explaining trade-offs

---

# Month 1 — Foundations

## Week 1 — Stage 1: Computer, web & developer foundations

*Weekly focus: How the internet works: clients, servers, DNS, HTTP/HTTPS and browsers.*

### Stage 1 — Computer, web & developer foundations

- **Tools & technologies:** VS Code, Chrome DevTools, terminal, GitHub
- **Stage checkpoint:** Explain what happens when a browser opens a URL; create a simple project folder and run commands.

**Day 1 — Concept and mental model:** How the internet works: clients, servers, DNS, HTTP/HTTPS and browsers

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “How the internet works: clients, servers, DNS, HTTP/HTTPS and browsers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** How the internet works: clients, servers, DNS, HTTP/HTTPS and browsers

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “How the internet works: clients, servers, DNS, HTTP/HTTPS and browsers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** How the internet works: clients, servers, DNS, HTTP/HTTPS and browsers

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “How the internet works: clients, servers, DNS, HTTP/HTTPS and browsers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** How the internet works: clients, servers, DNS, HTTP/HTTPS and browsers

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “How the internet works: clients, servers, DNS, HTTP/HTTPS and browsers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** How the internet works: clients, servers, DNS, HTTP/HTTPS and browsers

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “How the internet works: clients, servers, DNS, HTTP/HTTPS and browsers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** Files, folders, paths, extensions, terminal basics and environment variables

**Lesson focus:** using *GNU — Bash manual* as the primary reference, study its treatment of “Files, folders, paths, extensions, terminal basics and environment variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Git — Documentation](https://git-scm.com/doc); [Microsoft — Windows Terminal](https://learn.microsoft.com/en-us/windows/terminal/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** Files, folders, paths, extensions, terminal basics and environment variables

**Lesson focus:** using *GNU — Bash manual* as the primary reference, study its treatment of “Files, folders, paths, extensions, terminal basics and environment variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Git — Documentation](https://git-scm.com/doc); [Microsoft — Windows Terminal](https://learn.microsoft.com/en-us/windows/terminal/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 2 — Stage 1: Computer, web & developer foundations

*Weekly focus: How websites are structured; request/response lifecycle.*

**Day 1 — Independent exercise:** Files, folders, paths, extensions, terminal basics and environment variables

**Lesson focus:** using *GNU — Bash manual* as the primary reference, study its treatment of “Files, folders, paths, extensions, terminal basics and environment variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Git — Documentation](https://git-scm.com/doc); [Microsoft — Windows Terminal](https://learn.microsoft.com/en-us/windows/terminal/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** Files, folders, paths, extensions, terminal basics and environment variables

**Lesson focus:** using *GNU — Bash manual* as the primary reference, study its treatment of “Files, folders, paths, extensions, terminal basics and environment variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Git — Documentation](https://git-scm.com/doc); [Microsoft — Windows Terminal](https://learn.microsoft.com/en-us/windows/terminal/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** Files, folders, paths, extensions, terminal basics and environment variables

**Lesson focus:** using *GNU — Bash manual* as the primary reference, study its treatment of “Files, folders, paths, extensions, terminal basics and environment variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [Git — Documentation](https://git-scm.com/doc); [Microsoft — Windows Terminal](https://learn.microsoft.com/en-us/windows/terminal/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 4 — Concept and mental model:** How websites are structured; request/response lifecycle

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “How websites are structured; request/response lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** How websites are structured; request/response lifecycle

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “How websites are structured; request/response lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** How websites are structured; request/response lifecycle

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “How websites are structured; request/response lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** How websites are structured; request/response lifecycle

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “How websites are structured; request/response lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

## Week 3 — Stage 1: Computer, web & developer foundations

*Weekly focus: Developer workflow: editor, browser DevTools, documentation and debugging.*

**Day 1 — Explain-back and checkpoint:** How websites are structured; request/response lifecycle

**Lesson focus:** using *MDN — HTTP* as the primary reference, study its treatment of “How websites are structured; request/response lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** Developer workflow: editor, browser DevTools, documentation and debugging

**Lesson focus:** using *Playwright — Documentation* as the primary reference, study its treatment of “Developer workflow: editor, browser DevTools, documentation and debugging”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Playwright — Documentation](https://playwright.dev/docs/intro); [Selenium — Documentation](https://www.selenium.dev/documentation/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** Developer workflow: editor, browser DevTools, documentation and debugging

**Lesson focus:** using *Playwright — Documentation* as the primary reference, study its treatment of “Developer workflow: editor, browser DevTools, documentation and debugging”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Playwright — Documentation](https://playwright.dev/docs/intro); [Selenium — Documentation](https://www.selenium.dev/documentation/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** Developer workflow: editor, browser DevTools, documentation and debugging

**Lesson focus:** using *Playwright — Documentation* as the primary reference, study its treatment of “Developer workflow: editor, browser DevTools, documentation and debugging”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Playwright — Documentation](https://playwright.dev/docs/intro); [Selenium — Documentation](https://www.selenium.dev/documentation/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** Developer workflow: editor, browser DevTools, documentation and debugging

**Lesson focus:** using *Playwright — Documentation* as the primary reference, study its treatment of “Developer workflow: editor, browser DevTools, documentation and debugging”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Playwright — Documentation](https://playwright.dev/docs/intro); [Selenium — Documentation](https://www.selenium.dev/documentation/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** Developer workflow: editor, browser DevTools, documentation and debugging

**Lesson focus:** using *Playwright — Documentation* as the primary reference, study its treatment of “Developer workflow: editor, browser DevTools, documentation and debugging”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Playwright — Documentation](https://playwright.dev/docs/intro); [Selenium — Documentation](https://www.selenium.dev/documentation/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 2 — HTML, CSS & responsive interfaces

- **Tools & technologies:** HTML5, CSS3, Flexbox, Grid, browser DevTools
- **Stage checkpoint:** Build a responsive page that works on mobile and desktop; use semantic elements and accessible labels.

**Day 7 — Concept and mental model:** Semantic HTML, forms, accessibility basics and document structure

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Semantic HTML, forms, accessibility basics and document structure”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

## Week 4 — Stage 2: HTML, CSS & responsive interfaces

*Weekly focus: Semantic HTML, forms, accessibility basics and document structure.*

**Day 1 — Guided walkthrough:** Semantic HTML, forms, accessibility basics and document structure

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Semantic HTML, forms, accessibility basics and document structure”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Semantic HTML, forms, accessibility basics and document structure

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Semantic HTML, forms, accessibility basics and document structure”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Semantic HTML, forms, accessibility basics and document structure

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Semantic HTML, forms, accessibility basics and document structure”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Semantic HTML, forms, accessibility basics and document structure

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Semantic HTML, forms, accessibility basics and document structure”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 5 — Concept and mental model:** CSS selectors, box model, positioning, Flexbox and Grid

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “CSS selectors, box model, positioning, Flexbox and Grid”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout); [MDN — CSS grid layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** CSS selectors, box model, positioning, Flexbox and Grid

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “CSS selectors, box model, positioning, Flexbox and Grid”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout); [MDN — CSS grid layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** CSS selectors, box model, positioning, Flexbox and Grid

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “CSS selectors, box model, positioning, Flexbox and Grid”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout); [MDN — CSS grid layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

# Month 2 — Core concepts

## Week 5 — Stage 2: HTML, CSS & responsive interfaces

*Weekly focus: Responsive design, media queries, typography, spacing and reusable styles.*

**Day 1 — Edge cases and review:** CSS selectors, box model, positioning, Flexbox and Grid

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “CSS selectors, box model, positioning, Flexbox and Grid”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout); [MDN — CSS grid layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** CSS selectors, box model, positioning, Flexbox and Grid

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “CSS selectors, box model, positioning, Flexbox and Grid”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout); [MDN — CSS grid layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 3 — Concept and mental model:** Responsive design, media queries, typography, spacing and reusable styles

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Responsive design, media queries, typography, spacing and reusable styles”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [Material Design 3](https://m3.material.io/); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** Responsive design, media queries, typography, spacing and reusable styles

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Responsive design, media queries, typography, spacing and reusable styles”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [Material Design 3](https://m3.material.io/); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** Responsive design, media queries, typography, spacing and reusable styles

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Responsive design, media queries, typography, spacing and reusable styles”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [Material Design 3](https://m3.material.io/); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** Responsive design, media queries, typography, spacing and reusable styles

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Responsive design, media queries, typography, spacing and reusable styles”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [Material Design 3](https://m3.material.io/); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** Responsive design, media queries, typography, spacing and reusable styles

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Responsive design, media queries, typography, spacing and reusable styles”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [Material Design 3](https://m3.material.io/); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 6 — Stage 2: HTML, CSS & responsive interfaces

*Weekly focus: Browser rendering, accessibility checks and basic SEO.*

**Day 1 — Concept and mental model:** Browser rendering, accessibility checks and basic SEO

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Browser rendering, accessibility checks and basic SEO”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [MDN — Document Object Model](https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** Browser rendering, accessibility checks and basic SEO

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Browser rendering, accessibility checks and basic SEO”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [MDN — Document Object Model](https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** Browser rendering, accessibility checks and basic SEO

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Browser rendering, accessibility checks and basic SEO”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [MDN — Document Object Model](https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** Browser rendering, accessibility checks and basic SEO

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Browser rendering, accessibility checks and basic SEO”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [MDN — Document Object Model](https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** Browser rendering, accessibility checks and basic SEO

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Browser rendering, accessibility checks and basic SEO”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [MDN — Document Object Model](https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 3 — JavaScript programming

- **Tools & technologies:** JavaScript (ES6+), browser APIs
- **Stage checkpoint:** Solve small programming problems and consume a public API with loading and error states.

**Day 6 — Concept and mental model:** Variables, types, operators, conditions, loops and functions

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Variables, types, operators, conditions, loops and functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** Variables, types, operators, conditions, loops and functions

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Variables, types, operators, conditions, loops and functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 7 — Stage 3: JavaScript programming

*Weekly focus: Arrays, objects, scope, closures and modules.*

**Day 1 — Independent exercise:** Variables, types, operators, conditions, loops and functions

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Variables, types, operators, conditions, loops and functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** Variables, types, operators, conditions, loops and functions

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Variables, types, operators, conditions, loops and functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** Variables, types, operators, conditions, loops and functions

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Variables, types, operators, conditions, loops and functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 4 — Concept and mental model:** Arrays, objects, scope, closures and modules

**Lesson focus:** using *MDN — JavaScript Guide* as the primary reference, study its treatment of “Arrays, objects, scope, closures and modules”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** Arrays, objects, scope, closures and modules

**Lesson focus:** using *MDN — JavaScript Guide* as the primary reference, study its treatment of “Arrays, objects, scope, closures and modules”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** Arrays, objects, scope, closures and modules

**Lesson focus:** using *MDN — JavaScript Guide* as the primary reference, study its treatment of “Arrays, objects, scope, closures and modules”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** Arrays, objects, scope, closures and modules

**Lesson focus:** using *MDN — JavaScript Guide* as the primary reference, study its treatment of “Arrays, objects, scope, closures and modules”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

## Week 8 — Stage 3: JavaScript programming

*Weekly focus: DOM manipulation, events, forms and browser storage.*

**Day 1 — Explain-back and checkpoint:** Arrays, objects, scope, closures and modules

**Lesson focus:** using *MDN — JavaScript Guide* as the primary reference, study its treatment of “Arrays, objects, scope, closures and modules”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** DOM manipulation, events, forms and browser storage

**Lesson focus:** using *MDN — Document Object Model* as the primary reference, study its treatment of “DOM manipulation, events, forms and browser storage”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — Document Object Model](https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model); [MDN — Web Storage API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Storage_API); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** DOM manipulation, events, forms and browser storage

**Lesson focus:** using *MDN — Document Object Model* as the primary reference, study its treatment of “DOM manipulation, events, forms and browser storage”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — Document Object Model](https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model); [MDN — Web Storage API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Storage_API); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** DOM manipulation, events, forms and browser storage

**Lesson focus:** using *MDN — Document Object Model* as the primary reference, study its treatment of “DOM manipulation, events, forms and browser storage”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — Document Object Model](https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model); [MDN — Web Storage API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Storage_API); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** DOM manipulation, events, forms and browser storage

**Lesson focus:** using *MDN — Document Object Model* as the primary reference, study its treatment of “DOM manipulation, events, forms and browser storage”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — Document Object Model](https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model); [MDN — Web Storage API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Storage_API); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** DOM manipulation, events, forms and browser storage

**Lesson focus:** using *MDN — Document Object Model* as the primary reference, study its treatment of “DOM manipulation, events, forms and browser storage”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — Document Object Model](https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model); [MDN — Web Storage API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Storage_API); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 7 — Concept and mental model:** Promises, async/await, fetch, JSON and error handling

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “Promises, async/await, fetch, JSON and error handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

# Month 3 — Applied practice

## Week 9 — Stage 3: JavaScript programming

*Weekly focus: Promises, async/await, fetch, JSON and error handling.*

**Day 1 — Guided walkthrough:** Promises, async/await, fetch, JSON and error handling

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “Promises, async/await, fetch, JSON and error handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Promises, async/await, fetch, JSON and error handling

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “Promises, async/await, fetch, JSON and error handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Promises, async/await, fetch, JSON and error handling

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “Promises, async/await, fetch, JSON and error handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Promises, async/await, fetch, JSON and error handling

**Lesson focus:** using *MDN — Fetch API* as the primary reference, study its treatment of “Promises, async/await, fetch, JSON and error handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 4 — Frontend framework & application architecture

- **Tools & technologies:** React, React Router, TypeScript (recommended), Vite
- **Stage checkpoint:** Build a multi-page app with reusable components and typed data where applicable.

**Day 5 — Concept and mental model:** Components, props, state, events and component composition

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “Components, props, state, events and component composition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Material Design 3](https://m3.material.io/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** Components, props, state, events and component composition

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “Components, props, state, events and component composition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Material Design 3](https://m3.material.io/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** Components, props, state, events and component composition

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “Components, props, state, events and component composition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Material Design 3](https://m3.material.io/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

## Week 10 — Stage 4: Frontend framework & application architecture

*Weekly focus: Routing, forms, validation and reusable UI patterns.*

**Day 1 — Edge cases and review:** Components, props, state, events and component composition

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “Components, props, state, events and component composition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Material Design 3](https://m3.material.io/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** Components, props, state, events and component composition

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “Components, props, state, events and component composition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Material Design 3](https://m3.material.io/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 3 — Concept and mental model:** Routing, forms, validation and reusable UI patterns

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “Routing, forms, validation and reusable UI patterns”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** Routing, forms, validation and reusable UI patterns

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “Routing, forms, validation and reusable UI patterns”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** Routing, forms, validation and reusable UI patterns

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “Routing, forms, validation and reusable UI patterns”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** Routing, forms, validation and reusable UI patterns

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “Routing, forms, validation and reusable UI patterns”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** Routing, forms, validation and reusable UI patterns

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “Routing, forms, validation and reusable UI patterns”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 11 — Stage 4: Frontend framework & application architecture

*Weekly focus: API integration, loading/error/empty states and authentication flows.*

**Day 1 — Concept and mental model:** API integration, loading/error/empty states and authentication flows

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “API integration, loading/error/empty states and authentication flows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** API integration, loading/error/empty states and authentication flows

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “API integration, loading/error/empty states and authentication flows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** API integration, loading/error/empty states and authentication flows

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “API integration, loading/error/empty states and authentication flows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** API integration, loading/error/empty states and authentication flows

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “API integration, loading/error/empty states and authentication flows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** API integration, loading/error/empty states and authentication flows

**Lesson focus:** using *React — Learn* as the primary reference, study its treatment of “API integration, loading/error/empty states and authentication flows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [React — Learn](https://react.dev/learn); [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** State management principles, performance basics and accessibility

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “State management principles, performance basics and accessibility”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** State management principles, performance basics and accessibility

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “State management principles, performance basics and accessibility”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 12 — Stage 5: Backend programming & API design

*Weekly focus: Server-side fundamentals, routing, middleware and request lifecycle.*

**Day 1 — Independent exercise:** State management principles, performance basics and accessibility

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “State management principles, performance basics and accessibility”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** State management principles, performance basics and accessibility

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “State management principles, performance basics and accessibility”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** State management principles, performance basics and accessibility

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “State management principles, performance basics and accessibility”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 5 — Backend programming & API design

- **Tools & technologies:** Node.js, Express or NestJS, REST, Postman, OpenAPI
- **Stage checkpoint:** Design and test a documented API with validation and role-based access.

**Day 4 — Concept and mental model:** Server-side fundamentals, routing, middleware and request lifecycle

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Server-side fundamentals, routing, middleware and request lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [React — Learn](https://react.dev/learn); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** Server-side fundamentals, routing, middleware and request lifecycle

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Server-side fundamentals, routing, middleware and request lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [React — Learn](https://react.dev/learn); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** Server-side fundamentals, routing, middleware and request lifecycle

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Server-side fundamentals, routing, middleware and request lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [React — Learn](https://react.dev/learn); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** Server-side fundamentals, routing, middleware and request lifecycle

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Server-side fundamentals, routing, middleware and request lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [React — Learn](https://react.dev/learn); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

# Month 4 — Integration

## Week 13 — Stage 5: Backend programming & API design

*Weekly focus: REST conventions, HTTP methods, status codes and validation.*

**Day 1 — Explain-back and checkpoint:** Server-side fundamentals, routing, middleware and request lifecycle

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Server-side fundamentals, routing, middleware and request lifecycle”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [React — Learn](https://react.dev/learn); [Node.js — Learn](https://nodejs.org/en/learn)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** REST conventions, HTTP methods, status codes and validation

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “REST conventions, HTTP methods, status codes and validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** REST conventions, HTTP methods, status codes and validation

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “REST conventions, HTTP methods, status codes and validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** REST conventions, HTTP methods, status codes and validation

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “REST conventions, HTTP methods, status codes and validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** REST conventions, HTTP methods, status codes and validation

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “REST conventions, HTTP methods, status codes and validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** REST conventions, HTTP methods, status codes and validation

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “REST conventions, HTTP methods, status codes and validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 7 — Concept and mental model:** Authentication, authorization, sessions, tokens and password hashing

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization, sessions, tokens and password hashing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

## Week 14 — Stage 5: Backend programming & API design

*Weekly focus: Authentication, authorization, sessions, tokens and password hashing.*

**Day 1 — Guided walkthrough:** Authentication, authorization, sessions, tokens and password hashing

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization, sessions, tokens and password hashing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Authentication, authorization, sessions, tokens and password hashing

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization, sessions, tokens and password hashing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Authentication, authorization, sessions, tokens and password hashing

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization, sessions, tokens and password hashing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Authentication, authorization, sessions, tokens and password hashing

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization, sessions, tokens and password hashing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 5 — Concept and mental model:** Error handling, logging, file uploads and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Error handling, logging, file uploads and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** Error handling, logging, file uploads and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Error handling, logging, file uploads and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** Error handling, logging, file uploads and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Error handling, logging, file uploads and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

## Week 15 — Stage 6: Databases & data modelling

*Weekly focus: Relational concepts, tables, keys, relationships and normalization.*

**Day 1 — Edge cases and review:** Error handling, logging, file uploads and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Error handling, logging, file uploads and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** Error handling, logging, file uploads and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Error handling, logging, file uploads and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — JavaScript Guide](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 6 — Databases & data modelling

- **Tools & technologies:** PostgreSQL, SQL, Prisma or another ORM; optional MongoDB
- **Stage checkpoint:** Design a relational schema and write joins, constraints and migrations.

**Day 3 — Concept and mental model:** Relational concepts, tables, keys, relationships and normalization

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational concepts, tables, keys, relationships and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** Relational concepts, tables, keys, relationships and normalization

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational concepts, tables, keys, relationships and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** Relational concepts, tables, keys, relationships and normalization

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational concepts, tables, keys, relationships and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** Relational concepts, tables, keys, relationships and normalization

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational concepts, tables, keys, relationships and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** Relational concepts, tables, keys, relationships and normalization

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational concepts, tables, keys, relationships and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 16 — Stage 6: Databases & data modelling

*Weekly focus: SQL: SELECT, JOIN, GROUP BY, indexes and transactions.*

**Day 1 — Concept and mental model:** SQL: SELECT, JOIN, GROUP BY, indexes and transactions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “SQL: SELECT, JOIN, GROUP BY, indexes and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** SQL: SELECT, JOIN, GROUP BY, indexes and transactions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “SQL: SELECT, JOIN, GROUP BY, indexes and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** SQL: SELECT, JOIN, GROUP BY, indexes and transactions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “SQL: SELECT, JOIN, GROUP BY, indexes and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** SQL: SELECT, JOIN, GROUP BY, indexes and transactions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “SQL: SELECT, JOIN, GROUP BY, indexes and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** SQL: SELECT, JOIN, GROUP BY, indexes and transactions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “SQL: SELECT, JOIN, GROUP BY, indexes and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** Schema design, migrations, constraints and query optimization basics

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Schema design, migrations, constraints and query optimization basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [SQLite — Documentation](https://www.sqlite.org/docs.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** Schema design, migrations, constraints and query optimization basics

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Schema design, migrations, constraints and query optimization basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [SQLite — Documentation](https://www.sqlite.org/docs.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

# Month 5 — Systems and quality

## Week 17 — Stage 6: Databases & data modelling

*Weekly focus: Document databases and when a NoSQL model is appropriate.*

**Day 1 — Edge cases and review:** Schema design, migrations, constraints and query optimization basics

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Schema design, migrations, constraints and query optimization basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [SQLite — Documentation](https://www.sqlite.org/docs.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** Schema design, migrations, constraints and query optimization basics

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Schema design, migrations, constraints and query optimization basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [SQLite — Documentation](https://www.sqlite.org/docs.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** Document databases and when a NoSQL model is appropriate

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “Document databases and when a NoSQL model is appropriate”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** Document databases and when a NoSQL model is appropriate

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “Document databases and when a NoSQL model is appropriate”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** Document databases and when a NoSQL model is appropriate

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “Document databases and when a NoSQL model is appropriate”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** Document databases and when a NoSQL model is appropriate

**Lesson focus:** using *MDN — HTML* as the primary reference, study its treatment of “Document databases and when a NoSQL model is appropriate”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — HTML](https://developer.mozilla.org/en-US/docs/Web/HTML); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 7 — Full-stack integration & security

- **Tools & technologies:** React, backend framework, PostgreSQL, OWASP guidance
- **Stage checkpoint:** Demonstrate protected routes and server-side permission checks; never rely only on hiding UI controls.

**Day 7 — Concept and mental model:** Connect frontend, backend and database end-to-end

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Connect frontend, backend and database end-to-end”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

## Week 18 — Stage 7: Full-stack integration & security

*Weekly focus: Authentication lifecycle, authorization checks and secure session handling.*

**Day 1 — Guided and independent practice:** Connect frontend, backend and database end-to-end

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Connect frontend, backend and database end-to-end”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Connect frontend, backend and database end-to-end

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Connect frontend, backend and database end-to-end”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Connect frontend, backend and database end-to-end

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Connect frontend, backend and database end-to-end”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLite — Documentation](https://www.sqlite.org/docs.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 4 — Concept and mental model:** Authentication lifecycle, authorization checks and secure session handling

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication lifecycle, authorization checks and secure session handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** Authentication lifecycle, authorization checks and secure session handling

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication lifecycle, authorization checks and secure session handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** Authentication lifecycle, authorization checks and secure session handling

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication lifecycle, authorization checks and secure session handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** Authentication lifecycle, authorization checks and secure session handling

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication lifecycle, authorization checks and secure session handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---

## Week 19 — Stage 7: Full-stack integration & security

*Weekly focus: Input validation, output encoding, CORS, rate limiting and secrets management.*

**Day 1 — Concept and mental model:** Input validation, output encoding, CORS, rate limiting and secrets management

**Lesson focus:** using *W3C — Forms tutorial* as the primary reference, study its treatment of “Input validation, output encoding, CORS, rate limiting and secrets management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/); [React — Learn](https://react.dev/learn); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 2 — Guided and independent practice:** Input validation, output encoding, CORS, rate limiting and secrets management

**Lesson focus:** using *W3C — Forms tutorial* as the primary reference, study its treatment of “Input validation, output encoding, CORS, rate limiting and secrets management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/); [React — Learn](https://react.dev/learn); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 3 — Edge cases and review:** Input validation, output encoding, CORS, rate limiting and secrets management

**Lesson focus:** using *W3C — Forms tutorial* as the primary reference, study its treatment of “Input validation, output encoding, CORS, rate limiting and secrets management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/); [React — Learn](https://react.dev/learn); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 4 — Explain-back and checkpoint:** Input validation, output encoding, CORS, rate limiting and secrets management

**Lesson focus:** using *W3C — Forms tutorial* as the primary reference, study its treatment of “Input validation, output encoding, CORS, rate limiting and secrets management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/); [React — Learn](https://react.dev/learn); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 5 — Concept and mental model:** Common web risks: injection, XSS, CSRF, broken access control and dependency risks

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Common web risks: injection, XSS, CSRF, broken access control and dependency risks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [web.dev — Learn web development](https://web.dev/learn/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 6 — Guided and independent practice:** Common web risks: injection, XSS, CSRF, broken access control and dependency risks

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Common web risks: injection, XSS, CSRF, broken access control and dependency risks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [web.dev — Learn web development](https://web.dev/learn/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 7 — Edge cases and review:** Common web risks: injection, XSS, CSRF, broken access control and dependency risks

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Common web risks: injection, XSS, CSRF, broken access control and dependency risks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [web.dev — Learn web development](https://web.dev/learn/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

---

## Week 20 — Stage 8: Testing, quality & collaboration

*Weekly focus: Unit, integration and end-to-end testing concepts.*

**Day 1 — Explain-back and checkpoint:** Common web risks: injection, XSS, CSRF, broken access control and dependency risks

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Common web risks: injection, XSS, CSRF, broken access control and dependency risks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [web.dev — Learn web development](https://web.dev/learn/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 8 — Testing, quality & collaboration

- **Tools & technologies:** Vitest/Jest, React Testing Library, Playwright, Git, GitHub
- **Stage checkpoint:** Write tests for core workflows and resolve a bug using a reproducible test.

**Day 2 — Concept and mental model:** Unit, integration and end-to-end testing concepts

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Unit, integration and end-to-end testing concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 3 — Guided and independent practice:** Unit, integration and end-to-end testing concepts

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Unit, integration and end-to-end testing concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 4 — Edge cases and review:** Unit, integration and end-to-end testing concepts

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Unit, integration and end-to-end testing concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 5 — Explain-back and checkpoint:** Unit, integration and end-to-end testing concepts

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Unit, integration and end-to-end testing concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 6 — Concept and mental model:** Test API routes, UI components, forms and critical user journeys

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Test API routes, UI components, forms and critical user journeys”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Express — Routing](https://expressjs.com/en/guide/routing.html); [W3C — Introduction to Web Accessibility](https://www.w3.org/WAI/fundamentals/accessibility-intro/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** Test API routes, UI components, forms and critical user journeys

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Test API routes, UI components, forms and critical user journeys”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Express — Routing](https://expressjs.com/en/guide/routing.html); [W3C — Introduction to Web Accessibility](https://www.w3.org/WAI/fundamentals/accessibility-intro/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

## Week 21 — Stage 8: Testing, quality & collaboration

*Weekly focus: Git branches, pull requests, code reviews and issue tracking.*

**Day 1 — Edge cases and review:** Test API routes, UI components, forms and critical user journeys

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Test API routes, UI components, forms and critical user journeys”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Express — Routing](https://expressjs.com/en/guide/routing.html); [W3C — Introduction to Web Accessibility](https://www.w3.org/WAI/fundamentals/accessibility-intro/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** Test API routes, UI components, forms and critical user journeys

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “Test API routes, UI components, forms and critical user journeys”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Express — Routing](https://expressjs.com/en/guide/routing.html); [W3C — Introduction to Web Accessibility](https://www.w3.org/WAI/fundamentals/accessibility-intro/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** Git branches, pull requests, code reviews and issue tracking

**Lesson focus:** using *GitHub — GitHub flow* as the primary reference, study its treatment of “Git branches, pull requests, code reviews and issue tracking”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [Git — Documentation](https://git-scm.com/doc); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** Git branches, pull requests, code reviews and issue tracking

**Lesson focus:** using *GitHub — GitHub flow* as the primary reference, study its treatment of “Git branches, pull requests, code reviews and issue tracking”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [Git — Documentation](https://git-scm.com/doc); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** Git branches, pull requests, code reviews and issue tracking

**Lesson focus:** using *GitHub — GitHub flow* as the primary reference, study its treatment of “Git branches, pull requests, code reviews and issue tracking”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [Git — Documentation](https://git-scm.com/doc); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** Git branches, pull requests, code reviews and issue tracking

**Lesson focus:** using *GitHub — GitHub flow* as the primary reference, study its treatment of “Git branches, pull requests, code reviews and issue tracking”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [Git — Documentation](https://git-scm.com/doc); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 7 — Concept and mental model:** Linting, formatting, debugging and readable documentation

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Linting, formatting, debugging and readable documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

# Month 6 — Industry delivery

## Week 22 — Stage 9: Deployment, DevOps & observability

*Weekly focus: Builds, environment configuration and production vs development.*

**Day 1 — Guided and independent practice:** Linting, formatting, debugging and readable documentation

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Linting, formatting, debugging and readable documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Linting, formatting, debugging and readable documentation

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Linting, formatting, debugging and readable documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Linting, formatting, debugging and readable documentation

**Lesson focus:** using *MDN — Learn web development* as the primary reference, study its treatment of “Linting, formatting, debugging and readable documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [React — Learn](https://react.dev/learn); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 9 — Deployment, DevOps & observability

- **Tools & technologies:** Docker, GitHub Actions, cloud hosting platform, managed PostgreSQL
- **Stage checkpoint:** Deploy a full-stack app with secrets configured outside source code and a working health check.

**Day 4 — Concept and mental model:** Builds, environment configuration and production vs development

**Lesson focus:** using *The Twelve-Factor App* as the primary reference, study its treatment of “Builds, environment configuration and production vs development”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [The Twelve-Factor App](https://12factor.net/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** Builds, environment configuration and production vs development

**Lesson focus:** using *The Twelve-Factor App* as the primary reference, study its treatment of “Builds, environment configuration and production vs development”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [The Twelve-Factor App](https://12factor.net/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** Builds, environment configuration and production vs development

**Lesson focus:** using *The Twelve-Factor App* as the primary reference, study its treatment of “Builds, environment configuration and production vs development”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [The Twelve-Factor App](https://12factor.net/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** Builds, environment configuration and production vs development

**Lesson focus:** using *The Twelve-Factor App* as the primary reference, study its treatment of “Builds, environment configuration and production vs development”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [The Twelve-Factor App](https://12factor.net/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---

## Week 23 — Stage 9: Deployment, DevOps & observability

*Weekly focus: Deploy frontend, backend and database; domains, HTTPS and DNS.*

**Day 1 — Concept and mental model:** Deploy frontend, backend and database; domains, HTTPS and DNS

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Deploy frontend, backend and database; domains, HTTPS and DNS”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 2 — Guided and independent practice:** Deploy frontend, backend and database; domains, HTTPS and DNS

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Deploy frontend, backend and database; domains, HTTPS and DNS”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 3 — Edge cases and review:** Deploy frontend, backend and database; domains, HTTPS and DNS

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Deploy frontend, backend and database; domains, HTTPS and DNS”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 4 — Explain-back and checkpoint:** Deploy frontend, backend and database; domains, HTTPS and DNS

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Deploy frontend, backend and database; domains, HTTPS and DNS”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [MDN — HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 5 — Concept and mental model:** Docker fundamentals, CI/CD pipeline concepts and database backups

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Docker fundamentals, CI/CD pipeline concepts and database backups”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Docker — Get started](https://docs.docker.com/get-started/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 6 — Guided and independent practice:** Docker fundamentals, CI/CD pipeline concepts and database backups

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Docker fundamentals, CI/CD pipeline concepts and database backups”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Docker — Get started](https://docs.docker.com/get-started/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 7 — Edge cases and review:** Docker fundamentals, CI/CD pipeline concepts and database backups

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Docker fundamentals, CI/CD pipeline concepts and database backups”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Docker — Get started](https://docs.docker.com/get-started/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

---

## Week 24 — Stage 9: Deployment, DevOps & observability

*Weekly focus: Logs, monitoring, uptime, performance and rollback basics.*

**Day 1 — Explain-back and checkpoint:** Docker fundamentals, CI/CD pipeline concepts and database backups

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Docker fundamentals, CI/CD pipeline concepts and database backups”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Docker — Get started](https://docs.docker.com/get-started/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 2 — Concept and mental model:** Logs, monitoring, uptime, performance and rollback basics

**Lesson focus:** using *OpenTelemetry — What is it?* as the primary reference, study its treatment of “Logs, monitoring, uptime, performance and rollback basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 3 — Guided and independent practice:** Logs, monitoring, uptime, performance and rollback basics

**Lesson focus:** using *OpenTelemetry — What is it?* as the primary reference, study its treatment of “Logs, monitoring, uptime, performance and rollback basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 4 — Edge cases and review:** Logs, monitoring, uptime, performance and rollback basics

**Lesson focus:** using *OpenTelemetry — What is it?* as the primary reference, study its treatment of “Logs, monitoring, uptime, performance and rollback basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 5 — Explain-back and checkpoint:** Logs, monitoring, uptime, performance and rollback basics

**Lesson focus:** using *OpenTelemetry — What is it?* as the primary reference, study its treatment of “Logs, monitoring, uptime, performance and rollback basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 10 — Portfolio, system design & job readiness

- **Tools & technologies:** GitHub, portfolio site, diagramming tool, interview practice
- **Stage checkpoint:** Present the application end-to-end and explain architecture, security, tests and deployment.

**Day 6 — Concept and mental model:** System design basics: scalability, caching, queues and trade-offs

**Lesson focus:** using *Azure Architecture Center* as the primary reference, study its treatment of “System design basics: scalability, caching, queues and trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Redis — Documentation](https://redis.io/docs/latest/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** System design basics: scalability, caching, queues and trade-offs

**Lesson focus:** using *Azure Architecture Center* as the primary reference, study its treatment of “System design basics: scalability, caching, queues and trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Redis — Documentation](https://redis.io/docs/latest/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

## Week 25 — Stage 10: Portfolio, system design & job readiness

*Weekly focus: Performance, accessibility, SEO and maintainability review.*

**Day 1 — Edge cases and review:** System design basics: scalability, caching, queues and trade-offs

**Lesson focus:** using *Azure Architecture Center* as the primary reference, study its treatment of “System design basics: scalability, caching, queues and trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Redis — Documentation](https://redis.io/docs/latest/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** System design basics: scalability, caching, queues and trade-offs

**Lesson focus:** using *Azure Architecture Center* as the primary reference, study its treatment of “System design basics: scalability, caching, queues and trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Redis — Documentation](https://redis.io/docs/latest/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** Performance, accessibility, SEO and maintainability review

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Performance, accessibility, SEO and maintainability review”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** Performance, accessibility, SEO and maintainability review

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Performance, accessibility, SEO and maintainability review”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** Performance, accessibility, SEO and maintainability review

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Performance, accessibility, SEO and maintainability review”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** Performance, accessibility, SEO and maintainability review

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Performance, accessibility, SEO and maintainability review”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development); [W3C — Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 7 — Concept and mental model:** Write a strong README, screenshots, demo, architecture and project decisions

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Write a strong README, screenshots, demo, architecture and project decisions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

## Week 26 — Stage 10: Portfolio, system design & job readiness

*Weekly focus: Resume, GitHub profile, interview practice, debugging and explaining trade-offs.*

**Final industry set.** Complete the real-world delivery requirements below in addition to this week's concept work:

- Select a genuine user, campus, community or business problem.
- Gather requirements and define measurable success criteria.
- Design and implement an end-to-end solution using the domain tools.
- Handle realistic data, edge cases, accessibility/usability, security and reliability where relevant.
- Test with users or representative scenarios; record issues and improvements.
- Deploy, publish or package the work so it can be reviewed.
- Prepare a README/case study, architecture or design decisions, demo and presentation.
- Complete a timed problem-solving and technical interview practice.

**Day 1 — Guided and independent practice:** Write a strong README, screenshots, demo, architecture and project decisions

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Write a strong README, screenshots, demo, architecture and project decisions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Write a strong README, screenshots, demo, architecture and project decisions

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Write a strong README, screenshots, demo, architecture and project decisions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Write a strong README, screenshots, demo, architecture and project decisions

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Write a strong README, screenshots, demo, architecture and project decisions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/); [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 4 — Concept and mental model:** Resume, GitHub profile, interview practice, debugging and explaining trade-offs

**Lesson focus:** using *LeetCode — Practice* as the primary reference, study its treatment of “Resume, GitHub profile, interview practice, debugging and explaining trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [LeetCode — Practice](https://leetcode.com/); [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** Resume, GitHub profile, interview practice, debugging and explaining trade-offs

**Lesson focus:** using *LeetCode — Practice* as the primary reference, study its treatment of “Resume, GitHub profile, interview practice, debugging and explaining trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [LeetCode — Practice](https://leetcode.com/); [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** Resume, GitHub profile, interview practice, debugging and explaining trade-offs

**Lesson focus:** using *LeetCode — Practice* as the primary reference, study its treatment of “Resume, GitHub profile, interview practice, debugging and explaining trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [LeetCode — Practice](https://leetcode.com/); [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** Resume, GitHub profile, interview practice, debugging and explaining trade-offs

**Lesson focus:** using *LeetCode — Practice* as the primary reference, study its treatment of “Resume, GitHub profile, interview practice, debugging and explaining trade-offs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [LeetCode — Practice](https://leetcode.com/); [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [MDN — Learn web development](https://developer.mozilla.org/en-US/docs/Learn_web_development)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---
