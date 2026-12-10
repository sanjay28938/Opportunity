from typing import Any
from sqlalchemy.orm import Session
from app.models.project import ProjectTemplate

# The 11 Publication Gates
def validate_11_publication_gates(project_data: dict[str, Any]) -> tuple[bool, list[str]]:
    violations = []
    # Gate 1: Unique Slug
    slug = project_data.get("slug")
    if not slug or not isinstance(slug, str) or len(slug) < 3:
        violations.append("Gate 1 Failed: Valid slug required.")
    # Gate 2: Non-empty Title
    if not project_data.get("title") or len(project_data["title"]) < 5:
        violations.append("Gate 2 Failed: Descriptive title required.")
    # Gate 3: Engineering Problem Statement
    if not project_data.get("problem_statement") or len(project_data["problem_statement"]) < 20:
        violations.append("Gate 3 Failed: Comprehensive problem statement required.")
    # Gate 4: Prerequisites
    prereqs = project_data.get("prerequisites", [])
    if not prereqs or not isinstance(prereqs, list):
        violations.append("Gate 4 Failed: At least one prerequisite concept required.")
    # Gate 5: 3 to 5 Sequential Milestones
    milestones = project_data.get("milestones", [])
    if not (3 <= len(milestones) <= 5):
        violations.append(f"Gate 5 Failed: 3 to 5 milestones required (got {len(milestones)}).")
    # Gate 6: Milestone Deliverables and Instructions
    for idx, m in enumerate(milestones):
        if not m.get("instructions") or not m.get("deliverables") or not m.get("concept_ids"):
            violations.append(f"Gate 6 Failed: Milestone {idx} missing instructions, deliverables, or concept IDs.")
    # Gate 7: Milestone Types & Fault Repair Spec
    for idx, m in enumerate(milestones):
        m_type = m.get("milestone_type")
        if m_type not in ("feature_implementation", "fault_repair"):
            violations.append(f"Gate 7 Failed: Milestone {idx} has invalid milestone_type {m_type}.")
        if m_type == "fault_repair" and not m.get("fault_repair_spec"):
            violations.append(f"Gate 7 Failed: Fault repair milestone {idx} requires fault_repair_spec.")
    # Gate 8: 4-Axis Rubrics with Thresholds
    rubrics = project_data.get("rubrics", {})
    if not isinstance(rubrics, dict) or rubrics.get("functional_threshold", 0) < 0.80 or rubrics.get("quality_threshold", 0) < 0.75:
        violations.append("Gate 8 Failed: Rubrics must require functional >= 0.80 and quality >= 0.75.")
    # Gate 9: Exactly 3 Socratic Defense Questions
    defense = project_data.get("defense_questions", [])
    if len(defense) != 3:
        violations.append(f"Gate 9 Failed: Exactly 3 Socratic defense questions required (got {len(defense)}).")
    # Gate 10: Starter Files
    if not project_data.get("starter_files") or not isinstance(project_data["starter_files"], dict):
        violations.append("Gate 10 Failed: Starter files dictionary required.")
    # Gate 11: Version and Test Suite Version
    if not project_data.get("version") or not project_data.get("test_suite_version"):
        violations.append("Gate 11 Failed: Version and test_suite_version required.")

    return (len(violations) == 0, violations)

# 24 Project Catalog Blueprint Definitions
PROJECT_CATALOG: list[dict[str, Any]] = [
    # Domain 1: Java Projects (1 to 6)
    {
        "slug": "java-cli-task-manager",
        "domain_id": 1,
        "title": "In-Memory CLI Task Engine",
        "difficulty_level": 1,
        "tier": "foundational",
        "summary": "Build an interactive, robust in-memory task manager CLI supporting priority sorting and filtering.",
        "problem_statement": "Students must implement a command-line task management tool that maintains tasks in-memory, supports CRUD operations, filters by priority, and ensures defensive input parsing without crashing on edge cases.",
        "prerequisites": ["d1_w1d1_c1", "d1_w5d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Task Model & Priority Enum",
                "milestone_type": "feature_implementation",
                "instructions": "Implement the core Task entity with ID, title, description, and Priority enum (HIGH, MEDIUM, LOW).",
                "deliverables": ["Task.java"],
                "concept_ids": ["d1_w1d1_c1"],
                "public_test_criteria": "Assert task initialization and string formatting.",
                "hidden_test_criteria": "Verify invalid priority string parsing and negative ID rejection."
            },
            {
                "index": 1,
                "name": "Task Manager Engine",
                "milestone_type": "feature_implementation",
                "instructions": "Implement TaskManager class using dynamic array storage with add, list, and filterByPriority methods.",
                "deliverables": ["TaskManager.java"],
                "concept_ids": ["d1_w5d1_c1"],
                "public_test_criteria": "Assert task addition and retrieval.",
                "hidden_test_criteria": "Assert filtering on empty collections and duplicate task ID handling."
            },
            {
                "index": 2,
                "name": "Concurrent Modification Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and repair a ConcurrentModificationException occurring during batch task removal in TaskCleaner.",
                "deliverables": ["TaskCleaner.java"],
                "concept_ids": ["d1_w5d1_c1"],
                "public_test_criteria": "Assert task batch removal works for single elements.",
                "hidden_test_criteria": "Assert multiple elements removed during iteration without CME.",
                "fault_repair_spec": "Pre-patch test iterates ArrayList using standard foreach and calls remove(); post-patch uses Iterator.remove() or removeIf()."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional_completeness", "memory_efficiency", "exception_handling", "java_conventions"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "Why does ArrayList.remove() throw ConcurrentModificationException during enhanced for-loop iteration?", "competency": "Java Collections & ModCount"},
            {"id": "q2", "prompt": "What is the amortized time complexity of adding N elements to an ArrayList?", "competency": "Algorithmic Complexity & Resizing"},
            {"id": "q3", "prompt": "How does JVM stack allocation for local variables differ from heap allocation for objects?", "competency": "JVM Memory Architecture"}
        ],
        "starter_files": {
            "Task.java": "// Implement Task model here\npublic class Task {\n}\n",
            "TaskManager.java": "// Implement TaskManager here\npublic class TaskManager {\n}\n",
            "TaskCleaner.java": "// Fix ConcurrentModificationException here\nimport java.util.*;\npublic class TaskCleaner {\n    public static void removeCompleted(List<Task> tasks) {\n        for (Task t : tasks) { tasks.remove(t); }\n    }\n}\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "java-custom-collection",
        "domain_id": 1,
        "title": "Custom DynamicArray & HashMap Engine",
        "difficulty_level": 2,
        "tier": "intermediate",
        "summary": "Implement custom low-level collections without using java.util collections.",
        "problem_statement": "Students must implement custom generic DynamicArray and SimpleHashMap data structures using raw arrays, implementing automatic capacity doubling, collision handling via separate chaining, and rehashing.",
        "prerequisites": ["d1_w5d1_c1", "d1_w6d1_c1", "d1_w8d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Generic DynamicArray",
                "milestone_type": "feature_implementation",
                "instructions": "Implement DynamicArray<T> with capacity doubling and bounds checking.",
                "deliverables": ["DynamicArray.java"],
                "concept_ids": ["d1_w5d1_c1"],
                "public_test_criteria": "Insert and get elements.",
                "hidden_test_criteria": "Resize from capacity 4 to 1024 with zero lost elements."
            },
            {
                "index": 1,
                "name": "Separate Chaining HashMap",
                "milestone_type": "feature_implementation",
                "instructions": "Implement SimpleHashMap<K, V> using bucket nodes and linked separate chaining.",
                "deliverables": ["SimpleHashMap.java"],
                "concept_ids": ["d1_w6d1_c1"],
                "public_test_criteria": "Put and get key-value pairs.",
                "hidden_test_criteria": "Handling identical hash codes and null keys."
            },
            {
                "index": 2,
                "name": "Rehashing Infinite Loop Repair",
                "milestone_type": "fault_repair",
                "instructions": "Fix an infinite loop defect occurring during hash table resize when load factor exceeds 0.75.",
                "deliverables": ["SimpleHashMap.java"],
                "concept_ids": ["d1_w6d1_c1"],
                "public_test_criteria": "Resize table without throwing exceptions.",
                "hidden_test_criteria": "10,000 insertions verify table grows without hang.",
                "fault_repair_spec": "Pre-patch fails to clear node.next during bucket transfer; post-patch isolates each node before inserting into new table."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "collision_resolution", "generic_safety", "style"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "Why must hashCode and equals be overridden together when using HashMaps?", "competency": "Hash Table Invariants"},
            {"id": "q2", "prompt": "How does separate chaining compare with open addressing linear probing under high load factors?", "competency": "Collision Strategies"},
            {"id": "q3", "prompt": "How does Java type erasure restrict generic array creation?", "competency": "Generics & Type Erasure"}
        ],
        "starter_files": {
            "DynamicArray.java": "public class DynamicArray<T> {}\n",
            "SimpleHashMap.java": "public class SimpleHashMap<K, V> {}\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "java-stream-etl",
        "domain_id": 1,
        "title": "Financial Log Streaming ETL Engine",
        "difficulty_level": 2,
        "tier": "intermediate",
        "summary": "Process financial transaction logs using streaming pipelines and defensive exception handling.",
        "problem_statement": "Build an ETL engine that ingests large CSV/JSON transaction records, filters fraudulent records, aggregates volume by merchant, and avoids memory exhaustion.",
        "prerequisites": ["d1_w10d1_c1", "d1_w11d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Streaming File Parser",
                "milestone_type": "feature_implementation",
                "instructions": "Parse CSV lines lazily with AutoCloseable streams.",
                "deliverables": ["TransactionParser.java"],
                "concept_ids": ["d1_w11d1_c1"],
                "public_test_criteria": "Assert valid record parsing.",
                "hidden_test_criteria": "Assert resource leak prevention on corrupt EOF."
            },
            {
                "index": 1,
                "name": "Fraud Detection Pipeline",
                "milestone_type": "feature_implementation",
                "instructions": "Build stream filter and collector pipelines to tag anomalous volumes.",
                "deliverables": ["FraudDetector.java"],
                "concept_ids": ["d1_w10d1_c1"],
                "public_test_criteria": "Tag transactions above limit.",
                "hidden_test_criteria": "Custom grouping collector aggregations."
            },
            {
                "index": 2,
                "name": "File Descriptor Leak Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix an unclosed stream leak that causes OS file descriptor exhaustion under high batch loads.",
                "deliverables": ["StreamETLService.java"],
                "concept_ids": ["d1_w11d1_c1"],
                "public_test_criteria": "Run 100 batch files.",
                "hidden_test_criteria": "Verify open descriptor count remains constant after 1000 iterations.",
                "fault_repair_spec": "Pre-patch uses Files.lines without try-with-resources; post-patch wraps in try-with-resources."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "pipeline_laziness", "defensive_io", "style"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "Why are Java Stream pipelines evaluated lazily rather than eagerly?", "competency": "Stream Pipeline Mechanics"},
            {"id": "q2", "prompt": "What happens if an unhandled runtime exception occurs in a parallel stream worker?", "competency": "Parallel Streams & Exceptions"},
            {"id": "q3", "prompt": "When is AutoCloseable preferred over manual finally blocks for resource management?", "competency": "Resource Lifecycle & AutoCloseable"}
        ],
        "starter_files": {
            "TransactionParser.java": "public class TransactionParser {}\n",
            "FraudDetector.java": "public class FraudDetector {}\n",
            "StreamETLService.java": "public class StreamETLService {}\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "java-multithreaded-downloader",
        "domain_id": 1,
        "title": "Concurrent Segmented Downloader",
        "difficulty_level": 3,
        "tier": "advanced",
        "summary": "Download large files concurrently in byte segments using thread pools and atomic file assembly.",
        "problem_statement": "Implement a segmented file downloader using Java Concurrency Utilities, ThreadPoolExecutor, and CompletableFuture with progress tracking.",
        "prerequisites": ["d1_w12d1_c1", "d1_w13d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Byte Range Segment Worker",
                "milestone_type": "feature_implementation",
                "instructions": "Implement DownloadWorker to download specified byte ranges.",
                "deliverables": ["DownloadWorker.java"],
                "concept_ids": ["d1_w12d1_c1"],
                "public_test_criteria": "Assert single chunk download.",
                "hidden_test_criteria": "Handle worker socket timeouts."
            },
            {
                "index": 1,
                "name": "ThreadPool Orchestrator",
                "milestone_type": "feature_implementation",
                "instructions": "Manage worker pool and combine segment futures via CompletableFuture.allOf().",
                "deliverables": ["SegmentOrchestrator.java"],
                "concept_ids": ["d1_w13d1_c1"],
                "public_test_criteria": "Concurrent 4-segment download completes.",
                "hidden_test_criteria": "Thread starvation prevention under pool limit."
            },
            {
                "index": 2,
                "name": "Race Condition Counter Repair",
                "milestone_type": "fault_repair",
                "instructions": "Fix a thread-safety race condition in downloaded bytes counter that produces corrupted progress metrics.",
                "deliverables": ["ProgressTracker.java"],
                "concept_ids": ["d1_w12d1_c1"],
                "public_test_criteria": "Progress tracks correctly for single thread.",
                "hidden_test_criteria": "Verify 100 threads incrementing produce exact total without lost updates.",
                "fault_repair_spec": "Pre-patch uses primitive long count++; post-patch uses AtomicLong.addAndGet()."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "thread_safety", "resource_cleanup", "conventions"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "How does volatile visibility differ from atomic operations in the Java Memory Model?", "competency": "JMM & Happens-Before"},
            {"id": "q2", "prompt": "How do you prevent thread starvation when worker tasks submit subtasks to the same pool?", "competency": "ThreadPool Starvation"},
            {"id": "q3", "prompt": "Why is RandomAccessFile suitable for parallel writes from multiple threads?", "competency": "Concurrent File I/O"}
        ],
        "starter_files": {
            "DownloadWorker.java": "public class DownloadWorker {}\n",
            "SegmentOrchestrator.java": "public class SegmentOrchestrator {}\n",
            "ProgressTracker.java": "public class ProgressTracker {}\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "java-spring-rest-api",
        "domain_id": 1,
        "title": "E-Commerce Catalog REST API",
        "difficulty_level": 3,
        "tier": "advanced",
        "summary": "Build a production-grade Spring Boot service with validation, transactions, and optimistic locking.",
        "problem_statement": "Develop an enterprise REST catalog service with Spring MVC, Jakarta validation, transactional inventory reservations, and optimistic concurrency control.",
        "prerequisites": ["d1_w17d1_c1", "d1_w18d1_c1", "d1_w20d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Spring MVC REST Controllers",
                "milestone_type": "feature_implementation",
                "instructions": "Implement catalog REST endpoints with @Valid DTO validation and global exception handlers.",
                "deliverables": ["CatalogController.java"],
                "concept_ids": ["d1_w18d1_c1", "d1_w20d1_c1"],
                "public_test_criteria": "Assert HTTP 200/201 responses and 400 validation error bodies.",
                "hidden_test_criteria": "Assert XSS payload stripping and boundary validation."
            },
            {
                "index": 1,
                "name": "Transactional Inventory Reservation",
                "milestone_type": "feature_implementation",
                "instructions": "Implement @Transactional inventory reservation with optimistic locking (@Version).",
                "deliverables": ["InventoryService.java"],
                "concept_ids": ["d1_w17d1_c1"],
                "public_test_criteria": "Stock reservation decrements quantity.",
                "hidden_test_criteria": "OptimisticLockingFailureException thrown and handled on conflict."
            },
            {
                "index": 2,
                "name": "Concurrent Over-Allocation Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix a race condition where simultaneous checkout requests allow stock to drop below zero.",
                "deliverables": ["CheckoutService.java"],
                "concept_ids": ["d1_w17d1_c1"],
                "public_test_criteria": "Single checkout succeeds.",
                "hidden_test_criteria": "10 simultaneous checkouts on 1 item result in 1 success and 9 conflict rollbacks.",
                "fault_repair_spec": "Pre-patch does non-transactional read-then-write; post-patch uses database-level check constraint or repeatable read isolation."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "transactional_rigor", "api_architecture", "code_standards"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "What is the difference between READ_COMMITTED and REPEATABLE_READ isolation levels?", "competency": "Database Transactions & ACID"},
            {"id": "q2", "prompt": "How does Spring Dependency Injection manage bean lifecycles under different scopes?", "competency": "Spring Framework IoC"},
            {"id": "q3", "prompt": "How does optimistic locking prevent lost updates without holding database locks?", "competency": "Optimistic Locking & Concurrency"}
        ],
        "starter_files": {
            "CatalogController.java": "public class CatalogController {}\n",
            "InventoryService.java": "public class InventoryService {}\n",
            "CheckoutService.java": "public class CheckoutService {}\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "java-distributed-task-queue",
        "domain_id": 1,
        "title": "Resilient Distributed Worker Queue",
        "difficulty_level": 4,
        "tier": "capstone",
        "summary": "Design a fault-tolerant distributed worker queue with circuit breakers, dead-letter routing, and heartbeats.",
        "problem_statement": "Students must implement a distributed worker queue engine featuring consumer group routing, exponential retry backoff, circuit breaking under high failure rates, and orphan task recovery.",
        "prerequisites": ["d1_w13d1_c1", "d1_w20d1_c1", "d1_w25d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Queue Dispatch & Priority Routing",
                "milestone_type": "feature_implementation",
                "instructions": "Build priority task router with multiple consumer dispatch.",
                "deliverables": ["QueueDispatcher.java"],
                "concept_ids": ["d1_w13d1_c1"],
                "public_test_criteria": "Task enqueue and dequeue.",
                "hidden_test_criteria": "Priority ordering under high enqueue pressure."
            },
            {
                "index": 1,
                "name": "Circuit Breaker Integration",
                "milestone_type": "feature_implementation",
                "instructions": "Implement circuit breaker to transition between CLOSED, OPEN, and HALF-OPEN states based on worker error rates.",
                "deliverables": ["TaskCircuitBreaker.java"],
                "concept_ids": ["d1_w25d1_c1"],
                "public_test_criteria": "Circuit opens after 5 consecutive failures.",
                "hidden_test_criteria": "Half-open state recovery on subsequent successful execution."
            },
            {
                "index": 2,
                "name": "Orphan Task Recovery Repair",
                "milestone_type": "fault_repair",
                "instructions": "Fix task loss defect when a worker node crashes abruptly without sending an acknowledgement.",
                "deliverables": ["HeartbeatMonitor.java"],
                "concept_ids": ["d1_w25d1_c1"],
                "public_test_criteria": "Heartbeat registration works.",
                "hidden_test_criteria": "Simulated node crash triggers task timeout and reassignment within 500ms.",
                "fault_repair_spec": "Pre-patch does not check lease timestamps; post-patch scans active leases and reclaims expired tasks."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "architectural_resilience", "concurrency_safety", "standards"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "How do you achieve at-least-once message delivery without duplicating business side-effects?", "competency": "Idempotency & Delivery Guarantees"},
            {"id": "q2", "prompt": "How does the half-open state in a circuit breaker safely probe downstream health?", "competency": "Resilience & Circuit Breakers"},
            {"id": "q3", "prompt": "How do you detect and handle network split-brain between distributed queue nodes?", "competency": "Distributed Consensus & Partitions"}
        ],
        "starter_files": {
            "QueueDispatcher.java": "public class QueueDispatcher {}\n",
            "TaskCircuitBreaker.java": "public class TaskCircuitBreaker {}\n",
            "HeartbeatMonitor.java": "public class HeartbeatMonitor {}\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },

    # Domain 2: Python Projects (7 to 12)
    {
        "slug": "python-log-analyzer",
        "domain_id": 2,
        "title": "Structured Log Parser & Metrics Engine",
        "difficulty_level": 1,
        "tier": "foundational",
        "summary": "Build a high-throughput CLI tool to stream, parse, and summarize web server access logs.",
        "problem_statement": "Create a Python log analysis pipeline that parses standard Apache/Nginx combined access logs, calculates status code distributions and top IP addresses, using generators to process multi-gigabyte files with low memory usage.",
        "prerequisites": ["py_w1d1_setup_runtime", "py_w4d1_file_io_basics", "w1d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Regex Log Parser",
                "milestone_type": "feature_implementation",
                "instructions": "Implement parse_log_line(line: str) -> dict using regex.",
                "deliverables": ["parser.py"],
                "concept_ids": ["py_w1d1_setup_runtime"],
                "public_test_criteria": "Assert valid line parsing returns correct dict keys.",
                "hidden_test_criteria": "Assert malformed lines return None without raising unhandled exceptions."
            },
            {
                "index": 1,
                "name": "Streaming Log Reader",
                "milestone_type": "feature_implementation",
                "instructions": "Implement stream_log_records(file_path: str) generator.",
                "deliverables": ["streamer.py"],
                "concept_ids": ["py_w4d1_file_io_basics"],
                "public_test_criteria": "Assert generator yields dicts for each line.",
                "hidden_test_criteria": "Assert peak memory usage remains < 25 MB on 100,000 line input."
            },
            {
                "index": 2,
                "name": "Malformed Timestamp Crash Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix an unhandled ValueError when parsing corrupt ISO timestamps.",
                "deliverables": ["metrics.py"],
                "concept_ids": ["py_w4d1_file_io_basics"],
                "public_test_criteria": "Metrics calculation works on standard log.",
                "hidden_test_criteria": "Corrupt timestamps recorded in error counter rather than crashing pipeline.",
                "fault_repair_spec": "Pre-patch does naive datetime.strptime; post-patch catches ValueError and increments skipped_counter."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "memory_footprint", "defensive_parsing", "style"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "Why are generator pipelines memory-efficient when processing large log files in Python?", "competency": "Python Generators & Laziness"},
            {"id": "q2", "prompt": "How does Python buffer file I/O operations and when should flush() be invoked?", "competency": "File Buffering & OS Syscalls"},
            {"id": "q3", "prompt": "What is the performance difference between iteration over a file object and readlines()?", "competency": "Python I/O Performance"}
        ],
        "starter_files": {
            "parser.py": "def parse_log_line(line: str) -> dict:\n    pass\n",
            "streamer.py": "def stream_log_records(file_path: str):\n    pass\n",
            "metrics.py": "def calculate_metrics(records):\n    pass\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "python-config-validator",
        "domain_id": 2,
        "title": "Schema Validator with Custom Exceptions",
        "difficulty_level": 1,
        "tier": "foundational",
        "summary": "Build an extensible configuration validator using custom exception hierarchies.",
        "problem_statement": "Develop a JSON/YAML configuration validator that validates nested keys, types, and ranges, raising specific domain exceptions with preserved traceback context.",
        "prerequisites": ["py_w4d3_exception_handling", "py_w4d3_custom_exceptions"],
        "milestones": [
            {
                "index": 0,
                "name": "Custom Exception Hierarchy",
                "milestone_type": "feature_implementation",
                "instructions": "Define ConfigValidationError base and specific subclasses: MissingKeyError, TypeMismatchError, ValueRangeError.",
                "deliverables": ["exceptions.py"],
                "concept_ids": ["py_w4d3_custom_exceptions"],
                "public_test_criteria": "Assert all exceptions inherit from ConfigValidationError.",
                "hidden_test_criteria": "Assert custom error properties (field_name, expected_type, actual_value)."
            },
            {
                "index": 1,
                "name": "Recursive Dictionary Validator",
                "milestone_type": "feature_implementation",
                "instructions": "Implement validate_config(data: dict, schema: dict) recursively.",
                "deliverables": ["validator.py"],
                "concept_ids": ["py_w4d3_exception_handling"],
                "public_test_criteria": "Valid dictionary passes validation.",
                "hidden_test_criteria": "Nested 4-level dictionary correctly identifies deeply nested missing keys."
            },
            {
                "index": 2,
                "name": "Traceback Chaining Repair",
                "milestone_type": "fault_repair",
                "instructions": "Fix an exception masking bug where original parsing tracebacks are lost upon re-raising.",
                "deliverables": ["loader.py"],
                "concept_ids": ["py_w4d3_custom_exceptions"],
                "public_test_criteria": "Load config returns dict on valid JSON.",
                "hidden_test_criteria": "Verify __cause__ attribute on raised exception points to original JSONDecodeError.",
                "fault_repair_spec": "Pre-patch does 'raise ConfigValidationError(...)'; post-patch uses 'raise ConfigValidationError(...) from err'."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "exception_architecture", "code_clarity", "style"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "Why should custom exceptions inherit from Exception rather than BaseException in Python?", "competency": "Python Exception Hierarchy"},
            {"id": "q2", "prompt": "What is the role of 'raise ... from err' in debugging chained exceptions?", "competency": "Exception Chaining & Tracebacks"},
            {"id": "q3", "prompt": "When is EAFP (Easier to Ask for Forgiveness than Permission) preferred over LBYL in Python?", "competency": "Python Idiomatic Defensive Coding"}
        ],
        "starter_files": {
            "exceptions.py": "class ConfigValidationError(Exception):\n    pass\n",
            "validator.py": "def validate_config(data: dict, schema: dict) -> None:\n    pass\n",
            "loader.py": "def load_and_validate(file_path: str, schema: dict) -> dict:\n    pass\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "python-oop-inventory",
        "domain_id": 2,
        "title": "Object-Oriented Inventory & Billing System",
        "difficulty_level": 2,
        "tier": "intermediate",
        "summary": "Design an enterprise inventory management system with polymorphism, multiple inheritance, and SQL persistence.",
        "problem_statement": "Build an object-oriented inventory system with abstract base classes, composite discount policies, and SQLite transactional persistence.",
        "prerequisites": ["w6d1_c1", "w10d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Polymorphic Product Hierarchy",
                "milestone_type": "feature_implementation",
                "instructions": "Implement abstract Product with PhysicalProduct and DigitalProduct subclasses.",
                "deliverables": ["models.py"],
                "concept_ids": ["w6d1_c1"],
                "public_test_criteria": "Instantiate products and compute prices.",
                "hidden_test_criteria": "Verify abstract methods enforce implementation in subclasses."
            },
            {
                "index": 1,
                "name": "SQLite Persistence Layer",
                "milestone_type": "feature_implementation",
                "instructions": "Build transactional repository to save products and manage inventory counts.",
                "deliverables": ["repository.py"],
                "concept_ids": ["w10d1_c1"],
                "public_test_criteria": "Save and retrieve product from database.",
                "hidden_test_criteria": "Verify atomic rollback when stock deduction fails."
            },
            {
                "index": 2,
                "name": "MRO Diamond Inheritance Collision Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix a TypeError: Cannot create a consistent method resolution order in a composite discount class.",
                "deliverables": ["discounts.py"],
                "concept_ids": ["w6d1_c1"],
                "public_test_criteria": "Discount applied on single product.",
                "hidden_test_criteria": "Diamond inheritance class resolves MRO without error.",
                "fault_repair_spec": "Pre-patch specifies conflicting base class order; post-patch reorganizes inheritance using C3 linearization order."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "oop_design", "persistence_integrity", "style"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "How does Python compute the C3 Method Resolution Order (MRO) for multiple inheritance?", "competency": "C3 Linearization & MRO"},
            {"id": "q2", "prompt": "What are the trade-offs between composition and inheritance in domain modeling?", "competency": "Composition vs Inheritance"},
            {"id": "q3", "prompt": "How do database transactions prevent lost updates in concurrent inventory management?", "competency": "ACID & Relational Storage"}
        ],
        "starter_files": {
            "models.py": "class Product:\n    pass\n",
            "repository.py": "class ProductRepository:\n    pass\n",
            "discounts.py": "class DiscountPolicy:\n    pass\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "python-async-crawler",
        "domain_id": 2,
        "title": "AsyncIO Web Scraper with Semaphore Throttling",
        "difficulty_level": 3,
        "tier": "advanced",
        "summary": "Build an asynchronous web crawler that parses pages concurrently while strictly respecting rate limits.",
        "problem_statement": "Develop a high-performance web crawler using Python's asyncio and httpx/aiohttp, using semaphores to throttle requests per host and graceful cancellation.",
        "prerequisites": ["d2_w20d1_c1", "py_w4d3_exception_handling"],
        "milestones": [
            {
                "index": 0,
                "name": "Asynchronous URL Fetcher",
                "milestone_type": "feature_implementation",
                "instructions": "Implement async fetch_url(url: str, timeout: float) with retry on 5xx.",
                "deliverables": ["fetcher.py"],
                "concept_ids": ["d2_w20d1_c1"],
                "public_test_criteria": "Assert async fetch returns page HTML.",
                "hidden_test_criteria": "Assert timeout cancellation and retry backoff on HTTP 503."
            },
            {
                "index": 1,
                "name": "Semaphore Concurrency Controller",
                "milestone_type": "feature_implementation",
                "instructions": "Use asyncio.Semaphore to bound concurrency to N concurrent requests.",
                "deliverables": ["crawler.py"],
                "concept_ids": ["d2_w20d1_c1"],
                "public_test_criteria": "Crawl 10 URLs concurrently.",
                "hidden_test_criteria": "Verify active requests never exceed semaphore limit."
            },
            {
                "index": 2,
                "name": "Event Loop Blocking Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix an event loop stall caused by a synchronous regex/hash function blocking the loop.",
                "deliverables": ["parser.py"],
                "concept_ids": ["d2_w20d1_c1"],
                "public_test_criteria": "Parse single document.",
                "hidden_test_criteria": "Verify event loop heartbeat remains responsive (< 50ms latency) during heavy parsing.",
                "fault_repair_spec": "Pre-patch executes heavy CPU work synchronously on event loop; post-patch offloads to asyncio.to_thread()."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "async_concurrency", "robustness", "style"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "How does the Python asyncio event loop schedule coroutines vs OS thread preemptive scheduling?", "competency": "AsyncIO Event Loop Mechanics"},
            {"id": "q2", "prompt": "Why does a single synchronous blocking call in an async function degrade overall throughput?", "competency": "Event Loop Starvation"},
            {"id": "q3", "prompt": "How do asyncio semaphores prevent client-side network socket exhaustion?", "competency": "Concurrency Flow Control"}
        ],
        "starter_files": {
            "fetcher.py": "async def fetch_url(url: str, timeout: float = 5.0) -> str:\n    pass\n",
            "crawler.py": "class AsyncCrawler:\n    pass\n",
            "parser.py": "def parse_links(html: str) -> list[str]:\n    pass\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "python-fastapi-service",
        "domain_id": 2,
        "title": "Enterprise REST API with FastAPI & SQLAlchemy",
        "difficulty_level": 3,
        "tier": "advanced",
        "summary": "Construct a robust RESTful microservice with Pydantic v2 validation and async database sessions.",
        "problem_statement": "Build an enterprise REST API featuring Pydantic v2 schema validation, asynchronous SQLAlchemy 2.0 sessions, JWT authentication, and automated Pytest coverage.",
        "prerequisites": ["w14d1_c1", "w15d1_c1", "w21d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Pydantic Schemas & Routes",
                "milestone_type": "feature_implementation",
                "instructions": "Implement FastAPI routes with Pydantic v2 request/response models and custom validators.",
                "deliverables": ["routes.py", "schemas.py"],
                "concept_ids": ["w14d1_c1"],
                "public_test_criteria": "Assert HTTP 200/201 and HTTP 422 on invalid schema.",
                "hidden_test_criteria": "Assert nested field validation and email normalization."
            },
            {
                "index": 1,
                "name": "Async SQLAlchemy Repository",
                "milestone_type": "feature_implementation",
                "instructions": "Build async database repository with AsyncSession dependency injection.",
                "deliverables": ["repository.py"],
                "concept_ids": ["w15d1_c1"],
                "public_test_criteria": "CRUD operations against test database.",
                "hidden_test_criteria": "Assert session rollback on database error."
            },
            {
                "index": 2,
                "name": "Async Session Leak Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix a session sharing defect causing 'GreenletExit' or connection pool exhaustion under load.",
                "deliverables": ["dependencies.py"],
                "concept_ids": ["w15d1_c1"],
                "public_test_criteria": "Single request handles session cleanly.",
                "hidden_test_criteria": "50 concurrent requests handle sessions without connection leak.",
                "fault_repair_spec": "Pre-patch shares single global session across requests; post-patch uses yield dependency per request."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "architecture_di", "test_quality", "style"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "How does FastAPI leverage Pydantic for request coercion and response serialization?", "competency": "FastAPI & Pydantic Data Flow"},
            {"id": "q2", "prompt": "Why must database sessions be scoped per request in asynchronous web frameworks?", "competency": "Async Database Session Lifecycle"},
            {"id": "q3", "prompt": "How do FastAPI dependency injection yield blocks guarantee resource cleanup?", "competency": "Dependency Injection & Cleanups"}
        ],
        "starter_files": {
            "schemas.py": "from pydantic import BaseModel\n",
            "routes.py": "from fastapi import APIRouter\n",
            "repository.py": "class ItemRepository:\n    pass\n",
            "dependencies.py": "async def get_db():\n    pass\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "python-event-broker",
        "domain_id": 2,
        "title": "High-Performance In-Memory Pub/Sub Engine",
        "difficulty_level": 4,
        "tier": "capstone",
        "summary": "Build an in-memory message broker with topic pattern matching, consumer groups, and backpressure.",
        "problem_statement": "Design an in-memory event broker with wildcards (e.g. order.*), consumer group load balancing, bounded queues for backpressure, and message acknowledgements.",
        "prerequisites": ["d2_w20d1_c1", "w6d1_c1", "w21d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Topic Routing Tree",
                "milestone_type": "feature_implementation",
                "instructions": "Implement trie-based topic router supporting '*' and '#' wildcards.",
                "deliverables": ["router.py"],
                "concept_ids": ["w6d1_c1"],
                "public_test_criteria": "Assert exact and wildcard pattern matching.",
                "hidden_test_criteria": "Assert complex wildcard matching ('a.*.b.#')."
            },
            {
                "index": 1,
                "name": "Consumer Group Dispatcher",
                "milestone_type": "feature_implementation",
                "instructions": "Distribute messages round-robin among consumers in the same group.",
                "deliverables": ["dispatcher.py"],
                "concept_ids": ["d2_w20d1_c1"],
                "public_test_criteria": "Assert round-robin dispatch among 3 consumers.",
                "hidden_test_criteria": "Assert ACK/NACK redelivery to next consumer."
            },
            {
                "index": 2,
                "name": "Memory Exhaustion Backpressure Repair",
                "milestone_type": "fault_repair",
                "instructions": "Fix an unbounded memory growth bug when a slow consumer falls behind a fast producer.",
                "deliverables": ["queue.py"],
                "concept_ids": ["d2_w20d1_c1"],
                "public_test_criteria": "Enqueue and dequeue.",
                "hidden_test_criteria": "Fast publisher suspends execution when queue reaches max capacity of 1000 items.",
                "fault_repair_spec": "Pre-patch uses unbounded list; post-patch uses asyncio.Queue(maxsize=1000) with await queue.put()."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "concurrency_architecture", "resilience", "style"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "How do bounded queues enforce backpressure across asynchronous producer-consumer boundaries?", "competency": "Backpressure & Flow Control"},
            {"id": "q2", "prompt": "How does trie-based topic pattern matching achieve linear search performance?", "competency": "Data Structures & Pattern Matching"},
            {"id": "q3", "prompt": "What are the failure modes of consumer groups when a consumer crashes mid-processing?", "competency": "At-Least-Once Delivery & ACK Protocols"}
        ],
        "starter_files": {
            "router.py": "class TopicRouter:\n    pass\n",
            "dispatcher.py": "class GroupDispatcher:\n    pass\n",
            "queue.py": "class BoundedQueue:\n    pass\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },

    # Domain 3: Full Stack Projects (13 to 18)
    {
        "slug": "fs-interactive-kanban",
        "domain_id": 3,
        "title": "Vanilla DOM Interactive Kanban Board",
        "difficulty_level": 1,
        "tier": "foundational",
        "summary": "Build a responsive Kanban board with drag-and-drop state persistence without third-party libraries.",
        "problem_statement": "Construct a Kanban board in vanilla JavaScript/HTML5/CSS with drag-and-drop task movement, local storage state persistence, and event delegation.",
        "prerequisites": ["d3_w4d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Semantic Layout & Card Creation",
                "milestone_type": "feature_implementation",
                "instructions": "Build column layout and modal to create task cards dynamically in the DOM.",
                "deliverables": ["index.html", "kanban.js"],
                "concept_ids": ["d3_w4d1_c1"],
                "public_test_criteria": "Create task card and verify presence in DOM.",
                "hidden_test_criteria": "Assert user text is escaped to prevent stored XSS injection."
            },
            {
                "index": 1,
                "name": "HTML5 Drag and Drop Integration",
                "milestone_type": "feature_implementation",
                "instructions": "Implement dragstart, dragover, and drop event handlers using event delegation.",
                "deliverables": ["kanban.js"],
                "concept_ids": ["d3_w4d1_c1"],
                "public_test_criteria": "Drag card between columns.",
                "hidden_test_criteria": "Assert state persistence in localStorage upon drop."
            },
            {
                "index": 2,
                "name": "DOM Node Duplication Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix a bug where cards are cloned rather than moved, duplicating cards across columns.",
                "deliverables": ["kanban.js"],
                "concept_ids": ["d3_w4d1_c1"],
                "public_test_criteria": "Move card once.",
                "hidden_test_criteria": "Move card 10 times across columns; verify total card count remains exactly 1.",
                "fault_repair_spec": "Pre-patch does element.cloneNode(true) and appendChild; post-patch uses appendChild(draggedElement) directly."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "dom_efficiency", "clean_css", "organization"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "How does event delegation allow handling events on dynamically added task cards?", "competency": "DOM Event Delegation & Bubbling"},
            {"id": "q2", "prompt": "What causes browser reflow and repaint, and how do you minimize them during drag-and-drop?", "competency": "Browser Rendering Pipeline"},
            {"id": "q3", "prompt": "Why is element.textContent safer than element.innerHTML when displaying user input?", "competency": "Client-Side XSS Defense"}
        ],
        "starter_files": {
            "index.html": "<!DOCTYPE html><html><body><div id='board'></div></body></html>\n",
            "kanban.js": "// Implement Kanban logic here\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "fs-react-state-dashboard",
        "domain_id": 3,
        "title": "React Real-Time State Metrics Dashboard",
        "difficulty_level": 2,
        "tier": "intermediate",
        "summary": "Build a live operational metrics dashboard in React with state lifting and render optimization.",
        "problem_statement": "Develop a React metrics dashboard featuring composite state management, custom polling hooks, and memoization to prevent unnecessary re-renders.",
        "prerequisites": ["d3_w6d1_c1", "d3_w6d3_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Component Hierarchy & State Lifting",
                "milestone_type": "feature_implementation",
                "instructions": "Build MetricCard, FilterBar, and Dashboard components with lifted filter state.",
                "deliverables": ["Dashboard.tsx", "MetricCard.tsx"],
                "concept_ids": ["d3_w6d1_c1", "d3_w6d3_c1"],
                "public_test_criteria": "Metric cards render values matching state.",
                "hidden_test_criteria": "Changing filter updates all child cards consistently."
            },
            {
                "index": 1,
                "name": "Custom Polling Hook",
                "milestone_type": "feature_implementation",
                "instructions": "Implement useMetricsPolling(interval: number) hook.",
                "deliverables": ["useMetricsPolling.ts"],
                "concept_ids": ["d3_w6d3_c1"],
                "public_test_criteria": "Hook fetches data at configured interval.",
                "hidden_test_criteria": "Assert interval timer clears on component unmount."
            },
            {
                "index": 2,
                "name": "Infinite Render Loop Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix an infinite render loop caused by an unmemoized object passed to useEffect dependency array.",
                "deliverables": ["Dashboard.tsx"],
                "concept_ids": ["d3_w6d3_c1"],
                "public_test_criteria": "Dashboard renders once on mount.",
                "hidden_test_criteria": "Profiler test verifies re-render count <= 1 per data update.",
                "fault_repair_spec": "Pre-patch defines options object inline in render; post-patch wraps with useMemo or extracts primitive values."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "state_architecture", "render_optimization", "standards"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "How does the React Virtual DOM diffing algorithm determine which nodes to update?", "competency": "React Reconciliation & Virtual DOM"},
            {"id": "q2", "prompt": "Why can passing unmemoized objects in a useEffect dependency array cause infinite render loops?", "competency": "Hook Dependencies & Object Reference Identity"},
            {"id": "q3", "prompt": "Why must React state updates be treated as immutable rather than mutating objects in-place?", "competency": "State Immutability & Predictability"}
        ],
        "starter_files": {
            "Dashboard.tsx": "export const Dashboard = () => {};\n",
            "MetricCard.tsx": "export const MetricCard = () => {};\n",
            "useMetricsPolling.ts": "export const useMetricsPolling = () => {};\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "fs-node-api-engine",
        "domain_id": 3,
        "title": "Node.js Non-Blocking REST API Engine",
        "difficulty_level": 2,
        "tier": "intermediate",
        "summary": "Develop a high-throughput REST API using Node.js, Express, and raw PostgreSQL queries.",
        "problem_statement": "Build an asynchronous REST service in Node.js featuring Express middleware pipelines, connection pool management, and centralized error handling.",
        "prerequisites": ["d3_w5d1_c1", "d3_w9d1_c1", "d3_w10d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Express Middleware Pipeline",
                "milestone_type": "feature_implementation",
                "instructions": "Implement request logging, JSON body parsing, and route definitions.",
                "deliverables": ["app.js", "routes.js"],
                "concept_ids": ["d3_w9d1_c1"],
                "public_test_criteria": "Assert HTTP 200 responses on endpoints.",
                "hidden_test_criteria": "Assert 404 handler for unregistered routes."
            },
            {
                "index": 1,
                "name": "Database Connection Pool & Queries",
                "milestone_type": "feature_implementation",
                "instructions": "Implement pg.Pool queries with parameterized inputs.",
                "deliverables": ["db.js"],
                "concept_ids": ["d3_w10d1_c1"],
                "public_test_criteria": "Execute select query against test DB.",
                "hidden_test_criteria": "Assert SQL injection string is safely escaped by parameterized query."
            },
            {
                "index": 2,
                "name": "Unhandled Promise Crash Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix an unhandled promise rejection in an async route that crashes the Node.js process.",
                "deliverables": ["errorHandler.js"],
                "concept_ids": ["d3_w5d1_c1"],
                "public_test_criteria": "Error handler catches synchronous errors.",
                "hidden_test_criteria": "Async error returns HTTP 500 without crashing process or exiting.",
                "fault_repair_spec": "Pre-patch omits next(err) in async catch; post-patch uses asyncHandler wrapper or express 5 async handling."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "middleware_design", "security", "style"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "How does the Node.js event loop schedule microtasks (Promises) vs macrotasks (setTimeout)?", "competency": "Node.js Event Loop & Microtasks"},
            {"id": "q2", "prompt": "Why does a CPU-heavy synchronous loop in Node.js block all other incoming requests?", "competency": "Single-Threaded Concurrency"},
            {"id": "q3", "prompt": "How do parameterized queries protect against SQL injection at the protocol level?", "competency": "SQL Injection & Prepared Statements"}
        ],
        "starter_files": {
            "app.js": "const express = require('express');\n",
            "routes.js": "const router = require('express').Router();\n",
            "db.js": "const { Pool } = require('pg');\n",
            "errorHandler.js": "module.exports = (err, req, res, next) => {};\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "fs-jwt-auth-system",
        "domain_id": 3,
        "title": "Authentication & Role-Based Access Control System",
        "difficulty_level": 3,
        "tier": "advanced",
        "summary": "Build a complete authentication service with access/refresh tokens, password hashing, and RBAC.",
        "problem_statement": "Develop an authentication system in TypeScript featuring bcrypt password hashing, short-lived JWT access tokens, HttpOnly refresh token rotation, and role-based access control.",
        "prerequisites": ["d3_w10d1_c1", "d3_w13d3_c1", "d3_w14d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Password Hashing & Registration",
                "milestone_type": "feature_implementation",
                "instructions": "Implement user registration with bcrypt hashing (work factor 12).",
                "deliverables": ["authService.ts"],
                "concept_ids": ["d3_w14d1_c1"],
                "public_test_criteria": "Register user and verify hashed password in DB.",
                "hidden_test_criteria": "Assert plain text password is never stored or logged."
            },
            {
                "index": 1,
                "name": "Token Rotation & Middleware",
                "milestone_type": "feature_implementation",
                "instructions": "Implement access token verification and refresh token rotation.",
                "deliverables": ["tokenService.ts", "authMiddleware.ts"],
                "concept_ids": ["d3_w13d3_c1"],
                "public_test_criteria": "Valid token allows protected route access.",
                "hidden_test_criteria": "Replayed refresh token invalidates entire family of tokens."
            },
            {
                "index": 2,
                "name": "Timing Attack Vulnerability Repair",
                "milestone_type": "fault_repair",
                "instructions": "Fix a variable-time string comparison in signature checking that exposes the service to side-channel timing attacks.",
                "deliverables": ["cryptoUtils.ts"],
                "concept_ids": ["d3_w13d3_c1"],
                "public_test_criteria": "Signature check returns boolean.",
                "hidden_test_criteria": "Verify crypto.timingSafeEqual is used for constant-time comparison.",
                "fault_repair_spec": "Pre-patch does 'sig1 === sig2'; post-patch uses crypto.timingSafeEqual(Buffer.from(sig1), Buffer.from(sig2))."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "cryptographic_rigor", "typescript_types", "standards"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "What is the difference between authentication and authorization in modern web systems?", "competency": "AuthN vs AuthZ Architecture"},
            {"id": "q2", "prompt": "Why should refresh tokens be rotated on every use and stored in HttpOnly cookies?", "competency": "Token Lifecycle & Storage Security"},
            {"id": "q3", "prompt": "What is a timing attack and how does constant-time comparison mitigate it?", "competency": "Side-Channel Timing Attacks"}
        ],
        "starter_files": {
            "authService.ts": "export class AuthService {}\n",
            "tokenService.ts": "export class TokenService {}\n",
            "authMiddleware.ts": "export const authenticate = () => {};\n",
            "cryptoUtils.ts": "export const verifySig = (a: string, b: string): boolean => { return a === b; };\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "fs-realtime-collaborative-canvas",
        "domain_id": 3,
        "title": "Collaborative Multi-User Canvas with WebSockets",
        "difficulty_level": 3,
        "tier": "advanced",
        "summary": "Construct a multi-user drawing canvas where remote cursors and drawing actions sync in real time.",
        "problem_statement": "Build a real-time collaborative canvas application using WebSockets, vector coordinate broadcasting, client-side interpolation, and room partitioning.",
        "prerequisites": ["d3_w15d4_c2", "d3_w22d4_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Canvas Vector Engine",
                "milestone_type": "feature_implementation",
                "instructions": "Implement HTML5 Canvas stroke drawing with normalized coordinates.",
                "deliverables": ["Canvas.tsx"],
                "concept_ids": ["d3_w15d4_c2"],
                "public_test_criteria": "Render strokes on canvas.",
                "hidden_test_criteria": "Coordinate normalization handles varying viewport aspect ratios."
            },
            {
                "index": 1,
                "name": "WebSocket Room Sync Server",
                "milestone_type": "feature_implementation",
                "instructions": "Implement room-based WebSocket broadcast server with heartbeat ping/pong.",
                "deliverables": ["socketServer.ts"],
                "concept_ids": ["d3_w22d4_c1"],
                "public_test_criteria": "Broadcast message received by peer client.",
                "hidden_test_criteria": "Client disconnected if heartbeat fails after 3 retries."
            },
            {
                "index": 2,
                "name": "Cursor Flood Event Storm Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix server degradation caused by raw unthrottled mousemove events flooding the socket.",
                "deliverables": ["useCursorSync.ts"],
                "concept_ids": ["d3_w22d4_c1"],
                "public_test_criteria": "Cursor updates appear remotely.",
                "hidden_test_criteria": "Throttling limits outbound messages to maximum 60 updates/sec under rapid mouse movement.",
                "fault_repair_spec": "Pre-patch emits on every mousemove; post-patch throttles using requestAnimationFrame or 16ms timer."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "realtime_sync", "state_resilience", "style"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "When is WebSockets preferred over Server-Sent Events (SSE) or long polling?", "competency": "WebSocket vs SSE Trade-offs"},
            {"id": "q2", "prompt": "How do you reconcile optimistic local rendering with delayed remote updates over latency?", "competency": "State Reconciliation & Latency"},
            {"id": "q3", "prompt": "How do heartbeats prevent dangling zombie connections in WebSocket servers?", "competency": "Connection Lifecycle & Zombie Sockets"}
        ],
        "starter_files": {
            "Canvas.tsx": "export const Canvas = () => {};\n",
            "socketServer.ts": "export class SocketServer {}\n",
            "useCursorSync.ts": "export const useCursorSync = () => {};\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "fs-production-nextjs-platform",
        "domain_id": 3,
        "title": "Production Next.js Micro-SaaS with SSR & TypeScript",
        "difficulty_level": 4,
        "tier": "capstone",
        "summary": "Engineer a full-featured micro-SaaS application using Next.js App Router, SSR, Server Actions, and TypeScript.",
        "problem_statement": "Develop a production Next.js micro-SaaS platform leveraging Server and Client component boundaries, Server Actions with validation, and streaming SSR.",
        "prerequisites": ["d3_w14d1_c1", "d3_w15d4_c2", "d3_w21d6_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Server & Client Component Architecture",
                "milestone_type": "feature_implementation",
                "instructions": "Decompose platform into Server Components for data fetching and Client Components for interaction.",
                "deliverables": ["app/page.tsx", "components/ClientInteractive.tsx"],
                "concept_ids": ["d3_w21d6_c1"],
                "public_test_criteria": "Verify SSR HTML contains pre-rendered content.",
                "hidden_test_criteria": "Assert server secrets are not bundled into client bundle."
            },
            {
                "index": 1,
                "name": "Server Actions with Zod Validation",
                "milestone_type": "feature_implementation",
                "instructions": "Implement Server Actions for database mutations with Zod schema validation.",
                "deliverables": ["actions/projectActions.ts"],
                "concept_ids": ["d3_w14d1_c1"],
                "public_test_criteria": "Submit action and verify database record updated.",
                "hidden_test_criteria": "Assert invalid action payload returns structured errors without exception."
            },
            {
                "index": 2,
                "name": "SSR Hydration Mismatch Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix a React hydration mismatch error caused by server-client timezone differences.",
                "deliverables": ["components/FormattedDate.tsx"],
                "concept_ids": ["d3_w21d6_c1"],
                "public_test_criteria": "Date displays on screen.",
                "hidden_test_criteria": "Console logs verify zero React Hydration mismatch errors on load.",
                "fault_repair_spec": "Pre-patch formats date synchronously in render; post-patch uses useEffect or suppressHydrationWarning appropriately."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "nextjs_architecture", "security_performance", "standards"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "What are the security and performance boundaries between Server Components and Client Components?", "competency": "Next.js App Router Architecture"},
            {"id": "q2", "prompt": "How do Next.js Server Actions defend against Cross-Site Request Forgery (CSRF)?", "competency": "Server Actions & CSRF Defense"},
            {"id": "q3", "prompt": "What causes React hydration mismatches and what architectural patterns prevent them?", "competency": "SSR Hydration Lifecycle"}
        ],
        "starter_files": {
            "app/page.tsx": "export default function Page() {}\n",
            "components/ClientInteractive.tsx": "'use client';\nexport const ClientInteractive = () => {};\n",
            "actions/projectActions.ts": "'use server';\nexport async function updateProject() {}\n",
            "components/FormattedDate.tsx": "export const FormattedDate = () => {};\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },

    # Domain 4: Data Analyst Projects (19 to 24)
    {
        "slug": "da-tabular-cleaner",
        "domain_id": 4,
        "title": "Automated Dirty Data Normalization Pipeline",
        "difficulty_level": 1,
        "tier": "foundational",
        "summary": "Build an automated pipeline to ingest, clean, and validate corrupt tabular datasets.",
        "problem_statement": "Develop an automated dirty data ingestion and normalization pipeline in Python/Pandas that handles missing values, inconsistent formats, and type conversions.",
        "prerequisites": ["d4_w1d3_c2", "d4_w9d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Dirty Data Ingestion & Schema Audit",
                "milestone_type": "feature_implementation",
                "instructions": "Audit raw tabular data for null rates, type anomalies, and formatting irregularities.",
                "deliverables": ["auditor.py"],
                "concept_ids": ["d4_w1d3_c2"],
                "public_test_criteria": "Audit report identifies null columns accurately.",
                "hidden_test_criteria": "Handles files with inconsistent column counts."
            },
            {
                "index": 1,
                "name": "Type Coercion & Imputation Engine",
                "milestone_type": "feature_implementation",
                "instructions": "Implement median imputation for numerical data and mode imputation for categorical data.",
                "deliverables": ["cleaner.py"],
                "concept_ids": ["d4_w9d1_c1"],
                "public_test_criteria": "Cleaned dataset contains zero missing values in mandatory fields.",
                "hidden_test_criteria": "Imputation preserves underlying statistical distribution within 5% variance."
            },
            {
                "index": 2,
                "name": "Coercion Data Loss Repair",
                "milestone_type": "fault_repair",
                "instructions": "Fix a silent data corruption bug where pd.to_numeric(errors='coerce') wipes valid currency strings.",
                "deliverables": ["transformers.py"],
                "concept_ids": ["d4_w1d3_c2"],
                "public_test_criteria": "Transform numeric string column.",
                "hidden_test_criteria": "Currency strings ('$1,234.50') parsed to float 1234.50 with zero NaNs.",
                "fault_repair_spec": "Pre-patch calls pd.to_numeric directly; post-patch strips '$' and ',' before numeric coercion."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "statistical_validity", "defensive_parsing", "style"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "What are the distinctions between MCAR, MAR, and MNAR missing data mechanisms?", "competency": "Missing Data Mechanisms"},
            {"id": "q2", "prompt": "Why can careless mean imputation artificially suppress variance in numerical features?", "competency": "Imputation Trade-offs & Variance"},
            {"id": "q3", "prompt": "How does vectorization in NumPy/Pandas outperform Python loop-based element manipulation?", "competency": "Vectorization & SIMD Performance"}
        ],
        "starter_files": {
            "auditor.py": "def audit_schema(df):\n    pass\n",
            "cleaner.py": "def clean_dataset(df):\n    pass\n",
            "transformers.py": "def parse_numeric_columns(df):\n    pass\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "da-sql-analytics-mart",
        "domain_id": 4,
        "title": "Analytical Data Mart with Window Functions",
        "difficulty_level": 2,
        "tier": "intermediate",
        "summary": "Write complex SQL transformation queries to construct a dimensional data mart for business intelligence.",
        "problem_statement": "Design a dimensional star-schema data mart and implement advanced SQL queries utilizing window functions, running totals, and moving averages.",
        "prerequisites": ["d4_w5d1_c1", "d4_w6d4_c3"],
        "milestones": [
            {
                "index": 0,
                "name": "Star Schema DDL & Ingestion",
                "milestone_type": "feature_implementation",
                "instructions": "Create fact_sales and dim_date, dim_customer, dim_product tables with constraints.",
                "deliverables": ["schema.sql"],
                "concept_ids": ["d4_w5d1_c1"],
                "public_test_criteria": "Tables created and foreign keys enforced.",
                "hidden_test_criteria": "Verify surrogate key indexing and query execution plans."
            },
            {
                "index": 1,
                "name": "Window Functions & Moving Averages",
                "milestone_type": "feature_implementation",
                "instructions": "Write analytical queries calculating 7-day moving averages and month-over-month growth.",
                "deliverables": ["analytics.sql"],
                "concept_ids": ["d4_w6d4_c3"],
                "public_test_criteria": "Query returns moving average column matching test data.",
                "hidden_test_criteria": "Partitioning by product category correctly resets window frame."
            },
            {
                "index": 2,
                "name": "Window Frame Off-by-One Repair",
                "milestone_type": "fault_repair",
                "instructions": "Fix an off-by-one window frame error that includes the next row in rolling calculations.",
                "deliverables": ["analytics.sql"],
                "concept_ids": ["d4_w6d4_c3"],
                "public_test_criteria": "Single day calculation passes.",
                "hidden_test_criteria": "Assert 7-day window only considers 6 preceding days and current day.",
                "fault_repair_spec": "Pre-patch specifies ROWS BETWEEN 6 PRECEDING AND 1 FOLLOWING; post-patch corrects to ROWS BETWEEN 6 PRECEDING AND CURRENT ROW."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "sql_optimization", "dimensional_model", "style"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "What is the semantic difference between RANK(), DENSE_RANK(), and ROW_NUMBER() in SQL?", "competency": "SQL Ranking Functions"},
            {"id": "q2", "prompt": "How does COUNT(*) differ in behavior and performance from COUNT(column_name)?", "competency": "SQL Aggregation & NULL Handling"},
            {"id": "q3", "prompt": "What is the difference between ROWS BETWEEN and RANGE BETWEEN in SQL window frames?", "competency": "Window Frame Specifications"}
        ],
        "starter_files": {
            "schema.sql": "-- Define dimensional star schema\n",
            "analytics.sql": "-- Write analytical SQL queries\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "da-pandas-eda-reporter",
        "domain_id": 4,
        "title": "Exploratory Data Analysis & Profiling Engine",
        "difficulty_level": 2,
        "tier": "intermediate",
        "summary": "Build an automated exploratory data analysis tool that generates statistical profile reports.",
        "problem_statement": "Develop an automated statistical profiling library in Python that calculates univariate distributions, bivariate correlations, and categorical breakdowns.",
        "prerequisites": ["d4_w9d1_c1", "d4_w10d1_c1", "d4_w17d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Univariate Summary Profiler",
                "milestone_type": "feature_implementation",
                "instructions": "Calculate mean, median, IQR, skewness, and kurtosis for all numeric columns.",
                "deliverables": ["profiler.py"],
                "concept_ids": ["d4_w17d1_c1"],
                "public_test_criteria": "Profiler output contains expected statistical keys.",
                "hidden_test_criteria": "Zero variance columns handled without division by zero error."
            },
            {
                "index": 1,
                "name": "Split-Apply-Combine Aggregator",
                "milestone_type": "feature_implementation",
                "instructions": "Implement multi-column groupby aggregations using custom summary functions.",
                "deliverables": ["aggregator.py"],
                "concept_ids": ["d4_w10d1_c1"],
                "public_test_criteria": "Groupby computes group statistics correctly.",
                "hidden_test_criteria": "Empty groups handled gracefully without NaNs."
            },
            {
                "index": 2,
                "name": "High-Cardinality OOM Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix a memory exhaustion defect when grouping high-cardinality categorical columns.",
                "deliverables": ["profiler.py"],
                "concept_ids": ["d4_w9d1_c1"],
                "public_test_criteria": "Groupby on 10 categories runs fast.",
                "hidden_test_criteria": "Groupby on 100,000 distinct strings completes within 100 MB memory bound.",
                "fault_repair_spec": "Pre-patch converts entire DataFrame to object dtype; post-patch uses category dtype and chunked aggregation."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "statistical_depth", "memory_efficiency", "standards"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "When is Spearman rank correlation preferred over Pearson linear correlation?", "competency": "Bivariate Correlation Analysis"},
            {"id": "q2", "prompt": "How does the split-apply-combine paradigm optimize memory and computation in Pandas?", "competency": "Split-Apply-Combine Mechanics"},
            {"id": "q3", "prompt": "How does categorical dtype in Pandas reduce memory footprint compared to object arrays?", "competency": "Pandas Memory Architecture"}
        ],
        "starter_files": {
            "profiler.py": "def profile_dataset(df):\n    pass\n",
            "aggregator.py": "def compute_grouped_metrics(df, group_cols):\n    pass\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "da-ab-hypothesis-tester",
        "domain_id": 4,
        "title": "A/B Testing & Hypothesis Verification Engine",
        "difficulty_level": 3,
        "tier": "advanced",
        "summary": "Develop a rigorous statistical hypothesis testing framework for marketing and product experiments.",
        "problem_statement": "Build an A/B testing statistical engine in Python that performs power analysis, checks normality assumptions, conducts t-tests and chi-square tests, and computes confidence intervals.",
        "prerequisites": ["d4_w18d1_c1", "d4_w20d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Sample Size & Power Calculator",
                "milestone_type": "feature_implementation",
                "instructions": "Implement sample size estimation given effect size, alpha=0.05, and power=0.80.",
                "deliverables": ["power.py"],
                "concept_ids": ["d4_w20d1_c1"],
                "public_test_criteria": "Assert minimum sample size for 5% minimum detectable effect.",
                "hidden_test_criteria": "Handles non-standard alpha and power values."
            },
            {
                "index": 1,
                "name": "Hypothesis Testing Suite",
                "milestone_type": "feature_implementation",
                "instructions": "Implement two-sample t-test, Mann-Whitney U test, and chi-square test with p-value reporting.",
                "deliverables": ["tester.py"],
                "concept_ids": ["d4_w18d1_c1", "d4_w20d1_c1"],
                "public_test_criteria": "Compute p-value for control and treatment groups.",
                "hidden_test_criteria": "Shapiro-Wilk test automatically routes skewed data to non-parametric Mann-Whitney U."
            },
            {
                "index": 2,
                "name": "Unequal Variance P-Value Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix false positive rate inflation caused by assuming equal variance in two-sample t-test.",
                "deliverables": ["tester.py"],
                "concept_ids": ["d4_w20d1_c1"],
                "public_test_criteria": "T-test runs on equal variance samples.",
                "hidden_test_criteria": "Unequal variance samples use Welch's t-test with Satterthwaite degrees of freedom.",
                "fault_repair_spec": "Pre-patch calls scipy.stats.ttest_ind(..., equal_var=True); post-patch sets equal_var=False."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "statistical_methodology", "code_rigor", "documentation"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "What is the difference between Type I error (alpha) and Type II error (beta) in hypothesis testing?", "competency": "Statistical Decision Errors"},
            {"id": "q2", "prompt": "Why does a p-value less than 0.05 NOT prove that the alternative hypothesis is true?", "competency": "P-Value Interpretation"},
            {"id": "q3", "prompt": "Why must Welch's t-test be used when group variances are unequal?", "competency": "Assumption Testing & Robustness"}
        ],
        "starter_files": {
            "power.py": "def calculate_sample_size(effect_size, alpha=0.05, power=0.80):\n    pass\n",
            "tester.py": "def run_ab_test(control, treatment):\n    pass\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "da-streamlit-bi-dashboard",
        "domain_id": 4,
        "title": "Interactive Business Intelligence Dashboard",
        "difficulty_level": 3,
        "tier": "advanced",
        "summary": "Build an interactive, multi-page business intelligence dashboard using Streamlit and Plotly.",
        "problem_statement": "Develop a multi-page operational BI dashboard in Streamlit featuring dynamic filtering, caching with @st.cache_data, and responsive Plotly visualizations.",
        "prerequisites": ["d4_w10d1_c1", "d4_w25d1_c1", "d4_w25d3_c3"],
        "milestones": [
            {
                "index": 0,
                "name": "Multi-Page Layout & Sidebar Controls",
                "milestone_type": "feature_implementation",
                "instructions": "Structure Streamlit pages with shared session state and sidebar filters.",
                "deliverables": ["app.py", "pages/overview.py"],
                "concept_ids": ["d4_w25d1_c1"],
                "public_test_criteria": "Assert page loads and session state initializes.",
                "hidden_test_criteria": "Filter selections persist across page navigations."
            },
            {
                "index": 1,
                "name": "Interactive Plotly Visualizations",
                "milestone_type": "feature_implementation",
                "instructions": "Embed Plotly drill-down charts with responsive container width.",
                "deliverables": ["charts.py"],
                "concept_ids": ["d4_w25d3_c3"],
                "public_test_criteria": "Chart figures generate valid JSON specs.",
                "hidden_test_criteria": "Plotly charts re-render dynamically on filter change without full script reset."
            },
            {
                "index": 2,
                "name": "Widget State Wipe Repair",
                "milestone_type": "fault_repair",
                "instructions": "Fix a widget state wipe defect where user filter selections clear unexpectedly on button clicks.",
                "deliverables": ["app.py"],
                "concept_ids": ["d4_w25d1_c1"],
                "public_test_criteria": "Button click triggers action.",
                "hidden_test_criteria": "Dropdown selection remains intact after button click.",
                "fault_repair_spec": "Pre-patch does not bind widget key to st.session_state; post-patch uses key parameter and session state defaults."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "ui_polish", "caching_efficiency", "code_quality"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "How does the Streamlit execution model rerun the entire script on user interaction?", "competency": "Streamlit Execution Lifecycle"},
            {"id": "q2", "prompt": "How does @st.cache_data hash function arguments to determine cache hits?", "competency": "Caching Strategies & Serialization"},
            {"id": "q3", "prompt": "How do Plotly responsive charts optimize client-side rendering over WebSockets?", "competency": "Visualization Rendering & Browser DOM"}
        ],
        "starter_files": {
            "app.py": "import streamlit as st\n",
            "charts.py": "import plotly.express as px\n",
            "pages/overview.py": "import streamlit as st\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    },
    {
        "slug": "da-predictive-churn-pipeline",
        "domain_id": 4,
        "title": "End-to-End Customer Retention & Churn System",
        "difficulty_level": 4,
        "tier": "capstone",
        "summary": "Build an end-to-end analytical churn prediction system with leakage prevention, evaluation, and cohort insights.",
        "problem_statement": "Construct a customer retention analytics pipeline featuring cohort analysis, feature engineering with strict time-travel leakage prevention, classification modeling, and threshold optimization.",
        "prerequisites": ["d4_w10d1_c1", "d4_w17d1_c1", "d4_w20d1_c1"],
        "milestones": [
            {
                "index": 0,
                "name": "Cohort Retention Matrix",
                "milestone_type": "feature_implementation",
                "instructions": "Build monthly cohort retention matrix and churn rate calculations.",
                "deliverables": ["cohort.py"],
                "concept_ids": ["d4_w10d1_c1"],
                "public_test_criteria": "Generate cohort heatmap matrix.",
                "hidden_test_criteria": "Cohort sizes and percentages match ground truth."
            },
            {
                "index": 1,
                "name": "Feature Pipeline & Model Training",
                "milestone_type": "feature_implementation",
                "instructions": "Build scikit-learn feature pipeline with temporal train-test split and train classifier.",
                "deliverables": ["pipeline.py", "model.py"],
                "concept_ids": ["d4_w17d1_c1", "d4_w20d1_c1"],
                "public_test_criteria": "Train model and evaluate ROC-AUC.",
                "hidden_test_criteria": "Precision-recall curve evaluated under 95:5 class imbalance."
            },
            {
                "index": 2,
                "name": "Time-Travel Data Leakage Repair",
                "milestone_type": "fault_repair",
                "instructions": "Diagnose and fix a target leakage bug where customer churn status from future periods leaked into rolling training features.",
                "deliverables": ["pipeline.py"],
                "concept_ids": ["d4_w17d1_c1"],
                "public_test_criteria": "Features computed for single customer.",
                "hidden_test_criteria": "Features computed strictly using events before observation cutoff date.",
                "fault_repair_spec": "Pre-patch computes rolling sum without cutoff filter; post-patch filters event_date <= observation_date before aggregation."
            }
        ],
        "rubrics": {
            "functional_threshold": 0.80,
            "quality_threshold": 0.75,
            "axes": ["functional", "leakage_prevention", "business_impact", "code_standards"]
        },
        "defense_questions": [
            {"id": "q1", "prompt": "What is data leakage in time-series predictive modeling and how do temporal cutoffs prevent it?", "competency": "Data Leakage & Temporal Invariants"},
            {"id": "q2", "prompt": "Why is Precision-Recall AUC preferred over ROC-AUC when evaluating churn models on imbalanced datasets?", "competency": "Imbalanced Classification Metrics"},
            {"id": "q3", "prompt": "How do you choose an optimal probability threshold based on customer acquisition cost vs retention cost?", "competency": "Cost-Benefit Decision Optimization"}
        ],
        "starter_files": {
            "cohort.py": "def generate_cohort_matrix(df):\n    pass\n",
            "pipeline.py": "def build_features(df, cutoff_date):\n    pass\n",
            "model.py": "def train_churn_model(X, y):\n    pass\n"
        },
        "version": 1,
        "test_suite_version": "v1.0.0"
    }
]

def get_all_project_blueprints() -> list[dict[str, Any]]:
    return PROJECT_CATALOG

def get_project_blueprint(slug: str) -> dict[str, Any] | None:
    for p in PROJECT_CATALOG:
        if p["slug"] == slug:
            return p
    return None

def sync_project_templates_to_db(db: Session) -> int:
    count = 0
    for p in PROJECT_CATALOG:
        valid, violations = validate_11_publication_gates(p)
        if not valid:
            raise ValueError(f"Project blueprint '{p.get('slug')}' failed publication gates: {violations}")

        existing = db.query(ProjectTemplate).filter(ProjectTemplate.slug == p["slug"]).first()
        if existing:
            existing.domain_id = p["domain_id"]
            existing.title = p["title"]
            existing.difficulty_level = p["difficulty_level"]
            existing.tier = p["tier"]
            existing.summary = p["summary"]
            existing.problem_statement = p["problem_statement"]
            existing.prerequisites = p["prerequisites"]
            existing.milestones = p["milestones"]
            existing.rubrics = p["rubrics"]
            existing.defense_questions = p["defense_questions"]
            existing.starter_files = p["starter_files"]
            existing.version = p["version"]
            existing.test_suite_version = p["test_suite_version"]
            existing.is_active = True
        else:
            tmpl = ProjectTemplate(
                slug=p["slug"],
                domain_id=p["domain_id"],
                title=p["title"],
                difficulty_level=p["difficulty_level"],
                tier=p["tier"],
                summary=p["summary"],
                problem_statement=p["problem_statement"],
                prerequisites=p["prerequisites"],
                milestones=p["milestones"],
                rubrics=p["rubrics"],
                defense_questions=p["defense_questions"],
                starter_files=p["starter_files"],
                version=p["version"],
                test_suite_version=p["test_suite_version"],
                is_active=True,
            )
            db.add(tmpl)
        count += 1
    db.commit()
    return count
