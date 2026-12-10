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

// Pack E: Multi-Domain Advanced Visualizers
import NeuralNetworkVisualizer from "./packE/NeuralNetworkVisualizer";
import ModelEvaluationVisualizer from "./packE/ModelEvaluationVisualizer";
import DataPipelineOrchestratorVisualizer from "./packE/DataPipelineOrchestratorVisualizer";
import StreamProcessingVisualizer from "./packE/StreamProcessingVisualizer";
import EnterpriseIntegrationVisualizer from "./packE/EnterpriseIntegrationVisualizer";
import DesignSystemTokensVisualizer from "./packE/DesignSystemTokensVisualizer";
import WireframeUserFlowVisualizer from "./packE/WireframeUserFlowVisualizer";
import ConceptArchitectureDiagramVisualizer from "./packE/ConceptArchitectureDiagramVisualizer";
import { WEEKS_1_TO_3_CATALOG } from "./weeks1to3Catalog";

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

  // --- PACK E: MULTI-DOMAIN ADVANCED VISUALIZERS ---
  neural_network: {
    title: "Neural Network Architecture & Backpropagation Simulator",
    description: "Multilayer perceptron, weights, activation functions (ReLU, GELU, Sigmoid), loss calculation, and backpropagation.",
    kind: "3d",
    component: NeuralNetworkVisualizer,
    defaultParams: { activation: "relu", learningRate: 0.05, numEpochs: 25 },
    defaultSteps: [
      { caption: "Step 1: Input Vector & Feature Projection — Ingest batch of normalized feature inputs." },
      { caption: "Step 2: Dense Layer Weight Matrix Multiply — Compute z = W·x + b across hidden neurons." },
      { caption: "Step 3: Non-Linear Activation (ReLU/GELU) — Introduce non-linearity to prevent linear collapse." },
      { caption: "Step 4: Softmax & Loss Calculation — Compute cross-entropy loss against ground truth." },
      { caption: "Step 5: Backpropagation & Weight Update — Chain-rule gradient propagation updates weights." },
    ],
  },

  model_evaluation: {
    title: "Model Evaluation, Confusion Matrix & Decision Threshold",
    description: "Confusion matrix metrics (TP, FP, TN, FN), Precision, Recall, F1 score, Accuracy, ROC curve, and classification threshold tuning.",
    kind: "3d",
    component: ModelEvaluationVisualizer,
    defaultParams: { threshold: 0.50 },
    defaultSteps: [
      { caption: "Step 1: Baseline Decision Boundary (Threshold = 0.50) — Predictions partitioned into binary classes." },
      { caption: "Step 2: Confusion Matrix Accumulation — Compute True Positives, False Positives, True Negatives, False Negatives." },
      { caption: "Step 3: Precision & Recall Trade-off — Precision vs recall sensitivity under class imbalance." },
      { caption: "Step 4: Optimal F1 Harmonic Mean — Balance precision and recall for production readiness." },
    ],
  },

  data_pipeline_orchestrator: {
    title: "Data Pipeline & Directed Acyclic Graph (DAG) Orchestrator",
    description: "Airflow/dbt/Spark ETL pipeline with dependency graph, stage execution (Extract → Validate → Transform → Load → Warehouse), and failure recovery.",
    kind: "3d",
    component: DataPipelineOrchestratorVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: Ingestion & Extract — Raw upstream data extracted from transactional read replica." },
      { caption: "Step 2: Schema Validation & Great Expectations — Verify non-null constraints and data types." },
      { caption: "Step 3: Distributed Transform & Cleansing — Spark/dbt partition transforms and dimension models." },
      { caption: "Step 4: Quality & SLA Check — Invariant testing and latency threshold validation." },
      { caption: "Step 5: Warehouse Load & Commit — Atomic append/merge into target analytics warehouse." },
    ],
  },

  stream_processing: {
    title: "Distributed Stream Processing & Event Broker (Kafka / Flink)",
    description: "Partitioned event streams, producer publish, consumer groups, offset tracking, consumer lag, and high-watermark replication.",
    kind: "3d",
    component: StreamProcessingVisualizer,
    defaultParams: { partitionCount: 3 },
    defaultSteps: [
      { caption: "Step 1: Event Producer Publish — Producer writes partitioned events with deterministic keys." },
      { caption: "Step 2: Topic Partition Routing — Events distributed across topic partitions P0, P1, P2." },
      { caption: "Step 3: Consumer Group Parallel Read — Distributed consumers read from distinct assigned partitions." },
      { caption: "Step 4: High-Watermark Offset Commit — Consumers advance offsets atomically with zero message loss." },
    ],
  },

  enterprise_integration: {
    title: "Forward Deployed Enterprise Integration & Ingress Architecture",
    description: "Client enterprise topology: Legacy schema ingestion, HMAC validation, Dead-Letter Queue (DLQ) retry routing, and resilient database sync.",
    kind: "3d",
    component: EnterpriseIntegrationVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: Client Legacy System Push — Ingest proprietary webhook payload from customer VPC." },
      { caption: "Step 2: Security & HMAC Authentication — Cryptographic signature check and TLS verification." },
      { caption: "Step 3: Schema Adapter Transformation — Normalize legacy client payload into platform canonical schema." },
      { caption: "Step 4: DLQ & Idempotent Ingestion — Quarantine malformed payloads with automatic exponential backoff." },
      { caption: "Step 5: Platform Production Sync — Atomic persistence into high-availability production database." },
    ],
  },

  design_system_tokens: {
    title: "Design System Tokens, WCAG 2.1 Contrast & Spacing Scale",
    description: "Design token architecture: semantic color tokens, WCAG 2.1 AAA contrast ratio formula, modular typography scale, and 8pt spacing grid.",
    kind: "3d",
    component: DesignSystemTokensVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: Brand Token Definitions — Core color palettes and semantic intent tokens." },
      { caption: "Step 2: WCAG 2.1 Contrast Verification — Relative luminance calculation (L1 + 0.05) / (L2 + 0.05)." },
      { caption: "Step 3: Modular Typography Scale — Major third typographic rhythm from 12px to 32px." },
      { caption: "Step 4: 8pt Spacing Grid Alignment — Predictable layout rhythm across component containers." },
    ],
  },

  wireframe_user_flow: {
    title: "Interactive UI/UX Wireframe & User Flow State Machine",
    description: "Screen state transitions, modal overlays, validation states, user navigation journeys, and micro-interactions.",
    kind: "3d",
    component: WireframeUserFlowVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: Discovery Screen Wireframe — User lands on dashboard and reviews summary analytics." },
      { caption: "Step 2: Form Input & Validation State — Interactive fields display active focus and real-time validation." },
      { caption: "Step 3: Action Trigger & Modal Drawer — User triggers checkout/export flow with focused modal layer." },
      { caption: "Step 4: Confirmation State & Transition — State machine transitions to success screen with feedback." },
    ],
  },

  concept_architecture_diagram: {
    title: "Interactive Concept Architecture & Flow Diagram",
    description: "Universal architectural flow, module dependencies, operational lifecycle, and runtime invariants for theoretical & system concepts.",
    kind: "3d",
    component: ConceptArchitectureDiagramVisualizer,
    defaultParams: {},
    defaultSteps: [
      { caption: "Step 1: System Ingress & Precondition Evaluation — Contract boundaries, schema types, and authorization verified." },
      { caption: "Step 2: State Transformation Pipeline — Core algorithmic rules execute and memory state transitions occur." },
      { caption: "Step 3: Defensive Invariant Assertion — Post-conditions, transaction consistency, and error traps validated." },
      { caption: "Step 4: Output Delivery & Safe Resource Reclaim — Validated output delivered and system handles cleanly released." },
    ],
  },
};

export const VISUALIZER_ALIASES: Record<string, string> = {
  // Web & Backend Infrastructure
  deployment_pipeline: "cicd_pipeline",
  ci_cd_pipeline: "cicd_pipeline",
  github_actions: "cicd_pipeline",
  auth_flow: "jwt_auth_flow",
  auth_token_lifecycle: "jwt_auth_flow",
  api_simulator: "http_request_response",
  http_request_flow: "http_request_response",
  html_css_playground: "dom_tree",
  react_render: "react_fiber_tree",
  virtual_dom: "react_fiber_tree",
  react_virtual_dom: "react_fiber_tree",
  react_components: "react_fiber_tree",
  box_model: "css_box_model",
  box_model_3d: "css_box_model",
  express_middleware: "middleware_pipeline",
  docker_containers: "docker_container_engine",
  flexbox_grid: "flexbox_grid_layout",
  clean_architecture: "layered_architecture",
  closure_scope: "lexical_scope_closure",
  javascript_closures: "lexical_scope_closure",

  // Databases & SQL
  database_btree: "database_b_tree",
  btree: "database_b_tree",
  b_tree: "database_b_tree",
  database_indexing: "database_b_tree",
  joins: "sql_joins",
  db_relations: "sql_joins",
  sql_execution_order: "sql_stepper",

  // Data Analysis & Spreadsheets
  excel: "excel_grid",
  spreadsheet: "excel_grid",
  spreadsheet_formulas: "excel_grid",
  table_operations: "table_ops",
  dataframe_operations: "table_ops",
  data_cleaning_pipeline: "table_ops",
  dataframes: "table_ops",
  statistical_distributions: "stats_calculator",

  // AI / ML / Deep Learning (Directly Mapped to Pack E)
  neural_network: "neural_network",
  neural_networks: "neural_network",
  deep_learning: "neural_network",
  cnn_filter: "neural_network",
  attention_heatmap: "neural_network",
  backpropagation: "neural_network",
  gradient_descent: "neural_network",
  activation_functions: "neural_network",
  loss_function: "neural_network",
  perceptron: "neural_network",

  // Machine Learning & Model Evaluation
  model_evaluation: "model_evaluation",
  confusion_matrix: "model_evaluation",
  overfitting_curve: "model_evaluation",
  decision_tree_split: "model_evaluation",
  decision_tree: "model_evaluation",
  classification_boundary: "model_evaluation",
  linear_regression_fit: "model_evaluation",
  regression_fit: "model_evaluation",
  roc_curve: "model_evaluation",
  classification_metrics: "model_evaluation",
  kmeans_clusters: "model_evaluation",

  // Data Engineering & Pipelines
  data_pipeline: "data_pipeline_orchestrator",
  data_pipeline_orchestrator: "data_pipeline_orchestrator",
  etl_pipeline: "data_pipeline_orchestrator",
  spark_dag: "data_pipeline_orchestrator",
  airflow_dag: "data_pipeline_orchestrator",
  dbt_pipeline: "data_pipeline_orchestrator",
  data_warehouse: "data_pipeline_orchestrator",
  batch_processing: "data_pipeline_orchestrator",
  ml_pipeline: "data_pipeline_orchestrator",

  // Stream Processing & Event Streaming
  stream_processing: "stream_processing",
  kafka_stream: "stream_processing",
  event_stream: "stream_processing",
  kafka: "stream_processing",
  message_broker: "stream_processing",
  pub_sub: "stream_processing",
  event_driven: "stream_processing",
  flink_stream: "stream_processing",

  // Forward Deployed Engineer & Integrations
  enterprise_integration: "enterprise_integration",
  fde_adapter: "enterprise_integration",
  client_integration: "enterprise_integration",
  forward_deployed: "enterprise_integration",
  legacy_migration: "enterprise_integration",
  api_gateway_integration: "enterprise_integration",
  webhook_pipeline: "enterprise_integration",

  // UI/UX Design System Tokens & Wireframing
  design_system_tokens: "design_system_tokens",
  design_tokens: "design_system_tokens",
  wcag_contrast: "design_system_tokens",
  accessibility_contrast: "design_system_tokens",
  color_tokens: "design_system_tokens",
  typography_scale: "design_system_tokens",
  spacing_grid: "design_system_tokens",
  design_system: "design_system_tokens",
  wireframe_user_flow: "wireframe_user_flow",
  wireframe: "wireframe_user_flow",
  user_flow: "wireframe_user_flow",
  user_journey: "wireframe_user_flow",
  ux_flow: "wireframe_user_flow",
  screen_mockup: "wireframe_user_flow",
  prototyping: "wireframe_user_flow",
  usability_testing: "wireframe_user_flow",
  information_architecture: "wireframe_user_flow",
  interaction_design: "wireframe_user_flow",

  // Architecture & Flowcharts
  concept_architecture_diagram: "concept_architecture_diagram",
  concept_architecture: "concept_architecture_diagram",
  architecture_flowchart: "concept_architecture_diagram",
  system_architecture: "concept_architecture_diagram",
  rag_pipeline: "concept_architecture_diagram",

  // Core Runtime & Memory
  memory_model: "variable_reference_memory",
  call_stack: "execution_call_stack",
  loop_iteration: "loop_execution_flow",
  array: "array_memory_layout",
};

export function getNormalizedVisualizerId(visualizerId: string): string {
  if (!visualizerId || typeof visualizerId !== "string") return "";
  const cleanId = visualizerId.trim().toLowerCase().replace(/['"]/g, "");
  if (CLIENT_VISUALIZER_REGISTRY[cleanId]) return cleanId;
  if (VISUALIZER_ALIASES[cleanId]) return VISUALIZER_ALIASES[cleanId];
  const normalized = cleanId.replace(/[-\s]+/g, "_");
  if (CLIENT_VISUALIZER_REGISTRY[normalized]) return normalized;
  if (VISUALIZER_ALIASES[normalized]) return VISUALIZER_ALIASES[normalized];
  return cleanId;
}

export function getClientVisualizer(visualizerId: string): VisualizerMeta | null {
  if (!visualizerId || typeof visualizerId !== "string") return null;
  const normalized = getNormalizedVisualizerId(visualizerId);
  return CLIENT_VISUALIZER_REGISTRY[normalized] || null;
}

export interface ResolvedVisualizer {
  visualizerId: string;
  meta: VisualizerMeta;
  params: Record<string, any>;
  steps: { caption: string; op?: string; value?: any }[];
  altText: string;
  title: string;
  source: "content_block" | "semantic" | "curriculum_catalog";
}

/**
 * Deterministically identifies domain ID (1 to 10) from concept metadata or optional context.
 */
export function detectDomainId(concept: any, domainContext?: number | string): number {
  if (typeof domainContext === "number" && domainContext >= 1 && domainContext <= 10) {
    return domainContext;
  }
  if (typeof domainContext === "string" && domainContext.trim().length > 0) {
    const s = domainContext.toLowerCase();
    if (s.includes("java")) return 1;
    if (s.includes("python")) return 2;
    if (s.includes("full") || s.includes("web") || s.includes("frontend")) return 3;
    if (s.includes("analyst")) return 4;
    if (s.includes("forward") || s.includes("fde") || s.includes("deployed")) return 5;
    if (s.includes("backend")) return 6;
    if (s.includes("scientist") || s.includes("data science")) return 7;
    if (s.includes("ai") || s.includes("machine learning") || s.includes("ml")) return 8;
    if (s.includes("data engineer")) return 9;
    if (s.includes("ui") || s.includes("ux") || s.includes("design")) return 10;
  }

  if (concept?.domain_id && typeof concept.domain_id === "number" && concept.domain_id >= 1 && concept.domain_id <= 10) {
    return concept.domain_id;
  }

  const cid = String(concept?.id || "").toLowerCase();
  if (cid.startsWith("d10_")) return 10;
  if (cid.startsWith("d1_")) return 1;
  if (cid.startsWith("d2_") || cid.startsWith("py_") || (cid.startsWith("w") && !cid.startsWith("w_"))) return 2;
  if (cid.startsWith("d3_")) return 3;
  if (cid.startsWith("d4_")) return 4;
  if (cid.startsWith("d5_")) return 5;
  if (cid.startsWith("d6_")) return 6;
  if (cid.startsWith("d7_")) return 7;
  if (cid.startsWith("d8_")) return 8;
  if (cid.startsWith("d9_")) return 9;

  return 0;
}

/**
 * Domain Relevance Guard:
 * Prevents misleading fallbacks (e.g. CSS Box Model or React Fiber Tree for UI/UX or Backend or Python,
 * or Gaussian normal distribution bell curves for Neural Networks).
 */
export function isVisualizerDomainCompatible(domainId: number, visualizerId: string, textCorpus: string): boolean {
  const vid = visualizerId.toLowerCase();
  const norm = getNormalizedVisualizerId(vid);

  const isWebLayoutOrDom =
    norm === "css_box_model" ||
    vid === "css_box_model" ||
    vid === "box_model_3d" ||
    vid === "box_model" ||
    norm === "dom_tree" ||
    vid === "dom_tree" ||
    vid === "html_css_playground" ||
    norm === "react_fiber_tree" ||
    vid === "react_fiber_tree" ||
    vid === "react_render" ||
    norm === "flexbox_grid_layout" ||
    vid === "flexbox_grid_layout" ||
    vid === "flexbox_grid";

  // Domain 10: UI/UX Designer
  if (domainId === 10) {
    // UI/UX students must NEVER see CSS Box Model, DOM Tree, React Fiber Tree, or runtime code traces!
    if (
      isWebLayoutOrDom ||
      norm === "code_trace" ||
      norm === "variable_reference_memory" ||
      norm === "execution_call_stack" ||
      norm === "jvm_memory" ||
      norm === "thread_timeline" ||
      norm === "docker_container_engine" ||
      norm === "cicd_pipeline"
    ) {
      return false;
    }
    // Only allow stats_calculator if topic is explicitly quantitative metrics / A-B testing
    if (norm === "stats_calculator" || vid === "stats_calculator") {
      return /\b(metric|quantitative|sus|seq|csat|a\/b|hypothesis|significance)\b/i.test(textCorpus);
    }
    return true;
  }

  // Domain 8: AI / Machine Learning Engineer
  if (domainId === 8) {
    if (isWebLayoutOrDom || norm === "excel_grid") {
      return false;
    }
    // Never show normal distribution bell curve for neural networks, deep learning, or attention
    if (norm === "stats_calculator" || vid === "stats_calculator") {
      return /\b(normal|gaussian|distribution|z[-_]?score|hypothesis|p[-_]?val|bell\s*curve)\b/i.test(textCorpus);
    }
    return true;
  }

  // Domain 9: Data Engineer
  if (domainId === 9) {
    if (isWebLayoutOrDom || norm === "excel_grid") {
      return false;
    }
    // CI/CD is only acceptable if concept explicitly relates to DevOps/IaC/deployment
    if (norm === "cicd_pipeline" || vid === "cicd_pipeline" || vid === "deployment_pipeline") {
      return /\b(ci\/cd|devops|deploy|github\s*action|iac)\b/i.test(textCorpus);
    }
    return true;
  }

  // Domain 5: Forward Deployed Engineer
  if (domainId === 5) {
    if (isWebLayoutOrDom) {
      return false;
    }
    if (norm === "cicd_pipeline" || vid === "cicd_pipeline" || vid === "deployment_pipeline") {
      return /\b(ci\/cd|pipeline|deploy|github|release)\b/i.test(textCorpus);
    }
    return true;
  }

  // Domain 7: Data Scientist
  if (domainId === 7) {
    if (isWebLayoutOrDom) {
      return false;
    }
    if (norm === "stats_calculator" || vid === "stats_calculator") {
      return /\b(normal|gaussian|distribution|z[-_]?score|hypothesis|p[-_]?val|significance|t[-_]?test|anova|chi|bell\s*curve)\b/i.test(textCorpus);
    }
    return true;
  }

  // Domain 1 (Java), Domain 2 (Python), Domain 6 (Backend)
  if (domainId === 1 || domainId === 2 || domainId === 6) {
    if (
      isWebLayoutOrDom ||
      norm === "design_system_tokens" ||
      norm === "wireframe_user_flow"
    ) {
      return false;
    }
    return true;
  }

  // Domain 4: Data Analyst
  if (domainId === 4) {
    if (isWebLayoutOrDom || norm === "design_system_tokens") {
      return false;
    }
    return true;
  }

  return true;
}

/**
 * Universal domain-aware, concept-aware Visual Learning Resolver.
 * Resolves authentic interactive visualizers for every curriculum domain and every concept in OpportunityAI.
 */
export function resolveVisualizer(
  concept: any,
  weekNum?: number,
  dayTitle?: string,
  domainContext?: number | string
): ResolvedVisualizer | null {
  if (!concept) return null;

  const conceptId = concept.id || concept.concept_id;

  // 0. High-Priority Authentic Weeks 1-3 Pedagogical Catalog
  if (conceptId && WEEKS_1_TO_3_CATALOG[conceptId]) {
    const catalogEntry = WEEKS_1_TO_3_CATALOG[conceptId];
    const meta = getClientVisualizer(catalogEntry.visualizerId);
    if (meta) {
      return {
        visualizerId: catalogEntry.visualizerId,
        meta,
        params: { ...(meta.defaultParams || {}), ...(catalogEntry.params || {}) },
        steps: catalogEntry.steps,
        altText: catalogEntry.altText,
        title: catalogEntry.title,
        source: "curriculum_catalog",
      };
    }
  }

  // 1. Respect explicit visual waiver for pure theoretical concepts
  if (concept.visual_waived === true) {
    return null;
  }

  const domainId = detectDomainId(concept, domainContext);
  const textCorpus = `${concept.title || ""} ${dayTitle || ""} ${concept.id || ""}`.toLowerCase();

  // 1. Check content_blocks for explicit visualizer blocks with Domain Relevance Guard
  const blocks: any[] = concept.content_blocks || [];
  const visualBlocks = blocks.filter(
    (b: any) => b && (b.type === "visual" || b.type === "visual_interactive")
  );

  for (const block of visualBlocks) {
    const rawId = block.visualizer || block.visualizer_id || block.name || block.id;
    if (rawId) {
      const normalizedId = getNormalizedVisualizerId(rawId);
      
      // Guard against domain mismatch from legacy authored blocks
      if (isVisualizerDomainCompatible(domainId, normalizedId, textCorpus)) {
        const meta = getClientVisualizer(normalizedId);
        if (meta) {
          const steps =
            Array.isArray(block.steps) && block.steps.length > 0
              ? block.steps
              : Array.isArray(block.keyframes) && block.keyframes.length > 0
              ? block.keyframes
              : meta.defaultSteps || [
                  { caption: `Step 1: Runtime initializes state for ${meta.title}.` },
                  { caption: `Step 2: Memory pointers and execution frames are allocated.` },
                  { caption: `Step 3: Instructions execute, updating variables and registers.` },
                  { caption: `Step 4: Stack frame resolves and returns result.` },
                ];

          return {
            visualizerId: normalizedId,
            meta,
            params: { ...(meta.defaultParams || {}), ...(block.params || {}) },
            steps,
            altText: block.alt_text || meta.description,
            title: block.alt_text || meta.title,
            source: "content_block",
          };
        }
      }
    }
  }

  // 2. Domain-Specific Concept-Aware Semantic Resolution
  let matchedVisualizerId: string | null = null;

  switch (domainId) {
    case 10: {
      // Domain 10: UI/UX Designer
      if (/\b(token|color|palette|typography|font|contrast|wcag|spacing|grid|scale|accessibility|a11y|style\s*guide|handoff|redline)\b/i.test(textCorpus)) {
        matchedVisualizerId = "design_system_tokens";
      } else if (/\b(wireframe|user\s*flow|journey|screen|mockup|prototype|navigation|modal|drawer|component|card|layout|form|input|dashboard|interaction|usability|heuristic|interview|persona|task|scenario)\b/i.test(textCorpus)) {
        matchedVisualizerId = "wireframe_user_flow";
      } else if (/\b(metric|quantitative|sus|seq|csat|a\/b|hypothesis|significance)\b/i.test(textCorpus)) {
        matchedVisualizerId = "stats_calculator";
      } else {
        matchedVisualizerId = "concept_architecture_diagram";
      }
      break;
    }

    case 8: {
      // Domain 8: AI / Machine Learning Engineer
      if (/\b(neural|perceptron|deep\s*learning|backprop|gradient|cnn|convolution|attention|transformer|layer|epoch|activation|relu|gelu|sigmoid|softmax|loss|weight|vision|resnet|sequence|rnn|lstm|gru)\b/i.test(textCorpus)) {
        matchedVisualizerId = "neural_network";
      } else if (/\b(evaluation|metric|confusion\s*matrix|precision|recall|f1|accuracy|roc|auc|threshold|overfit|decision\s*tree|split|classification|boundary|benchmark|rouge|bleu)\b/i.test(textCorpus)) {
        matchedVisualizerId = "model_evaluation";
      } else if (/\b(pipeline|airflow|dag|etl|orchestrat|mlops|kubeflow|ingestion|feature\s*store|batch|monitoring|drift)\b/i.test(textCorpus)) {
        matchedVisualizerId = "data_pipeline_orchestrator";
      } else if (/\b(stream|kafka|realtime|event|latency|triton|vllm|inference|throughput|serving)\b/i.test(textCorpus)) {
        matchedVisualizerId = "stream_processing";
      } else {
        matchedVisualizerId = "concept_architecture_diagram";
      }
      break;
    }

    case 9: {
      // Domain 9: Data Engineer
      if (/\b(kafka|stream|flink|spark\s*stream|consumer|producer|topic|partition|offset|lag|broker|event|pub[-_]?sub|cdc|debezium|wal)\b/i.test(textCorpus)) {
        matchedVisualizerId = "stream_processing";
      } else if (/\b(etl|dag|airflow|spark|dbt|pipeline|batch|orchestrat|warehouse|lake|dimension|fact|ingestion|great\s*expectations|lineage|lakehouse|delta|iceberg)\b/i.test(textCorpus)) {
        matchedVisualizerId = "data_pipeline_orchestrator";
      } else if (/\b(b[-_]?tree|index|indexing|scan|columnar|parquet|snappy|orc)\b/i.test(textCorpus)) {
        matchedVisualizerId = "database_b_tree";
      } else if (/\b(join|foreign\s*key|schema|star|snowflake|kimball)\b/i.test(textCorpus)) {
        matchedVisualizerId = "sql_joins";
      } else if (/\b(sql|query|select|group\s*by|having|window)\b/i.test(textCorpus)) {
        matchedVisualizerId = "sql_stepper";
      } else if (/\b(thread|concurren|parallel|lock|deadlock)\b/i.test(textCorpus)) {
        matchedVisualizerId = "thread_timeline";
      } else if (/\b(ci\/cd|devops|deploy|iac)\b/i.test(textCorpus)) {
        matchedVisualizerId = "cicd_pipeline";
      } else {
        matchedVisualizerId = "data_pipeline_orchestrator";
      }
      break;
    }

    case 5: {
      // Domain 5: Forward Deployed Engineer
      if (/\b(integration|adapter|legacy|webhook|hmac|dlq|client|enterprise|ingestion|migration|security|vpc|partner|gateway|saml|sso|identity)\b/i.test(textCorpus)) {
        matchedVisualizerId = "enterprise_integration";
      } else if (/\b(pipeline|etl|sync|batch|orchestrat|dag|great\s*expectations)\b/i.test(textCorpus)) {
        matchedVisualizerId = "data_pipeline_orchestrator";
      } else if (/\b(docker|container|kubernetes|helm|sandbox)\b/i.test(textCorpus)) {
        matchedVisualizerId = "docker_container_engine";
      } else if (/\b(http|api|rest|endpoint|json|request|response)\b/i.test(textCorpus)) {
        matchedVisualizerId = "http_request_response";
      } else if (/\b(stream|event|kafka|queue)\b/i.test(textCorpus)) {
        matchedVisualizerId = "stream_processing";
      } else {
        matchedVisualizerId = "enterprise_integration";
      }
      break;
    }

    case 7: {
      // Domain 7: Data Scientist
      if (/\b(neural|deep\s*learning|gradient\s*descent|cnn|transformer)\b/i.test(textCorpus)) {
        matchedVisualizerId = "neural_network";
      } else if (/\b(decision\s*tree|random\s*forest|confusion\s*matrix|evaluation|metric|precision|recall|f1|roc|auc|overfit|classification|logistic|regression|model|xgboost|lightgbm|catboost|ensemble)\b/i.test(textCorpus)) {
        matchedVisualizerId = "model_evaluation";
      } else if (/\b(normal|gaussian|distribution|z[-_]?score|hypothesis|p[-_]?val|confidence|variance|std|bell\s*curve|t[-_]?test|anova|chi)\b/i.test(textCorpus)) {
        matchedVisualizerId = "stats_calculator";
      } else if (/\b(dataframe|pandas|series|numpy|data\s*cleaning|missing|imput|filter|group\s*by|feature|wrangling)\b/i.test(textCorpus)) {
        matchedVisualizerId = "table_ops";
      } else if (/\b(pipeline|etl|dag|extract|transform|load)\b/i.test(textCorpus)) {
        matchedVisualizerId = "data_pipeline_orchestrator";
      } else {
        matchedVisualizerId = "concept_architecture_diagram";
      }
      break;
    }

    case 6: {
      // Domain 6: Backend Developer
      if (/\b(layered|clean\s*architecture|controller|service|repository|dto|mvc)\b/i.test(textCorpus)) {
        matchedVisualizerId = "layered_architecture";
      } else if (/\b(jwt|auth|token|oauth|session|security|bearer)\b/i.test(textCorpus)) {
        matchedVisualizerId = "jwt_auth_flow";
      } else if (/\b(middleware|interceptor|cors|pipeline|express)\b/i.test(textCorpus)) {
        matchedVisualizerId = "middleware_pipeline";
      } else if (/\b(docker|container|dockerfile|image)\b/i.test(textCorpus)) {
        matchedVisualizerId = "docker_container_engine";
      } else if (/\b(b[-_]?tree|database\s*index|indexing|index\s*scan)\b/i.test(textCorpus)) {
        matchedVisualizerId = "database_b_tree";
      } else if (/\b(join|inner\s*join|left\s*join|cross\s*join|db_relations)\b/i.test(textCorpus)) {
        matchedVisualizerId = "sql_joins";
      } else if (/\b(kafka|stream|message\s*queue|event|rabbit|redis)\b/i.test(textCorpus)) {
        matchedVisualizerId = "stream_processing";
      } else if (/\b(ci\/cd|pipeline|github\s*actions|deployment)\b/i.test(textCorpus)) {
        matchedVisualizerId = "cicd_pipeline";
      } else if (/\b(http|request|response|rest\s*api|endpoint|dns|tcp)\b/i.test(textCorpus)) {
        matchedVisualizerId = "http_request_response";
      } else {
        matchedVisualizerId = "layered_architecture";
      }
      break;
    }

    case 4: {
      // Domain 4: Data Analyst
      if (/\b(excel|spreadsheet|vlookup|xlookup|sumifs|pivot\s*table)\b/i.test(textCorpus)) {
        matchedVisualizerId = "excel_grid";
      } else if (/\b(distribution|normal\s*distribution|gaussian|z[-_]?score|hypothesis|p[-_]?val|bell\s*curve)\b/i.test(textCorpus)) {
        matchedVisualizerId = "stats_calculator";
      } else if (/\b(join|inner\s*join|left\s*join|cross\s*join|relational)\b/i.test(textCorpus)) {
        matchedVisualizerId = "sql_joins";
      } else if (/\b(sql|query\s*execution|select|where|group\s*by|having)\b/i.test(textCorpus)) {
        matchedVisualizerId = "sql_stepper";
      } else if (/\b(dataframe|pandas|series|table|vectorized|groupby|data_cleaning)\b/i.test(textCorpus)) {
        matchedVisualizerId = "table_ops";
      } else {
        matchedVisualizerId = "table_ops";
      }
      break;
    }

    case 3: {
      // Domain 3: Full Stack Web Developer
      if (/\b(react|fiber|virtual\s*dom|reconciliation|jsx|hook|component)\b/i.test(textCorpus)) {
        matchedVisualizerId = "react_fiber_tree";
      } else if (/\b(flexbox|grid\s*layout|css\s*grid|flex\s*direction)\b/i.test(textCorpus)) {
        matchedVisualizerId = "flexbox_grid_layout";
      } else if (/\b(box\s*model|margin|padding|border|content\s*box)\b/i.test(textCorpus)) {
        matchedVisualizerId = "css_box_model";
      } else if (/\b(dom|document\s*object|html\s*element|tag|queryselector)\b/i.test(textCorpus)) {
        matchedVisualizerId = "dom_tree";
      } else if (/\b(event\s*loop|microtask|macrotask|call\s*stack|promise|callback)\b/i.test(textCorpus)) {
        matchedVisualizerId = "event_loop";
      } else if (/\b(closure|lexical\s*scope|scope\s*chain)\b/i.test(textCorpus)) {
        matchedVisualizerId = "lexical_scope_closure";
      } else if (/\b(jwt|token|auth|bearer|signature)\b/i.test(textCorpus)) {
        matchedVisualizerId = "jwt_auth_flow";
      } else if (/\b(http|request|response|rest\s*api|endpoint|dns|tcp)\b/i.test(textCorpus)) {
        matchedVisualizerId = "http_request_response";
      } else if (/\b(ci\/cd|pipeline|github\s*actions|deployment)\b/i.test(textCorpus)) {
        matchedVisualizerId = "cicd_pipeline";
      } else if (/\b(join|inner\s*join|left\s*join|cross\s*join)\b/i.test(textCorpus)) {
        matchedVisualizerId = "sql_joins";
      } else {
        matchedVisualizerId = "dom_tree";
      }
      break;
    }

    case 1: {
      // Domain 1: Java Developer
      if (/\b(jvm|bytecode|jdk|jre|classloader|garbage\s*collect)\b/i.test(textCorpus)) {
        matchedVisualizerId = "jvm_memory";
      } else if (/\b(hashmap|hash\s*table|bucket|hashcode)\b/i.test(textCorpus)) {
        matchedVisualizerId = "hashmap_buckets";
      } else if (/\b(thread|concurrency|deadlock|mutex|synchronized|race\s*condition)\b/i.test(textCorpus)) {
        matchedVisualizerId = "thread_timeline";
      } else if (/\b(exception|try\s*catch|throw|stack\s*trace|checked\s*exception)\b/i.test(textCorpus)) {
        matchedVisualizerId = "exception_flow";
      } else if (/\b(oop|class|inheritance|polymorphism|encapsulation|interface|abstract\s*class)\b/i.test(textCorpus)) {
        matchedVisualizerId = "oop_objects";
      } else if (/\b(array|contiguous|pointer\s*arithmetic|dynamic\s*array|vector)\b/i.test(textCorpus)) {
        matchedVisualizerId = "array_memory_layout";
      } else if (/\b(loop|while\s*loop|for\s*loop|iteration|accumulator)\b/i.test(textCorpus)) {
        matchedVisualizerId = "loop_execution_flow";
      } else {
        matchedVisualizerId = "jvm_memory";
      }
      break;
    }

    case 2: {
      // Domain 2: Python Developer
      if (/\b(variable|dynamic\s*typing|stack\s*vs\s*heap|reference|pointer|heap\s*allocation)\b/i.test(textCorpus)) {
        matchedVisualizerId = "variable_reference_memory";
      } else if (/\b(call\s*stack|recursion|activation\s*frame)\b/i.test(textCorpus)) {
        matchedVisualizerId = "execution_call_stack";
      } else if (/\b(string\s*slicing|slice|substring|reverse\s*string)\b/i.test(textCorpus)) {
        matchedVisualizerId = "string_slicing";
      } else if (/\b(loop|while\s*loop|for\s*loop|iteration|accumulator)\b/i.test(textCorpus)) {
        matchedVisualizerId = "loop_execution_flow";
      } else if (/\b(control\s*flow|if\s*else|branching|switch|conditional)\b/i.test(textCorpus)) {
        matchedVisualizerId = "control_flow";
      } else if (/\b(oop|class|inheritance|polymorphism|encapsulation)\b/i.test(textCorpus)) {
        matchedVisualizerId = "oop_objects";
      } else if (/\b(array|list|dynamic\s*array|sequence)\b/i.test(textCorpus)) {
        matchedVisualizerId = "array_memory_layout";
      } else {
        matchedVisualizerId = "code_trace";
      }
      break;
    }

    default: {
      // Cross-Domain General Semantic Mapping
      const generalSemanticMap: Array<{ pattern: RegExp; id: string }> = [
        { pattern: /\b(jvm|bytecode|jdk|jre|classloader|garbage\s*collect)/i, id: "jvm_memory" },
        { pattern: /\b(hashmap|hash\s*table|bucket|hashcode)\b/i, id: "hashmap_buckets" },
        { pattern: /\b(thread|concurrency|deadlock|mutex|synchronized)\b/i, id: "thread_timeline" },
        { pattern: /\b(exception|try\s*catch|throw|stack\s*trace)\b/i, id: "exception_flow" },
        { pattern: /\b(oop|class|inheritance|polymorphism|encapsulation)\b/i, id: "oop_objects" },
        { pattern: /\b(react|fiber|virtual\s*dom)\b/i, id: "react_fiber_tree" },
        { pattern: /\b(flexbox|grid\s*layout|css\s*grid)\b/i, id: "flexbox_grid_layout" },
        { pattern: /\b(box\s*model|margin|padding|border)\b/i, id: "css_box_model" },
        { pattern: /\b(dom|document\s*object|html\s*element)\b/i, id: "dom_tree" },
        { pattern: /\b(http|request|response|rest\s*api)\b/i, id: "http_request_response" },
        { pattern: /\b(middleware|pipeline|express|cors)\b/i, id: "middleware_pipeline" },
        { pattern: /\b(jwt|token|auth|bearer)\b/i, id: "jwt_auth_flow" },
        { pattern: /\b(docker|container|image|dockerfile)\b/i, id: "docker_container_engine" },
        { pattern: /\b(ci\/cd|pipeline|github\s*actions|deployment)\b/i, id: "cicd_pipeline" },
        { pattern: /\b(clean\s*architecture|layered|controller|service)\b/i, id: "layered_architecture" },
        { pattern: /\b(b[-_]?tree|database\s*index|indexing)\b/i, id: "database_b_tree" },
        { pattern: /\b(join|inner\s*join|left\s*join)\b/i, id: "sql_joins" },
        { pattern: /\b(sql|query\s*execution|select|where)\b/i, id: "sql_stepper" },
        { pattern: /\b(excel|spreadsheet|vlookup|xlookup)\b/i, id: "excel_grid" },
        { pattern: /\b(dataframe|pandas|series|table)\b/i, id: "table_ops" },
        { pattern: /\b(normal\s*distribution|gaussian|z[-_]?score|hypothesis)\b/i, id: "stats_calculator" },
      ];

      for (const entry of generalSemanticMap) {
        if (entry.pattern.test(textCorpus)) {
          matchedVisualizerId = entry.id;
          break;
        }
      }
    }
  }

  // Resolve metadata for matched visualizer
  if (matchedVisualizerId) {
    const meta = getClientVisualizer(matchedVisualizerId);
    if (meta) {
      const customParams = { ...(meta.defaultParams || {}) };
      if (matchedVisualizerId === "concept_architecture_diagram") {
        customParams.conceptTitle = concept.title;
        customParams.language =
          domainId === 10
            ? "UI/UX Architecture"
            : domainId === 8
            ? "AI/ML System Architecture"
            : domainId === 9
            ? "Data Engineering Pipeline"
            : domainId === 5
            ? "Enterprise Ingress Architecture"
            : domainId === 7
            ? "Data Science Workflow"
            : "Software Architecture";
      }

      return {
        visualizerId: matchedVisualizerId,
        meta,
        params: customParams,
        steps: meta.defaultSteps || [
          { caption: `Step 1: Runtime initializes state for ${meta.title}.` },
          { caption: `Step 2: Memory pointers and execution frames are allocated.` },
          { caption: `Step 3: Instructions execute, updating variables and registers.` },
          { caption: `Step 4: Stack frame resolves and returns result.` },
        ],
        altText: meta.description,
        title: meta.title,
        source: "semantic",
      };
    }
  }

  // 3. Honest, Universal Fallback:
  // For Python / code concepts, fallback to code_trace. For all others, provide concept architecture diagram!
  const finalFallbackId = domainId === 2 ? "code_trace" : "concept_architecture_diagram";
  const fallbackMeta = getClientVisualizer(finalFallbackId);

  if (fallbackMeta) {
    return {
      visualizerId: finalFallbackId,
      meta: fallbackMeta,
      params: {
        ...(fallbackMeta.defaultParams || {}),
        conceptTitle: concept.title,
        language: domainId === 10 ? "UI/UX Architecture" : "System Architecture",
      },
      steps: fallbackMeta.defaultSteps || [
        { caption: `Step 1: Ingress specifications evaluated for ${concept.title}.` },
        { caption: `Step 2: Core invariants and transformation rules executed.` },
        { caption: `Step 3: System state and verification completed.` },
      ],
      altText: fallbackMeta.description,
      title: fallbackMeta.title,
      source: "semantic",
    };
  }

  return null;
}


