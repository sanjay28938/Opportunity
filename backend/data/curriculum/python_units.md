# Python Developer Curriculum Units

Master unit breakdown for Python Developer track. Each unit defines core competencies, learning hours, tier classification, and visual requirements.

| code | title | tier | hours | is_project | summary | visuals |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| U01 | Python Syntax, Variables & Dynamic Memory Model | essential | 25.0 | false | Python runtime setup, dynamic typing, variable pointers, object identities, and memory allocations. | variable_reference_memory |
| U02 | Conditional Decisions, Branching Logic & Loop Controls | essential | 25.0 | false | Boolean evaluations, if/elif/else branching, while loops, for range iterations, and loop control statements. | control_flow |
| U03 | Functions, Parameter Scopes & Call Stack Frames | essential | 30.0 | false | Function definitions, positional and keyword arguments, LEGB variable scoping, activation frames, and recursion. | execution_call_stack |
| U04 | Strings, Slicing Windows & Array Memory Architecture | essential | 25.0 | false | String immutability, slice syntax [start:stop:step], index offsets, formatting, and contiguous memory layout. | string_slicing |
| U05 | Collections: Lists, Tuples & Memory Mutation Mechanics | essential | 30.0 | false | List over-allocation, dynamic array resizing, tuple immutability, slicing copies, and shallow vs deep copies. | array_memory_layout |
| U06 | Dictionaries, Hash Functions & Hash Collision Buckets | essential | 35.0 | false | Hash table data structures, hash functions, O(1) key lookups, hash collision handling, and dict iteration. | hashmap_buckets |
| U07 | Object-Oriented Programming & Class Blueprints | essential | 35.0 | false | Classes, objects, __init__ constructors, instance vs class attributes, encapsulation, and methods. | oop_objects |
| U08 | OOP Inheritance, Polymorphism & Encapsulation | essential | 35.0 | false | Single and multiple inheritance, super() resolution order, method overriding, and private attributes. | oop_objects |
| U09 | Python Core Capstone: Robust CLI Application & Defensive Coding | essential | 40.0 | true | Production command-line tool with robust argument parsing, error recovery, file IO, and comprehensive logging. | code_trace |
| U10 | Relational Database Schema Design & SQL DDL | standard | 30.0 | false | Relational database principles, entity relationships, primary/foreign keys, and CREATE TABLE DDL queries. | sql_joins |
| U11 | SQL Queries: Filtering, Aggregations & GROUP BY | standard | 30.0 | false | SQL SELECT statements, WHERE filtering, aggregate functions (COUNT, SUM, AVG), GROUP BY, and HAVING. | sql_joins |
| U12 | SQL Joins: INNER, LEFT, RIGHT & Full Outer Joins | standard | 35.0 | false | Relational set theory, INNER JOIN, LEFT JOIN, RIGHT JOIN, Cartesian products, and join optimization. | sql_joins |
| U13 | Database Transactions, ACID Guarantees & Indexing | standard | 35.0 | false | ACID transaction semantics, commit/rollback, isolation levels, B-tree indexes, and execution plans. | sql_joins |
| U14 | HTTP Protocol, Status Codes & Request/Response Flow | standard | 30.0 | false | HTTP methods (GET, POST, PUT, DELETE), headers, URL parameters, status code ranges, and JSON payloads. | http_request_response |
| U15 | REST API Development with FastAPI & Uvicorn | standard | 35.0 | false | FastAPI route decorators, query/path parameters, dependency injection, and automatic OpenAPI Swagger docs. | http_request_response |
| U16 | SQLAlchemy ORM 2.0 & Pydantic Data Validation | standard | 35.0 | false | Declarative ORM models, session lifecycle, relationship mappings, and Pydantic v2 data serialization. | http_request_response |
| U17 | Authentication, Password Hashing & JWT Security | standard | 35.0 | false | User registration flows, bcrypt password hashing, JWT token signing/verification, and route protection. | http_request_response |
| U18 | Web Fundamentals, HTML5 & DOM Tree Architecture | standard | 30.0 | false | Web client architecture, HTML5 structure, DOM tree representation, and RESTful data binding. | dom_tree |
| U19 | Python Backend Integration Capstone: Authenticated Enterprise API | standard | 45.0 | true | Production-grade REST API backend with user authentication, SQLAlchemy database persistence, and Pydantic schemas. | http_request_response |
| U20 | Asynchronous Programming, Event Loop & AsyncIO | deep | 35.0 | false | AsyncIO event loop mechanics, coroutines, async/await syntax, Task scheduling, and non-blocking I/O. | event_loop |
| U21 | Concurrency, Multithreading & Thread Synchronization | deep | 35.0 | false | Thread creation, Global Interpreter Lock (GIL), race conditions, mutex locks, and thread-safe queues. | thread_timeline |
| U22 | Automated Unit Testing & Mocking with Pytest | deep | 30.0 | false | Pytest test discovery, assertions, test fixtures, monkeypatching, mock objects, and coverage reporting. | code_trace |
| U23 | Process Memory Management, Profiling & Garbage Collection | deep | 35.0 | false | Reference counting, generational garbage collection, memory profiling, and memory leak diagnosis. | variable_reference_memory |
| U24 | Caching with Redis & Asynchronous Task Queues with Celery | deep | 35.0 | false | Cache-Aside pattern, Redis key-value storage, Celery background workers, and asynchronous job queues. | thread_timeline |
| U25 | Containerization with Docker & Microservices Architecture | deep | 40.0 | false | Docker container packaging, multi-stage builds, environment isolation, and multi-service Docker Compose. | http_request_response |
| U26 | Distributed Systems Capstone Deployment & Cloud Infrastructure | deep | 50.0 | true | Scalable production service with containerized microservices, Redis caching, Celery workers, and CI/CD automation. | code_trace |
