# Java Developer Curriculum Units

Master unit breakdown for Java Developer track. Each unit defines core competencies, learning hours, tier classification, and visual requirements.

| code | title | tier | hours | is_project | summary | visuals |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| U01 | Java Syntax, JVM Architecture & Bytecode Execution | essential | 25.0 | false | JVM, JRE, JDK internals, bytecode compilation, classloaders, and runtime data areas. | variable_reference_memory |
| U02 | Primitive Types, Operators & Stack/Heap Memory Layout | essential | 25.0 | false | Primitive vs reference types, variable scopes, stack allocation, and heap references. | variable_reference_memory |
| U03 | Control Flow, Branching & Loop Iteration Patterns | essential | 25.0 | false | if/else logic, switch statements, while loops, for-each iteration, and branch control. | control_flow |
| U04 | Methods, Parameter Passing & Stack Frame Lifecycles | essential | 30.0 | false | Pass-by-value semantics, method overloading, return values, call stack frames, and recursion. | execution_call_stack |
| U05 | Arrays, Strings & Immutability Mechanics | essential | 30.0 | false | Multidimensional arrays, String pool, StringBuilder, memory efficiency, and immutability. | array_memory_layout |
| U06 | Object-Oriented Principles: Classes, Constructors & Encapsulation | essential | 35.0 | false | Class definitions, new keyword, this reference, constructors, access modifiers, and getters/setters. | oop_objects |
| U07 | OOP Inheritance, Polymorphism & Interface Contracts | essential | 35.0 | false | Class inheritance, super keyword, method overriding, abstract classes, and multiple interface implementation. | oop_objects |
| U08 | Exception Handling, Stack Traces & Resource Management | essential | 30.0 | false | Checked vs unchecked exceptions, try-catch-finally, try-with-resources, and custom exceptions. | exception_flow |
| U09 | Core Java Capstone: Console Management System & OOP Design | essential | 40.0 | true | Production command-line enterprise management system applying OOP principles and resource safety. | code_trace |
| U10 | Java Generics & Type Erasure Mechanics | standard | 30.0 | false | Generic classes, interfaces, methods, bounded wildcards, and compiler type erasure. | type_checker |
| U11 | Collections Framework: Lists, Sets & Queues | standard | 35.0 | false | ArrayList, LinkedList, HashSet, TreeSet, PriorityQueue, and iterator navigation. | array_memory_layout |
| U12 | HashMaps, Hash Codes & Bucket Collisions | standard | 35.0 | false | HashMap internals, hashCode(), equals() contracts, bucket arrays, and red-black tree conversion. | hashmap_buckets |
| U13 | Relational Schema Design & SQL Queries | standard | 30.0 | false | Relational entities, normal forms, primary/foreign keys, and standard SELECT DDL queries. | sql_joins |
| U14 | SQL Joins, Aggregations & Database Indexing | standard | 35.0 | false | Multi-table joins, aggregate functions, GROUP BY, and B-Tree database indexing plans. | sql_joins |
| U15 | Java Database Connectivity (JDBC) & Connection Pools | standard | 35.0 | false | JDBC driver architecture, PreparedStatements, HikariCP connection pooling, and SQL injection prevention. | sql_joins |
| U16 | Spring Boot Framework Foundations & Inversion of Control | standard | 35.0 | false | Dependency Injection, IoC container, Spring Beans lifecycle, and application.properties configuration. | http_request_response |
| U17 | Building RESTful APIs with Spring MVC & DTOs | standard | 35.0 | false | @RestController, request mapping, HTTP status codes, validation annotations, and DTO patterns. | http_request_response |
| U18 | Spring Data JPA, Hibernate & Relational Mappings | standard | 40.0 | false | Entity mappings, repository interfaces, JPQL queries, lazy loading, and transactional management. | orm_mapping |
| U19 | Enterprise Java Backend Capstone: Spring Boot REST Microservice | standard | 45.0 | true | Full enterprise REST service with Spring Boot, Spring Data JPA, validation, and relational PostgreSQL. | http_request_response |
| U20 | Concurrency, Thread Lifecycle & Synchronization | deep | 35.0 | false | Thread creation, Runnable, synchronized blocks, volatile keyword, race conditions, and deadlocks. | thread_timeline |
| U21 | Java Virtual Threads (Project Loom) & High-Throughput I/O | deep | 35.0 | false | Virtual threads, carrier thread pinning, structured concurrency, and non-blocking enterprise I/O. | thread_timeline |
| U22 | Unit Testing with JUnit 5, Mockito & AssertJ | deep | 30.0 | false | Unit testing, test annotations, mock beans with Mockito, verify assertions, and integration testing. | code_trace |
| U23 | JVM Garbage Collection, Memory Tuning & Profiling | deep | 35.0 | false | GC algorithms (G1, ZGC), heap generation tuning, memory profiling with JConsole, and heap dumps. | variable_reference_memory |
| U24 | Spring Security, JWT & Role-Based Access Control | deep | 35.0 | false | Spring Security filter chain, password hashing, JWT stateless authentication, and method security. | auth_flow |
| U25 | Microservices with Spring Cloud, Docker & Kafka | deep | 40.0 | false | Service discovery with Eureka, API Gateway, Docker containerization, and Kafka event streaming. | pub_sub_queue |
| U26 | Cloud Enterprise Capstone: Containerized Distributed Microservices | deep | 50.0 | true | Distributed enterprise system with Spring Boot microservices, Docker Compose, Kafka messaging, and CI/CD. | microservices_mesh |
