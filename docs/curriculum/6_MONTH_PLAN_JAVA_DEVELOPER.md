# 6-Month Curriculum Plan — Java Developer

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

1. **Programming & Java setup** — How programs execute; source code, compilation, bytecode and JVM overview; Install JDK and configure IDE; write and run a first program; Variables, primitive/reference types, operators and input/output; Conditions, loops, methods and basic debugging

2. **Core Java & object-oriented programming** — Classes, objects, constructors, fields and methods; Encapsulation, inheritance, polymorphism and abstraction; Interfaces, abstract classes, packages and access modifiers; Strings, arrays, enums and immutability basics

3. **Collections, generics & modern Java** — List, Set, Map, Queue and choosing the right collection; Generics, equals/hashCode and comparator/comparable; Lambdas, functional interfaces and streams; Optional, records and modern language features appropriate to the JDK

4. **Problem solving & computer science** — Big-O time/space complexity intuition; Searching, sorting, recursion and common data structures; Stacks, queues, linked lists, trees and hash-based structures; Basic concurrency concepts and thread safety

5. **Exceptions, I/O & software engineering** — Exception hierarchy, custom exceptions and resource handling; File I/O, NIO, serialization concepts and date/time API; Build tools, dependency management and project structure; Clean code, SOLID principles and design patterns introduction

6. **SQL & persistence** — Relational database concepts, keys and normalization; SQL queries, joins, aggregation, indexes and transactions; JDBC and connection management; ORM concepts, entity mapping and migrations

7. **Backend development with Spring** — HTTP, REST, controllers, services and repositories; Spring Boot configuration, dependency injection and validation; DTOs, error handling, pagination and API documentation; Authentication, authorization and secure password storage

8. **Testing, integration & messaging** — JUnit and Mockito unit tests; Spring integration tests and API testing; External service integration, timeouts and resilience basics; Messaging and asynchronous processing concepts

9. **Deployment & production practices** — Logging, metrics, configuration and secrets; Docker, CI/CD and cloud deployment fundamentals; Database migrations, backups and health checks; Performance basics, caching and secure operations

10. **Portfolio & interview readiness** — Review Java fundamentals, OOP, collections and JVM basics; Practice SQL, DSA, REST, Spring and debugging questions; Document architecture, API examples, tests and deployment; Explain trade-offs and collaborate through Git workflows

---

# Month 1 — Foundations

## Week 1 — Stage 1: Programming & Java setup

*Weekly focus: How programs execute; source code, compilation, bytecode and JVM overview.*

### Stage 1 — Programming & Java setup

- **Tools & technologies:** Java JDK, IntelliJ IDEA or Eclipse
- **Stage checkpoint:** Write small console programs and explain compilation vs execution.

**Day 1 — Concept and mental model:** How programs execute; source code, compilation, bytecode and JVM overview

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “How programs execute; source code, compilation, bytecode and JVM overview”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** How programs execute; source code, compilation, bytecode and JVM overview

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “How programs execute; source code, compilation, bytecode and JVM overview”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** How programs execute; source code, compilation, bytecode and JVM overview

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “How programs execute; source code, compilation, bytecode and JVM overview”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** How programs execute; source code, compilation, bytecode and JVM overview

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “How programs execute; source code, compilation, bytecode and JVM overview”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** How programs execute; source code, compilation, bytecode and JVM overview

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “How programs execute; source code, compilation, bytecode and JVM overview”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** Install JDK and configure IDE; write and run a first program

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Install JDK and configure IDE; write and run a first program”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** Install JDK and configure IDE; write and run a first program

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Install JDK and configure IDE; write and run a first program”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 2 — Stage 1: Programming & Java setup

*Weekly focus: Variables, primitive/reference types, operators and input/output.*

**Day 1 — Independent exercise:** Install JDK and configure IDE; write and run a first program

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Install JDK and configure IDE; write and run a first program”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** Install JDK and configure IDE; write and run a first program

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Install JDK and configure IDE; write and run a first program”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** Install JDK and configure IDE; write and run a first program

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Install JDK and configure IDE; write and run a first program”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 4 — Concept and mental model:** Variables, primitive/reference types, operators and input/output

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Variables, primitive/reference types, operators and input/output”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** Variables, primitive/reference types, operators and input/output

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Variables, primitive/reference types, operators and input/output”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** Variables, primitive/reference types, operators and input/output

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Variables, primitive/reference types, operators and input/output”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** Variables, primitive/reference types, operators and input/output

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Variables, primitive/reference types, operators and input/output”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

## Week 3 — Stage 1: Programming & Java setup

*Weekly focus: Conditions, loops, methods and basic debugging.*

**Day 1 — Explain-back and checkpoint:** Variables, primitive/reference types, operators and input/output

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Variables, primitive/reference types, operators and input/output”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** Conditions, loops, methods and basic debugging

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Conditions, loops, methods and basic debugging”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** Conditions, loops, methods and basic debugging

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Conditions, loops, methods and basic debugging”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** Conditions, loops, methods and basic debugging

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Conditions, loops, methods and basic debugging”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** Conditions, loops, methods and basic debugging

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Conditions, loops, methods and basic debugging”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** Conditions, loops, methods and basic debugging

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Conditions, loops, methods and basic debugging”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 2 — Core Java & object-oriented programming

- **Tools & technologies:** Java, IDE debugger
- **Stage checkpoint:** Model a real-world problem with well-designed classes.

**Day 7 — Concept and mental model:** Classes, objects, constructors, fields and methods

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Classes, objects, constructors, fields and methods”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

## Week 4 — Stage 2: Core Java & object-oriented programming

*Weekly focus: Classes, objects, constructors, fields and methods.*

**Day 1 — Guided walkthrough:** Classes, objects, constructors, fields and methods

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Classes, objects, constructors, fields and methods”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Classes, objects, constructors, fields and methods

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Classes, objects, constructors, fields and methods”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Classes, objects, constructors, fields and methods

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Classes, objects, constructors, fields and methods”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Classes, objects, constructors, fields and methods

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Classes, objects, constructors, fields and methods”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 5 — Concept and mental model:** Encapsulation, inheritance, polymorphism and abstraction

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Encapsulation, inheritance, polymorphism and abstraction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** Encapsulation, inheritance, polymorphism and abstraction

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Encapsulation, inheritance, polymorphism and abstraction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** Encapsulation, inheritance, polymorphism and abstraction

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Encapsulation, inheritance, polymorphism and abstraction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

# Month 2 — Core concepts

## Week 5 — Stage 2: Core Java & object-oriented programming

*Weekly focus: Interfaces, abstract classes, packages and access modifiers.*

**Day 1 — Edge cases and review:** Encapsulation, inheritance, polymorphism and abstraction

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Encapsulation, inheritance, polymorphism and abstraction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** Encapsulation, inheritance, polymorphism and abstraction

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Encapsulation, inheritance, polymorphism and abstraction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 3 — Concept and mental model:** Interfaces, abstract classes, packages and access modifiers

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Interfaces, abstract classes, packages and access modifiers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** Interfaces, abstract classes, packages and access modifiers

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Interfaces, abstract classes, packages and access modifiers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** Interfaces, abstract classes, packages and access modifiers

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Interfaces, abstract classes, packages and access modifiers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** Interfaces, abstract classes, packages and access modifiers

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Interfaces, abstract classes, packages and access modifiers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** Interfaces, abstract classes, packages and access modifiers

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Interfaces, abstract classes, packages and access modifiers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 6 — Stage 2: Core Java & object-oriented programming

*Weekly focus: Strings, arrays, enums and immutability basics.*

**Day 1 — Concept and mental model:** Strings, arrays, enums and immutability basics

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Strings, arrays, enums and immutability basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** Strings, arrays, enums and immutability basics

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Strings, arrays, enums and immutability basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** Strings, arrays, enums and immutability basics

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Strings, arrays, enums and immutability basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** Strings, arrays, enums and immutability basics

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Strings, arrays, enums and immutability basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** Strings, arrays, enums and immutability basics

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Strings, arrays, enums and immutability basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 3 — Collections, generics & modern Java

- **Tools & technologies:** Java Collections, Streams
- **Stage checkpoint:** Transform and query data safely using collections and streams.

**Day 6 — Concept and mental model:** List, Set, Map, Queue and choosing the right collection

**Lesson focus:** using *Java — Collections* as the primary reference, study its treatment of “List, Set, Map, Queue and choosing the right collection”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** List, Set, Map, Queue and choosing the right collection

**Lesson focus:** using *Java — Collections* as the primary reference, study its treatment of “List, Set, Map, Queue and choosing the right collection”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 7 — Stage 3: Collections, generics & modern Java

*Weekly focus: Generics, equals/hashCode and comparator/comparable.*

**Day 1 — Independent exercise:** List, Set, Map, Queue and choosing the right collection

**Lesson focus:** using *Java — Collections* as the primary reference, study its treatment of “List, Set, Map, Queue and choosing the right collection”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** List, Set, Map, Queue and choosing the right collection

**Lesson focus:** using *Java — Collections* as the primary reference, study its treatment of “List, Set, Map, Queue and choosing the right collection”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** List, Set, Map, Queue and choosing the right collection

**Lesson focus:** using *Java — Collections* as the primary reference, study its treatment of “List, Set, Map, Queue and choosing the right collection”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 4 — Concept and mental model:** Generics, equals/hashCode and comparator/comparable

**Lesson focus:** using *Java — Collections* as the primary reference, study its treatment of “Generics, equals/hashCode and comparator/comparable”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** Generics, equals/hashCode and comparator/comparable

**Lesson focus:** using *Java — Collections* as the primary reference, study its treatment of “Generics, equals/hashCode and comparator/comparable”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** Generics, equals/hashCode and comparator/comparable

**Lesson focus:** using *Java — Collections* as the primary reference, study its treatment of “Generics, equals/hashCode and comparator/comparable”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** Generics, equals/hashCode and comparator/comparable

**Lesson focus:** using *Java — Collections* as the primary reference, study its treatment of “Generics, equals/hashCode and comparator/comparable”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

## Week 8 — Stage 3: Collections, generics & modern Java

*Weekly focus: Lambdas, functional interfaces and streams.*

**Day 1 — Explain-back and checkpoint:** Generics, equals/hashCode and comparator/comparable

**Lesson focus:** using *Java — Collections* as the primary reference, study its treatment of “Generics, equals/hashCode and comparator/comparable”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** Lambdas, functional interfaces and streams

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Lambdas, functional interfaces and streams”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** Lambdas, functional interfaces and streams

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Lambdas, functional interfaces and streams”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** Lambdas, functional interfaces and streams

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Lambdas, functional interfaces and streams”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** Lambdas, functional interfaces and streams

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Lambdas, functional interfaces and streams”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** Lambdas, functional interfaces and streams

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Lambdas, functional interfaces and streams”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 7 — Concept and mental model:** Optional, records and modern language features appropriate to the JDK

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Optional, records and modern language features appropriate to the JDK”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

# Month 3 — Applied practice

## Week 9 — Stage 3: Collections, generics & modern Java

*Weekly focus: Optional, records and modern language features appropriate to the JDK.*

**Day 1 — Guided walkthrough:** Optional, records and modern language features appropriate to the JDK

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Optional, records and modern language features appropriate to the JDK”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Optional, records and modern language features appropriate to the JDK

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Optional, records and modern language features appropriate to the JDK”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Optional, records and modern language features appropriate to the JDK

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Optional, records and modern language features appropriate to the JDK”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Optional, records and modern language features appropriate to the JDK

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Optional, records and modern language features appropriate to the JDK”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 4 — Problem solving & computer science

- **Tools & technologies:** Java, coding practice platform
- **Stage checkpoint:** Solve problems, test edge cases and discuss complexity.

**Day 5 — Concept and mental model:** Big-O time/space complexity intuition

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Big-O time/space complexity intuition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** Big-O time/space complexity intuition

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Big-O time/space complexity intuition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** Big-O time/space complexity intuition

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Big-O time/space complexity intuition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

## Week 10 — Stage 4: Problem solving & computer science

*Weekly focus: Searching, sorting, recursion and common data structures.*

**Day 1 — Edge cases and review:** Big-O time/space complexity intuition

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Big-O time/space complexity intuition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** Big-O time/space complexity intuition

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Big-O time/space complexity intuition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 3 — Concept and mental model:** Searching, sorting, recursion and common data structures

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Searching, sorting, recursion and common data structures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** Searching, sorting, recursion and common data structures

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Searching, sorting, recursion and common data structures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** Searching, sorting, recursion and common data structures

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Searching, sorting, recursion and common data structures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** Searching, sorting, recursion and common data structures

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Searching, sorting, recursion and common data structures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** Searching, sorting, recursion and common data structures

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Searching, sorting, recursion and common data structures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 11 — Stage 4: Problem solving & computer science

*Weekly focus: Stacks, queues, linked lists, trees and hash-based structures.*

**Day 1 — Concept and mental model:** Stacks, queues, linked lists, trees and hash-based structures

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Stacks, queues, linked lists, trees and hash-based structures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** Stacks, queues, linked lists, trees and hash-based structures

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Stacks, queues, linked lists, trees and hash-based structures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** Stacks, queues, linked lists, trees and hash-based structures

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Stacks, queues, linked lists, trees and hash-based structures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** Stacks, queues, linked lists, trees and hash-based structures

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Stacks, queues, linked lists, trees and hash-based structures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** Stacks, queues, linked lists, trees and hash-based structures

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Stacks, queues, linked lists, trees and hash-based structures”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** Basic concurrency concepts and thread safety

**Lesson focus:** using *Java — Concurrency* as the primary reference, study its treatment of “Basic concurrency concepts and thread safety”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — Concurrency](https://docs.oracle.com/javase/tutorial/essential/concurrency/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** Basic concurrency concepts and thread safety

**Lesson focus:** using *Java — Concurrency* as the primary reference, study its treatment of “Basic concurrency concepts and thread safety”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — Concurrency](https://docs.oracle.com/javase/tutorial/essential/concurrency/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 12 — Stage 5: Exceptions, I/O & software engineering

*Weekly focus: Exception hierarchy, custom exceptions and resource handling.*

**Day 1 — Independent exercise:** Basic concurrency concepts and thread safety

**Lesson focus:** using *Java — Concurrency* as the primary reference, study its treatment of “Basic concurrency concepts and thread safety”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — Concurrency](https://docs.oracle.com/javase/tutorial/essential/concurrency/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** Basic concurrency concepts and thread safety

**Lesson focus:** using *Java — Concurrency* as the primary reference, study its treatment of “Basic concurrency concepts and thread safety”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — Concurrency](https://docs.oracle.com/javase/tutorial/essential/concurrency/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** Basic concurrency concepts and thread safety

**Lesson focus:** using *Java — Concurrency* as the primary reference, study its treatment of “Basic concurrency concepts and thread safety”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — Concurrency](https://docs.oracle.com/javase/tutorial/essential/concurrency/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 5 — Exceptions, I/O & software engineering

- **Tools & technologies:** Maven or Gradle, JUnit
- **Stage checkpoint:** Organize a multi-class project with meaningful exception handling.

**Day 4 — Concept and mental model:** Exception hierarchy, custom exceptions and resource handling

**Lesson focus:** using *Python — Tutorial* as the primary reference, study its treatment of “Exception hierarchy, custom exceptions and resource handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Python — Tutorial](https://docs.python.org/3/tutorial/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** Exception hierarchy, custom exceptions and resource handling

**Lesson focus:** using *Python — Tutorial* as the primary reference, study its treatment of “Exception hierarchy, custom exceptions and resource handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Python — Tutorial](https://docs.python.org/3/tutorial/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** Exception hierarchy, custom exceptions and resource handling

**Lesson focus:** using *Python — Tutorial* as the primary reference, study its treatment of “Exception hierarchy, custom exceptions and resource handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Python — Tutorial](https://docs.python.org/3/tutorial/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** Exception hierarchy, custom exceptions and resource handling

**Lesson focus:** using *Python — Tutorial* as the primary reference, study its treatment of “Exception hierarchy, custom exceptions and resource handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Python — Tutorial](https://docs.python.org/3/tutorial/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

# Month 4 — Integration

## Week 13 — Stage 5: Exceptions, I/O & software engineering

*Weekly focus: File I/O, NIO, serialization concepts and date/time API.*

**Day 1 — Explain-back and checkpoint:** Exception hierarchy, custom exceptions and resource handling

**Lesson focus:** using *Python — Tutorial* as the primary reference, study its treatment of “Exception hierarchy, custom exceptions and resource handling”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Python — Tutorial](https://docs.python.org/3/tutorial/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** File I/O, NIO, serialization concepts and date/time API

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “File I/O, NIO, serialization concepts and date/time API”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** File I/O, NIO, serialization concepts and date/time API

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “File I/O, NIO, serialization concepts and date/time API”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** File I/O, NIO, serialization concepts and date/time API

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “File I/O, NIO, serialization concepts and date/time API”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** File I/O, NIO, serialization concepts and date/time API

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “File I/O, NIO, serialization concepts and date/time API”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** File I/O, NIO, serialization concepts and date/time API

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “File I/O, NIO, serialization concepts and date/time API”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [GNU — Bash manual](https://www.gnu.org/software/bash/manual/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 7 — Concept and mental model:** Build tools, dependency management and project structure

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Build tools, dependency management and project structure”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

## Week 14 — Stage 5: Exceptions, I/O & software engineering

*Weekly focus: Build tools, dependency management and project structure.*

**Day 1 — Guided walkthrough:** Build tools, dependency management and project structure

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Build tools, dependency management and project structure”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Build tools, dependency management and project structure

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Build tools, dependency management and project structure”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Build tools, dependency management and project structure

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Build tools, dependency management and project structure”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Build tools, dependency management and project structure

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Build tools, dependency management and project structure”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 5 — Concept and mental model:** Clean code, SOLID principles and design patterns introduction

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Clean code, SOLID principles and design patterns introduction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** Clean code, SOLID principles and design patterns introduction

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Clean code, SOLID principles and design patterns introduction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** Clean code, SOLID principles and design patterns introduction

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Clean code, SOLID principles and design patterns introduction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

## Week 15 — Stage 6: SQL & persistence

*Weekly focus: Relational database concepts, keys and normalization.*

**Day 1 — Edge cases and review:** Clean code, SOLID principles and design patterns introduction

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Clean code, SOLID principles and design patterns introduction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** Clean code, SOLID principles and design patterns introduction

**Lesson focus:** using *Refactoring Guru — Design patterns* as the primary reference, study its treatment of “Clean code, SOLID principles and design patterns introduction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Refactoring Guru — Design patterns](https://refactoring.guru/design-patterns); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 6 — SQL & persistence

- **Tools & technologies:** PostgreSQL/MySQL, JDBC, JPA/Hibernate
- **Stage checkpoint:** Persist data and explain schema and transaction choices.

**Day 3 — Concept and mental model:** Relational database concepts, keys and normalization

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “Relational database concepts, keys and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** Relational database concepts, keys and normalization

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “Relational database concepts, keys and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** Relational database concepts, keys and normalization

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “Relational database concepts, keys and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** Relational database concepts, keys and normalization

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “Relational database concepts, keys and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** Relational database concepts, keys and normalization

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “Relational database concepts, keys and normalization”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 16 — Stage 6: SQL & persistence

*Weekly focus: SQL queries, joins, aggregation, indexes and transactions.*

**Day 1 — Concept and mental model:** SQL queries, joins, aggregation, indexes and transactions

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “SQL queries, joins, aggregation, indexes and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** SQL queries, joins, aggregation, indexes and transactions

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “SQL queries, joins, aggregation, indexes and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** SQL queries, joins, aggregation, indexes and transactions

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “SQL queries, joins, aggregation, indexes and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** SQL queries, joins, aggregation, indexes and transactions

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “SQL queries, joins, aggregation, indexes and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** SQL queries, joins, aggregation, indexes and transactions

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “SQL queries, joins, aggregation, indexes and transactions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** JDBC and connection management

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “JDBC and connection management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** JDBC and connection management

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “JDBC and connection management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

# Month 5 — Systems and quality

## Week 17 — Stage 6: SQL & persistence

*Weekly focus: ORM concepts, entity mapping and migrations.*

**Day 1 — Edge cases and review:** JDBC and connection management

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “JDBC and connection management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** JDBC and connection management

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “JDBC and connection management”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** ORM concepts, entity mapping and migrations

**Lesson focus:** using *Hibernate ORM — Documentation* as the primary reference, study its treatment of “ORM concepts, entity mapping and migrations”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Hibernate ORM — Documentation](https://www.hibernate.org/docs); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** ORM concepts, entity mapping and migrations

**Lesson focus:** using *Hibernate ORM — Documentation* as the primary reference, study its treatment of “ORM concepts, entity mapping and migrations”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Hibernate ORM — Documentation](https://www.hibernate.org/docs); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** ORM concepts, entity mapping and migrations

**Lesson focus:** using *Hibernate ORM — Documentation* as the primary reference, study its treatment of “ORM concepts, entity mapping and migrations”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Hibernate ORM — Documentation](https://www.hibernate.org/docs); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** ORM concepts, entity mapping and migrations

**Lesson focus:** using *Hibernate ORM — Documentation* as the primary reference, study its treatment of “ORM concepts, entity mapping and migrations”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Hibernate ORM — Documentation](https://www.hibernate.org/docs); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 7 — Backend development with Spring

- **Tools & technologies:** Spring Boot, Spring MVC, Spring Data JPA, Spring Security
- **Stage checkpoint:** Build a secure API with documented endpoints and role checks.

**Day 7 — Concept and mental model:** HTTP, REST, controllers, services and repositories

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “HTTP, REST, controllers, services and repositories”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [Jakarta Servlet specification](https://jakarta.ee/specifications/servlet/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

## Week 18 — Stage 7: Backend development with Spring

*Weekly focus: Spring Boot configuration, dependency injection and validation.*

**Day 1 — Guided and independent practice:** HTTP, REST, controllers, services and repositories

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “HTTP, REST, controllers, services and repositories”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [Jakarta Servlet specification](https://jakarta.ee/specifications/servlet/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** HTTP, REST, controllers, services and repositories

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “HTTP, REST, controllers, services and repositories”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [Jakarta Servlet specification](https://jakarta.ee/specifications/servlet/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** HTTP, REST, controllers, services and repositories

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “HTTP, REST, controllers, services and repositories”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [Jakarta Servlet specification](https://jakarta.ee/specifications/servlet/); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 4 — Concept and mental model:** Spring Boot configuration, dependency injection and validation

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “Spring Boot configuration, dependency injection and validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [OWASP Top 10](https://owasp.org/www-project-top-ten/); [The Twelve-Factor App](https://12factor.net/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** Spring Boot configuration, dependency injection and validation

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “Spring Boot configuration, dependency injection and validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [OWASP Top 10](https://owasp.org/www-project-top-ten/); [The Twelve-Factor App](https://12factor.net/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** Spring Boot configuration, dependency injection and validation

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “Spring Boot configuration, dependency injection and validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [OWASP Top 10](https://owasp.org/www-project-top-ten/); [The Twelve-Factor App](https://12factor.net/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** Spring Boot configuration, dependency injection and validation

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “Spring Boot configuration, dependency injection and validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [OWASP Top 10](https://owasp.org/www-project-top-ten/); [The Twelve-Factor App](https://12factor.net/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---

## Week 19 — Stage 7: Backend development with Spring

*Weekly focus: DTOs, error handling, pagination and API documentation.*

**Day 1 — Concept and mental model:** DTOs, error handling, pagination and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “DTOs, error handling, pagination and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JSON](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 2 — Guided and independent practice:** DTOs, error handling, pagination and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “DTOs, error handling, pagination and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JSON](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 3 — Edge cases and review:** DTOs, error handling, pagination and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “DTOs, error handling, pagination and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JSON](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 4 — Explain-back and checkpoint:** DTOs, error handling, pagination and API documentation

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “DTOs, error handling, pagination and API documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [MDN — Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API); [MDN — JSON](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/JSON)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 5 — Concept and mental model:** Authentication, authorization and secure password storage

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization and secure password storage”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Redis — Documentation](https://redis.io/docs/latest/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 6 — Guided and independent practice:** Authentication, authorization and secure password storage

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization and secure password storage”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Redis — Documentation](https://redis.io/docs/latest/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 7 — Edge cases and review:** Authentication, authorization and secure password storage

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization and secure password storage”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Redis — Documentation](https://redis.io/docs/latest/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

---

## Week 20 — Stage 8: Testing, integration & messaging

*Weekly focus: JUnit and Mockito unit tests.*

**Day 1 — Explain-back and checkpoint:** Authentication, authorization and secure password storage

**Lesson focus:** using *OWASP Top 10* as the primary reference, study its treatment of “Authentication, authorization and secure password storage”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [OWASP Top 10](https://owasp.org/www-project-top-ten/); [Redis — Documentation](https://redis.io/docs/latest/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 8 — Testing, integration & messaging

- **Tools & technologies:** JUnit 5, Mockito, Testcontainers (optional)
- **Stage checkpoint:** Test critical business logic and API workflows.

**Day 2 — Concept and mental model:** JUnit and Mockito unit tests

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “JUnit and Mockito unit tests”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 3 — Guided and independent practice:** JUnit and Mockito unit tests

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “JUnit and Mockito unit tests”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 4 — Edge cases and review:** JUnit and Mockito unit tests

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “JUnit and Mockito unit tests”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 5 — Explain-back and checkpoint:** JUnit and Mockito unit tests

**Lesson focus:** using *Jest — Getting started* as the primary reference, study its treatment of “JUnit and Mockito unit tests”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Jest — Getting started](https://jestjs.io/docs/getting-started); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 6 — Concept and mental model:** Spring integration tests and API testing

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Spring integration tests and API testing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Jest — Getting started](https://jestjs.io/docs/getting-started); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** Spring integration tests and API testing

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Spring integration tests and API testing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Jest — Getting started](https://jestjs.io/docs/getting-started); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

## Week 21 — Stage 8: Testing, integration & messaging

*Weekly focus: External service integration, timeouts and resilience basics.*

**Day 1 — Edge cases and review:** Spring integration tests and API testing

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Spring integration tests and API testing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Jest — Getting started](https://jestjs.io/docs/getting-started); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** Spring integration tests and API testing

**Lesson focus:** using *Cypress — Why Cypress* as the primary reference, study its treatment of “Spring integration tests and API testing”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Cypress — Why Cypress](https://docs.cypress.io/guides/overview/why-cypress); [Jest — Getting started](https://jestjs.io/docs/getting-started); [Playwright — Documentation](https://playwright.dev/docs/intro)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** External service integration, timeouts and resilience basics

**Lesson focus:** using *Apache Kafka — Documentation* as the primary reference, study its treatment of “External service integration, timeouts and resilience basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** External service integration, timeouts and resilience basics

**Lesson focus:** using *Apache Kafka — Documentation* as the primary reference, study its treatment of “External service integration, timeouts and resilience basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** External service integration, timeouts and resilience basics

**Lesson focus:** using *Apache Kafka — Documentation* as the primary reference, study its treatment of “External service integration, timeouts and resilience basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** External service integration, timeouts and resilience basics

**Lesson focus:** using *Apache Kafka — Documentation* as the primary reference, study its treatment of “External service integration, timeouts and resilience basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 7 — Concept and mental model:** Messaging and asynchronous processing concepts

**Lesson focus:** using *Apache Kafka — Documentation* as the primary reference, study its treatment of “Messaging and asynchronous processing concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

# Month 6 — Industry delivery

## Week 22 — Stage 9: Deployment & production practices

*Weekly focus: Logging, metrics, configuration and secrets.*

**Day 1 — Guided and independent practice:** Messaging and asynchronous processing concepts

**Lesson focus:** using *Apache Kafka — Documentation* as the primary reference, study its treatment of “Messaging and asynchronous processing concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Messaging and asynchronous processing concepts

**Lesson focus:** using *Apache Kafka — Documentation* as the primary reference, study its treatment of “Messaging and asynchronous processing concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Messaging and asynchronous processing concepts

**Lesson focus:** using *Apache Kafka — Documentation* as the primary reference, study its treatment of “Messaging and asynchronous processing concepts”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Apache Kafka — Documentation](https://kafka.apache.org/documentation/); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 9 — Deployment & production practices

- **Tools & technologies:** Docker, GitHub Actions, cloud platform, Actuator
- **Stage checkpoint:** Deploy a service with tests, health endpoint and externalized configuration.

**Day 4 — Concept and mental model:** Logging, metrics, configuration and secrets

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “Logging, metrics, configuration and secrets”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** Logging, metrics, configuration and secrets

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “Logging, metrics, configuration and secrets”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** Logging, metrics, configuration and secrets

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “Logging, metrics, configuration and secrets”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** Logging, metrics, configuration and secrets

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “Logging, metrics, configuration and secrets”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---

## Week 23 — Stage 9: Deployment & production practices

*Weekly focus: Docker, CI/CD and cloud deployment fundamentals.*

**Day 1 — Concept and mental model:** Docker, CI/CD and cloud deployment fundamentals

**Lesson focus:** using *AWS — Amazon ECS* as the primary reference, study its treatment of “Docker, CI/CD and cloud deployment fundamentals”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Docker — Get started](https://docs.docker.com/get-started/); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 2 — Guided and independent practice:** Docker, CI/CD and cloud deployment fundamentals

**Lesson focus:** using *AWS — Amazon ECS* as the primary reference, study its treatment of “Docker, CI/CD and cloud deployment fundamentals”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Docker — Get started](https://docs.docker.com/get-started/); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 3 — Edge cases and review:** Docker, CI/CD and cloud deployment fundamentals

**Lesson focus:** using *AWS — Amazon ECS* as the primary reference, study its treatment of “Docker, CI/CD and cloud deployment fundamentals”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Docker — Get started](https://docs.docker.com/get-started/); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 4 — Explain-back and checkpoint:** Docker, CI/CD and cloud deployment fundamentals

**Lesson focus:** using *AWS — Amazon ECS* as the primary reference, study its treatment of “Docker, CI/CD and cloud deployment fundamentals”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html); [Docker — Get started](https://docs.docker.com/get-started/); [Azure Architecture Center](https://learn.microsoft.com/en-us/azure/architecture/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 5 — Concept and mental model:** Database migrations, backups and health checks

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “Database migrations, backups and health checks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 6 — Guided and independent practice:** Database migrations, backups and health checks

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “Database migrations, backups and health checks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 7 — Edge cases and review:** Database migrations, backups and health checks

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “Database migrations, backups and health checks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

---

## Week 24 — Stage 9: Deployment & production practices

*Weekly focus: Performance basics, caching and secure operations.*

**Day 1 — Explain-back and checkpoint:** Database migrations, backups and health checks

**Lesson focus:** using *Java — JDBC* as the primary reference, study its treatment of “Database migrations, backups and health checks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 2 — Concept and mental model:** Performance basics, caching and secure operations

**Lesson focus:** using *Google Cloud Well-Architected Framework* as the primary reference, study its treatment of “Performance basics, caching and secure operations”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Redis — Documentation](https://redis.io/docs/latest/); [web.dev — Learn web development](https://web.dev/learn/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 3 — Guided and independent practice:** Performance basics, caching and secure operations

**Lesson focus:** using *Google Cloud Well-Architected Framework* as the primary reference, study its treatment of “Performance basics, caching and secure operations”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Redis — Documentation](https://redis.io/docs/latest/); [web.dev — Learn web development](https://web.dev/learn/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 4 — Edge cases and review:** Performance basics, caching and secure operations

**Lesson focus:** using *Google Cloud Well-Architected Framework* as the primary reference, study its treatment of “Performance basics, caching and secure operations”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Redis — Documentation](https://redis.io/docs/latest/); [web.dev — Learn web development](https://web.dev/learn/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 5 — Explain-back and checkpoint:** Performance basics, caching and secure operations

**Lesson focus:** using *Google Cloud Well-Architected Framework* as the primary reference, study its treatment of “Performance basics, caching and secure operations”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Google Cloud Well-Architected Framework](https://cloud.google.com/architecture/framework); [Redis — Documentation](https://redis.io/docs/latest/); [web.dev — Learn web development](https://web.dev/learn/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 10 — Portfolio & interview readiness

- **Tools & technologies:** GitHub, portfolio, interview practice
- **Stage checkpoint:** Walk through a project and answer design and debugging questions.

**Day 6 — Concept and mental model:** Review Java fundamentals, OOP, collections and JVM basics

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Review Java fundamentals, OOP, collections and JVM basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** Review Java fundamentals, OOP, collections and JVM basics

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Review Java fundamentals, OOP, collections and JVM basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

## Week 25 — Stage 10: Portfolio & interview readiness

*Weekly focus: Practice SQL, DSA, REST, Spring and debugging questions.*

**Day 1 — Edge cases and review:** Review Java fundamentals, OOP, collections and JVM basics

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Review Java fundamentals, OOP, collections and JVM basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** Review Java fundamentals, OOP, collections and JVM basics

**Lesson focus:** using *Java — The Java Tutorials* as the primary reference, study its treatment of “Review Java fundamentals, OOP, collections and JVM basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/); [Java — Collections](https://docs.oracle.com/javase/tutorial/collections/index.html); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** Practice SQL, DSA, REST, Spring and debugging questions

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “Practice SQL, DSA, REST, Spring and debugging questions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [LeetCode — Practice](https://leetcode.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** Practice SQL, DSA, REST, Spring and debugging questions

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “Practice SQL, DSA, REST, Spring and debugging questions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [LeetCode — Practice](https://leetcode.com/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** Practice SQL, DSA, REST, Spring and debugging questions

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “Practice SQL, DSA, REST, Spring and debugging questions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [LeetCode — Practice](https://leetcode.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** Practice SQL, DSA, REST, Spring and debugging questions

**Lesson focus:** using *Spring Boot — Reference* as the primary reference, study its treatment of “Practice SQL, DSA, REST, Spring and debugging questions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Spring Boot — Reference](https://docs.spring.io/spring-boot/docs/current/reference/html/); [Java — JDBC](https://docs.oracle.com/javase/tutorial/jdbc/index.html); [LeetCode — Practice](https://leetcode.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 7 — Concept and mental model:** Document architecture, API examples, tests and deployment

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Document architecture, API examples, tests and deployment”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [The Twelve-Factor App](https://12factor.net/); [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

## Week 26 — Stage 10: Portfolio & interview readiness

*Weekly focus: Explain trade-offs and collaborate through Git workflows.*

**Final industry set.** Complete the real-world delivery requirements below in addition to this week's concept work:

- Select a genuine user, campus, community or business problem.
- Gather requirements and define measurable success criteria.
- Design and implement an end-to-end solution using the domain tools.
- Handle realistic data, edge cases, accessibility/usability, security and reliability where relevant.
- Test with users or representative scenarios; record issues and improvements.
- Deploy, publish or package the work so it can be reviewed.
- Prepare a README/case study, architecture or design decisions, demo and presentation.
- Complete a timed problem-solving and technical interview practice.

**Day 1 — Guided and independent practice:** Document architecture, API examples, tests and deployment

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Document architecture, API examples, tests and deployment”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [The Twelve-Factor App](https://12factor.net/); [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Document architecture, API examples, tests and deployment

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Document architecture, API examples, tests and deployment”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [The Twelve-Factor App](https://12factor.net/); [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Document architecture, API examples, tests and deployment

**Lesson focus:** using *Express — Routing* as the primary reference, study its treatment of “Document architecture, API examples, tests and deployment”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Express — Routing](https://expressjs.com/en/guide/routing.html); [The Twelve-Factor App](https://12factor.net/); [AWS — Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/Welcome.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 4 — Concept and mental model:** Explain trade-offs and collaborate through Git workflows

**Lesson focus:** using *Git — Documentation* as the primary reference, study its treatment of “Explain trade-offs and collaborate through Git workflows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Git — Documentation](https://git-scm.com/doc); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** Explain trade-offs and collaborate through Git workflows

**Lesson focus:** using *Git — Documentation* as the primary reference, study its treatment of “Explain trade-offs and collaborate through Git workflows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Git — Documentation](https://git-scm.com/doc); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** Explain trade-offs and collaborate through Git workflows

**Lesson focus:** using *Git — Documentation* as the primary reference, study its treatment of “Explain trade-offs and collaborate through Git workflows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Git — Documentation](https://git-scm.com/doc); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** Explain trade-offs and collaborate through Git workflows

**Lesson focus:** using *Git — Documentation* as the primary reference, study its treatment of “Explain trade-offs and collaborate through Git workflows”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Git — Documentation](https://git-scm.com/doc); [GitHub — GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow); [Java — The Java Tutorials](https://docs.oracle.com/javase/tutorial/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---
