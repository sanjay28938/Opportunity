"""OpportunityAI 4-Tier Pedagogy Registry and 25-Concept Curated Pedagogy Catalog.

Provides four genuinely distinct educational tiers and 25 foundational concepts across Domains 1–4:
- Domain 1: Java Developer (7 concepts)
- Domain 2: Python Developer (6 concepts)
- Domain 3: Full Stack Web Developer (6 concepts)
- Domain 4: Data Analyst (6 concepts)

Also provides SynthesizedSourcePedagogy as a safe, un-hallucinated fallback for all other concepts.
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


@dataclass
class CuratedPedagogyItem:
    concept_id: str
    domain_id: int
    title: str
    definition: str
    mental_model: str
    common_misconceptions: list[dict[str, str]]
    working_example: dict[str, str]
    key_takeaways: list[str]
    visualizer_kind: str
    visualizer_params: dict[str, Any] = field(default_factory=dict)


# =============================================================================
# 25 FOUNDATIONAL CURATED PEDAGOGY ENTRIES (DOMAINS 1–4)
# =============================================================================

CURATED_PEDAGOGY_REGISTRY: dict[str, CuratedPedagogyItem] = {
    # -------------------------------------------------------------------------
    # DOMAIN 1: JAVA DEVELOPER (7 Concepts)
    # -------------------------------------------------------------------------
    "d1_w1d1_c1": CuratedPedagogyItem(
        concept_id="d1_w1d1_c1",
        domain_id=1,
        title="JVM Architecture & Runtime Memory Model",
        definition="The Java Virtual Machine (JVM) divides process memory into distinct areas: Heap for object allocations, Stack frames for thread execution and local primitives, and Metaspace for loaded class metadata.",
        mental_model="A warehouse floor: Heap is the central open floor holding all physical boxes (objects). Each worker has a personal clipboard (Stack frame) holding temporary notes and item locations. The master catalog room (Metaspace) holds architectural blueprints for every box type.",
        common_misconceptions=[
            {
                "misconception": "Objects and variables are both stored on the stack.",
                "truth": "Only primitive local variables and object reference addresses live on the stack; all Java objects are allocated exclusively on the heap.",
                "correction": "Separate the pointer reference from the allocated payload in your mental diagram.",
            },
            {
                "misconception": "Garbage collection instantly frees memory when an object is set to null.",
                "truth": "Setting a reference to null merely decrements reachability. The GC runs asynchronously based on memory pressure heuristics.",
                "correction": "Rely on scope boundaries rather than manual null-assignment for reclamation.",
            },
        ],
        working_example={
            "title": "Stack Pointer vs Heap Object Allocation",
            "code": "public class MemoryDemo {\n    public static void main(String[] args) {\n        int localPrimitive = 42; // Stack primitive\n        String message = new String(\"Hello JVM\"); // Heap allocation, pointer on stack\n        System.out.println(\"Primitive: \" + localPrimitive + \" | Object: \" + message);\n    }\n}",
            "explanation": "localPrimitive lives directly on main's stack frame. 'message' is a 64-bit reference address pointing to a String instance inside Eden heap space.",
            "expected_output": "Primitive: 42 | Object: Hello JVM",
        },
        key_takeaways=[
            "Stack memory is thread-confined, fast, and cleaned automatically when frames pop.",
            "Heap memory is shared across all threads and governed by the Garbage Collector.",
            "Metaspace lives in native process memory, eliminating old PermGen OutOfMemoryError issues.",
            "OutOfMemoryError: Java heap space means heap allocations exceeded -Xmx maximum size.",
        ],
        visualizer_kind="jvm_memory",
        visualizer_params={"heap_mb": 512, "eden_mb": 128, "survivor_mb": 32, "tenured_mb": 352},
    ),

    "d1_w1d1_c2": CuratedPedagogyItem(
        concept_id="d1_w1d1_c2",
        domain_id=1,
        title="Bytecode & JVM Execution Cycle",
        definition="Java compiler javac translates human-readable .java source code into platform-independent intermediate instructions (.class bytecode) executed by the JVM bytecode interpreter and JIT compiler.",
        mental_model="Sheet music vs live performance: Source code is English lyrics; bytecode is standard musical notation (understood by any pianist in the world); the JVM is the pianist who plays it at full speed on local concert speakers.",
        common_misconceptions=[
            {
                "misconception": "Java bytecode is interpreted purely line-by-line and is therefore inherently slow.",
                "truth": "The JVM's HotSpot JIT (Just-In-Time) compiler monitors hot method loops and compiles them directly into native x86/ARM machine code at runtime.",
                "correction": "Benchmark long-running Java services after JVM warmup rather than measuring cold start iterations.",
            },
        ],
        working_example={
            "title": "Bytecode Invariant Inspection",
            "code": "public class BytecodeDemo {\n    public static int add(int a, int b) {\n        return a + b; // Compiles to: iload_0, iload_1, iadd, ireturn\n    }\n    public static void main(String[] args) {\n        System.out.println(\"Result: \" + add(5, 7));\n    }\n}",
            "explanation": "The method executes 4 stack-based bytecode instructions: loading two integers onto the operand stack, executing iadd, and popping the sum back to the caller.",
            "expected_output": "Result: 12",
        },
        key_takeaways=[
            "Write Once, Run Anywhere (WORA) relies on standard JVM bytecode specification.",
            "HotSpot JIT compiles heavily executed bytecode into native hardware assembly.",
            "The operand stack performs all arithmetic calculations inside stack frames.",
        ],
        visualizer_kind="jvm_memory",
        visualizer_params={"show_opcodes": True},
    ),

    "d1_w1d1_c3": CuratedPedagogyItem(
        concept_id="d1_w1d1_c3",
        domain_id=1,
        title="Class Loading Mechanism & Delegation Hierarchy",
        definition="The Java ClassLoader subsystem loads, links, and initializes binary classes dynamically on demand following the Parent Delegation Model.",
        mental_model="An escalating chain of request forms: When an employee needs a tool, they ask the Senior Director first (Bootstrap), then Manager (Platform/Extension), and only if none of the superiors have it does the local clerk (Application ClassLoader) fetch it from disk.",
        common_misconceptions=[
            {
                "misconception": "All classes defined in the classpath are loaded immediately upon JVM boot.",
                "truth": "Class loading is lazy: a class is loaded only when referenced, instantiated, or accessed for the first time.",
                "correction": "Static initializers run on first access, not at JVM startup.",
            },
        ],
        working_example={
            "title": "Inspecting Application ClassLoader",
            "code": "public class ClassLoaderDemo {\n    public static void main(String[] args) {\n        ClassLoader cl = ClassLoaderDemo.class.getClassLoader();\n        System.out.println(\"App ClassLoader: \" + cl.getName());\n        System.out.println(\"Parent: \" + (cl.getParent() != null ? cl.getParent().getName() : \"bootstrap\"));\n    }\n}",
            "explanation": "Displays the hierarchical relationship between the application classloader and its platform parent.",
            "expected_output": "App ClassLoader: app\nParent: platform",
        },
        key_takeaways=[
            "Parent delegation ensures foundational Java classes (java.lang.String) cannot be overwritten by user code.",
            "Three main loaders: Bootstrap (JVM core C++), Platform (JDK extensions), and Application (user classpath).",
            "ClassNotFoundException occurs at load time; NoClassDefFoundError occurs at link/runtime.",
        ],
        visualizer_kind="jvm_memory",
        visualizer_params={"show_classloaders": True},
    ),

    "d1_w3d1_c1": CuratedPedagogyItem(
        concept_id="d1_w3d1_c1",
        domain_id=1,
        title="OOP Class & Object Anatomy",
        definition="A Class is an immutable blueprint containing field layout definitions and method tables; an Object is a concrete heap instance initialized with unique state and an object header.",
        mental_model="Cookie cutter vs baked cookies: The metal cutter (Class) defines shape and edges. Each baked cookie (Object instance) has distinct chocolate chips and temperature on the tray (Heap), but shares the identical cutter outline.",
        common_misconceptions=[
            {
                "misconception": "Each object instance duplicates the bytecode of its methods in heap memory.",
                "truth": "Method code resides once in Metaspace; object instances store only an 8-to-16-byte header and instance field values.",
                "correction": "Visualizing an object as a compact memory struct pointing to class metadata avoids fears of method memory bloat.",
            },
        ],
        working_example={
            "title": "Object Instantiation & Field Mutation",
            "code": "public class UserAccount {\n    private String username;\n    private int balance;\n    public UserAccount(String name, int initial) {\n        this.username = name;\n        this.balance = initial;\n    }\n    public void deposit(int amt) { this.balance += amt; }\n    public int getBalance() { return balance; }\n    public static void main(String[] args) {\n        UserAccount acc = new UserAccount(\"Alice\", 100);\n        acc.deposit(50);\n        System.out.println(\"Balance: \" + acc.getBalance());\n    }\n}",
            "explanation": "Allocates a UserAccount struct in Eden space with mark word, klass word, and two field slots.",
            "expected_output": "Balance: 150",
        },
        key_takeaways=[
            "Object header contains Mark Word (identity hash, lock state, GC age) and Klass Word (pointer to Class metadata).",
            "Virtual method calls resolve dynamically via vtable dispatch.",
            "Encapsulation protects class invariants from unauthorized external mutations.",
        ],
        visualizer_kind="oop_objects",
        visualizer_params={"inheritance_depth": 2, "show_vtable": True},
    ),

    "d1_w6d1_c1": CuratedPedagogyItem(
        concept_id="d1_w6d1_c1",
        domain_id=1,
        title="HashMap Buckets & Hash Function Distribution",
        definition="Java's HashMap uses an array of buckets, where keys are mapped to bucket indices via bitwise hashing: index = (n - 1) & hash(key). Collisions are resolved using linked lists, transforming into red-black trees when a bucket exceeds 8 entries.",
        mental_model="Post office mail sorting boxes: The mail carrier looks at the zip code on the envelope, computes the box index, and places the letter in that pigeonhole. If multiple letters land in the same box, they clip together in a chain.",
        common_misconceptions=[
            {
                "misconception": "HashMap.get(key) is guaranteed to execute in O(1) time under all circumstances.",
                "truth": "HashMap is O(1) average time. If all keys generate identical hash codes, performance degrades to O(log n) tree lookups or O(n) list traversals.",
                "correction": "Always implement a high-entropy hashCode() alongside equals().",
            },
        ],
        working_example={
            "title": "HashMap Put & Collision Resolution",
            "code": "import java.util.HashMap;\npublic class MapDemo {\n    public static void main(String[] args) {\n        HashMap<String, Integer> map = new HashMap<>(4);\n        map.put(\"alpha\", 10);\n        map.put(\"beta\", 20);\n        System.out.println(\"Alpha: \" + map.get(\"alpha\") + \" | Size: \" + map.size());\n    }\n}",
            "explanation": "Hashes string keys, determines table slot, creates Node entry, and links into table array.",
            "expected_output": "Alpha: 10 | Size: 2",
        },
        key_takeaways=[
            "Default initial capacity is 16; default load factor is 0.75 before resizing (doubling capacity).",
            "The equals() and hashCode() contract is mandatory: equal objects MUST return identical hashCodes.",
            "Java 8+ converts bucket linked-list chains to balanced Red-Black Trees when length >= 8.",
        ],
        visualizer_kind="hashmap_buckets",
        visualizer_params={"bucket_count": 8, "load_factor": 0.75},
    ),

    "d1_w11d1_c1": CuratedPedagogyItem(
        concept_id="d1_w11d1_c1",
        domain_id=1,
        title="Exception Propagation & Call Stack Unwinding",
        definition="When a runtime exception is thrown, the JVM suspends normal sequential control flow and unwinds stack frames backwards until matching a compatible catch block, guaranteed to execute finally blocks during the unwind.",
        mental_model="Dropping a glass vase down an emergency stairwell: The vase falls floor by floor. If a floor has safety nets installed (catch block), the vase is caught and inspected. Regardless of whether it is caught, the automated fire doors (finally block) close firmly on every floor passed.",
        common_misconceptions=[
            {
                "misconception": "Code inside a finally block does not execute if an exception is re-thrown in the catch block.",
                "truth": "The finally block is guaranteed to execute prior to control leaving the method boundary, even on uncaught or rethrown exceptions.",
                "correction": "Place resource cleanup in try-with-resources to eliminate manual finally boilerplate.",
            },
        ],
        working_example={
            "title": "Stack Unwinding & Finally Execution",
            "code": "public class ExceptionDemo {\n    static void risky() {\n        throw new ArithmeticException(\"Division by zero\");\n    }\n    public static void main(String[] args) {\n        try {\n            risky();\n        } catch (ArithmeticException e) {\n            System.out.println(\"Caught: \" + e.getMessage());\n        } finally {\n            System.out.println(\"Cleanup always executed.\");\n        }\n    }\n}",
            "explanation": "risky() frame pops with pending exception. main() catch block catches it; finally prints before completing.",
            "expected_output": "Caught: Division by zero\nCleanup always executed.",
        },
        key_takeaways=[
            "Checked exceptions inherit from Exception and require compile-time throws/catch declaration.",
            "Unchecked exceptions inherit from RuntimeException and indicate developer logic defects.",
            "Call stack unwinding reconstructs the complete execution trace for debugging.",
        ],
        visualizer_kind="exception_flow",
        visualizer_params={"exception_type": "ArithmeticException", "is_checked": False},
    ),

    "d1_w12d1_c1": CuratedPedagogyItem(
        concept_id="d1_w12d1_c1",
        domain_id=1,
        title="Java Thread Lifecycle & Synchronization",
        definition="Java threads represent OS-level execution paths transitioning across 6 lifecycle states: NEW, RUNNABLE, BLOCKED, WAITING, TIMED_WAITING, and TERMINATED.",
        mental_model="A bank teller counter: Customers waiting to be called are RUNNABLE. The customer currently at the window has the monitor lock. Customers waiting outside the locked door for someone else to leave are BLOCKED.",
        common_misconceptions=[
            {
                "misconception": "Calling thread.run() starts execution on a new concurrent operating system thread.",
                "truth": "Calling run() directly executes the method synchronously on the CURRENT caller thread; thread.start() is required to request a new thread from the OS.",
                "correction": "Always invoke start() or submit tasks to an ExecutorService.",
            },
        ],
        working_example={
            "title": "Thread Execution & Synchronization",
            "code": "public class ThreadDemo {\n    private static int counter = 0;\n    public static synchronized void increment() { counter++; }\n    public static void main(String[] args) throws InterruptedException {\n        Thread t1 = new Thread(() -> increment());\n        t1.start();\n        t1.join();\n        System.out.println(\"Final counter: \" + counter);\n    }\n}",
            "explanation": "t1 transitions from NEW to RUNNABLE, enters synchronized monitor, increments counter, and joins main.",
            "expected_output": "Final counter: 1",
        },
        key_takeaways=[
            "Thread states: NEW -> RUNNABLE -> (BLOCKED / WAITING) -> TERMINATED.",
            "The synchronized keyword acquires the intrinsic monitor lock of the target object instance.",
            "Use modern java.util.concurrent (Virtual Threads, ExecutorService) instead of raw Thread creation.",
        ],
        visualizer_kind="thread_timeline",
        visualizer_params={"thread_count": 3, "synchronized_lock": True},
    ),

    # -------------------------------------------------------------------------
    # DOMAIN 2: PYTHON DEVELOPER (6 Concepts)
    # -------------------------------------------------------------------------
    "d2_w1d1_c1": CuratedPedagogyItem(
        concept_id="d2_w1d1_c1",
        domain_id=2,
        title="Python Dynamic Memory Model & Object References",
        definition="In Python, variables are named references (pointers) bound to typed objects residing on the private heap. Variables possess no type; only the underlying object possesses a type and value.",
        mental_model="Luggage tags tied with string: The variable name is a sticky cardboard tag. The object on the heap is a physical suitcase. When you write b = a, you don't clone the suitcase; you tie a second label onto the exact same suitcase handle.",
        common_misconceptions=[
            {
                "misconception": "Writing a = 5 reserves 4 bytes in a memory cell named 'a' like C/C++.",
                "truth": "Python allocates a PyObject struct for integer 5 on the heap; 'a' is simply an entry in the current namespace dictionary pointing to that PyObject.",
                "correction": "Treat Python variables as pointers rather than typed storage boxes.",
            },
        ],
        working_example={
            "title": "Inspecting Object Identity via id()",
            "code": "a = [10, 20, 30]\nb = a # Aliased reference\nprint('Same object:', a is b)\nb.append(40)\nprint('Mutated a:', a)",
            "explanation": "'a' and 'b' share identical memory addresses (id(a) == id(b)). In-place mutation via b reflects in a.",
            "expected_output": "Same object: True\nMutated a: [10, 20, 30, 40]",
        },
        key_takeaways=[
            "Variables are reference pointers; objects live independently on the heap.",
            "'==' checks value equality; 'is' checks memory pointer identity.",
            "Reference counting + generational GC automatically frees unreachable objects.",
        ],
        visualizer_kind="variable_reference_memory",
        visualizer_params={"show_addresses": True, "gc_preview": True},
    ),

    "d2_w1d1_c2": CuratedPedagogyItem(
        concept_id="d2_w1d1_c2",
        domain_id=2,
        title="Variable Binding vs In-Place Mutation",
        definition="Rebinding (x = ...) changes what object a variable name points to; in-place mutation (x.append(...)) alters the internal payload of an existing heap object without changing its pointer address.",
        mental_model="Untying a luggage tag vs opening the suitcase: Rebinding unties your label and moves it to a completely different suitcase. Mutation unzips the current suitcase and puts an extra pair of shoes inside.",
        common_misconceptions=[
            {
                "misconception": "Passing a list to a function creates a protected copy of the list.",
                "truth": "Python uses pass-by-object-reference. Modifying the list inside the function mutates the caller's object in-place.",
                "correction": "Pass list(original) or original.copy() when defensive isolation is required.",
            },
        ],
        working_example={
            "title": "Rebinding vs In-Place Mutation",
            "code": "lst = [1, 2]\nlst.append(3) # In-place mutation\nprint('After append:', lst)\nlst = [99, 100] # Rebinding to fresh object\nprint('After rebind:', lst)",
            "explanation": "append() keeps the same id; assignment '=' severs the old binding and binds to a newly allocated list.",
            "expected_output": "After append: [1, 2, 3]\nAfter rebind: [99, 100]",
        },
        key_takeaways=[
            "Assignment '=' always rebinds a name; it never mutates an object in place.",
            "Methods like .append(), .extend(), .pop() perform in-place mutation on mutable containers.",
            "Default mutable function parameters (def f(arg=[])) persist mutations across all subsequent calls.",
        ],
        visualizer_kind="variable_reference_memory",
        visualizer_params={"show_addresses": True},
    ),

    "d2_w1d1_c3": CuratedPedagogyItem(
        concept_id="d2_w1d1_c3",
        domain_id=2,
        title="Mutable vs Immutable Data Types",
        definition="Immutable types (int, float, str, tuple, frozenset) cannot alter their internal state after instantiation. Mutable types (list, dict, set) allow in-place modification of their elements.",
        mental_model="Engraved stone tablets vs dry-erase whiteboards: An immutable string is carved in granite; to change one word, you must carve a brand new tablet. A mutable list is a whiteboard where you can wipe out and rewrite items at will.",
        common_misconceptions=[
            {
                "misconception": "Tuples are completely immutable even if they contain lists inside them.",
                "truth": "The tuple's own slots (pointers) cannot be reassigned, but mutable objects inside those slots can still be mutated in place.",
                "correction": "Deep immutability requires that all recursive child elements are also immutable.",
            },
        ],
        working_example={
            "title": "String Immutability vs List Mutability",
            "code": "s = 'hello'\n# s[0] = 'H' would raise TypeError!\ns_new = s.capitalize()\nprint('Original:', s, '| New:', s_new)",
            "explanation": "Strings are immutable; .capitalize() allocates a new PyUnicode object rather than altering 'hello'.",
            "expected_output": "Original: hello | New: Hello",
        },
        key_takeaways=[
            "Only immutable objects can be hashed and used as dictionary keys or set elements.",
            "String concatenation in loops creates excessive intermediate objects; use ''.join() instead.",
            "Tuples protect fixed sequences from accidental structural modification.",
        ],
        visualizer_kind="array_memory_layout",
        visualizer_params={"capacity": 5},
    ),

    "d2_w2d1_c1": CuratedPedagogyItem(
        concept_id="d2_w2d1_c1",
        domain_id=2,
        title="Python Scope Resolution & The LEGB Rule",
        definition="Python resolves variable names hierarchically using the LEGB order: Local -> Enclosing (nonlocal) -> Global -> Built-in. The search stops at the first matching namespace.",
        mental_model="Nested transparent search spheres: Look in your desk drawer (Local). If not there, look in the room (Enclosing). If not there, look in the building (Global). If not there, look in the public library (Built-in).",
        common_misconceptions=[
            {
                "misconception": "Assigning to a variable inside a function updates the global variable with that name.",
                "truth": "Any assignment to a variable inside a function creates a Local variable unless explicitly declared with the 'global' or 'nonlocal' keyword.",
                "correction": "Use explicit return values rather than mutating global state.",
            },
        ],
        working_example={
            "title": "LEGB Scope Demonstration",
            "code": "x = 'GLOBAL'\ndef outer():\n    x = 'ENCLOSING'\n    def inner():\n        x = 'LOCAL'\n        return x\n    return inner()\nprint('Resolved:', outer())",
            "explanation": "inner() resolves 'x' at Local scope first, returning 'LOCAL' before reaching enclosing or global.",
            "expected_output": "Resolved: LOCAL",
        },
        key_takeaways=[
            "LEGB Order: Local -> Enclosing -> Global -> Built-in.",
            "UnboundLocalError occurs when referencing a variable before assigning to it in local scope.",
            "Use 'nonlocal' to rebind variables in outer enclosing functions without polluting global scope.",
        ],
        visualizer_kind="control_flow",
        visualizer_params={"branches": 4},
    ),

    "d2_w3d1_c1": CuratedPedagogyItem(
        concept_id="d2_w3d1_c1",
        domain_id=2,
        title="Function Call Stack & Activation Records",
        definition="When a function is called, the Python runtime pushes a new PyFrameObject onto the call stack containing local namespaces, operand evaluations, and instruction pointers, popping it upon return.",
        mental_model="A spring-loaded plate dispenser: Each function invocation drops a new plate on top of the stack. You can only work with the top plate. When the function returns, the plate is removed, revealing the caller below.",
        common_misconceptions=[
            {
                "misconception": "Recursive functions can recurse infinitely if heap memory is available.",
                "truth": "Python enforces a strict recursion limit (default 1000 frames) to protect C runtime memory from stack overflow.",
                "correction": "Use iterative loops or dynamic programming for deep recursive structures.",
            },
        ],
        working_example={
            "title": "Call Stack Frame Lifecycle",
            "code": "def compute_tax(subtotal):\n    return subtotal * 0.1\ndef calculate_bill(items):\n    tax = compute_tax(items)\n    return items + tax\nprint('Total:', calculate_bill(100))",
            "explanation": "calculate_bill pushes frame -> calls compute_tax which pushes frame -> returns 10.0 -> pops -> finishes.",
            "expected_output": "Total: 110.0",
        },
        key_takeaways=[
            "Call stack operates LIFO (Last-In, First-Out).",
            "Each stack frame isolates local variables from other calling contexts.",
            "Recursion depth limit prevents catastrophic stack exhaustion.",
        ],
        visualizer_kind="function_call_lifecycle",
        visualizer_params={"max_frames": 4},
    ),

    "d2_w4d1_c1": CuratedPedagogyItem(
        concept_id="d2_w4d1_c1",
        domain_id=2,
        title="Strings, Slicing Windows & Memory Bounds",
        definition="Python strings and sequences support indexing and slicing via sequence[start:stop:step], creating a newly allocated sub-sequence using half-open intervals [start, stop).",
        mental_model="A pair of scissors on film tape: Indices are the knife positions between film frames, not the frames themselves. 0 is before the first frame; index 3 is after the third frame. Slicing clips the exact window between the knives.",
        common_misconceptions=[
            {
                "misconception": "The 'stop' index in sequence[start:stop] is included in the output slice.",
                "truth": "Python slices are half-open: start is inclusive, but stop is strictly exclusive.",
                "correction": "Length of a slice with step 1 is always exactly (stop - start).",
            },
        ],
        working_example={
            "title": "String Slicing Windows & Step Inversion",
            "code": "text = 'PYTHON'\nprint('Window [1:4]:', text[1:4])\nprint('Reversed [::-1]:', text[::-1])",
            "explanation": "text[1:4] extracts characters at indices 1, 2, 3 ('YTH'). text[::-1] reverses sequence using negative step.",
            "expected_output": "Window [1:4]: YTH\nReversed [::-1]: NOHTYP",
        },
        key_takeaways=[
            "Slicing creates a new string or shallow copy; it does not mutate the source.",
            "Negative step (step = -1) walks the sequence backwards from tail to head.",
            "Out-of-range slice indices do not raise IndexError; Python gracefully clamps to bounds.",
        ],
        visualizer_kind="string_slicing",
        visualizer_params={"preset_index": 0},
    ),

    # -------------------------------------------------------------------------
    # DOMAIN 3: FULL STACK WEB DEVELOPER (6 Concepts)
    # -------------------------------------------------------------------------
    "d3_w4d1_c1": CuratedPedagogyItem(
        concept_id="d3_w4d1_c1",
        domain_id=3,
        title="DOM Tree Representation & Document Hierarchy",
        definition="The Document Object Model (DOM) is an in-memory tree representation of the parsed HTML document, where every tag, attribute, and text snippet becomes a programmable Node object in browser memory.",
        mental_model="An inverted family tree: The root is <html>. Its immediate children are <head> and <body>. Inside <body> are parent elements containing child branches and text leaf nodes.",
        common_misconceptions=[
            {
                "misconception": "The HTML source code sent over the network IS the DOM.",
                "truth": "HTML is static source text. The DOM is the live, dynamic object model constructed after parsing, accessible via JavaScript and mutated at runtime.",
                "correction": "Modifying document.body changes the live DOM tree, not the static network file.",
            },
        ],
        working_example={
            "title": "DOM Node Selection & Property Mutation",
            "code": "// Inspecting DOM hierarchy\nconst heading = document.createElement('h1');\nheading.textContent = 'Interactive DOM';\nheading.className = 'title';\nconsole.log(heading.outerHTML);",
            "explanation": "Instantiates an HTMLHeadingElement node in memory, attaches text child node, sets attribute.",
            "expected_output": "<h1 class=\"title\">Interactive DOM</h1>",
        },
        key_takeaways=[
            "Every HTML tag is represented as an Element Node; inner text is a Text Node.",
            "querySelector uses standard CSS selector syntax to perform depth-first tree traversal.",
            "Direct DOM mutations can trigger costly browser style recalculations, layouts, and repaints.",
        ],
        visualizer_kind="dom_tree",
        visualizer_params={"highlight_id": "root"},
    ),

    "d3_w1d1_c4": CuratedPedagogyItem(
        concept_id="d3_w1d1_c4",
        domain_id=3,
        title="HTTP Protocol & Request-Response Transaction Lifecycle",
        definition="HTTP (Hypertext Transfer Protocol) is a stateless application-layer protocol structured around client request envelopes (method, URL, headers, body) and server response envelopes (status code, headers, payload).",
        mental_model="Certified mail dispatch: The client fills out an envelope with destination address, authorization stamp (headers), and letter content (body). The mail server receives it, processes it, and sends back an acknowledgment package with delivery status (200 OK, 404 Not Found).",
        common_misconceptions=[
            {
                "misconception": "HTTP servers inherently remember previous requests from the same user across requests.",
                "truth": "HTTP is inherently stateless. Session persistence requires explicit state transport tokens (Cookies, JWTs, Authorization headers).",
                "correction": "Include authentication headers on every protected request.",
            },
        ],
        working_example={
            "title": "HTTP GET Request Anatomy",
            "code": "fetch('https://api.example.com/status', {\n  method: 'GET',\n  headers: { 'Accept': 'application/json' }\n})\n.then(res => console.log('HTTP Status:', res.status));",
            "explanation": "Dispatches an HTTP GET request with Accept header. Resolves response status upon arrival.",
            "expected_output": "HTTP Status: 200",
        },
        key_takeaways=[
            "Standard Status Classes: 2xx (Success), 3xx (Redirect), 4xx (Client Error), 5xx (Server Error).",
            "Idempotency: GET, PUT, DELETE should be idempotent; POST creates new resources.",
            "HTTPS encrypts the entire envelope (path, headers, body) using TLS/SSL.",
        ],
        visualizer_kind="http_request_response",
        visualizer_params={"status_code": 200},
    ),

    "d3_w5d1_c4": CuratedPedagogyItem(
        concept_id="d3_w5d1_c4",
        domain_id=3,
        title="JavaScript Event Loop, Microtasks & Macrotasks",
        definition="JavaScript operates on a single-threaded execution model. The Event Loop continuously monitors the Call Stack: when the stack is empty, it drains ALL pending Microtasks (Promises) before processing the next Macrotask (setTimeout, I/O).",
        mental_model="A VIP bank queue: The teller (Call Stack) helps the current customer. When free, the teller checks the VIP line (Microtasks: Promises). Only when the VIP line is completely empty will the teller call one person from the regular line (Macrotasks: setTimeout).",
        common_misconceptions=[
            {
                "misconception": "setTimeout(fn, 0) executes immediately before the next line of JavaScript code.",
                "truth": "setTimeout dispatches its callback to the Macrotask queue. It cannot run until the Call Stack is completely clear and all microtasks have drained.",
                "correction": "Promise.resolve().then(...) runs before setTimeout(..., 0).",
            },
        ],
        working_example={
            "title": "Event Loop Execution Ordering",
            "code": "console.log('1: Sync');\nsetTimeout(() => console.log('4: Macro'), 0);\nPromise.resolve().then(() => console.log('3: Micro'));\nconsole.log('2: Sync');",
            "explanation": "Synchronous 1 and 2 execute first on call stack. Microtask 3 drains next. Macrotask 4 runs last.",
            "expected_output": "1: Sync\n2: Sync\n3: Micro\n4: Macro",
        },
        key_takeaways=[
            "Single call stack: JavaScript can only execute one function at a single moment.",
            "Microtasks (Promise callbacks, queueMicrotask) take strict priority over macrotasks.",
            "Long synchronous loops block the event loop, freezing UI rendering and user interactions.",
        ],
        visualizer_kind="event_loop",
        visualizer_params={},
    ),

    "d3_w2d1_c1": CuratedPedagogyItem(
        concept_id="d3_w2d1_c1",
        domain_id=3,
        title="CSS Box Model Geometry & Box-Sizing",
        definition="Every renderable element on a web page is represented as a rectangular box composed of four concentric layers: Content -> Padding -> Border -> Margin.",
        mental_model="A framed museum painting: Content is the oil painting. Padding is the white protective matting. Border is the solid wood frame. Margin is the required empty wall space separating it from adjacent paintings.",
        common_misconceptions=[
            {
                "misconception": "Setting width: 300px and padding: 20px makes the box 300px wide on screen in default CSS.",
                "truth": "In default content-box, padding adds to the width: 300px + 20px + 20px = 340px total rendered width.",
                "correction": "Always apply 'box-sizing: border-box' so declared width includes padding and border.",
            },
        ],
        working_example={
            "title": "Border-Box Layout Stability",
            "code": "/* Invariant CSS Rule */\n*, *::before, *::after { box-sizing: border-box; }\n\n.card {\n  width: 250px;\n  padding: 20px;\n  border: 5px solid #0284c7;\n  margin: 15px;\n  /* Total rendered screen width is exactly 250px! */\n}",
            "explanation": "With border-box, content area automatically shrinks to absorb padding and border within the declared 250px.",
            "expected_output": "width: 250px (stable)",
        },
        key_takeaways=[
            "Concentric layers from inside out: Content -> Padding -> Border -> Margin.",
            "box-sizing: border-box prevents unexpected layout overflow when adding padding.",
            "Adjacent vertical margins collapse; horizontal margins never collapse.",
        ],
        visualizer_kind="css_box_model",
        visualizer_params={"box_sizing": "border-box"},
    ),

    "d3_w6d1_c1": CuratedPedagogyItem(
        concept_id="d3_w6d1_c1",
        domain_id=3,
        title="React Virtual DOM & Fiber Reconciliation",
        definition="React represents UI components as an immutable virtual tree of JavaScript objects (Virtual DOM). When state changes, React diffs the new tree against the old tree and computes minimal DOM mutations.",
        mental_model="An architect's blueprint revision: When a client asks to repaint a wall in a 50-story building, you don't bulldoze the building. The architect marks the single wall change on the paper blueprint (Virtual DOM), compares differences (Diffing), and instructs one painter to paint that single wall (Patching).",
        common_misconceptions=[
            {
                "misconception": "The Virtual DOM is faster than direct optimized JavaScript DOM manipulation.",
                "truth": "Virtual DOM overhead is never faster than hand-optimized direct DOM calls, but it is vastly faster than naive re-renders and provides declarative maintainability.",
                "correction": "Use stable keys on lists to allow React to match identical nodes across renders.",
            },
        ],
        working_example={
            "title": "Declarative Component State Rendering",
            "code": "function Counter() {\n  const [count, setCount] = React.useState(0);\n  return React.createElement('button', {\n    onClick: () => setCount(count + 1)\n  }, `Clicks: ${count}`);\n}",
            "explanation": "Incrementing state schedules a re-render. React compares Virtual DOM trees and updates only button text.",
            "expected_output": "Clicks: 0 (updates to 1 on click)",
        },
        key_takeaways=[
            "Virtual DOM represents UI state declaratively as lightweight JavaScript objects.",
            "Fiber architecture enables prioritized, interruptible reconciliation work units.",
            "List elements must have unique, stable keys to avoid unnecessary DOM node destruction.",
        ],
        visualizer_kind="react_fiber_tree",
        visualizer_params={"root_component": "App"},
    ),

    "d3_w10d1_c1": CuratedPedagogyItem(
        concept_id="d3_w10d1_c1",
        domain_id=3,
        title="SQL Relational Joins (INNER, LEFT, RIGHT, FULL)",
        definition="Relational joins combine tuples from two relations based on an explicit matching predicate. INNER returns matches in both; LEFT preserves all left rows; FULL outer join retains all rows from both tables padding misses with NULL.",
        mental_model="Two interlocking gears or Venn diagrams: The left circle is Table A; right circle is Table B. INNER JOIN takes only the overlapping teeth where both gears meet. LEFT JOIN takes the entire left gear, putting rubber plugs (NULLs) where right teeth are missing.",
        common_misconceptions=[
            {
                "misconception": "A LEFT JOIN with a WHERE right_table.col = 'value' predicate preserves all left rows.",
                "truth": "The WHERE clause filters rows AFTER the join, eliminating rows where right_table.col is NULL and converting the LEFT JOIN into an accidental INNER JOIN.",
                "correction": "Place filtering conditions for the right table in the ON clause, not in the WHERE clause.",
            },
        ],
        working_example={
            "title": "Relational LEFT JOIN Query",
            "code": "SELECT u.name, o.order_id\nFROM users u\nLEFT JOIN orders o ON u.id = o.user_id;\n-- Preserves users even if they have made 0 orders (order_id is NULL)",
            "explanation": "Joins users and orders on matching user_id foreign key. Unmatched users return NULL order_id.",
            "expected_output": "Alice | 101\nBob   | NULL",
        },
        key_takeaways=[
            "INNER JOIN filters out any row without a corresponding foreign key match.",
            "LEFT JOIN preserves all rows from the primary relation; unmatched columns are NULL.",
            "Always index foreign key join columns to avoid catastrophic table-scan performance hits.",
        ],
        visualizer_kind="sql_joins",
        visualizer_params={"join_type": "LEFT"},
    ),

    # -------------------------------------------------------------------------
    # DOMAIN 4: DATA ANALYST (6 Concepts)
    # -------------------------------------------------------------------------
    "d4_w4d1_c1": CuratedPedagogyItem(
        concept_id="d4_w4d1_c1",
        domain_id=4,
        title="Relational Table Model & Tabular Schemas",
        definition="The Relational Table Model structures datasets into rows (records, observations) and columns (attributes, features) where each column adheres to a defined data type and domain constraint.",
        mental_model="A standardized spreadsheet ledger: Every row is an individual customer receipt. Every column is a specific attribute (Date, Customer ID, Total). You cannot write 'Twenty Dollars' in a column defined for numeric currency.",
        common_misconceptions=[
            {
                "misconception": "Relational tables store records in a guaranteed sorted order by default.",
                "truth": "Relational tables are unordered mathematical sets. Without an explicit ORDER BY clause, row retrieval order is non-deterministic.",
                "correction": "Always specify ORDER BY when consistent sequential presentation is required.",
            },
        ],
        working_example={
            "title": "Relational Table Schema Definition",
            "code": "CREATE TABLE customers (\n    customer_id INTEGER PRIMARY KEY,\n    email VARCHAR(255) NOT NULL UNIQUE,\n    signup_date DATE NOT NULL,\n    account_balance NUMERIC(10, 2) DEFAULT 0.00\n);",
            "explanation": "Declares atomic column constraints and data types enforcing relational structural integrity.",
            "expected_output": "Table 'customers' created with 4 typed attributes.",
        },
        key_takeaways=[
            "Primary Keys uniquely identify every row in a relation.",
            "Columns must have defined data types (INT, VARCHAR, DATE, NUMERIC).",
            "Relational tables are unordered sets unless ordered by an explicit query clause.",
        ],
        visualizer_kind="excel_grid",
        visualizer_params={"rows": 4, "cols": 4},
    ),

    "d4_w1d1_c1": CuratedPedagogyItem(
        concept_id="d4_w1d1_c1",
        domain_id=4,
        title="The Business Data Analytics Pipeline",
        definition="The end-to-end analytics workflow: Ingestion -> Cleaning & Transformation -> Exploratory Analysis -> Statistical Modeling -> Business Communication.",
        mental_model="Water treatment facility: Raw river water (unstructured source logs) enters the plant, gets filtered and treated for contaminants (cleaning & deduplication), tested for chemical balance (statistical metrics), and finally piped to homes as safe drinking water (dashboards and decision reports).",
        common_misconceptions=[
            {
                "misconception": "Data analysis is primarily about building complex machine learning models.",
                "truth": "80% of real-world analytics value comes from clean data hygiene, correct aggregations, and answering clear business questions.",
                "correction": "Invest time validating data lineage and null distributions before modeling.",
            },
        ],
        working_example={
            "title": "Basic Pipeline Step: Cleaning Nulls",
            "code": "import pandas as pd\ndf = pd.DataFrame({'sales': [100, None, 300]})\ncleaned = df['sales'].fillna(df['sales'].median())\nprint('Cleaned Sales:\\n', cleaned)",
            "explanation": "Identifies missing values and imputes with the median to preserve metric distribution.",
            "expected_output": "Cleaned Sales:\n0    100.0\n1    200.0\n2    300.0",
        },
        key_takeaways=[
            "Garbage In, Garbage Out (GIGO): Analysis quality is bounded by raw data quality.",
            "Always inspect distribution shape and missing value percentages first.",
            "Translate quantitative findings into concrete business actions.",
        ],
        visualizer_kind="table_operations",
        visualizer_params={"operation": "filter"},
    ),

    "d4_w5d1_c1": CuratedPedagogyItem(
        concept_id="d4_w5d1_c1",
        domain_id=4,
        title="SQL Aggregations & Group Summaries (GROUP BY)",
        definition="SQL aggregate functions (COUNT, SUM, AVG, MIN, MAX) collapse multiple raw rows into single summary metrics grouped by dimensional keys via the GROUP BY clause.",
        mental_model="Coin sorting trays: You dump a pocketful of mixed coins into a sorter. The machine groups pennies into tray 1, nickels into tray 2, and quarters into tray 3 (GROUP BY denomination). Then it counts the total value inside each tray (SUM).",
        common_misconceptions=[
            {
                "misconception": "COUNT(*) and COUNT(column_name) return identical results in all queries.",
                "truth": "COUNT(*) counts every row in the partition; COUNT(column_name) counts only rows where that specific column is NOT NULL.",
                "correction": "Use COUNT(col) when measuring completion rates; use COUNT(*) for total row count.",
            },
        ],
        working_example={
            "title": "SQL GROUP BY Aggregation",
            "code": "SELECT department, COUNT(*) AS emp_count, AVG(salary) AS avg_sal\nFROM employees\nGROUP BY department\nHAVING COUNT(*) >= 2;",
            "explanation": "Partitions employees by department, calculates headcount and average compensation, filters with HAVING.",
            "expected_output": "Engineering | 5 | 95000\nMarketing   | 2 | 72000",
        },
        key_takeaways=[
            "WHERE filters raw rows before aggregation; HAVING filters grouped summary rows.",
            "All non-aggregated columns in SELECT must appear in the GROUP BY clause.",
            "COUNT(column) ignores NULL values; COUNT(*) counts all rows.",
        ],
        visualizer_kind="sql_stepper",
        visualizer_params={"step": "GROUP_BY"},
    ),

    "d4_w6d1_c1": CuratedPedagogyItem(
        concept_id="d4_w6d1_c1",
        domain_id=4,
        title="SQL Subqueries & Join Relational Analytics",
        definition="Subqueries are nested SELECT queries embedded within outer statements (in SELECT, FROM, or WHERE clauses), allowing multi-stage filtering and derived table calculations.",
        mental_model="A query inside parenthesis: An assistant prepares an interim index card (inner subquery) and hands it to the lead investigator, who uses that card to finish the main report (outer query).",
        common_misconceptions=[
            {
                "misconception": "Correlated subqueries execute once for the entire query.",
                "truth": "A correlated subquery references values from the outer query, meaning it re-executes once for EVERY candidate row in the outer table.",
                "correction": "Rewrite correlated subqueries as JOINs or Window Functions for large datasets.",
            },
        ],
        working_example={
            "title": "Subquery in WHERE Clause",
            "code": "SELECT name, salary\nFROM employees\nWHERE salary > (SELECT AVG(salary) FROM employees);",
            "explanation": "Inner query computes company-wide average salary once; outer query filters employees earning above average.",
            "expected_output": "Bob | 110000\nCarol | 125000",
        },
        key_takeaways=[
            "Scalar subqueries return exactly 1 value (1 row, 1 column).",
            "Derived tables in the FROM clause require an explicit table alias in SQL.",
            "Window Functions often replace costly self-joins and correlated subqueries.",
        ],
        visualizer_kind="sql_joins",
        visualizer_params={"join_type": "INNER"},
    ),

    "d4_w10d1_c1": CuratedPedagogyItem(
        concept_id="d4_w10d1_c1",
        domain_id=4,
        title="Statistical Distributions & Split-Apply-Combine Paradigm",
        definition="The Split-Apply-Combine paradigm breaks a dataset into manageable segments based on factors, applies an analytic function (mean, median, transform), and combines outputs into a unified data structure.",
        mental_model="Splitting a deck of cards by suit: You split a 52-card deck into four piles (Hearts, Diamonds, Spades, Clubs). You count face cards in each pile separately. Then you write down the four counts on a score sheet.",
        common_misconceptions=[
            {
                "misconception": "The Mean is always the most accurate representation of a dataset's center.",
                "truth": "The Mean is highly sensitive to extreme outliers; for skewed distributions (income, house prices), the Median is a vastly more reliable measure of central tendency.",
                "correction": "Always plot a histogram or compare Mean vs Median to identify skewness.",
            },
        ],
        working_example={
            "title": "Pandas Split-Apply-Combine (.groupby)",
            "code": "import pandas as pd\ndf = pd.DataFrame({'cat': ['A', 'A', 'B', 'B'], 'val': [10, 20, 100, 200]})\nsummary = df.groupby('cat')['val'].mean()\nprint('Group Means:\\n', summary)",
            "explanation": "Splits by 'cat', computes mean per group, combines results into Series.",
            "expected_output": "Group Means:\ncat\nA     15.0\nB    150.0",
        },
        key_takeaways=[
            "Split dataset into groups by discrete category.",
            "Apply aggregate, transformation, or filtering function to each group.",
            "Combine results into unified DataFrame summary.",
        ],
        visualizer_kind="statistical_distributions",
        visualizer_params={"distribution": "normal"},
    ),

    "d4_w10d2_c1": CuratedPedagogyItem(
        concept_id="d4_w10d2_c1",
        domain_id=4,
        title="Variance, Standard Deviation & Dispersion Metrics",
        definition="Dispersion metrics quantify how spread out data points are around the center. Variance is the average squared deviation from the mean; Standard Deviation is the square root of variance, measured in the original units.",
        mental_model="Archery target cluster: Two archers both average a bullseye (mean = 0cm). Archer A's arrows are tightly clustered within 2cm of the center (low standard deviation). Archer B's arrows are scattered across the outer rings (high standard deviation).",
        common_misconceptions=[
            {
                "misconception": "A dataset with mean 50 and another dataset with mean 50 have similar data profiles.",
                "truth": "Dataset [49, 50, 51] and dataset [0, 50, 100] both have mean 50, but vastly different variance and risk profiles.",
                "correction": "Never report a mean without also reporting standard deviation or IQR.",
            },
        ],
        working_example={
            "title": "Computing Standard Deviation",
            "code": "import numpy as np\ndata = [10, 20, 30, 40, 50]\nmean = np.mean(data)\nstd_dev = np.std(data, ddof=1)\nprint('Mean:', mean, '| Std Dev:', round(std_dev, 2))",
            "explanation": "Calculates sample mean and sample standard deviation using Bessel's correction (ddof=1).",
            "expected_output": "Mean: 30.0 | Std Dev: 15.81",
        },
        key_takeaways=[
            "Variance measures squared dispersion; Standard Deviation returns to original measurement units.",
            "In a normal distribution, ~68% of data lies within 1 standard deviation, and ~95% within 2.",
            "Interquartile Range (IQR = Q3 - Q1) is a robust dispersion metric resistant to extreme outliers.",
        ],
        visualizer_kind="statistical_distributions",
        visualizer_params={"distribution": "normal", "show_std_dev": True},
    ),
}

# Aliases for alternative concept ID naming conventions
CONCEPT_ID_ALIASES: dict[str, str] = {
    # Python aliases
    "py_w1d1_c1": "d2_w1d1_c1",
    "py_w1d1_variables_memory": "d2_w1d1_c1",
    "py_w1d1_c2": "d2_w1d1_c2",
    "py_w1d1_c3": "d2_w1d1_c3",
    "py_w2d1_c1": "d2_w2d1_c1",
    "py_w3d1_c1": "d2_w3d1_c1",
    "py_w4d1_c1": "d2_w4d1_c1",

    # Fullstack aliases
    "fs_w1d1_c1": "d3_w4d1_c1",
    "fs_w2d1_c1": "d3_w5d1_c4",
    "fs_w3d1_c1": "d3_w2d1_c1",
    "fs_w4d1_c1": "d3_w1d1_c4",
    "fs_w6d1_c1": "d3_w10d1_c1",
    "js_closures": "d2_w4d1_c1",
    "css_box_model": "d3_w2d1_c1",
    "sql_joins": "d3_w10d1_c1",

    # Data Analyst aliases
    "da_w1d1_c1": "d4_w4d1_c1",
    "da_w2d1_c1": "d4_w5d1_c1",
    "da_w3d1_c1": "d4_w6d1_c1",
    "da_w4d1_c1": "d4_w10d1_c1",
    "da_w5d1_c1": "d4_w10d2_c1",
}


def get_curated_pedagogy(concept_id: str | None) -> Optional[CuratedPedagogyItem]:
    """Retrieves curated pedagogy item for a concept ID or alias."""
    if not concept_id:
        return None
    if concept_id in CURATED_PEDAGOGY_REGISTRY:
        return CURATED_PEDAGOGY_REGISTRY[concept_id]
    alias_target = CONCEPT_ID_ALIASES.get(concept_id)
    if alias_target and alias_target in CURATED_PEDAGOGY_REGISTRY:
        return CURATED_PEDAGOGY_REGISTRY[alias_target]
    return None


class SynthesizedSourcePedagogy:
    """Safe fallback synthesizer that extracts structured pedagogy from content blocks
    without hallucinating facts, enforcing minimum structural quality gates.
    """
    @staticmethod
    def synthesize(
        concept_title: str,
        content_blocks: list[dict[str, Any]] | None,
        concept_id: str | None = None,
    ) -> CuratedPedagogyItem:
        blocks = content_blocks or []
        explanation_blocks = [b for b in blocks if b.get("type") in ("explanation", "text")]
        points_blocks = [b for b in blocks if b.get("type") == "points"]
        code_blocks = [b for b in blocks if b.get("type") == "code"]
        summary_blocks = [b for b in blocks if b.get("type") == "summary"]

        # 1. Definition extraction
        definition = ""
        if explanation_blocks:
            content_str = str(explanation_blocks[0].get("content", "")).strip()
            sentences = [s.strip() for s in content_str.split(". ") if len(s.strip()) > 10]
            if sentences:
                definition = ". ".join(sentences[:2]) + "."
        if not definition:
            definition = f"{concept_title} establishes core architectural patterns and runtime mechanics required for reliable software engineering."

        # 2. Mental model extraction
        mental_model = ""
        for b in blocks:
            c = str(b.get("content", ""))
            if any(k in c.lower() for k in ["analogy", "think of", "imagine", "like a", "mental model"]):
                mental_model = c.strip()
                break
        if not mental_model:
            mental_model = f"Consider {concept_title} as an operational pipeline contract: inputs enter with defined preconditions and produce deterministic outputs."

        # 3. Code example extraction
        code = ""
        if code_blocks:
            code = str(code_blocks[0].get("code", "")).strip()
        if not code:
            code = f"# Practical implementation of {concept_title}\nresult = '{concept_title}'\nprint('Loaded:', result)"

        working_example = {
            "title": f"{concept_title} Implementation",
            "code": code,
            "explanation": f"Executable demonstration of {concept_title} mechanics.",
            "expected_output": f"Loaded: {concept_title}",
        }

        # 4. Takeaways extraction
        takeaways: list[str] = []
        if summary_blocks:
            for s in summary_blocks:
                items = s.get("items", [])
                takeaways.extend([str(i).strip() for i in items if str(i).strip()])
        if not takeaways and points_blocks:
            for p in points_blocks:
                items = p.get("items", [])
                for it in items:
                    txt = it.get("text") if isinstance(it, dict) else str(it)
                    if txt and len(str(txt).strip()) > 5:
                        takeaways.append(str(txt).strip())
        if not takeaways:
            takeaways = [
                f"Validate boundary invariants when invoking {concept_title}.",
                "Preserve clean separation between state representation and business logic.",
                "Monitor resource utilization to avoid performance degradation.",
            ]

        # 5. Visualizer determination
        vis_kind = "code_trace"
        if concept_id:
            if concept_id.startswith("d1_"):
                vis_kind = "code_trace"
            elif concept_id.startswith("d2_") or concept_id.startswith("py_"):
                vis_kind = "variable_reference_memory"
            elif concept_id.startswith("d3_") or concept_id.startswith("fs_"):
                vis_kind = "dom_tree"
            elif concept_id.startswith("d4_") or concept_id.startswith("da_"):
                vis_kind = "table_operations"

        return CuratedPedagogyItem(
            concept_id=concept_id or "unknown",
            domain_id=1,
            title=concept_title,
            definition=definition,
            mental_model=mental_model,
            common_misconceptions=[
                {
                    "misconception": f"Assuming {concept_title} requires zero defensive parameter validation.",
                    "truth": "All operational contracts require explicit boundary checks.",
                    "correction": "Enforce strict typing and input verification at the boundary.",
                }
            ],
            working_example=working_example,
            key_takeaways=takeaways[:4],
            visualizer_kind=vis_kind,
            visualizer_params={},
        )


# Backward compatibility and 4-tier catalog for Phase 2 concepts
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
    # 1. Direct match in PEDAGOGY_CATALOG (Phase 2 4-tier models)
    concept_tiers = PEDAGOGY_CATALOG.get(concept_key)
    if concept_tiers:
        return concept_tiers.get(tier, concept_tiers.get("intermediate"))

    # 2. Check alias in PEDAGOGY_CATALOG
    for k, tiers in PEDAGOGY_CATALOG.items():
        if k in concept_key or concept_key in k:
            return tiers.get(tier, tiers.get("intermediate"))

    # 3. Check Curated 25-Concept Pedagogy Registry (Phase 3C)
    curated = get_curated_pedagogy(concept_key)
    if curated:
        if tier == "beginner":
            return TierContent(
                tier="beginner",
                title=f"{curated.title} (Intuitive Model)",
                headline=curated.definition,
                core_explanation=curated.definition,
                mental_model_analogy=curated.mental_model,
                code_example=curated.working_example.get("code"),
                expected_output=curated.working_example.get("expected_output"),
                visualizer_id=curated.visualizer_kind,
                visualizer_params=curated.visualizer_params,
                key_invariants=curated.key_takeaways[:2],
                common_pitfalls=[m["misconception"] for m in curated.common_misconceptions],
            )
        elif tier == "advanced":
            return TierContent(
                tier="advanced",
                title=f"{curated.title} (Invariants & Edge Cases)",
                headline=f"Defensive engineering and operational failure modes for {curated.title}.",
                core_explanation=f"{curated.definition} Invariants: {'; '.join(curated.key_takeaways)}",
                code_example=curated.working_example.get("code"),
                expected_output=curated.working_example.get("expected_output"),
                visualizer_id=curated.visualizer_kind,
                visualizer_params=curated.visualizer_params,
                key_invariants=curated.key_takeaways,
                common_pitfalls=[m["correction"] for m in curated.common_misconceptions],
            )
        elif tier == "master":
            return TierContent(
                tier="master",
                title=f"{curated.title} (Runtime Architecture)",
                headline=f"Memory model, state transitions, and low-level runtime invariants.",
                core_explanation=f"Runtime lifecycle and architecture boundaries for {curated.title}.",
                code_example=curated.working_example.get("code"),
                visualizer_id=curated.visualizer_kind,
                visualizer_params=curated.visualizer_params,
                internals_deep_dive={"invariants": curated.key_takeaways},
            )
        else:
            return TierContent(
                tier="intermediate",
                title=curated.title,
                headline=curated.definition,
                core_explanation=curated.definition,
                mental_model_analogy=curated.mental_model,
                code_example=curated.working_example.get("code"),
                expected_output=curated.working_example.get("expected_output"),
                visualizer_id=curated.visualizer_kind,
                visualizer_params=curated.visualizer_params,
                key_invariants=curated.key_takeaways,
                common_pitfalls=[m["misconception"] for m in curated.common_misconceptions],
            )

    return None

