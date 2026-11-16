"""OpportunityAI 4-Tier Pedagogy Registry.

Provides four genuinely distinct educational tiers for concepts:
1. Beginner: Intuitive real-world analogy, plain English, zero jargon, prerequisite bridge.
2. Intermediate: Standard production implementation, line-by-line syntax walkthrough.
3. Advanced: Edge cases, memory model, performance trade-offs, architecture patterns.
4. Master: Runtime engine internals, bytecode opcodes, compiler optimizations.
"""

from dataclasses import dataclass, field
from typing import Any, Literal, Optional

PedagogyTier = Literal["beginner", "intermediate", "advanced", "master"]


@dataclass
class TierContent:
    tier: PedagogyTier
    title: str
    headline: str
    core_explanation: str
    mental_model_analogy: Optional[str] = None
    code_example: Optional[str] = None
    expected_output: Optional[str] = None
    visualizer_id: Optional[str] = None
    visualizer_params: dict[str, Any] = field(default_factory=dict)
    key_invariants: list[str] = field(default_factory=list)
    common_pitfalls: list[str] = field(default_factory=list)
    internals_deep_dive: Optional[dict[str, Any]] = None


PEDAGOGY_CATALOG: dict[str, dict[PedagogyTier, TierContent]] = {
    # -------------------------------------------------------------------------
    # 1. JAVASCRIPT / WEB: LEXICAL CLOSURES
    # -------------------------------------------------------------------------
    "js_closures": {
        "beginner": TierContent(
            tier="beginner",
            title="The Backpack & The Secret Box",
            headline="Functions pack their own memory backpack when they are created.",
            core_explanation=(
                "Imagine you are given a secret backpack when leaving home. Inside is a notebook containing your home address. "
                "Even if your home is locked up and you travel to a distant city, you can always reach into your backpack to read that address. "
                "In programming, when a function is born inside another function, it takes a 'backpack' (called a Closure) "
                "containing all the variables from its birthplace. Even after the outer function finishes, the inner function still carries that backpack."
            ),
            mental_model_analogy="A backpack containing outer-scope variables that stays attached to the inner function wherever it goes.",
            code_example=(
                "function createBackpack() {\n"
                "  let secretItem = 'Golden Key'; // Put into the backpack\n"
                "  \n"
                "  return function checkBackpack() {\n"
                "    console.log('Found in backpack:', secretItem);\n"
                "  };\n"
                "}\n\n"
                "const openBag = createBackpack();\n"
                "openBag(); // Prints: Found in backpack: Golden Key"
            ),
            expected_output="Found in backpack: Golden Key",
            visualizer_id="lexical_scope_closure",
            visualizer_params={"mode": "backpack_analogy"},
            key_invariants=[
                "Inner functions can see outer function variables.",
                "Outer function variables stay alive as long as the inner function exists.",
            ],
            common_pitfalls=[
                "Thinking variables disappear as soon as the outer function finishes executing.",
            ],
        ),
        "intermediate": TierContent(
            tier="intermediate",
            title="Lexical Scope & Enclosing Environment Records",
            headline="Functions retain references to their outer lexical environment.",
            core_explanation=(
                "In JavaScript, functions form closures around their lexical scope. When an outer function executes, "
                "it creates a Lexical Environment Record on the heap. If an inner function is returned or passed as a callback, "
                "it retains an internal reference ([[Environment]]) to that environment record. "
                "This allows data encapsulation and private state without classes."
            ),
            code_example=(
                "function makeCounter(initialValue = 0) {\n"
                "  let count = initialValue; // Private encapsulated state\n"
                "  \n"
                "  return {\n"
                "    increment: () => ++count,\n"
                "    decrement: () => --count,\n"
                "    getValue: () => count,\n"
                "  };\n"
                "}\n\n"
                "const counter = makeCounter(10);\n"
                "console.log(counter.increment()); // 11\n"
                "console.log(counter.getValue());  // 11"
            ),
            expected_output="11\n11",
            visualizer_id="lexical_scope_closure",
            visualizer_params={"mode": "standard_execution"},
            key_invariants=[
                "Scope is determined at author time (lexical), not at invocation time.",
                "Encapsulated variables are truly private and inaccessible from outside.",
            ],
            common_pitfalls=[
                "Accidentally sharing a loop counter variable when declared with 'var' instead of 'let'.",
            ],
        ),
        "advanced": TierContent(
            tier="advanced",
            title="Memory Retention, Shared Scope Contexts & Leaks",
            headline="Multiple closures in the same scope share a single heap Context object.",
            core_explanation=(
                "V8 and SpiderMonkey optimize closures by grouping all captured variables in a single scope into a shared heap 'Context' object. "
                "If closure A retains a massive 50MB array and sibling closure B only needs a 4-byte integer, "
                "keeping closure B alive on a global listener will keep the ENTIRE Context (including the 50MB buffer) reachable, "
                "preventing garbage collection unless explicit nullification is performed."
            ),
            code_example=(
                "function setupListeners() {\n"
                "  const hugeBuffer = new Array(1_000_000).fill('data'); // 8MB+\n"
                "  const id = 42;\n"
                "  \n"
                "  // Leaking closure: even though onTick only uses 'id', \n"
                "  // it shares the same Context object holding hugeBuffer!\n"
                "  window.addEventListener('resize', () => console.log('ID:', id));\n"
                "}\n"
                "// Fix: Decouple scope or nullify hugeBuffer when no longer needed."
            ),
            visualizer_id="lexical_scope_closure",
            visualizer_params={"mode": "heap_shared_context", "show_gc": True},
            key_invariants=[
                "Closures capture variables by reference, not by value copy.",
                "Sibling closures share heap context objects.",
            ],
            common_pitfalls=[
                "Retaining unwanted memory via long-lived DOM event listeners or timers holding closures.",
            ],
        ),
        "master": TierContent(
            tier="master",
            title="V8 Ignition Bytecode & Heap Context Allocation",
            headline="Compiler opcodes: CreateFunctionContext, PushContext, LdaContextSlot.",
            core_explanation=(
                "At the compiler level, V8's parser analyzes variable usage. If a variable escapes the stack frame, "
                "V8 emits Ignition bytecode instruction 'CreateFunctionContext [slot_count]'. "
                "When the inner function accesses that variable, it does not perform dynamic name resolution; "
                "it emits 'LdaContextSlot [context_reg], [slot_index], [depth]', accessing the heap offset in O(1) constant time."
            ),
            code_example=(
                "// Disassembled V8 Ignition Bytecode for closure variable read:\n"
                "// LdaContextSlot <context>, [slot_index=4], [depth=1]\n"
                "// Star r0\n"
                "// Return"
            ),
            visualizer_id="lexical_scope_closure",
            visualizer_params={"mode": "v8_bytecode_inspector"},
            internals_deep_dive={
                "v8_opcodes": ["CreateFunctionContext", "PushContext", "LdaContextSlot", "StaContextSlot"],
                "memory_alignment": "Managed Heap Context pointers aligned to 64-bit word boundaries with tagged pointers.",
            },
        ),
    },

    # -------------------------------------------------------------------------
    # 2. SQL / DATABASE: RELATIONAL JOINS
    # -------------------------------------------------------------------------
    "sql_joins": {
        "beginner": TierContent(
            tier="beginner",
            title="The ID-Badge Matching Game",
            headline="Matching students to clubs using student ID numbers.",
            core_explanation=(
                "Imagine you have two paper lists: List A has Student Names with their Student IDs. "
                "List B has Club Names with the Leader's Student ID. "
                "An INNER JOIN is like finding only the students whose ID appears on BOTH lists. "
                "A LEFT JOIN keeps every single student from List A, and if they don't lead a club, writes 'None' beside their name."
            ),
            mental_model_analogy="Matching two paper rosters side-by-side using a shared ID badge number.",
            code_example=(
                "-- Find only students who lead a club:\n"
                "SELECT students.name, clubs.club_name\n"
                "FROM students\n"
                "INNER JOIN clubs ON students.id = clubs.leader_id;"
            ),
            expected_output="Alice | Chess Club\nBob   | Coding Club",
            visualizer_id="sql_joins",
            visualizer_params={"join_type": "INNER"},
            key_invariants=["Joins connect two tables using matching values in shared columns."],
            common_pitfalls=["Forgetting the ON clause and creating an accidental cross product."],
        ),
        "intermediate": TierContent(
            tier="intermediate",
            title="Relational Algebra & Outer Join Projections",
            headline="Explicit INNER, LEFT, RIGHT, and FULL outer join mechanics.",
            core_explanation=(
                "SQL Joins combine columns from one or more tables based on a related predicate. "
                "INNER JOIN returns rows where the join predicate evaluates to TRUE. "
                "LEFT OUTER JOIN returns all rows from the left relation, padding right-relation attributes with NULL "
                "when no match satisfies the ON predicate."
            ),
            code_example=(
                "SELECT e.emp_id, e.name, d.dept_name\n"
                "FROM employees e\n"
                "LEFT JOIN departments d ON e.dept_id = d.dept_id;"
            ),
            expected_output="1 | Alice   | Engineering\n2 | Bob     | Design\n3 | Charlie | NULL",
            visualizer_id="sql_joins",
            visualizer_params={"join_type": "LEFT"},
            key_invariants=[
                "ON filters rows before the join; WHERE filters rows after outer-join null extension."
            ],
            common_pitfalls=[
                "Placing right-table filter predicates in the WHERE clause of a LEFT JOIN, turning it into an accidental INNER JOIN."
            ],
        ),
        "advanced": TierContent(
            tier="advanced",
            title="Query Optimizer Algorithms: Nested Loop, Hash & Merge Joins",
            headline="How the relational query engine physically joins rows on disk and memory.",
            core_explanation=(
                "The database query planner selects an execution algorithm based on table statistics: "
                "1. Nested Loop Join: O(N * M) or O(N log M) with index; optimal for small outer tables with indexed inner tables. "
                "2. Hash Join: Builds an in-memory hash table on the smaller table in O(N), then probes in O(M); optimal for large unsorted datasets. "
                "3. Sort-Merge Join: Sorts both relations on join key, then steps sequentially; optimal when both inputs are pre-indexed."
            ),
            code_example=(
                "EXPLAIN QUERY PLAN\n"
                "SELECT e.name, d.dept_name\n"
                "FROM employees e\n"
                "JOIN departments d ON e.dept_id = d.dept_id;\n"
                "-- Output indicates: SCAN e, SEARCH d USING AUTOMATIC COVERING INDEX"
            ),
            visualizer_id="sql_joins",
            visualizer_params={"join_type": "HASH_JOIN_EXPLAIN"},
            key_invariants=["Index on the foreign key turns O(N*M) full table scans into O(N log M) index seeks."],
            common_pitfalls=["Joining on unindexed foreign keys causing catastrophic disk I/O bottlenecks."],
        ),
        "master": TierContent(
            tier="master",
            title="B-Tree Index Traversals & Distributed Partition Joins",
            headline="B-Tree leaf page seeks and distributed shuffle hash joins across cluster nodes.",
            core_explanation=(
                "At the storage engine layer, index seeks traverse B-Tree internal nodes down to leaf pages in O(log B(N)) I/O ops. "
                "In distributed databases (PostgreSQL clusters, Spark, CockroachDB), joins require network data shuffling "
                "to re-partition rows with identical join keys onto the same executor before local hash matching."
            ),
            code_example=(
                "// Distributed Join Plan:\n"
                "// Exchange(HashPartitioning[dept_id])\n"
                "// HashJoin(keys=[e.dept_id == d.dept_id], type=Inner)"
            ),
            visualizer_id="sql_joins",
            visualizer_params={"join_type": "DISTRIBUTED_SHUFFLE"},
        ),
    },

    # -------------------------------------------------------------------------
    # 3. HTML/CSS: BOX MODEL & LAYOUT
    # -------------------------------------------------------------------------
    "css_box_model": {
        "beginner": TierContent(
            tier="beginner",
            title="The Picture Frame Analogy",
            headline="Content is the photo, padding is the matting, border is the frame, margin is the wall space.",
            core_explanation=(
                "Think of every website element as a framed picture hanging on a wall: "
                "1. Content: The actual photo in the middle. "
                "2. Padding: The cardboard matting around the photo. "
                "3. Border: The physical wooden frame holding it together. "
                "4. Margin: The empty wall space keeping it away from other frames."
            ),
            mental_model_analogy="A framed picture: Content (photo) -> Padding (matting) -> Border (frame) -> Margin (wall gap).",
            code_example=(
                ".card {\n"
                "  width: 200px;\n"
                "  padding: 20px; /* Space inside the frame */\n"
                "  border: 4px solid black; /* The frame */\n"
                "  margin: 30px; /* Space outside the frame */\n"
                "}"
            ),
            visualizer_id="css_box_model",
            visualizer_params={"mode": "beginner_layers"},
            key_invariants=["Padding is INSIDE the border; Margin is OUTSIDE the border."],
            common_pitfalls=["Confusing padding with margin when trying to create space between sibling elements."],
        ),
        "intermediate": TierContent(
            tier="intermediate",
            title="Box-Sizing Invariants: Content-Box vs. Border-Box",
            headline="Total rendered width calculation: content-box expands; border-box absorbs.",
            core_explanation=(
                "By default in CSS (box-sizing: content-box), the 'width' property applies ONLY to the content. "
                "Adding padding and borders increases the element's actual rendered width on the screen: "
                "Total Width = width + left/right padding + left/right border. "
                "With 'box-sizing: border-box', the declared width includes padding and border, preventing layout breaks."
            ),
            code_example=(
                "/* Modern CSS Reset Invariant */\n"
                "*, *::before, *::after {\n"
                "  box-sizing: border-box;\n"
                "}\n\n"
                ".box {\n"
                "  width: 300px; /* Stays exactly 300px on screen regardless of padding! */\n"
                "  padding: 24px;\n"
                "  border: 2px solid #0284c7;\n"
                "}"
            ),
            visualizer_id="css_box_model",
            visualizer_params={"mode": "box_sizing_toggle"},
            key_invariants=["border-box absorbs padding and border into the specified width."],
            common_pitfalls=["Forgetting box-sizing: border-box and causing elements with 100% width + padding to overflow their parent."],
        ),
        "advanced": TierContent(
            tier="advanced",
            title="Margin Collapsing, Block Formatting Contexts & Stacking",
            headline="Vertical margin collapsing rules and how BFCs isolate box calculation.",
            core_explanation=(
                "Adjacent vertical margins collapse into a single margin equal to max(margin_top, margin_bottom). "
                "Margin collapsing does NOT occur on horizontal margins, flex items, grid items, or elements creating a "
                "Block Formatting Context (overflow: hidden, display: flow-root)."
            ),
            code_example=(
                ".p1 { margin-bottom: 30px; }\n"
                ".p2 { margin-top: 20px; }\n"
                "/* Rendered vertical distance is 30px, NOT 50px (collapsed!) */\n\n"
                "/* Prevent collapse: */\n"
                ".parent { display: flow-root; }"
            ),
            visualizer_id="css_box_model",
            visualizer_params={"mode": "margin_collapse"},
        ),
        "master": TierContent(
            tier="master",
            title="Browser Layout Engine: Inline Formatting Context & Subpixel Snapping",
            headline="Blink LayoutNG geometry calculation and subpixel fractional layout rounding.",
            core_explanation=(
                "In modern Blink/Gecko rendering engines, LayoutNG performs fragmentation and inline layout. "
                "Layout coordinates use 64-bit fixed-point units (LayoutUnits, 1/64th of a pixel). "
                "During paint rasterization, subpixel rounding snaps borders to physical display pixel grids, "
                "which can cause 1px alignment jitter on high-DPI displays if box dimensions are fractional."
            ),
            visualizer_id="css_box_model",
            visualizer_params={"mode": "subpixel_raster_grid"},
        ),
    },
}


def get_pedagogy_content(concept_key: str, tier: PedagogyTier = "intermediate") -> Optional[TierContent]:
    """Retrieves the pedagogy content for a concept at the designated tier with fallback."""
    concept_tiers = PEDAGOGY_CATALOG.get(concept_key)
    if not concept_tiers:
        # Fallback to general concept matching if exact key not found
        for k, tiers in PEDAGOGY_CATALOG.items():
            if k in concept_key or concept_key in k:
                return tiers.get(tier, tiers.get("intermediate"))
        return None
    return concept_tiers.get(tier, concept_tiers.get("intermediate"))
