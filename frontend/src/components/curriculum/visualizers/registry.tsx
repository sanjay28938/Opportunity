"use client";

import React from "react";
// Pack A
import VariableReferenceMemoryVisualizer from "./packA/VariableReferenceMemoryVisualizer";
import ExecutionCallStackVisualizer from "./packA/ExecutionCallStackVisualizer";
import LoopExecutionFlowVisualizer from "./packA/LoopExecutionFlowVisualizer";
import ArrayMemoryLayoutVisualizer from "./packA/ArrayMemoryLayoutVisualizer";
import FunctionCallLifecycleVisualizer from "./packA/FunctionCallLifecycleVisualizer";
import CodeTraceVisualizer from "./packA/CodeTraceVisualizer";
import ControlFlowVisualizer from "./packA/ControlFlowVisualizer";
import StringSlicingVisualizer from "./packA/StringSlicingVisualizer";

// Pack B
import OOPObjectsVisualizer from "./packB/OOPObjectsVisualizer";
import JVMMemoryVisualizer from "./packB/JVMMemoryVisualizer";
import ExceptionFlowVisualizer from "./packB/ExceptionFlowVisualizer";
import HashMapBucketsVisualizer from "./packB/HashMapBucketsVisualizer";
import ThreadTimelineVisualizer from "./packB/ThreadTimelineVisualizer";

// Pack C
import DOMTreeVisualizer from "./packC/DOMTreeVisualizer";
import HTTPRequestResponseVisualizer from "./packC/HTTPRequestResponseVisualizer";
import EventLoopVisualizer from "./packC/EventLoopVisualizer";
import SQLJoinsVisualizer from "./packC/SQLJoinsVisualizer";
import CSSBoxModelVisualizer from "./packC/CSSBoxModelVisualizer";
import ReactFiberTreeVisualizer from "./packC/ReactFiberTreeVisualizer";
import MiddlewarePipelineVisualizer from "./packC/MiddlewarePipelineVisualizer";
import DatabaseBTreeVisualizer from "./packC/DatabaseBTreeVisualizer";
import JWTAuthFlowVisualizer from "./packC/JWTAuthFlowVisualizer";
import DockerContainerEngineVisualizer from "./packC/DockerContainerEngineVisualizer";
import CICDPipelineVisualizer from "./packC/CICDPipelineVisualizer";
import FlexboxGridLayoutVisualizer from "./packC/FlexboxGridLayoutVisualizer";
import LayeredArchitectureVisualizer from "./packC/LayeredArchitectureVisualizer";
import LexicalScopeClosureVisualizer from "./packC/LexicalScopeClosureVisualizer";

// Pack D: Data Analyst
import ExcelGridVisualizer from "./packD/ExcelGridVisualizer";
import TableOperationsVisualizer from "./packD/TableOperationsVisualizer";
import SQLStepperVisualizer from "./packD/SQLStepperVisualizer";
import StatisticalDistributionsVisualizer from "./packD/StatisticalDistributionsVisualizer";

export interface VisualizerMeta {
  title: string;
  description: string;
  kind: "3d" | "animation2d" | "trace" | "table" | "playground";
  component: React.ComponentType<{
    params?: Record<string, any>;
    activeStep?: number;
    reducedMotion?: boolean;
    onParamChange?: (k: string, v: any) => void;
  }>;
  defaultParams: Record<string, any>;
  defaultSteps?: { caption: string; op?: string; value?: any }[];
}

export const CLIENT_VISUALIZER_REGISTRY: Record<string, VisualizerMeta> = {
  // --- PACK A CORE ---
  variable_reference_memory: {
    title: "Stack vs Heap Variable References",
    description: "Stack memory variables, heap allocations, pointer arrows, and garbage collection.",
    kind: "3d",
    component: VariableReferenceMemoryVisualizer,
    defaultParams: { show_addresses: true, gc_preview: true },
    defaultSteps: [
      { caption: "Step 1: Declare local pointer variables (scores, user_name) on the active stack frame." },
      { caption: "Step 2: Allocate contiguous heap block at 0x10A4 and assign reference pointer." },
      { caption: "Step 3: Variable aliasing: alias_scores points to identical heap address (refCount = 2)." },
      { caption: "Step 4: Orphan object identified (refCount = 0); Garbage Collector reclaims memory." },
    ],
  },
  memory_model: {
    title: "Stack vs Heap Variable References",
    description: "Stack memory variables, heap allocations, pointer arrows, and garbage collection.",
    kind: "3d",
    component: VariableReferenceMemoryVisualizer,
    defaultParams: { show_addresses: true, gc_preview: true },
    defaultSteps: [
      { caption: "Step 1: Declare local pointer variables (scores, user_name) on the active stack frame." },
      { caption: "Step 2: Allocate contiguous heap block at 0x10A4 and assign reference pointer." },
      { caption: "Step 3: Variable aliasing: alias_scores points to identical heap address (refCount = 2)." },
      { caption: "Step 4: Orphan object identified (refCount = 0); Garbage Collector reclaims memory." },
    ],
  },

  execution_call_stack: {
    title: "Call Stack Activation & Frame Lifecycle",
    description: "Function frames, arguments, local variables, return pointers, and recursion overflow.",
    kind: "3d",
    component: ExecutionCallStackVisualizer,
    defaultParams: { max_depth: 6 },
    defaultSteps: [
      { caption: "Step 1: Initialize global module scope <module> on bottom frame of the call stack." },
      { caption: "Step 2: Function invocation pushes calculate_total() activation frame with local scope." },
      { caption: "Step 3: Nested call pushes compute_tax() frame onto top of stack." },
      { caption: "Step 4: Top frame resolves return value (8.0) and pops off the call stack." },
    ],
  },
  call_stack: {
    title: "Call Stack Activation & Frame Lifecycle",
    description: "Function frames, arguments, local variables, return pointers, and recursion overflow.",
    kind: "3d",
    component: ExecutionCallStackVisualizer,
    defaultParams: { max_depth: 6 },
    defaultSteps: [
      { caption: "Step 1: Initialize global module scope <module> on bottom frame of the call stack." },
      { caption: "Step 2: Function invocation pushes calculate_total() activation frame with local scope." },
      { caption: "Step 3: Nested call pushes compute_tax() frame onto top of stack." },
      { caption: "Step 4: Top frame resolves return value (8.0) and pops off the call stack." },
    ],
  },

  loop_execution_flow: {
    title: "Loop Iteration & Accumulator Pipeline",
    description: "Loop counter, condition evaluation, body execution, and accumulator state.",
    kind: "3d",
    component: LoopExecutionFlowVisualizer,
    defaultParams: { iterations: 4 },
    defaultSteps: [
      { caption: "Step 1: Loop counter i = 0 initialized; condition i < 4 evaluates to true." },
      { caption: "Step 2: Body executes: accumulator total updates with current iteration value." },
      { caption: "Step 3: Counter increments i++; boundary guard re-checked." },
      { caption: "Step 4: Loop condition evaluates to false; execution jumps past loop block." },
    ],
  },
  loop_iteration: {
    title: "Loop Iteration & Accumulator Pipeline",
    description: "Loop counter, condition evaluation, body execution, and accumulator state.",
    kind: "3d",
    component: LoopExecutionFlowVisualizer,
    defaultParams: { iterations: 4 },
    defaultSteps: [
      { caption: "Step 1: Loop counter i = 0 initialized; condition i < 4 evaluates to true." },
      { caption: "Step 2: Body executes: accumulator total updates with current iteration value." },
      { caption: "Step 3: Counter increments i++; boundary guard re-checked." },
      { caption: "Step 4: Loop condition evaluates to false; execution jumps past loop block." },
    ],
  },

  array_memory_layout: {
    title: "Contiguous Array Memory Layout & Offsets",
    description: "Base address arithmetic, element byte offsets, and dynamic array reallocation.",
    kind: "3d",
    component: ArrayMemoryLayoutVisualizer,
    defaultParams: { element_size_bytes: 4, base_address: "0x1000" },
    defaultSteps: [
      { caption: "Step 1: Contiguous memory chunk allocated starting at base address 0x1000." },
      { caption: "Step 2: Element offset calculated: address = base + (index * 4 bytes)." },
      { caption: "Step 3: CPU hardware reads memory in O(1) time utilizing cache lines." },
      { caption: "Step 4: Dynamic array doubles capacity when reallocation threshold is reached." },
    ],
  },
  array: {
    title: "Contiguous Array Memory Layout & Offsets",
    description: "Base address arithmetic, element byte offsets, and dynamic array reallocation.",
    kind: "3d",
    component: ArrayMemoryLayoutVisualizer,
    defaultParams: { element_size_bytes: 4, base_address: "0x1000" },
    defaultSteps: [
      { caption: "Step 1: Contiguous memory chunk allocated starting at base address 0x1000." },
      { caption: "Step 2: Element offset calculated: address = base + (index * 4 bytes)." },
      { caption: "Step 3: CPU hardware reads memory in O(1) time utilizing cache lines." },
      { caption: "Step 4: Dynamic array doubles capacity when reallocation threshold is reached." },
    ],
  },

  function_call_lifecycle: {
    title: "Function Scope & Parameter Passing",
    description: "Pass-by-value vs pass-by-object-sharing, local scope binding, and return values.",
    kind: "3d",
    component: FunctionCallLifecycleVisualizer,
    defaultParams: { pass_by: "reference" },
    defaultSteps: [
      { caption: "Step 1: Arguments passed by reference into function parameter bindings." },
      { caption: "Step 2: Local execution environment created, isolating mutations from global scope." },
      { caption: "Step 3: Function body executes operations and prepares return payload." },
      { caption: "Step 4: Return value transferred to caller and local frame popped." },
    ],
  },

  // Week 1 Visualizers
  code_trace: {
    title: "Line-by-Line Code Execution Trace",
    description: "Code line execution pointer with variable watch and terminal console output.",
    kind: "trace",
    component: CodeTraceVisualizer,
    defaultParams: { language: "python" },
  },
  control_flow: {
    title: "Conditional Branching Flowchart",
    description: "Evaluates if/elif/else conditions and highlights active branch execution path.",
    kind: "3d",
    component: ControlFlowVisualizer,
    defaultParams: {},
  },
  string_slicing: {
    title: "String Slicing & Negative Index Window",
    description: "Positive and negative indices with sliding window [start:stop:step] selector.",
    kind: "3d",
    component: StringSlicingVisualizer,
    defaultParams: {},
  },

  // --- PACK B: Java Extras ---
  oop_objects: {
    title: "OOP Blueprint to Heap Instantiated Objects",
    description: "Class blueprint to instantiated objects, inheritance trees, and dynamic polymorphism.",
    kind: "3d",
    component: OOPObjectsVisualizer,
    defaultParams: { class_name: "Dog", parent_class: "Animal", polymorphic: true },
  },
  jvm_memory: {
    title: "JVM Memory Architecture & GC Sweeps",
    description: "JVM Eden, Survivor spaces (S0/S1), Tenured Old Gen, Metaspace, and GC sweeps.",
    kind: "3d",
    component: JVMMemoryVisualizer,
    defaultParams: { eden_capacity_mb: 100, tenure_threshold: 3 },
  },
  exception_flow: {
    title: "Java Exception Control Routing (Try/Catch/Finally)",
    description: "Try, catch, finally path routing under normal vs thrown exception execution.",
    kind: "3d",
    component: ExceptionFlowVisualizer,
    defaultParams: { exception_type: "ArithmeticException", handled: true },
  },
  hashmap_buckets: {
    title: "HashMap Buckets, Hash Index & Treeification",
    description: "Hash function index hashing, bucket collision lists, and treeification.",
    kind: "3d",
    component: HashMapBucketsVisualizer,
    defaultParams: { capacity: 8, treeify_threshold: 8 },
  },
  thread_timeline: {
    title: "Multi-Thread Timeline & Concurrency Locks",
    description: "Multi-thread interleaving, race conditions, locks, and synchronization.",
    kind: "animation2d",
    component: ThreadTimelineVisualizer,
    defaultParams: { thread_count: 2, synchronized: true },
  },

  // --- PACK C: Web & Data ---
  dom_tree: {
    title: "Document Object Model (DOM) Tree Hierarchy",
    description: "Live DOM hierarchy reacting to DOM mutations, querySelector, and event bubbling.",
    kind: "3d",
    component: DOMTreeVisualizer,
    defaultParams: { initial_nodes: 6, allow_mutation: true },
    defaultSteps: [
      { caption: "Step 1: document.querySelector('#submit-btn') queries the DOM tree and highlights the matching button element." },
      { caption: "Step 2: document.querySelectorAll('.item-list') scans child nodes and retrieves all matching <li> elements." },
      { caption: "Step 3: ul.appendChild(document.createElement('li')) mutates the live DOM tree by injecting a new dynamic node." },
      { caption: "Step 4: Event Bubbling: Clicking <button> dispatches an event that bubbles upward: <button> → <main> → <body> → <html> → document." },
    ],
  },
  http_request_response: {
    title: "HTTP Request/Response Packet Lifecycle",
    description: "Client browser to API gateway to application server packet flow and HTTP status codes.",
    kind: "3d",
    component: HTTPRequestResponseVisualizer,
    defaultParams: { method: "GET", endpoint: "/api/users", status_code: 200 },
    defaultSteps: [
      { caption: "Step 1: Client initiates TCP 3-way handshake (SYN → SYN-ACK → ACK) & negotiates encrypted TLS 1.3 session." },
      { caption: "Step 2: Browser serializes HTTP request headers & payload and transmits packet over network bridge." },
      { caption: "Step 3: API Gateway authenticates request headers, dispatches route controller, and queries database." },
      { caption: "Step 4: Server streams HTTP 200 OK response with JSON payload. Client browser receives, parses, and renders data." },
    ],
  },
  http_request_flow: {
    title: "HTTP Request/Response Packet Lifecycle",
    description: "Client browser to API gateway to application server packet flow and HTTP status codes.",
    kind: "3d",
    component: HTTPRequestResponseVisualizer,
    defaultParams: { method: "GET", endpoint: "/api/users", status_code: 200 },
    defaultSteps: [
      { caption: "Step 1: Client initiates TCP 3-way handshake (SYN → SYN-ACK → ACK) & negotiates encrypted TLS 1.3 session." },
      { caption: "Step 2: Browser serializes HTTP request headers & payload and transmits packet over network bridge." },
      { caption: "Step 3: API Gateway authenticates request headers, dispatches route controller, and queries database." },
      { caption: "Step 4: Server streams HTTP 200 OK response with JSON payload. Client browser receives, parses, and renders data." },
    ],
  },
  event_loop: {
    title: "JavaScript Runtime Event Loop & Queues",
    description: "JavaScript call stack, Web APIs, task queue, and microtask queue scheduler.",
    kind: "animation2d",
    component: EventLoopVisualizer,
    defaultParams: { microtasks: 2, macrotasks: 2 },
    defaultSteps: [
      { caption: "Step 1: Main thread executes synchronous script sequentially on the Call Stack." },
      { caption: "Step 2: Async I/O and setTimeout operations offloaded to background Web APIs." },
      { caption: "Step 3: Call stack clears; Event Loop immediately drains all pending Microtasks (Promise handlers)." },
      { caption: "Step 4: Event loop dequeues Macrotask callback and pushes frame onto Call Stack for execution." },
    ],
  },
  sql_joins: {
    title: "SQL Joins (INNER, LEFT, RIGHT, FULL) & Venn Sets",
    description: "Relational database tables, primary/foreign keys, and join intersection Venn planes.",
    kind: "3d",
    component: SQLJoinsVisualizer,
    defaultParams: { join_type: "INNER", show_venn: true },
    defaultSteps: [
      { caption: "Step 1: INNER JOIN evaluates ON a.dept_id = b.dept_id, returning only rows with matching keys in both tables." },
      { caption: "Step 2: LEFT JOIN preserves all rows from left table (Employees), filling unmatched department attributes with NULL." },
      { caption: "Step 3: RIGHT JOIN preserves all rows from right table (Departments), filling unmatched employee attributes with NULL." },
      { caption: "Step 4: FULL OUTER JOIN produces the complete Cartesian union, retaining all unmatched rows with NULL padding." },
    ],
  },
  db_relations: {
    title: "SQL Joins (INNER, LEFT, RIGHT, FULL) & Venn Sets",
    description: "Relational database tables, primary/foreign keys, and join intersection Venn planes.",
    kind: "3d",
    component: SQLJoinsVisualizer,
    defaultParams: { join_type: "INNER", show_venn: true },
    defaultSteps: [
      { caption: "Step 1: INNER JOIN evaluates ON a.dept_id = b.dept_id, returning only rows with matching keys in both tables." },
      { caption: "Step 2: LEFT JOIN preserves all rows from left table (Employees), filling unmatched department attributes with NULL." },
      { caption: "Step 3: RIGHT JOIN preserves all rows from right table (Departments), filling unmatched employee attributes with NULL." },
      { caption: "Step 4: FULL OUTER JOIN produces the complete Cartesian union, retaining all unmatched rows with NULL padding." },
    ],
  },
  css_box_model: {
    title: "CSS Box Model & Box-Sizing Explorer",
    description: "Exploded 3D layers of Margin, Border, Padding, and Content with content-box vs border-box.",
    kind: "3d",
    component: CSSBoxModelVisualizer,
    defaultParams: { margin: 20, border: 4, padding: 16, width: 200, height: 120, box_sizing: "content-box" },
    defaultSteps: [
      { caption: "Step 1: Content Box — Inner dimension where text, images, and child components are rendered." },
      { caption: "Step 2: Padding Layer — Internal spacing clearing an area around the content inside the border." },
      { caption: "Step 3: Border Layer — Visible boundary stroke enclosing padding and content area." },
      { caption: "Step 4: Margin Layer & 3D Isometric View — Outer transparent margin clearing spacing between sibling elements." },
    ],
  },
  box_model_3d: {
    title: "CSS Box Model & Box-Sizing Explorer",
    description: "Exploded 3D layers of Margin, Border, Padding, and Content with content-box vs border-box.",
    kind: "3d",
    component: CSSBoxModelVisualizer,
    defaultParams: { margin: 20, border: 4, padding: 16, width: 200, height: 120, box_sizing: "content-box" },
    defaultSteps: [
      { caption: "Step 1: Content Box — Inner dimension where text, images, and child components are rendered." },
      { caption: "Step 2: Padding Layer — Internal spacing clearing an area around the content inside the border." },
      { caption: "Step 3: Border Layer — Visible boundary stroke enclosing padding and content area." },
      { caption: "Step 4: Margin Layer & 3D Isometric View — Outer transparent margin clearing spacing between sibling elements." },
    ],
  },

  // --- PACK C NEW ARCHITECTURAL VISUALIZERS ---
  lexical_scope_closure: {
    title: "Lexical Scope & Closures Deep Dive",
    description: "Interactive mental model, stack vs heap context retention, and V8 bytecode disassembly.",
    kind: "animation2d",
    component: LexicalScopeClosureVisualizer,
    defaultParams: { mode: "beginner" },
    defaultSteps: [
      { caption: "Step 1: Outer function executes and declares local variables." },
      { caption: "Step 2: Inner function is created, closing over outer lexical scope." },
      { caption: "Step 3: Outer function returns and its stack frame is popped." },
      { caption: "Step 4: Inner function invoked later preserves closed-over variables on the managed heap." },
    ],
  },
  closure_scope: {
    title: "Lexical Scope & Closures Deep Dive",
    description: "Interactive mental model, stack vs heap context retention, and V8 bytecode disassembly.",
    kind: "animation2d",
    component: LexicalScopeClosureVisualizer,
    defaultParams: { mode: "beginner" },
  },
  javascript_closures: {
    title: "Lexical Scope & Closures Deep Dive",
    description: "Interactive mental model, stack vs heap context retention, and V8 bytecode disassembly.",
    kind: "animation2d",
    component: LexicalScopeClosureVisualizer,
    defaultParams: { mode: "beginner" },
  },

  react_fiber_tree: {
    title: "React Fiber Architecture & Reactive State Diffing",
    description: "3D Component Hierarchy, Fiber Nodes, Virtual DOM Diffing, and Real DOM Commit.",
    kind: "3d",
    component: ReactFiberTreeVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: Component Initialization — Fiber tree constructed in memory on initial mount." },
      { caption: "Step 2: Reactive State Mutation — User action dispatches useState state update." },
      { caption: "Step 3: Virtual DOM Reconciliation — React diffs old and new fiber trees." },
      { caption: "Step 4: Real DOM Commit — Targeted browser DOM patch executed synchronously." },
    ],
  },
  react_virtual_dom: {
    title: "React Fiber Architecture & Reactive State Diffing",
    description: "3D Component Hierarchy, Fiber Nodes, Virtual DOM Diffing, and Real DOM Commit.",
    kind: "3d",
    component: ReactFiberTreeVisualizer,
    defaultParams: {},
  },
  react_components: {
    title: "React Fiber Architecture & Reactive State Diffing",
    description: "3D Component Hierarchy, Fiber Nodes, Virtual DOM Diffing, and Real DOM Commit.",
    kind: "3d",
    component: ReactFiberTreeVisualizer,
    defaultParams: {},
  },

  middleware_pipeline: {
    title: "Express.js Middleware Pipeline & Request Flow",
    description: "Inbound request pipeline: CORS, Body Parser, Auth Guard, Controller Handler, and next().",
    kind: "3d",
    component: MiddlewarePipelineVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: Socket Ingress & CORS — Preflight check & security headers verified." },
      { caption: "Step 2: Body Parser — TCP byte stream buffered and parsed into req.body." },
      { caption: "Step 3: Auth Guard — JWT signature validated and req.user attached." },
      { caption: "Step 4: Route Controller — Business logic executed and response prepared." },
      { caption: "Step 5: Response Egress — HTTP 200 OK serialized and socket flushed." },
    ],
  },
  express_middleware: {
    title: "Express.js Middleware Pipeline & Request Flow",
    description: "Inbound request pipeline: CORS, Body Parser, Auth Guard, Controller Handler, and next().",
    kind: "3d",
    component: MiddlewarePipelineVisualizer,
    defaultParams: {},
  },

  database_b_tree: {
    title: "PostgreSQL B-Tree Index vs Sequential Table Scan",
    description: "Multi-level B-Tree root, branch, and leaf page seeks vs O(N) sequential table scans.",
    kind: "3d",
    component: DatabaseBTreeVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: Root Page Inspection — Query planner reads Level 0 key boundaries [200, 600]." },
      { caption: "Step 2: Branch Page Traversal — Binary navigation selects Branch Page #103." },
      { caption: "Step 3: Leaf Pointer Resolution — Leaf Page #420 extracts tuple ID (Block 42, Offset 8)." },
      { caption: "Step 4: Heap Tuple Retrieval — Table record loaded in 0.038ms without full table scan." },
    ],
  },
  database_indexing: {
    title: "PostgreSQL B-Tree Index vs Sequential Table Scan",
    description: "Multi-level B-Tree root, branch, and leaf page seeks vs O(N) sequential table scans.",
    kind: "3d",
    component: DatabaseBTreeVisualizer,
    defaultParams: {},
  },

  jwt_auth_flow: {
    title: "JWT Token Architecture & Stateless Authentication",
    description: "Header, Payload, and HMAC Signature token structure with 3-actor verification flow.",
    kind: "3d",
    component: JWTAuthFlowVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: Client Login — Inbound credentials validated by Auth Gateway." },
      { caption: "Step 2: Token Issuance — Cryptographic signature generated via HMAC-SHA256." },
      { caption: "Step 3: Bearer Authorization — Client includes token in Authorization header." },
      { caption: "Step 4: Stateless Verification — Microservice validates signature in O(1) time." },
    ],
  },
  auth_token_lifecycle: {
    title: "JWT Token Architecture & Stateless Authentication",
    description: "Header, Payload, and HMAC Signature token structure with 3-actor verification flow.",
    kind: "3d",
    component: JWTAuthFlowVisualizer,
    defaultParams: {},
  },

  docker_container_engine: {
    title: "Docker Container Architecture & OS Kernel Isolation",
    description: "Host hardware, Linux kernel namespaces, cgroups resource quotas, and isolated containers.",
    kind: "3d",
    component: DockerContainerEngineVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: Namespace Isolation — Kernel initializes isolated pid, net, and mnt trees." },
      { caption: "Step 2: Cgroups Resource Quotas — Hard limits enforced for container CPU and memory." },
      { caption: "Step 3: Layered Image Mount — Container mounts read-only image layers and writable copy." },
      { caption: "Step 4: Port Bridge Translation — Host port 80/443 mapped to container listening sockets." },
    ],
  },
  docker_containers: {
    title: "Docker Container Architecture & OS Kernel Isolation",
    description: "Host hardware, Linux kernel namespaces, cgroups resource quotas, and isolated containers.",
    kind: "3d",
    component: DockerContainerEngineVisualizer,
    defaultParams: {},
  },

  cicd_pipeline: {
    title: "CI/CD Deployment Pipeline & GitHub Actions Automation",
    description: "Automated git push, linting, test suites, container packaging, and zero-downtime deployment.",
    kind: "3d",
    component: CICDPipelineVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: Commit Trigger — GitHub Actions webhook triggers cloud runner VM." },
      { caption: "Step 2: Static Analysis — TypeScript and ESLint verify zero type discrepancies." },
      { caption: "Step 3: Automated Testing — 166 pytest and Jest test suites execute in isolation." },
      { caption: "Step 4: Docker Container Packaging — Multi-stage production image built and pushed." },
      { caption: "Step 5: Zero-Downtime Rollout — Health probes verified before shifting live user traffic." },
    ],
  },
  github_actions: {
    title: "CI/CD Deployment Pipeline & GitHub Actions Automation",
    description: "Automated git push, linting, test suites, container packaging, and zero-downtime deployment.",
    kind: "3d",
    component: CICDPipelineVisualizer,
    defaultParams: {},
  },

  flexbox_grid_layout: {
    title: "CSS Flexbox & CSS Grid Interactive Layout Studio",
    description: "Multi-axis alignment, flex-direction, justify-content, align-items, and CSS grid tracks.",
    kind: "3d",
    component: FlexboxGridLayoutVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: Main Axis Row — Items distribute horizontally along the main flex axis." },
      { caption: "Step 2: Justify Content Space-Between — Free space distributed evenly between child cards." },
      { caption: "Step 3: Cross Axis Column Switch — Flex direction shifts to vertical column flow." },
      { caption: "Step 4: Responsive Wrap — Items gracefully wrap to subsequent rows upon viewport constraint." },
    ],
  },
  flexbox_grid: {
    title: "CSS Flexbox & CSS Grid Interactive Layout Studio",
    description: "Multi-axis alignment, flex-direction, justify-content, align-items, and CSS grid tracks.",
    kind: "3d",
    component: FlexboxGridLayoutVisualizer,
    defaultParams: {},
  },

  layered_architecture: {
    title: "Clean Layered Architecture & Separation of Concerns",
    description: "Router → Controller (Zod) → Service (Domain Logic) → Repository → PostgreSQL Database.",
    kind: "3d",
    component: LayeredArchitectureVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: Router Ingress — Express router matches HTTP route and extracts parameters." },
      { caption: "Step 2: Controller DTO Validation — Zod schema validates input invariants before business logic." },
      { caption: "Step 3: Domain Service Execution — Authoritative business rules executed independently of DB." },
      { caption: "Step 4: Repository Data Access — Query constructed and executed within ACID transaction." },
      { caption: "Step 5: Response Serialization — Validated domain output mapped to clean response DTO." },
    ],
  },
  clean_architecture: {
    title: "Clean Layered Architecture & Separation of Concerns",
    description: "Router → Controller (Zod) → Service (Domain Logic) → Repository → PostgreSQL Database.",
    kind: "3d",
    component: LayeredArchitectureVisualizer,
    defaultParams: {},
  },

  // --- PACK D: DATA ANALYST VISUALIZERS ---
  excel_grid: {
    title: "Excel & Spreadsheet Dynamic Formula Matrix",
    description: "Spreadsheet grid, formula dependencies, VLOOKUP, XLOOKUP, SUMIFS, and cell precedent evaluation.",
    kind: "3d",
    component: ExcelGridVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: VLOOKUP Evaluation — Scans lookup vector and extracts column value by static index offset." },
      { caption: "Step 2: Modern XLOOKUP — Direct return-vector retrieval without index offsets or left-to-right limits." },
      { caption: "Step 3: SUMIFS Multi-Condition Aggregator — Evaluates criteria filters and sums matching cells." },
      { caption: "Step 4: Logical IF Decision Tree — Tests boolean predicate and resolves True/False branches." },
    ],
  },
  spreadsheet_formulas: {
    title: "Excel & Spreadsheet Dynamic Formula Matrix",
    description: "Spreadsheet grid, formula dependencies, VLOOKUP, XLOOKUP, SUMIFS, and cell precedent evaluation.",
    kind: "3d",
    component: ExcelGridVisualizer,
    defaultParams: {},
  },

  table_ops: {
    title: "Pandas DataFrame Matrix & Vectorized Operations",
    description: "Tabular DataFrame memory layout, Boolean bitmask filtering, GroupBy aggregations, and vectorized math.",
    kind: "3d",
    component: TableOperationsVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: DataFrame Ingestion — Contiguous PyArray columnar memory structure loaded into RAM." },
      { caption: "Step 2: Boolean Bitmask Filtering — Applies element-wise condition in O(N) time with zero Python loops." },
      { caption: "Step 3: GroupBy Partitioning — Hash-partitions rows into categorical buckets and executes aggregations." },
      { caption: "Step 4: Column Sorting & Windowing — Timsort algorithm orders rows with O(N log N) time complexity." },
      { caption: "Step 5: Vectorized Column Math — SIMD instructions execute column-wise division in compiled C." },
    ],
  },
  dataframe_operations: {
    title: "Pandas DataFrame Matrix & Vectorized Operations",
    description: "Tabular DataFrame memory layout, Boolean bitmask filtering, GroupBy aggregations, and vectorized math.",
    kind: "3d",
    component: TableOperationsVisualizer,
    defaultParams: {},
  },
  data_cleaning_pipeline: {
    title: "Pandas DataFrame Matrix & Vectorized Operations",
    description: "Tabular DataFrame memory layout, Boolean bitmask filtering, GroupBy aggregations, and vectorized math.",
    kind: "3d",
    component: TableOperationsVisualizer,
    defaultParams: {},
  },

  sql_stepper: {
    title: "SQL Logical Query Execution Order Stepper",
    description: "RDBMS pipeline: FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY/LIMIT.",
    kind: "3d",
    component: SQLStepperVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: FROM & JOIN — Identifies candidate tables and builds intermediate Cartesian join buffer." },
      { caption: "Step 2: WHERE Filter — Discards non-matching raw rows before any grouping or aggregation begins." },
      { caption: "Step 3: GROUP BY — Collapses raw records into distinct categorical buckets for summary metrics." },
      { caption: "Step 4: HAVING Filter — Applies conditional boundaries against computed aggregate metrics." },
      { caption: "Step 5: SELECT Projection — Computes expressions, resolves aggregates, and assigns column aliases." },
      { caption: "Step 6: ORDER BY & LIMIT — Sorts final records and restricts returned row count for client response." },
    ],
  },
  sql_execution_order: {
    title: "SQL Logical Query Execution Order Stepper",
    description: "RDBMS pipeline: FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY/LIMIT.",
    kind: "3d",
    component: SQLStepperVisualizer,
    defaultParams: {},
  },

  stats_calculator: {
    title: "Normal Distribution & Hypothesis Significance Curve",
    description: "Gaussian probability density function, mean μ, std dev σ, empirical rule (68-95-99.7), and Z-score testing.",
    kind: "3d",
    component: StatisticalDistributionsVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: Baseline Population Mean — Center of symmetric bell curve at μ (Z = 0.0)." },
      { caption: "Step 2: First Standard Deviation (±1σ) — Encloses 68.2% of all random population observations." },
      { caption: "Step 3: Critical Significance Boundary (±2σ / |Z| ≥ 1.96) — Rejection threshold for α = 0.05 hypothesis tests." },
      { caption: "Step 4: Extreme Outlier Tail (±3σ) — Captures top 0.3% anomalies and high-impact deviations." },
    ],
  },
  statistical_distributions: {
    title: "Normal Distribution & Hypothesis Significance Curve",
    description: "Gaussian probability density function, mean μ, std dev σ, empirical rule (68-95-99.7), and Z-score testing.",
    kind: "3d",
    component: StatisticalDistributionsVisualizer,
    defaultParams: {},
  },
};

export function getClientVisualizer(visualizerId: string): VisualizerMeta | null {
  return CLIENT_VISUALIZER_REGISTRY[visualizerId] || null;
}
