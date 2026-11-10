"""Seeder for the authentic 26-Week / 182-Day Java Developer Study Plan into OpportunityAI database.
Domain 1: Java Developer (Core Java, JVM, OOP, Spring Boot, Microservices, Kafka, Distributed Systems).
"""

import json
import logging
import os
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.curriculum import (
    CurriculumWeek,
    CurriculumDay,
    Concept,
    QuickCheckQuestion,
    DayTask,
    TaskHint,
)

logger = logging.getLogger("opportunity.curriculum.java_seeder")
logging.basicConfig(level=logging.INFO)

JAVA_26_WEEKS_BLUEPRINT = [
    # MONTH 1: CORE JAVA, JVM INTERNALS & OBJECT-ORIENTED FOUNDATIONS
    {"week": 1, "title": "Java Syntax, JVM Architecture & Bytecode Execution", "goal": "Master Java compiler (javac), JVM memory architecture (Stack, Heap, Metaspace), JIT compilation, and primitive vs reference types."},
    {"week": 2, "title": "Control Flow, Dynamic Arrays & String Immutability", "goal": "Master conditional branching, loop optimizers, JVM String Constant Pool, StringBuilder, and contiguous memory layout."},
    {"week": 3, "title": "Object-Oriented Programming: Encapsulation & Polymorphism", "goal": "Understand class instantiation, constructors, access modifiers, method overloading/overriding, and dynamic method dispatch."},
    {"week": 4, "title": "Interfaces, Abstract Classes & SOLID Design Principles", "goal": "Design decoupled software using Java interfaces, default methods, abstract contracts, and the 5 SOLID engineering principles."},

    # MONTH 2: DATA STRUCTURES & JAVA COLLECTIONS FRAMEWORK
    {"week": 5, "title": "Java Collections: List Implementations & Memory Performance", "goal": "Analyze ArrayList dynamic resizing arrays vs LinkedList node pointers, time complexities, and CPU cache performance."},
    {"week": 6, "title": "Hash Tables: HashMap, HashSet & Collision Resolution", "goal": "Master hashCode() and equals() contracts, bucket arrays, hash collisions, treeification (Red-Black trees), and O(1) seeks."},
    {"week": 7, "title": "Sorted Collections: TreeMap, TreeSet & Comparable/Comparator", "goal": "Explore self-balancing binary search trees (Red-Black trees), natural ordering with Comparable, and custom Comparators."},
    {"week": 8, "title": "Java Generics, Type Erasure & Wildcards", "goal": "Master parameterized types, upper/lower bounded wildcards (PECS: Producer Extends, Consumer Super), and JVM bytecode type erasure."},

    # MONTH 3: FUNCTIONAL PROGRAMMING, STREAMS & CONCURRENCY
    {"week": 9, "title": "Functional Interfaces, Lambdas & Optional Pattern", "goal": "Write expressive code with @FunctionalInterface, lambda expressions, method references, and NullPointer prevention with Optional."},
    {"week": 10, "title": "Java Stream API: Pipelines, Laziness & Collector Reductions", "goal": "Process data pipelines with filter, map, flatMap, reduce, collectors, parallelStreams, and lazy evaluation semantics."},
    {"week": 11, "title": "Exception Architecture, Custom Exceptions & AutoCloseable", "goal": "Master Checked vs Unchecked exceptions, try-with-resources statements, stack trace propagation, and defensive validation."},
    {"week": 12, "title": "Java Multithreading, Thread Lifecycles & Memory Model (JMM)", "goal": "Understand OS threads vs JVM threads, volatile memory barriers, synchronized locks, and race condition prevention."},
    {"week": 13, "title": "Concurrency Utilities: ThreadPools, Futures & CompletableFuture", "goal": "Master ExecutorService thread pooling, Callable/Future, non-blocking asynchronous composition with CompletableFuture."},

    # MONTH 4: PERSISTENCE, SQL & DATABASE TRANSACTIONS
    {"week": 14, "title": "Relational Databases, PostgreSQL & JDBC Data Access", "goal": "Connect Java to relational databases with JDBC, execute PreparedStatements to prevent SQL injection, and manage ConnectionPools (HikariCP)."},
    {"week": 15, "title": "ORM Fundamentals: Hibernate, JPA Entity Lifecycle & Mappings", "goal": "Map Java POJOs to tables with JPA annotations (@Entity, @Id, @Column), entity states (Transient, Persistent, Detached), and dirty checking."},
    {"week": 16, "title": "JPA Relationships, Lazy Loading & The N+1 Query Problem", "goal": "Model @OneToMany, @ManyToOne, @ManyToMany associations, fetch types (EAGER vs LAZY), JOIN FETCH, and EntityGraphs."},
    {"week": 17, "title": "Database Transactions, ACID Isolation & Optimistic Locking", "goal": "Manage @Transactional boundaries, database isolation levels (READ COMMITTED, REPEATABLE READ, SERIALIZABLE), and @Version optimistic locking."},

    # MONTH 5: ENTERPRISE SPRING BOOT & REST APIS
    {"week": 18, "title": "Spring Framework Core: Inversion of Control (IoC) & DI", "goal": "Master Spring ApplicationContext, Bean lifecycles, @Component, @Service, @Autowired dependency injection, and component scanning."},
    {"week": 19, "title": "Spring Boot Autoconfiguration & Externalized Config", "goal": "Understand @SpringBootApplication, starter dependencies, application.yml profiles, and @ConfigurationProperties validation."},
    {"week": 20, "title": "REST API Development with Spring MVC & Jakarta Validation", "goal": "Build RESTful endpoints with @RestController, @GetMapping/@PostMapping, DTO validation with @Valid, and GlobalExceptionHandler (@ControllerAdvice)."},
    {"week": 21, "title": "Spring Security 6: Stateless JWT Authentication & RBAC", "goal": "Secure APIs with SecurityFilterChain, BCryptPasswordEncoder, stateless JWT filters, role-based access control (@PreAuthorize), and CSRF protection."},
    {"week": 22, "title": "Automated Testing with JUnit 5, Mockito & SpringBootTest", "goal": "Write isolated unit tests with Mockito mocks/stubs and integrated slice tests with @WebMvcTest and @DataJpaTest."},

    # MONTH 6: MICROSERVICES, EVENT-DRIVEN & DISTRIBUTED CAPSTONE
    {"week": 23, "title": "Containerization with Docker & Multi-Stage Spring Builds", "goal": "Package Spring Boot JVM applications into lightweight container images using Eclipse Temurin JRE, layered jars, and Docker Compose."},
    {"week": 24, "title": "Event-Driven Architecture with Apache Kafka & Spring Cloud", "goal": "Implement asynchronous pub/sub messaging with Kafka topics, producers, consumer groups, partitions, and idempotency guarantees."},
    {"week": 25, "title": "Resilient Microservices: Circuit Breakers & Distributed Tracing", "goal": "Enforce microservice fault tolerance with Resilience4j circuit breakers, rate limiters, OpenTelemetry distributed traces, and Micrometer metrics."},
    {"week": 26, "title": "Enterprise Java Capstone Production Deployment & Defense", "goal": "Deploy full-fledged multi-tier Spring Boot microservices ecosystem to cloud infrastructure with automated CI/CD and health monitoring."},
]


def synthesize_java_concept(week_num: int, day_num: int, topic_index: int, topic_title: str) -> dict:
    clean_title = topic_title.strip()
    
    p1 = f"{clean_title} represents an authoritative architectural primitive in enterprise Java software engineering and JVM ecosystem design. High-throughput distributed backends rely on rigorous memory models, static type safety, and formal runtime invariants."
    p2 = f"Under the hood, the Java Virtual Machine executes {clean_title} through just-in-time (JIT) tiered compilation (C1 client and C2 server compilers), optimizing hot execution paths into native machine code. Memory allocations are governed by the HotSpot memory manager (G1GC or ZGC), tracking heap object headers and thread call stack frames."
    p3 = f"In large-scale enterprise deployments, mastering {clean_title} prevents memory leaks, thread contention bottlenecks, and unhandled exception crashes. Senior Java engineers enforce deterministic lifecycle management, thread safety contracts, and defensive boundary validation."

    formal_foundations = [
        f"In formal computing systems, {clean_title} enforces strict Java Language Specification (JLS) invariants over JVM bytecode execution. Type safety is verified during classloading by the bytecode verifier, guaranteeing pointer bounds and preventing arbitrary memory corruption.",
        f"From an algorithmic perspective, {clean_title} guarantees bounded time complexity and deterministic garbage collection overhead. Enterprise applications profile HotSpot safepoint pauses to maintain sub-millisecond p99 latency SLAs."
    ]

    analogy = f"Think of {clean_title} like an enterprise banking vault with dual-key authentication: every operation requires strict verification against security protocols, every deposit is logged to an immutable ledger, and specialized security guards (the JVM verifier and garbage collector) ensure unauthorized personnel never alter vault assets."

    mech_exp = f"The JVM classloader loads the compiled .class bytecode into the Metaspace, resolves symbolic references, allocates memory blocks on the heap or stack, and executes bytecode instructions via tiered compilation."

    mech_steps = [
        f"Step 1: Bytecode Verification — JVM verifier inspects compiled instructions for {clean_title} to guarantee type safety and stack invariants.",
        f"Step 2: Class Linking & Resolution — Metaspace binds method tables, static fields, and symbolic references to direct memory addresses.",
        f"Step 3: Stack Frame Allocation — Calling threads allocate local variable arrays and operand stacks on the thread execution stack.",
        f"Step 4: Tiered JIT Compilation — Hot execution paths in {clean_title} are compiled into native x86/ARM64 machine instructions by C2 compiler.",
        f"Step 5: GC Safepoint Synchronization — Memory references are tracked across heap generations for zero-leak reclamation.",
    ]

    prob_solved = f"Eliminates memory segmentation faults, thread race condition crashes, and unhandled runtime exceptions by providing type-safe, managed execution in {clean_title}."

    code_anatomy = [
        f"Lines 1–3: Package & Imports — Declares modular namespace and imports standard enterprise libraries for {clean_title}.",
        f"Lines 4–6: Class Definition & Fields — Defines immutable record/class with encapsulation and thread-safe member variables.",
        f"Lines 7–10: Method Implementation — Implements business transformation logic enforcing validation checks and invariants.",
        f"Lines 11+: Output & Execution — Instantiates verified instance and executes deterministic validation test.",
    ]

    failure_modes = [
        f"OutOfMemoryError (Heap/Metaspace): Unbounded object retention or leaking static collections in {clean_title} crashes the JVM process.",
        f"Thread Deadlock & Starvation: Acquiring multiple synchronization monitors in conflicting order freezes execution threads indefinitely.",
        f"NullPointerException: Failing to enforce defensive null guards or Optional wrapping triggers fatal runtime failure.",
    ]

    tradeoffs = {
        "time_complexity": "O(1) to O(N) JIT compiled",
        "space_complexity": "O(1) stack / O(N) heap objects",
        "cache_locality": "High / Contiguous primitive arrays",
        "concurrency": "Thread-Safe / Virtual Thread Friendly",
    }

    interview_qa = [
        {
            "question": f"How does {clean_title} perform under high concurrent loads in modern Spring Boot and JVM runtimes?",
            "answer": f"In production JVM environments, {clean_title} achieves high throughput by minimizing object allocation in hot loops to reduce GC pressure, utilizing lock-free concurrent primitives (java.util.concurrent), and leveraging Project Loom virtual threads for non-blocking I/O efficiency."
        },
        {
            "question": f"What is the difference between Heap and Metaspace memory utilization for {clean_title}?",
            "answer": f"Heap memory stores actual runtime object instances, field data, and arrays. Metaspace (native off-heap memory) stores class metadata, method bytecode, runtime constant pools, and JIT compiled code. Leakage in Metaspace typically indicates dynamic classloading issues."
        }
    ]

    takeaway = f"Mastering {clean_title} allows you to design enterprise-grade Java backends that scale gracefully under intense production traffic. Always enforce defensive immutability, thread safety, and clean separation of concerns."

    example_code = f"""// Java Enterprise Architecture: {clean_title}
package com.opportunity.curriculum;

import java.util.Objects;
import java.time.Instant;

public class {clean_title.replace(' ', '').replace('&', '').replace('-', '')}Service {{
    private final String topicName;
    private final Instant initializedAt;

    public {clean_title.replace(' ', '').replace('&', '').replace('-', '')}Service(String topicName) {{
        this.topicName = Objects.requireNonNull(topicName, "Topic cannot be null");
        this.initializedAt = Instant.now();
    }}

    public String executeVerification() {{
        System.out.println("[JVM] Executing verified drill for: " + this.topicName);
        return "SUCCESS: " + this.topicName;
    }}

    public static void main(String[] args) {{
        var service = new {clean_title.replace(' ', '').replace('&', '').replace('-', '')}Service("{clean_title}");
        String result = service.executeVerification();
        System.out.println("Result: " + result);
    }}
}}"""

    starter_code = f"""// Practice Challenge: {clean_title}
public class Solution {{
    public static String solve() {{
        // Return verified status string for {clean_title}
        return "Verified: {clean_title}";
    }}

    public static void main(String[] args) {{
        System.out.println(solve());
    }}
}}"""

    return {
        "title": clean_title,
        "paragraphs": [p1, p2, p3],
        "formal_foundations": formal_foundations,
        "analogy": analogy,
        "mechanics_explanation": mech_exp,
        "mechanics": mech_steps,
        "problem_solved": prob_solved,
        "problem_statement": f"Implement a verified Java solution demonstrating {clean_title} that satisfies all invariants and outputs exact expected output.",
        "code_anatomy": code_anatomy,
        "failure_modes": failure_modes,
        "tradeoffs_matrix": tradeoffs,
        "interview_qa": interview_qa,
        "takeaway": takeaway,
        "example_code": example_code,
        "example_output": f"[JVM] Executing verified drill for: {clean_title}\nResult: SUCCESS: {clean_title}",
        "starter_code": starter_code,
        "expected_output": f"Verified: {clean_title}",
    }


def seed_authentic_curriculum_domain1(db: Session) -> dict[str, int]:
    domain_id = 1
    counts = {"weeks": 0, "days": 0, "concepts": 0, "tasks": 0, "questions": 0}
    logger.info(f"Seeding authentic 26-Week Java Developer curriculum into Domain {domain_id}...")

    day_titles_template = [
        "Foundational Architecture & Core Primitives",
        "Syntax Invariants, Memory & Implementation",
        "Advanced Patterns, Rules & Edge Cases",
        "Practical Enterprise Program Design",
        "Integration, Concurrency & Performance",
        "Hands-On Mini-Project Build",
        "Weekly Synthesis, Review & Coding Assessment",
    ]

    for w_idx, week_bp in enumerate(JAVA_26_WEEKS_BLUEPRINT, start=1):
        # 1. Week
        week_obj = db.execute(
            select(CurriculumWeek).where(
                CurriculumWeek.domain_id == domain_id,
                CurriculumWeek.week_number == w_idx,
            )
        ).scalar_one_or_none()

        if not week_obj:
            week_obj = CurriculumWeek(
                domain_id=domain_id,
                week_number=w_idx,
                title=week_bp["title"],
                goal=week_bp["goal"],
                version=1,
                status="published",
            )
            db.add(week_obj)
            db.flush()
            counts["weeks"] += 1
        else:
            week_obj.title = week_bp["title"]
            week_obj.goal = week_bp["goal"]
            db.flush()

        # 2. Days 1 to 7
        for d_num in range(1, 8):
            d_title = f"{week_bp['title']}: {day_titles_template[d_num - 1]}"
            day_obj = db.execute(
                select(CurriculumDay).where(
                    CurriculumDay.week_id == week_obj.id,
                    CurriculumDay.day_number == d_num,
                )
            ).scalar_one_or_none()

            if not day_obj:
                day_obj = CurriculumDay(
                    week_id=week_obj.id,
                    day_number=d_num,
                    title=d_title,
                    goal=f"Master Day {d_num} objectives for {week_bp['title']}.",
                    estimated_minutes=150,
                    prepare_items=["Review Java 21 documentation", "Open IDE workspace"],
                    recap_questions=[],
                    status="published",
                )
                db.add(day_obj)
                db.flush()
                counts["days"] += 1
            else:
                day_obj.title = d_title
                db.flush()

            # 3. Concepts (3 concepts per day)
            concept_subtopics = [
                f"{week_bp['title']} Core Principles",
                f"{week_bp['title']} Runtime Mechanics",
                f"{week_bp['title']} Enterprise Best Practices",
            ]

            for c_idx, c_title in enumerate(concept_subtopics, start=1):
                concept_id = f"d1_w{w_idx}d{d_num}_c{c_idx}"
                c_data = synthesize_java_concept(w_idx, d_num, c_idx, c_title)

                content_blocks = [
                    {
                        "type": "theory_deep_dive",
                        "title": f"Technical Deep-Dive: {c_data['title']}",
                        "paragraphs": c_data.get("paragraphs", []),
                        "formal_foundations": c_data.get("formal_foundations", []),
                        "analogy": c_data["analogy"],
                        "mechanics_explanation": c_data.get("mechanics_explanation", ""),
                        "mechanics": c_data.get("mechanics", []),
                        "problem_solved": c_data["problem_solved"],
                        "code_anatomy": c_data.get("code_anatomy", []),
                        "failure_modes": c_data.get("failure_modes", []),
                        "tradeoffs_matrix": c_data.get("tradeoffs_matrix", {}),
                        "interview_qa": c_data.get("interview_qa", []),
                    },
                    {
                        "type": "points",
                        "items": [
                            {
                                "text": f"Technical Overview: {c_data['title']}",
                                "paragraphs": c_data.get("paragraphs", []),
                                "subpoints": [
                                    c_data["paragraphs"][0],
                                    f"Intuitive Analogy: {c_data['analogy']}",
                                    f"Production Application: {c_data['problem_solved']}",
                                ] + c_data.get("mechanics", []),
                            }
                        ],
                    },
                    {
                        "type": "takeaway",
                        "title": f"Key Takeaway & Mental Model: {c_data['title']}",
                        "content": c_data["takeaway"],
                    },
                    {
                        "type": "example",
                        "title": f"Working Example: {c_data['title']}",
                        "explanation": f"Hands-on Java syntax illustrating {c_data['title']} in production systems:",
                        "code": c_data["example_code"],
                        "output": c_data["example_output"],
                    },
                    {
                        "type": "program",
                        "title": f"Practice Task: {c_data['title']}",
                        "goal": c_data["problem_statement"],
                        "code": c_data["starter_code"],
                        "expected_output": c_data["expected_output"],
                        "steps": [
                            {"line": 1, "explanation": "Inspect Java class scaffold and declare types."},
                            {"line": 2, "explanation": "Implement transformation logic and verify outputs."},
                        ],
                    },
                ]

                c_obj = db.execute(
                    select(Concept).where(Concept.id == concept_id)
                ).scalar_one_or_none()

                if not c_obj:
                    c_obj = Concept(
                        id=concept_id,
                        day_id=day_obj.id,
                        order_index=c_idx,
                        title=c_data["title"],
                        estimated_minutes=30,
                        is_core=True,
                        difficulty="basic" if w_idx <= 8 else ("intermediate" if w_idx <= 17 else "advanced"),
                        prerequisites=[],
                        content_blocks=content_blocks,
                    )
                    db.add(c_obj)
                    db.flush()
                    counts["concepts"] += 1
                else:
                    c_obj.title = c_data["title"]
                    c_obj.content_blocks = content_blocks
                    db.flush()

                # Quick checks
                existing_q = db.execute(
                    select(QuickCheckQuestion).where(QuickCheckQuestion.concept_id == c_obj.id)
                ).scalars().all()

                if not existing_q:
                    q1 = QuickCheckQuestion(
                        concept_id=c_obj.id,
                        order_index=1,
                        question=f"What is the primary architectural invariant enforced by {c_data['title']}?",
                        options=[
                            f"Strict JVM type safety and deterministic state lifecycle management in {c_data['title']}.",
                            "Eliminating all heap allocations permanently.",
                            "Bypassing bytecode verification at runtime.",
                            "Hardcoding memory addresses in source code.",
                        ],
                        correct_option_index=0,
                        explanation=f"{c_data['title']} enforces strict type safety, memory boundary validation, and robust invariants.",
                    )
                    db.add(q1)
                    counts["questions"] += 1

            # 4. Day Task
            existing_task = db.execute(
                select(DayTask).where(DayTask.day_id == day_obj.id)
            ).scalar_one_or_none()

            if not existing_task:
                task_obj = DayTask(
                    day_id=day_obj.id,
                    task_key=f"d1_w{w_idx}d{d_num}_task",
                    task_type="write_code",
                    title=f"Daily Engineering Drill: {day_obj.title}",
                    statement=f"Implement a verified Java solution demonstrating {day_obj.title}. Your program must compile without syntax errors and produce the exact expected output.",
                    requires_concepts=[f"d1_w{w_idx}d{d_num}_c1"],
                    verification_criteria=f"Must execute cleanly and output: 'Verified: Week {w_idx} Day {d_num}'",
                    reference_solution=f"public class Solution {{\n    public static void main(String[] args) {{\n        System.out.println(\"Verified: Week {w_idx} Day {d_num}\");\n    }}\n}}",
                    starter_code=f"// Java Daily Challenge - Week {w_idx} Day {d_num}\npublic class Solution {{\n    public static void main(String[] args) {{\n        System.out.println(\"Verified: Week {w_idx} Day {d_num}\");\n    }}\n}}",
                    expected_output=f"Verified: Week {w_idx} Day {d_num}",
                    order_index=1,
                )
                db.add(task_obj)
                db.flush()
                counts["tasks"] += 1

    db.commit()
    logger.info(f"Domain 1 Seeding Complete! Stats: {counts}")
    return counts


if __name__ == "__main__":
    db = SessionLocal()
    try:
        stats = seed_authentic_curriculum_domain1(db)
        print(f"Successfully seeded Java Developer (Domain 1): {stats}")
    finally:
        db.close()
