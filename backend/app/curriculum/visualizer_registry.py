"""Visualizer Registry for OpportunityAI Learning Engine.

Each visualizer declares a kind:
- '3d': Three.js interactive 3D spatial models
- 'animation2d': 2D canvas/SVG/state animations
- 'table': Interactive data tables and calculations
- 'trace': Line-by-line code execution tracing
- 'playground': Sandboxed iframe execution environments
"""

from typing import Literal

VisualizerKind = Literal["3d", "animation2d", "table", "trace", "playground"]

# Registry maps visualizer ID to metadata: kind and human-readable description
VISUALIZER_REGISTRY: dict[str, dict[str, str]] = {
    # --- PACK A: Programming Core (Python, Java, DSA) ---
    "code_trace": {
        "kind": "trace",
        "pack": "A",
        "description": "Line-by-line code execution with variable watch, call stack, heap, and console output.",
        "default_params": {"language": "python", "speed": 1.0},
    },
    "variable_reference_memory": {
        "kind": "3d",
        "pack": "A",
        "description": "Stack vs Heap memory, reference arrows, reassignments, mutation, and garbage collection.",
        "default_params": {"show_addresses": True, "gc_preview": True},
    },
    "execution_call_stack": {
        "kind": "3d",
        "pack": "A",
        "description": "Call stack frames, return values, recursion depth, and stack overflow boundary.",
        "default_params": {"max_depth": 8, "recursion_mode": False},
    },
    "loop_execution_flow": {
        "kind": "3d",
        "pack": "A",
        "description": "Loop counter, condition evaluation, body execution, and accumulator state.",
        "default_params": {"iterations": 4, "step_delay_ms": 600},
    },
    "array_memory_layout": {
        "kind": "3d",
        "pack": "A",
        "description": "Contiguous memory slots, index offsets (base + i * size), and dynamic array resizing.",
        "default_params": {"element_size_bytes": 4, "base_address": "0x1000", "initial_capacity": 4},
    },
    "function_call_lifecycle": {
        "kind": "3d",
        "pack": "A",
        "description": "Parameter passing (by value vs by reference/sharing), local scope creation, and return value transfer.",
        "default_params": {"pass_by": "reference", "nested": False},
    },
    # Aliases for cross-compatibility
    "array": {
        "kind": "3d",
        "pack": "A",
        "description": "3D array elements with contiguous index memory and pointer lookups.",
        "default_params": {"element_size_bytes": 4, "base_address": "0x1000"},
    },
    "stack_queue": {
        "kind": "3d",
        "pack": "A",
        "description": "3D LIFO Stack and FIFO Queue push/pop operations.",
        "default_params": {"mode": "stack"},
    },
    "linked_list": {
        "kind": "3d",
        "pack": "A",
        "description": "3D singly and doubly linked nodes with next/prev pointer traversal.",
        "default_params": {"doubly_linked": False},
    },
    "binary_tree": {
        "kind": "3d",
        "pack": "A",
        "description": "3D hierarchical binary tree / BST traversal and search paths.",
        "default_params": {"traversal": "inorder"},
    },
    "graph_traversal": {
        "kind": "3d",
        "pack": "A",
        "description": "3D weighted graph with BFS, DFS, and Dijkstra shortest path highlights.",
        "default_params": {"algorithm": "bfs"},
    },
    "sorting": {
        "kind": "3d",
        "pack": "A",
        "description": "3D bars sorting comparison (Bubble, Merge, Quick Sort).",
        "default_params": {"algorithm": "bubble"},
    },
    "memory_model": {
        "kind": "3d",
        "pack": "A",
        "description": "3D stack frames, heap allocation, references, and pointer bridges.",
        "default_params": {"show_addresses": True},
    },
    "control_flow": {
        "kind": "3d",
        "pack": "A",
        "description": "A 3D ball rolls through an if/elif/else branch decision flowchart.",
        "default_params": {"condition_type": "comparison"},
    },
    "loop_iteration": {
        "kind": "3d",
        "pack": "A",
        "description": "A pointer steps through range/sequence values while loop variable and accumulators update.",
        "default_params": {"iterations": 5},
    },
    "call_stack": {
        "kind": "3d",
        "pack": "A",
        "description": "Function call frames pushing/popping with arguments, local variables, and returns.",
        "default_params": {"max_depth": 5},
    },
    "string_slicing": {
        "kind": "3d",
        "pack": "A",
        "description": "Indexed character blocks with sliding window selectors for [start:stop:step] and negative indices.",
        "default_params": {"step": 1},
    },

    # --- PACK B: Java Extras ---
    "oop_objects": {
        "kind": "3d",
        "pack": "B",
        "description": "Class blueprint to instantiated objects, inheritance trees, and polymorphism.",
        "default_params": {"class_name": "Dog", "parent_class": "Animal", "polymorphic": True},
    },
    "jvm_memory": {
        "kind": "3d",
        "pack": "B",
        "description": "JVM Eden, Survivor spaces, Tenured Old Gen, Metaspace, and GC sweep.",
        "default_params": {"eden_capacity_mb": 100, "tenure_threshold": 3, "auto_gc": False},
    },
    "exception_flow": {
        "kind": "3d",
        "pack": "B",
        "description": "Try, catch, finally path routing under thrown exceptions.",
        "default_params": {"exception_type": "ArithmeticException", "handled": True},
    },
    "hashmap_buckets": {
        "kind": "3d",
        "pack": "B",
        "description": "Hash function index hashing, bucket collision lists, and treeification.",
        "default_params": {"capacity": 8, "treeify_threshold": 8},
    },
    "thread_timeline": {
        "kind": "animation2d",
        "pack": "B",
        "description": "Multi-thread interleaving, race conditions, locks, and synchronization.",
        "default_params": {"thread_count": 2, "synchronized": True},
    },

    # --- PACK C: Full-Stack ---
    "html_css_playground": {
        "kind": "playground",
        "pack": "C",
        "description": "Sandboxed iframe HTML/CSS live preview with strict CSP.",
        "default_params": {"theme": "dark"},
    },
    "box_model_3d": {
        "kind": "3d",
        "pack": "C",
        "description": "Exploded 3D layers of Margin, Border, Padding, and Content with Flex/Grid axes.",
        "default_params": {"margin": 20, "border": 4, "padding": 16, "width": 200, "height": 120, "box_sizing": "content-box"},
    },
    "css_box_model": {
        "kind": "3d",
        "pack": "C",
        "description": "Exploded 3D layers of Margin, Border, Padding, and Content with Flex/Grid axes.",
        "default_params": {"margin": 20, "border": 4, "padding": 16, "width": 200, "height": 120, "box_sizing": "content-box"},
    },
    "dom_tree": {
        "kind": "3d",
        "pack": "C",
        "description": "Live DOM hierarchy reacting to DOM mutations and event bubbling.",
        "default_params": {"initial_nodes": 6, "allow_mutation": True},
    },
    "event_loop": {
        "kind": "animation2d",
        "pack": "C",
        "description": "JavaScript call stack, Web APIs, task queue, and microtask queue scheduler.",
        "default_params": {"microtasks": 2, "macrotasks": 2},
    },
    "http_request_flow": {
        "kind": "3d",
        "pack": "C",
        "description": "Client browser to API gateway to application server to database packet flow.",
        "default_params": {"method": "GET", "endpoint": "/api/users", "status_code": 200},
    },
    "http_request_response": {
        "kind": "3d",
        "pack": "C",
        "description": "Client browser to API gateway to application server to database packet flow.",
        "default_params": {"method": "GET", "endpoint": "/api/users", "status_code": 200},
    },
    "api_simulator": {
        "kind": "playground",
        "pack": "C",
        "description": "In-browser mock REST API with fake in-memory CRUD endpoints and status codes.",
        "default_params": {"initial_resource": "users"},
    },
    "auth_flow": {
        "kind": "animation2d",
        "pack": "C",
        "description": "JWT authentication sequence, token verification, and session storage.",
        "default_params": {"token_type": "JWT"},
    },
    "react_render": {
        "kind": "3d",
        "pack": "C",
        "description": "React component tree, Virtual DOM diffing, and selective real DOM paint.",
        "default_params": {"component_depth": 3},
    },
    "db_relations": {
        "kind": "3d",
        "pack": "C",
        "description": "Relational database tables, primary/foreign keys, and join intersection planes.",
        "default_params": {"join_type": "INNER", "show_venn": True},
    },
    "sql_joins": {
        "kind": "3d",
        "pack": "C",
        "description": "Relational database tables, primary/foreign keys, and join intersection planes.",
        "default_params": {"join_type": "INNER", "show_venn": True},
    },
    "deployment_pipeline": {
        "kind": "3d",
        "pack": "C",
        "description": "Git commit to CI test runner, Docker build, and cloud pod deployment.",
        "default_params": {"stages": 4},
    },

    # --- PACK D: Data Analyst ---
    "table_ops": {
        "kind": "table",
        "pack": "D",
        "description": "Interactive dataset with filter, sort, group by, aggregate, and join arithmetic.",
    },
    "sql_stepper": {
        "kind": "table",
        "pack": "D",
        "description": "SQL clause execution in logical order (FROM, WHERE, GROUP BY, HAVING, SELECT, LIMIT).",
    },
    "stats_calculator": {
        "kind": "table",
        "pack": "D",
        "description": "Live editable dataset with mean, median, mode, variance, and standard deviation arithmetic.",
    },
    "excel_grid": {
        "kind": "table",
        "pack": "D",
        "description": "Spreadsheet grid with formula evaluations, cell precedents, and SUMIFS/VLOOKUP.",
    },

    # --- PACK E: AI / Machine Learning ---
    "ml_pipeline": {
        "kind": "animation2d",
        "pack": "E",
        "description": "Raw data cleaning, feature engineering, train/test split, and model evaluation stages.",
    },
    "gradient_descent": {
        "kind": "3d",
        "pack": "E",
        "description": "3D loss surface with descending particle and learning rate parameter controls.",
    },
    "linear_regression_fit": {
        "kind": "animation2d",
        "pack": "E",
        "description": "Line fitting with real-time squared residual error calculations.",
    },
    "decision_tree_split": {
        "kind": "3d",
        "pack": "E",
        "description": "Decision tree node splitting with Gini impurity / entropy metrics.",
    },
    "kmeans_clusters": {
        "kind": "animation2d",
        "pack": "E",
        "description": "K-means centroid convergence iterations on 2D data points.",
    },
    "classification_boundary": {
        "kind": "animation2d",
        "pack": "E",
        "description": "Logistic regression and KNN classification decision boundary surfaces.",
    },
    "confusion_matrix": {
        "kind": "table",
        "pack": "E",
        "description": "Interactive TP/FP/TN/FN matrix with dynamic precision, recall, and F1 calculations.",
    },
    "overfitting_curve": {
        "kind": "animation2d",
        "pack": "E",
        "description": "Train vs. validation error divergence as model complexity increases.",
    },
    "neural_network": {
        "kind": "3d",
        "pack": "E",
        "description": "Multi-layer perceptron with real-number forward pass and backprop weight updates.",
    },
    "cnn_filter": {
        "kind": "animation2d",
        "pack": "E",
        "description": "Convolutional kernel sliding across pixel matrices to generate feature maps.",
    },
    "attention_heatmap": {
        "kind": "table",
        "pack": "E",
        "description": "Transformer self-attention token-to-token scaled dot-product weight matrix.",
    },
    "rag_pipeline": {
        "kind": "animation2d",
        "pack": "E",
        "description": "Query embedding, vector database cosine retrieval, context augmentation, and LLM output.",
    },
}


def is_valid_visualizer(visualizer_id: str) -> bool:
    """Checks if a visualizer ID is registered."""
    return visualizer_id in VISUALIZER_REGISTRY


def get_visualizer_kind(visualizer_id: str) -> VisualizerKind | None:
    """Returns the kind ('3d', 'trace', 'table', 'animation2d', 'playground') of a registered visualizer."""
    entry = VISUALIZER_REGISTRY.get(visualizer_id)
    return entry["kind"] if entry else None


def get_visualizer_metadata(visualizer_id: str) -> dict | None:
    """Returns metadata (kind, pack, description, default_params) for a registered visualizer."""
    return VISUALIZER_REGISTRY.get(visualizer_id)


def list_visualizers(pack: str | None = None) -> dict[str, dict]:
    """Returns all registered visualizers, optionally filtered by pack."""
    if pack:
        return {k: v for k, v in VISUALIZER_REGISTRY.items() if v.get("pack") == pack}
    return VISUALIZER_REGISTRY

