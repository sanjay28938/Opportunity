"""Phase 2A Curriculum Definitions for Domain 2: Python Developer (14 Days).
Preserves Days 1-3 concept IDs and introduces authored Days 4-14 concepts (py_v2_...).
"""
true = True
false = False
null = None


PYTHON_DAYS_DATA = [
  {
    "id": 1,
    "week_id": 1,
    "day_number": 1,
    "title": "Python Runtime Model, Script Execution & Dynamic Memory",
    "goal": "Master how CPython compiles source into bytecode (.pyc), executes on the virtual evaluation stack, and manages dynamic typing and memory references.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Install Python 3.12+ and verify with python --version",
      "Open interactive REPL and practice expression evaluation"
    ],
    "recap_questions": [
      {
        "question": "What is CPython?",
        "answer": "The standard reference implementation of Python written in C, compiling source to bytecode and executing it on an evaluation stack."
      },
      {
        "question": "How are variables represented in Python?",
        "answer": "Variables are pointer names bound to PyObject heap allocations containing type descriptor, value, and reference count."
      }
    ],
    "concepts": [
      {
        "id": "py_w1d1_setup_runtime",
        "title": "Python Runtime, Scripts, and Print Output",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "CPython compiles Python source code into bytecode (.pyc) before executing it on its stack-based virtual machine.",
              "Unlike compiled languages that emit machine instructions, Python bytecode executes within a virtual evaluation loop (ceval.c)."
            ],
            "analogy": "Python's runtime is like an orchestra conductor reading musical sheet notation (bytecode) and directing musicians in real time.",
            "key_principles": [
              "Source code compiles to bytecode before execution.",
              "Dynamic evaluation allows runtime introspection."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "python script.py invokes compiler and virtual machine."
              },
              {
                "text": "print() streams text to sys.stdout with configurable separators."
              },
              {
                "text": "__name__ == '__main__' guards module execution."
              }
            ]
          },
          {
            "type": "example",
            "title": "Runtime Execution & Inspection",
            "code": "import sys\nprint(f'Python version: {sys.version}')\nprint('Runtime initialized successfully!')",
            "explanation": "Imports sys module to inspect the CPython runtime version and executes output.",
            "expected_output": "Python version: 3.12...\nRuntime initialized successfully!"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Python is purely interpreted line-by-line without compilation.",
                "truth": "Python compiles source files to bytecode (.pyc) before interpretation.",
                "correction": "Recognize that syntax errors are caught during compilation pass."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "CPython",
              "Bytecode",
              "Virtual Machine",
              "sys.stdout",
              "REPL"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Python compiles source to bytecode and executes on a virtual evaluation stack."
            ]
          }
        ]
      },
      {
        "id": "py_w1d1_variables_memory",
        "title": "Variables, Dynamic Typing, and Object References",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_w1d1_setup_runtime"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "In Python, variables do not store raw values directly; they are names bound to PyObject instances in heap memory.",
              "Every object maintains a type pointer and an internal reference counter (ob_refcnt)."
            ],
            "analogy": "Variables are like luggage tags tied to suitcases; multiple tags can point to the same physical bag.",
            "key_principles": [
              "Variables are name bindings to heap objects.",
              "Assignment never copies data; it binds a reference."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Names point to objects in heap memory."
              },
              {
                "text": "id() returns the memory address of an object."
              },
              {
                "text": "is checks identity (same memory address); == checks value equality."
              }
            ]
          },
          {
            "type": "example",
            "title": "Object Identity vs Equality",
            "code": "a = [1, 2, 3]\nb = a\nc = [1, 2, 3]\nprint(f'a is b: {a is b}')\nprint(f'a is c: {a is c}')\nprint(f'a == c: {a == c}')",
            "explanation": "Demonstrates identical references vs distinct objects with matching values.",
            "expected_output": "a is b: True\na is c: False\na == c: True"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using 'is' to compare numbers or strings.",
                "truth": "'is' checks memory pointer equality; small integers and strings are interned, creating illusory behavior.",
                "correction": "Always use '==' for value comparisons and 'is' only for singletons like None."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "PyObject",
              "ob_refcnt",
              "Name Binding",
              "Identity",
              "Equality"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Variables are pointers to heap objects; distinguish between identity and equality."
            ]
          }
        ]
      },
      {
        "id": "py_w1d1_input_type_casting",
        "title": "User Input Ingestion and Explicit Type Conversion",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_w1d1_variables_memory"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The input() function reads a line from standard input as a string. Python is strongly typed, so explicit conversion is required.",
              "Attempting arithmetic between string and numeric types raises a TypeError."
            ],
            "analogy": "input() delivers a raw text package; explicit type casting unpacks it into a usable tool.",
            "key_principles": [
              "Python does not perform implicit type coercion between strings and numbers.",
              "Type conversion functions (int, float, str) construct new objects."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "input() always returns a str instance."
              },
              {
                "text": "int() and float() parse numeric strings or raise ValueError."
              },
              {
                "text": "Always validate or catch exceptions on user input."
              }
            ]
          },
          {
            "type": "example",
            "title": "Explicit Type Casting",
            "code": "raw_age = '25'\nage = int(raw_age)\nprint(f'Next year age: {age + 1}')",
            "explanation": "Converts string '25' to integer before performing addition.",
            "expected_output": "Next year age: 26"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Assuming input() automatically detects numbers.",
                "truth": "input() always returns str.",
                "correction": "Explicitly convert with int() or float()."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "input()",
              "int()",
              "float()",
              "TypeError",
              "ValueError",
              "Type Casting"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Explicit type conversion is mandatory when ingesting input in strongly-typed Python."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 2,
    "week_id": 1,
    "day_number": 2,
    "title": "Control Flow, Logical Operators & Indefinite Iteration",
    "goal": "Master if/elif/else branching trees, boolean logic with short-circuit evaluation, and while loops with loop invariants.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review boolean truth tables",
      "Understand truthy vs falsy values in Python"
    ],
    "recap_questions": [
      {
        "question": "Which values are falsy in Python?",
        "answer": "None, False, 0, 0.0, empty strings '', empty sequences (), [], and empty mappings {}."
      },
      {
        "question": "How does short-circuit evaluation work in 'and' / 'or'?",
        "answer": "'and' stops at the first falsy operand; 'or' stops at the first truthy operand, returning the evaluated object."
      }
    ],
    "concepts": [
      {
        "id": "py_w1d2_arithmetic_precedence",
        "title": "Arithmetic Operators, Floor Division, Modulo, and Precedence",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_w1d1_input_type_casting"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Python provides robust arithmetic operators including true division (/), floor division (//), and modulo (%).",
              "Division always returns a float in Python 3. Floor division rounds towards negative infinity (floor)."
            ],
            "analogy": "Floor division is like packing whole boxes, while modulo gives the loose leftovers.",
            "key_principles": [
              "/ produces float; // produces integer floor.",
              "-7 // 2 evaluates to -4 due to rounding towards negative infinity."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Precedence: parentheses > exponentiation (**) > multiplication/division > addition/subtraction."
              },
              {
                "text": "Modulo (%) is essential for cyclic buffers and parity checks."
              }
            ]
          },
          {
            "type": "example",
            "title": "Division Mechanics",
            "code": "print(f'True division: {7 / 2}')\nprint(f'Floor division: {7 // 2}')\nprint(f'Modulo remainder: {7 % 2}')",
            "explanation": "Demonstrates true division, floor division, and modulo.",
            "expected_output": "True division: 3.5\nFloor division: 3\nModulo remainder: 1"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Expecting -7 // 2 to equal -3.",
                "truth": "Python floors towards negative infinity, producing -4.",
                "correction": "Account for negative floor semantics in index computations."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Floor Division",
              "Modulo",
              "Precedence",
              "True Division"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Python arithmetic adheres to mathematically rigorous floor semantics."
            ]
          }
        ]
      },
      {
        "id": "py_w1d2_string_slicing",
        "title": "String Indexing, Slicing, and Formatting with F-Strings",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_w1d2_arithmetic_precedence"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Strings in Python are immutable sequences of Unicode characters supporting 0-based positive indexing and negative reverse indexing.",
              "Slicing syntax [start:stop:step] extracts sub-sequences efficiently without modifying the source string."
            ],
            "analogy": "A string slice is like framing a specific window in a panoramic photograph.",
            "key_principles": [
              "Strings are immutable in Python; operations return new string objects.",
              "Slicing is bounds-safe and never raises IndexError on over-indexed slices."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "s[0] gets first char; s[-1] gets last char."
              },
              {
                "text": "s[start:stop:step] produces a new substring."
              },
              {
                "text": "f-strings evaluate expressions at runtime with formatting specifiers."
              }
            ]
          },
          {
            "type": "example",
            "title": "String Slicing and Formatting",
            "code": "text = 'OpportunityAI'\nprint(f'Prefix: {text[:11]}')\nprint(f'Reverse: {text[::-1]}')\npi = 3.1415926\nprint(f'Formatted: {pi:.2f}')",
            "explanation": "Shows forward slicing, sequence reversal via negative step, and float formatting.",
            "expected_output": "Prefix: Opportunity\nReverse: IAytinutroppO\nFormatted: 3.14"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Attempting in-place string mutation: s[0] = 'X'.",
                "truth": "Strings are strictly immutable; item assignment raises TypeError.",
                "correction": "Construct a new string via slicing or string methods."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "String Immutability",
              "Slicing",
              "Step Parameter",
              "F-Strings",
              "IndexError"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Strings are immutable sequences sliced safely with [start:stop:step]."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w1d2_while_loops",
        "title": "Indefinite Iteration: While Loops, Sentinel Values & Loop Invariants",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_w1d2_string_slicing"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "While loops execute a block of code as long as a controlling boolean condition evaluates to True.",
              "Unlike definite iteration over sequences, while loops model indefinite iteration governed by runtime state changes, user input, or convergence thresholds. Maintaining a loop invariant and guaranteeing progress toward the termination condition prevents infinite execution loops."
            ],
            "analogy": "A while loop is like a thermostat: it keeps heating the room continuously until the measured temperature reaches the setpoint, at which point it turns off.",
            "key_principles": [
              "while evaluates condition prior to entering each iteration cycle.",
              "A state progression expression must be executed inside the loop body to guarantee termination.",
              "break terminates loop execution immediately; continue skips directly to the next condition evaluation."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "while condition: checks condition before each iteration."
              },
              {
                "text": "Sentinel values and state mutations ensure safe loop termination."
              },
              {
                "text": "while-else blocks execute when condition becomes False without hitting break."
              }
            ]
          },
          {
            "type": "example",
            "title": "Stateful While Loop with Sentinel",
            "code": "countdown = 3\nwhile countdown > 0:\n    print(f'T-minus {countdown}...')\n    countdown -= 1\nprint('Blastoff!')",
            "explanation": "Decrements countdown state on each cycle until condition countdown > 0 becomes False.",
            "expected_output": "T-minus 3...\nT-minus 2...\nT-minus 1...\nBlastoff!"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Omitting the state progression statement inside the while loop body.",
                "truth": "The loop condition remains True indefinitely, freezing the program in an infinite loop.",
                "correction": "Ensure every execution branch inside the loop moves state closer to termination."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "while",
              "Loop Invariant",
              "Sentinel Value",
              "Infinite Loop",
              "Convergence"
            ]
          },
          {
            "type": "summary",
            "items": [
              "While loops model indefinite iteration controlled by boolean condition re-evaluation."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 3,
    "week_id": 1,
    "day_number": 3,
    "title": "Functions, Scopes & Parameter Mechanics",
    "goal": "Master function definitions (def), local vs global vs nonlocal variable scopes (LEGB rule), parameter passing mechanics, and default/keyword arguments.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Understand that functions in Python are first-class objects",
      "Review the LEGB scope hierarchy: Local, Enclosing, Global, Built-in"
    ],
    "recap_questions": [
      {
        "question": "What is the LEGB rule?",
        "answer": "Name resolution order: Local scope, Enclosing functions, Global module scope, and Built-in namespace."
      },
      {
        "question": "Why is using a mutable default argument dangerous in Python?",
        "answer": "Default arguments are evaluated once at function definition time; mutable defaults are shared across all calls."
      }
    ],
    "concepts": [
      {
        "id": "py_w1d3_conditionals_flow",
        "title": "If-Elif-Else Decision Trees and Truthy/Falsy Evaluation",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w1d2_while_loops"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Branching structures evaluate conditional expressions to determine code execution pathways.",
              "Python tests truthiness via bool() conversion, allowing concise conditional checks on collections and numbers."
            ],
            "analogy": "A decision tree is like a railroad switch track routing a train based on switch signals.",
            "key_principles": [
              "Conditions are evaluated lazily from top to bottom.",
              "First true condition executes; remaining branches are skipped."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "if / elif / else manage multi-path decisions."
              },
              {
                "text": "Empty collections evaluate to False in boolean context."
              },
              {
                "text": "Short-circuiting in and/or prevents unnecessary evaluation."
              }
            ]
          },
          {
            "type": "example",
            "title": "Decision Tree Execution",
            "code": "score = 85\nif score >= 90:\n    grade = 'A'\nelif score >= 80:\n    grade = 'B'\nelse:\n    grade = 'C'\nprint(f'Assigned Grade: {grade}')",
            "explanation": "Demonstrates sequential branch evaluation.",
            "expected_output": "Assigned Grade: B"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Writing 'if x == True:' instead of 'if x:'.",
                "truth": "Comparing to True is non-idiomatic and fails for truthy values like non-empty lists.",
                "correction": "Use idiomatic truthiness checks: 'if items:'."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Branching",
              "Elif",
              "Truthy",
              "Falsy",
              "Short-Circuit"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Control flow directs program pathways based on truthiness evaluation."
            ]
          }
        ]
      },
      {
        "id": "py_w1d3_functions_def",
        "title": "Function Definitions, Return Semantics & Call Stacks",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_w1d3_conditionals_flow"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Functions encapsulate reusable logic behind named interfaces. In Python, functions are first-class citizen objects.",
              "Every call pushes a stack frame containing local variable bindings; return delivers a value and pops the frame."
            ],
            "analogy": "A function is like a certified laboratory test: inputs go in, standard steps run in isolation, and verified results return.",
            "key_principles": [
              "Functions without explicit return statement return None by default.",
              "Functions can return multiple values packed as tuples."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "def defines a callable function object."
              },
              {
                "text": "return terminates execution and yields values to caller."
              },
              {
                "text": "Tuple unpacking allows clean multi-value returns."
              }
            ]
          },
          {
            "type": "example",
            "title": "Function Definition & Multi-Return",
            "code": "def divide_with_remainder(a, b):\n    return a // b, a % b\n\nq, r = divide_with_remainder(17, 5)\nprint(f'Quotient: {q}, Remainder: {r}')",
            "explanation": "Returns two values packed as a tuple, cleanly unpacked by caller.",
            "expected_output": "Quotient: 3, Remainder: 2"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Forgetting that functions return None if return is omitted.",
                "truth": "Functions always return a value; omitting return implicitly returns None.",
                "correction": "Ensure explicit return for value-producing functions."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "def",
              "Call Stack",
              "Stack Frame",
              "Tuple Unpacking",
              "First-Class Functions"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Functions encapsulate logic and return explicit values or None."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w1d3_scope_params",
        "title": "LEGB Scope Resolution, Parameter Passing (*args, **kwargs) & Default Mechanics",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_w1d3_functions_def"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Python resolves variable names using the LEGB lookup chain: Local, Enclosing closures, Global module scope, and Built-ins. Assigning inside a function creates a local variable unless explicitly declared with 'global' or 'nonlocal'.",
              "Parameters support positional arguments, keyword arguments, *args (variable positional tuple), **kwargs (variable keyword dict), and default arguments. Default values are evaluated once at function definition time, making mutable defaults dangerous."
            ],
            "analogy": "LEGB is like looking for a tool: first in your pocket (Local), then your workbench (Enclosing), then the garage (Global), then the hardware store (Built-in).",
            "key_principles": [
              "Variables assigned in function bodies are local by default.",
              "*args collects extra positional arguments into a tuple; **kwargs collects keyword arguments into a dictionary.",
              "Never use mutable objects ([], {}) as default parameter values; use None as a sentinel."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "LEGB determines identifier resolution order."
              },
              {
                "text": "*args collects variable positional arguments as a tuple."
              },
              {
                "text": "**kwargs collects variable keyword arguments as a dictionary."
              },
              {
                "text": "Default values evaluate once at definition; always use None sentinel for mutable defaults."
              }
            ]
          },
          {
            "type": "example",
            "title": "Defensive Default Arguments and *args/**kwargs",
            "code": "def log_event(event_name, *tags, metadata=None, **extra):\n    if metadata is None:\n        metadata = {}\n    return {'event': event_name, 'tags': tags, 'metadata': metadata, 'extra': extra}\n\nprint(log_event('user_signup', 'web', 'tier_1', role='student'))",
            "explanation": "Safely combines positional, *args, None sentinel default, and **kwargs.",
            "expected_output": "{'event': 'user_signup', 'tags': ('web', 'tier_1'), 'metadata': {}, 'extra': {'role': 'student'}}"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Writing def func(items=[]): to initialize an empty list parameter.",
                "truth": "The list is created once at definition and shared across all calls, accumulating state.",
                "correction": "Always use def func(items=None): and initialize if items is None: items = []."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "LEGB",
              "*args",
              "**kwargs",
              "Mutable Default",
              "Sentinel Value",
              "Scope Resolution"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Understand LEGB name resolution and use None sentinels for mutable default arguments."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 4,
    "week_id": 1,
    "day_number": 4,
    "title": "Sequence Data Structures: Lists, Tuples & Memory Mutation",
    "goal": "Master mutable list arrays, memory over-allocation in CPython, immutable tuples, shallow vs deep copying, and sequence operations.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review contiguous array memory layouts",
      "Understand pointer array indirection in CPython"
    ],
    "recap_questions": [
      {
        "question": "How does CPython list allocation work?",
        "answer": "Lists are contiguous pointer arrays over-allocated by an exponential growth factor to achieve amortized O(1) appends."
      },
      {
        "question": "What is the difference between shallow and deep copy?",
        "answer": "A shallow copy duplicates the container but keeps references to the same nested objects; a deep copy recursively duplicates all child objects."
      }
    ],
    "concepts": [
      {
        "id": "py_v2_w1d4_lists",
        "title": "Python Lists & Dynamic Memory Over-Allocation",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_w1d3_default_keyword_args"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Python lists are mutable, variable-length sequence arrays implemented as contiguous blocks of object pointers (PyObject**).",
              "To provide amortized O(1) append operations, CPython allocates extra capacity whenever the list grows beyond its current buffer size."
            ],
            "analogy": "A Python list is like a row of auditorium seats with reserved buffer spaces; when people arrive, extra seats are already held so everyone doesn't have to relocate immediately.",
            "key_principles": [
              "append() is amortized O(1); insert(0, item) is O(N) due to shifting all pointers.",
              "Lists store references to objects, not the raw data values directly."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "append() adds to end; pop() removes from end."
              },
              {
                "text": "pop(0) shifts elements and is expensive."
              },
              {
                "text": "Over-allocation prevents constant realloc calls."
              }
            ]
          },
          {
            "type": "example",
            "title": "List Growth & Amortized Complexity",
            "code": "import sys\nitems = []\nfor i in range(5):\n    items.append(i)\n    print(f'Len: {len(items)}, Byte size: {sys.getsizeof(items)}')",
            "explanation": "Shows how internal byte size jumps in non-linear increments due to over-allocation.",
            "expected_output": "Len: 1, Byte size: 88\nLen: 2, Byte size: 88\nLen: 3, Byte size: 88\nLen: 4, Byte size: 88\nLen: 5, Byte size: 120"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using list.insert(0, val) inside loops.",
                "truth": "Inserting at index 0 requires shifting every existing pointer by 1, leading to O(N^2) complexity.",
                "correction": "Use collections.deque for efficient double-ended queue operations."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "PyObject**",
              "Amortized O(1)",
              "Over-Allocation",
              "Contiguous Array",
              "sys.getsizeof"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Lists are contiguous pointer arrays with amortized O(1) appends via over-allocation."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w1d4_tuples",
        "title": "Tuples, Immutability & Hashability Invariants",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w1d4_lists"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Tuples are fixed-length, immutable sequences. Because their size and contents cannot change after creation, CPython optimizes their memory allocation and garbage collection.",
              "A tuple is hashable only if all of its constituent elements are themselves hashable."
            ],
            "analogy": "A tuple is like an engraved brass plaque: once cast, the sequence of letters cannot be altered without melting down the entire metal.",
            "key_principles": [
              "Tuples consume less memory than lists of identical length.",
              "Tuples containing mutable elements (like lists) cannot be used as dictionary keys."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Tuples use parentheses () and trailing commas for single elements: (1,)."
              },
              {
                "text": "Tuples can be used as dictionary keys if all elements are hashable."
              },
              {
                "text": "CPython reuses small empty/cached tuples to reduce GC pressure."
              }
            ]
          },
          {
            "type": "example",
            "title": "Tuple Hashability and Dictionary Keys",
            "code": "coord = (10, 20)\ncache = {coord: 'Origin Server'}\nprint(f'Cached value: {cache[coord]}')\ntry:\n    invalid_key = (1, [2, 3])\n    hash(invalid_key)\nexcept TypeError as ex:\n    print(f'Caught error: {ex}')",
            "explanation": "Illustrates that tuples containing immutable items can be hashed and used as dictionary keys, whereas tuples with mutable items raise TypeError.",
            "expected_output": "Cached value: Origin Server\nCaught error: unhashable type: 'list'"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Creating a single-element tuple without a comma: x = (5).",
                "truth": "Parentheses around an expression without a trailing comma evaluate to an integer, not a tuple.",
                "correction": "Always add a trailing comma: x = (5,)."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Tuple",
              "Immutability",
              "Hashability",
              "Trailing Comma",
              "Cache Key"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Tuples provide immutable sequence storage and can serve as dictionary keys when elements are hashable."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w1d4_memory_mutation",
        "title": "Memory Mutation, Aliasing & Shallow vs Deep Copying",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w1d4_tuples"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "When a mutable object is assigned to multiple variables, all variables alias the exact same heap memory. Mutating one alters all.",
              "A shallow copy (list.copy() or copy.copy()) creates a new container but copies references to nested objects. copy.deepcopy() recursively copies all nested levels."
            ],
            "analogy": "A shallow copy is like photocopying a table of contents that still points to the same library books; a deep copy photocopies the entire library.",
            "key_principles": [
              "Assignment never copies objects; it creates an alias.",
              "Modifying a nested mutable object in a shallow copy mutates the original."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "b = a creates an alias (a is b)."
              },
              {
                "text": "b = a.copy() creates a shallow clone."
              },
              {
                "text": "copy.deepcopy() isolates nested structures completely."
              }
            ]
          },
          {
            "type": "example",
            "title": "Aliasing vs Shallow Copy vs Deep Copy",
            "code": "import copy\norig = [[1, 2], [3, 4]]\nshallow = orig.copy()\ndeep = copy.deepcopy(orig)\norig[0][0] = 99\nprint(f'Original: {orig}')\nprint(f'Shallow: {shallow}')\nprint(f'Deep: {deep}')",
            "explanation": "Mutating a nested list alters the shallow copy because nested pointers are shared, but the deep copy remains pristine.",
            "expected_output": "Original: [[99, 2], [3, 4]]\nShallow: [[99, 2], [3, 4]]\nDeep: [[1, 2], [3, 4]]"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Assuming list.copy() protects nested lists from mutation.",
                "truth": "Shallow copy only clones the outermost pointer array.",
                "correction": "Use copy.deepcopy() when dealing with nested structures."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Aliasing",
              "Shallow Copy",
              "Deep Copy",
              "copy.deepcopy",
              "Pointer Sharing"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Distinguish between aliasing, shallow copying, and deep copying to prevent unexpected state mutations."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 5,
    "week_id": 1,
    "day_number": 5,
    "title": "Hash-Based Collections: Dictionaries & Sets",
    "goal": "Master hash table mechanics in CPython, compact dictionary memory layouts, set mathematics, and collision resolution via open addressing with perturbation.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review hash functions and hash table fundamentals",
      "Understand key uniqueness and hash collisions"
    ],
    "recap_questions": [
      {
        "question": "How does CPython resolve hash collisions in dictionaries?",
        "answer": "Using open addressing with a recurrence perturbation formula that samples pseudo-random sequence indexes."
      },
      {
        "question": "Why must dictionary keys be hashable and immutable?",
        "answer": "If a key mutates after insertion, its hash value changes and it can no longer be located in its assigned hash bucket."
      }
    ],
    "concepts": [
      {
        "id": "py_v2_w1d5_dicts",
        "title": "Dictionaries & Compact Hash Table Layout",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w1d4_memory_mutation"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Python dictionaries provide key-value mappings backed by compact hash tables. Since Python 3.6+, dictionaries preserve insertion order by storing entries in a dense array alongside a sparse hash index table.",
              "Key lookups compute hash(key) and resolve table offsets in average O(1) time."
            ],
            "analogy": "A dictionary is like a hotel room registry: the index table points guests (hashes) directly to their assigned room numbers (dense entries).",
            "key_principles": [
              "dict preserves insertion order since Python 3.6+ as a language spec guarantee.",
              "Dictionary lookups, insertions, and deletions are amortized O(1)."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Keys must implement __hash__ and __eq__."
              },
              {
                "text": "dict.get(key, default) avoids KeyError."
              },
              {
                "text": "dict.setdefault() and collections.defaultdict simplify grouped aggregations."
              }
            ]
          },
          {
            "type": "example",
            "title": "Dictionary Operations & Ordering",
            "code": "user = {'id': 101, 'name': 'Alice', 'role': 'Engineer'}\nprint(f'Keys in insertion order: {list(user.keys())}')\nprint(f'Safe lookup: {user.get(\"department\", \"General\")}')",
            "explanation": "Demonstrates order preservation and safe key retrieval without throwing KeyError.",
            "expected_output": "Keys in insertion order: ['id', 'name', 'role']\nSafe lookup: General"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Accessing missing keys with dict[key] without handling KeyError.",
                "truth": "Bracket syntax throws KeyError when a key is absent.",
                "correction": "Use dict.get(key, default) or 'if key in dict:' for optional keys."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Compact Hash Table",
              "Insertion Order",
              "KeyError",
              "hash()",
              "Dense Array"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Dictionaries provide fast O(1) key-value access while guaranteeing insertion order."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w1d5_sets",
        "title": "Sets, Mathematical Set Theory & Deduplication",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w1d5_dicts"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Sets are mutable, unordered collections of unique hashable objects implemented using a hash table containing only keys without values.",
              "Sets support mathematical set operations: union (|), intersection (&), difference (-), and symmetric difference (^)."
            ],
            "analogy": "A set is like a security checkpoint scanner: duplicate passes are rejected, and only distinct valid credentials remain.",
            "key_principles": [
              "Set membership testing ('x in s') is O(1) compared to list search O(N).",
              "Set elements must be immutable and hashable."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "set() eliminates duplicates from sequences."
              },
              {
                "text": "Union: s1 | s2; Intersection: s1 & s2; Difference: s1 - s2."
              },
              {
                "text": "frozenset provides an immutable, hashable set variant."
              }
            ]
          },
          {
            "type": "example",
            "title": "Mathematical Set Operations",
            "code": "engineers = {'Alice', 'Bob', 'Charlie'}\nmanagers = {'Bob', 'Diana'}\nprint(f'Both roles (Intersection): {engineers & managers}')\nprint(f'All personnel (Union): {engineers | managers}')\nprint(f'Engineers only (Difference): {engineers - managers}')",
            "explanation": "Computes set intersection, union, and difference in clean declarative syntax.",
            "expected_output": "Both roles (Intersection): {'Bob'}\nAll personnel (Union): {'Alice', 'Bob', 'Charlie', 'Diana'}\nEngineers only (Difference): {'Alice', 'Charlie'}"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using a list for repeated membership checks inside loops.",
                "truth": "Searching an item in a list of N elements is O(N), yielding O(N^2) in loops.",
                "correction": "Convert candidate collections to set for O(1) membership lookups."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Set Theory",
              "Intersection",
              "Union",
              "Deduplication",
              "frozenset"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Sets deliver O(1) membership testing and mathematical operations on unique elements."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w1d5_hash_table_mechanics",
        "title": "Hash Functions, Collisions & Open Addressing Perturbation",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "py_v2_w1d5_sets"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "When a key is inserted into a dictionary, CPython executes hash(key) to compute an integer hash code, masked to fit the hash table capacity.",
              "If two keys hash to the same bucket index, CPython resolves the collision using open addressing with a perturbation recurrence: j = (5*j + 1 + perturb) >> 5."
            ],
            "analogy": "Open addressing perturbation is like a parking lot algorithm: if slot 5 is occupied, a deterministic formula checks slot 26, then 11, until an empty spot is found.",
            "key_principles": [
              "CPython resizes hash tables when load factor exceeds 2/3 (66%).",
              "Hash randomization (SipHash) prevents hash-flooding denial-of-service attacks."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Hash codes are randomized per Python process for security."
              },
              {
                "text": "Custom classes override __hash__ and __eq__ together."
              },
              {
                "text": "Never mutate objects used as dictionary keys."
              }
            ]
          },
          {
            "type": "example",
            "title": "Custom Hashable Class Invariants",
            "code": "class Record:\n    def __init__(self, key):\n        self.key = key\n    def __hash__(self):\n        return hash(self.key)\n    def __eq__(self, other):\n        return isinstance(other, Record) and self.key == other.key\n\nr1 = Record('A1')\nr2 = Record('A1')\ndata = {r1: 'Active'}\nprint(f'Found via r2: {data.get(r2)}')",
            "explanation": "Demonstrates how matching __hash__ and __eq__ allows two distinct instances with equal state to look up the same dictionary entry.",
            "expected_output": "Found via r2: Active"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Implementing __eq__ without implementing __hash__ in custom classes.",
                "truth": "Python sets __hash__ to None if __eq__ is overridden without __hash__, making instances unhashable.",
                "correction": "Always implement both __hash__ and __eq__ simultaneously."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Open Addressing",
              "Perturbation",
              "SipHash",
              "Hash Collision",
              "Load Factor"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Properly coordinate __hash__ and __eq__ to preserve hash table invariants."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 6,
    "week_id": 1,
    "day_number": 6,
    "title": "Comprehensions & Advanced Iteration",
    "goal": "Master list, dictionary, and set comprehensions, lazy generator expressions, the iterator protocol (__iter__, __next__), and itertools.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review for-in loop mechanics",
      "Understand eager collection construction vs lazy stream generation"
    ],
    "recap_questions": [
      {
        "question": "What is the difference between a list comprehension and a generator expression?",
        "answer": "A list comprehension eagerly builds the full list in memory; a generator expression produces items lazily on demand with O(1) memory."
      },
      {
        "question": "How does the iterator protocol signal that iteration is finished?",
        "answer": "By raising a StopIteration exception when __next__() has no further items."
      }
    ],
    "concepts": [
      {
        "id": "py_v2_w1d6_comprehensions",
        "title": "List, Set & Dictionary Comprehensions with Filtering",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w1d5_hash_table_mechanics"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Comprehensions provide a concise, declarative syntax for transforming and filtering iterable sequences into lists, sets, or dictionaries.",
              "Under the hood, CPython optimizes comprehensions using specialized LIST_APPEND, SET_ADD, and MAP_ADD opcodes executed in local scope."
            ],
            "analogy": "A comprehension is like an automated assembly line with inspection gates: parts enter, pass through sorting filters, and are assembled in a single sweep.",
            "key_principles": [
              "Comprehensions execute faster than manual append loops due to specialized bytecode.",
              "Avoid deep nesting (more than 2 levels) to maintain readability."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "List: [expr for x in iterable if cond]."
              },
              {
                "text": "Dict: {k_expr: v_expr for x in iterable if cond}."
              },
              {
                "text": "Set: {expr for x in iterable if cond}."
              }
            ]
          },
          {
            "type": "example",
            "title": "Comprehensions in Action",
            "code": "squares = [x**2 for x in range(1, 6) if x % 2 != 0]\nlookup = {x: x**2 for x in squares}\nprint(f'Odd squares: {squares}')\nprint(f'Lookup mapping: {lookup}')",
            "explanation": "Constructs filtered list and dictionary in clean declarative syntax.",
            "expected_output": "Odd squares: [1, 9, 25]\nLookup mapping: {1: 1, 9: 81, 25: 625}"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using comprehensions purely for side effects: [print(x) for x in items].",
                "truth": "Comprehensions allocate a list in memory; doing so for side effects wastes memory.",
                "correction": "Use standard for loops for side effects."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "List Comprehension",
              "Dict Comprehension",
              "LIST_APPEND",
              "Filter Expression",
              "Declarative"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Comprehensions transform sequences cleanly and efficiently into target data structures."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w1d6_generators",
        "title": "Generator Functions, yield & The Iterator Protocol",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w1d6_comprehensions"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "A generator function contains the 'yield' statement. When invoked, it returns a generator iterator without executing the function body immediately.",
              "Each call to next() resumes execution until the next yield, producing values on demand with constant O(1) memory overhead."
            ],
            "analogy": "A generator is like a water dispenser with a push button: it pours one cup at a time when requested, rather than flooding the room with a million cups all at once.",
            "key_principles": [
              "Generators preserve frame state between yields.",
              "Ideal for processing massive datasets, log streams, and infinite sequences."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "yield pauses execution and yields a value."
              },
              {
                "text": "Generator expressions use parentheses: (x**2 for x in seq)."
              },
              {
                "text": "StopIteration terminates iteration loops."
              }
            ]
          },
          {
            "type": "example",
            "title": "Streaming Large Ranges with Generators",
            "code": "def count_up(limit):\n    n = 1\n    while n <= limit:\n        yield n\n        n += 1\n\ngen = count_up(3)\nprint(next(gen))\nprint(next(gen))\nprint(next(gen))",
            "explanation": "Demonstrates sequential yield stepping and state resumption across calls.",
            "expected_output": "1\n2\n3"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Trying to iterate over a generator twice.",
                "truth": "Generators are single-pass iterators; once exhausted, subsequent iterations yield nothing.",
                "correction": "Re-instantiate the generator or convert to list if reuse is required."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "yield",
              "Generator",
              "Iterator Protocol",
              "StopIteration",
              "Lazy Evaluation"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Generators deliver memory-efficient on-demand iteration for large data streams."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w1d6_itertools",
        "title": "Advanced Iteration Mechanics with itertools",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "py_v2_w1d6_generators"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The standard library itertools module provides composable, high-performance iterator building blocks implemented in fast C.",
              "Key functions include chain() for combining streams, islice() for lazy slicing, and groupby() for streaming aggregation."
            ],
            "analogy": "itertools is like a set of industrial piping valves and connectors: you can chain, split, or filter high-volume data streams without ever storing the fluid.",
            "key_principles": [
              "itertools iterators consume O(1) auxiliary memory.",
              "itertools.chain() links multiple iterables without concatenating them."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "chain(seq1, seq2) iterates sequences sequentially."
              },
              {
                "text": "islice(gen, start, stop) slices iterators without exhausting memory."
              },
              {
                "text": "product() computes cartesian products."
              }
            ]
          },
          {
            "type": "example",
            "title": "Chaining and Slicing Streams",
            "code": "import itertools\ncombined = itertools.chain([1, 2], [3, 4])\nslice_view = list(itertools.islice(combined, 1, 3))\nprint(f'Sliced chained items: {slice_view}')",
            "explanation": "Demonstrates lazy iterator composition using chain and islice.",
            "expected_output": "Sliced chained items: [2, 3]"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using itertools.groupby on unsorted data.",
                "truth": "groupby only groups consecutive matching elements; non-consecutive duplicates appear as separate groups.",
                "correction": "Always sort data by the grouping key before calling itertools.groupby."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "itertools",
              "chain",
              "islice",
              "groupby",
              "Memory Efficiency"
            ]
          },
          {
            "type": "summary",
            "items": [
              "itertools provides fast C-level building blocks for complex iterator workflows."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 7,
    "week_id": 1,
    "day_number": 7,
    "title": "Week 1 Consolidation, Architecture Defense & Project: Student Gradebook Analytics",
    "goal": "Consolidate Week 1 foundations by building a robust CLI Gradebook Analytics system featuring structured data models, statistical computations, and error handling.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review Week 1: runtime, control flow, functions, sequences, dicts, and comprehensions",
      "Prepare modular project architecture"
    ],
    "recap_questions": [
      {
        "question": "How should multi-student grade data be structured in memory?",
        "answer": "Using a dictionary mapping student IDs to dict records containing names, subject scores lists, and calculated aggregates."
      },
      {
        "question": "How do you defensively handle missing student records?",
        "answer": "Using dict.get() with sentinels or checking key membership before querying scores."
      }
    ],
    "concepts": [
      {
        "id": "py_v2_w1d7_project_architecture",
        "title": "CLI Gradebook Data Architecture & Record Modeling",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w1d6_itertools"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Building robust CLI analytics requires a clean data layer that separates raw record storage from business metrics and presentation.",
              "We model student grade records as structured dictionary schemas with defensive validation on assignment."
            ],
            "analogy": "Data architecture is like the blueprint of an office filing cabinet: having labeled drawers for raw files, active calculations, and summary reports prevents chaos.",
            "key_principles": [
              "Decouple storage structures from reporting functions.",
              "Validate scores (0 to 100) at ingestion time."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Store student records indexed by unique ID."
              },
              {
                "text": "Nest subject grades as dict mappings."
              },
              {
                "text": "Keep calculated metrics idempotent."
              }
            ]
          },
          {
            "type": "example",
            "title": "Gradebook Record Ingestion",
            "code": "gradebook = {}\ndef add_student(s_id, name, scores):\n    gradebook[s_id] = {'name': name, 'scores': scores}\nadd_student('S101', 'Alice', [88, 92, 79])\nprint(f'Student record added: {gradebook[\"S101\"][\"name\"]}')",
            "explanation": "Initializes student database record with validated score lists.",
            "expected_output": "Student record added: Alice"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Modifying student scores directly without validation.",
                "truth": "Allows negative scores or values over 100 to corrupt statistical averages.",
                "correction": "Use setter helper functions with boundary assertions."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Data Modeling",
              "Schema",
              "Record Ingestion",
              "Idempotency",
              "Validation"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Clean record modeling is the foundation of reliable analytics software."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w1d7_gradebook_implementation",
        "title": "Statistical Metrics Computation & Report Formatting",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w1d7_project_architecture"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Analytics engines process raw observations into business metrics: arithmetic means, median percentiles, letter grade classifications, and class-wide performance rankings.",
              "Using comprehensions and standard math functions yields concise, maintainable reporting logic."
            ],
            "analogy": "Computing summary metrics is like generating a medical chart: raw lab numbers are translated into clear diagnostic health indicators.",
            "key_principles": [
              "Use sum(scores) / len(scores) with division-by-zero guards.",
              "Format tabular output using aligned f-string specifiers."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Calculate GPA and average scores per student."
              },
              {
                "text": "Rank students by descending overall average."
              },
              {
                "text": "Generate formatted ASCII summary tables."
              }
            ]
          },
          {
            "type": "example",
            "title": "Grade Computation and Tabular Output",
            "code": "def compute_gpa(scores):\n    return sum(scores) / len(scores) if scores else 0.0\navg = compute_gpa([88, 92, 79])\nprint(f'Student Average: {avg:.2f}')",
            "explanation": "Calculates arithmetic mean with division-by-zero protection and formats to two decimal places.",
            "expected_output": "Student Average: 86.33"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Failing to guard against empty score lists when calculating averages.",
                "truth": "sum([]) / len([]) triggers ZeroDivisionError.",
                "correction": "Always check 'if scores:' before division."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Arithmetic Mean",
              "ZeroDivisionError",
              "ASCII Table",
              "Format Specifiers",
              "Ranking"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Analytical computations require defensive guards against empty data collections."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w1d7_defense_review",
        "title": "Code Review, Defensive Edge Cases & Architectural Defense",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "py_v2_w1d7_gradebook_implementation"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Engineering excellence requires code defensiveness: ensuring your application handles empty datasets, malformed inputs, duplicate IDs, and extreme outliers without crashing.",
              "During architectural defense, engineers explain complexity trade-offs and justify their data structure choices."
            ],
            "analogy": "Architectural defense is like a building inspection: you verify that the structural foundations can withstand storms, power cuts, and unexpected stress loads.",
            "key_principles": [
              "Test boundary conditions: 0 scores, duplicate student IDs, single-student class.",
              "Defend O(1) dictionary lookups vs O(N) list searches."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Handle non-numeric score inputs gracefully."
              },
              {
                "text": "Prevent duplicate student IDs from overwriting existing profiles."
              },
              {
                "text": "Document asymptotic complexity of report generation."
              }
            ]
          },
          {
            "type": "example",
            "title": "Defensive ID Registration",
            "code": "def register_student(book, s_id, name):\n    if s_id in book:\n        raise ValueError(f'Student ID {s_id} already registered.')\n    book[s_id] = {'name': name, 'scores': []}\n\nbook = {'S1': {'name': 'Sam', 'scores': []}}\ntry:\n    register_student(book, 'S1', 'Duplicate')\nexcept ValueError as ex:\n    print(f'Handled defense: {ex}')",
            "explanation": "Defends against silent overwrites by raising explicit ValueError on duplicate key registration.",
            "expected_output": "Handled defense: Student ID S1 already registered."
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Allowing duplicate IDs to silently overwrite existing data.",
                "truth": "Silently loses previous grades and records without audit traces.",
                "correction": "Raise explicit exceptions or return error status flags."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Architectural Defense",
              "Edge Cases",
              "Audit Trail",
              "Boundary Conditions",
              "Code Review"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Defend system integrity through strict input validation and boundary protections."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 8,
    "week_id": 2,
    "day_number": 1,
    "title": "Robust Programming: Exception Handling & Defensive Design",
    "goal": "Master Python exception hierarchies (BaseException vs Exception), try/except/else/finally execution flows, custom domain exceptions, and defensive contracts.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review built-in exceptions: ValueError, KeyError, TypeError, IndexError",
      "Understand stack trace unwinding"
    ],
    "recap_questions": [
      {
        "question": "What is the purpose of the 'else' block in try/except?",
        "answer": "The else block executes only if the try block completes successfully without raising any exceptions."
      },
      {
        "question": "Why should you never catch BaseException directly?",
        "answer": "Catching BaseException intercepts KeyboardInterrupt and SystemExit, preventing clean program termination."
      }
    ],
    "concepts": [
      {
        "id": "py_v2_w2d1_exceptions",
        "title": "The Exception Hierarchy & try/except/else/finally Flow",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w1d7_defense_review"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Python treats exceptions as first-class objects deriving from BaseException. Application code should inherit from or catch 'Exception', preserving system signals like KeyboardInterrupt.",
              "The try/except/else/finally construct provides total control over error containment and resource cleanup."
            ],
            "analogy": "Exception handling is like a hospital emergency triage: minor cuts are treated locally, while systemic crises escalate to specialists without shutting down the facility.",
            "key_principles": [
              "finally always executes, even if return or break occurs inside try.",
              "else runs only when no exception was raised in try."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Catch specific exceptions (ValueError), never bare 'except:'."
              },
              {
                "text": "try isolates risky operations."
              },
              {
                "text": "finally guarantees resource settlement."
              }
            ]
          },
          {
            "type": "example",
            "title": "try/except/else/finally Complete Lifecycle",
            "code": "try:\n    val = int('42')\nexcept ValueError:\n    print('Conversion failed!')\nelse:\n    print(f'Parsed successfully: {val}')\nfinally:\n    print('Cleanup complete.')",
            "explanation": "Executes try, succeeds, triggers else, and finishes with mandatory finally.",
            "expected_output": "Parsed successfully: 42\nCleanup complete."
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using bare 'except:' without specifying an exception class.",
                "truth": "Bare except catches system signals like KeyboardInterrupt and memory aborts, making programs unkillable.",
                "correction": "Always catch Exception or specific subclasses."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "BaseException",
              "Exception",
              "try-except-else-finally",
              "Stack Unwinding",
              "Cleanup"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Structure exception handling defensively using specific exception types and finally blocks."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d1_custom_exceptions",
        "title": "Creating Domain-Specific Custom Exceptions & Exception Chaining",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d1_exceptions"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Enterprise systems define custom domain exceptions inheriting from Exception to distinguish application-level logic failures from low-level runtime errors.",
              "Python 3 exception chaining ('raise ... from err') preserves the original cause traceback for production observability."
            ],
            "analogy": "A custom exception is like a company's specific warranty return form: it carries exact business context rather than a generic error code.",
            "key_principles": [
              "Custom exceptions should subclass Exception, not BaseException.",
              "Use 'raise NewException() from original_error' to preserve root causes."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Define base AppError for your package."
              },
              {
                "text": "Attach diagnostic metadata (entity_id, status_code) to exception attributes."
              },
              {
                "text": "Preserve stack traces via explicit chaining."
              }
            ]
          },
          {
            "type": "example",
            "title": "Custom Exception and Explicit Chaining",
            "code": "class InsufficientFundsError(Exception):\n    def __init__(self, balance, amount):\n        super().__init__(f'Cannot withdraw {amount}; balance is {balance}')\n        self.balance = balance\n        self.amount = amount\n\ntry:\n    raise InsufficientFundsError(50, 100)\nexcept InsufficientFundsError as err:\n    print(f'Caught: {err}')",
            "explanation": "Demonstrates declaring and handling domain exceptions carrying structured context.",
            "expected_output": "Caught: Cannot withdraw 100; balance is 50"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Raising generic string messages like raise 'Error'.",
                "truth": "Python 3 strictly disallows raising non-exception objects; strings trigger TypeError.",
                "correction": "Always instantiate an Exception subclass."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Custom Exception",
              "Exception Chaining",
              "Traceback",
              "Root Cause",
              "Domain Error"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Define domain exception hierarchies to provide structured diagnostic context."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d1_defensive_design",
        "title": "Defensive Programming: Assertions, Sentinels & Fail-Fast Principles",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d1_custom_exceptions"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Defensive programming mandates failing fast: validating preconditions immediately at method boundaries before partial state mutation occurs.",
              "Python assertions ('assert cond, msg') verify internal developer invariants during testing, but must not be used for user input validation because assertions can be disabled with the -O optimize flag."
            ],
            "analogy": "Failing fast is like checking your passport before leaving for the airport, rather than discovering it is missing at the boarding gate.",
            "key_principles": [
              "Assertions verify internal invariants and can be stripped with python -O.",
              "Use explicit ValueError / TypeError for user and external data validation."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Validate arguments at function entry."
              },
              {
                "text": "Use sentinel objects (object()) for unique missingness checks."
              },
              {
                "text": "Fail immediately to avoid corrupting persistent state."
              }
            ]
          },
          {
            "type": "example",
            "title": "Fail-Fast Boundary Validation",
            "code": "def transfer(amount):\n    if not isinstance(amount, (int, float)) or amount <= 0:\n        raise ValueError(f'Transfer amount must be positive number: {amount}')\n    return f'Transferred ${amount:.2f}'\n\ntry:\n    transfer(-20)\nexcept ValueError as ex:\n    print(f'Validation rejected: {ex}')",
            "explanation": "Rejects invalid inputs at the method boundary with clear diagnostic error.",
            "expected_output": "Validation rejected: Transfer amount must be positive number: -20"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using assert for production user authentication or validation.",
                "truth": "Running 'python -O' removes all assert statements entirely, bypassing checks.",
                "correction": "Use explicit 'if not cond: raise ValueError' for production validation."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Fail-Fast",
              "Assertions",
              "Preconditions",
              "Sentinel",
              "-O Flag"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Validate inputs at boundaries and fail fast to preserve system integrity."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 9,
    "week_id": 2,
    "day_number": 2,
    "title": "File I/O, Context Managers & JSON/CSV Serialization",
    "goal": "Master OS file stream interactions, buffer flushing, deterministic resource management via context managers (with), and structured JSON/CSV data exchange.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review standard filesystem paths and directory trees",
      "Understand text encoding (UTF-8) vs binary byte streams"
    ],
    "recap_questions": [
      {
        "question": "Why is using 'with open(...) as f:' mandatory in production Python?",
        "answer": "The context manager guarantees file descriptor closure upon exiting the block, even if unhandled exceptions occur."
      },
      {
        "question": "What is the difference between json.dump and json.dumps?",
        "answer": "json.dump writes directly to an open file stream; json.dumps serializes data into an in-memory string."
      }
    ],
    "concepts": [
      {
        "id": "py_v2_w2d2_file_streams",
        "title": "File Streams, Buffer Mechanics & UTF-8 Encodings",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d1_defensive_design"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Files are accessed as streamed OS file descriptors in text mode ('r', 'w', 'a') or binary mode ('rb', 'wb').",
              "In text mode, CPython handles newline translation ('\\n') and character decoding via the specified encoding (always specify encoding='utf-8')."
            ],
            "analogy": "A file stream is like a pipeline connected to a reservoir: opening opens the valve, reading draws water through filters, and closing seals the valve.",
            "key_principles": [
              "Always specify encoding='utf-8' explicitly to prevent OS-dependent encoding bugs.",
              "Files use buffered I/O; changes commit to disk upon flush() or close()."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "'r': read; 'w': overwrite; 'a': append."
              },
              {
                "text": "read() reads entire file; readline() reads line; readlines() reads all lines into list."
              },
              {
                "text": "Binary mode ('rb', 'wb') bypasses encoding for images and serialized bytes."
              }
            ]
          },
          {
            "type": "example",
            "title": "Buffered File Writing and Reading",
            "code": "import io\nstream = io.StringIO()\nstream.write('OpportunityAI File Engine\\nLine 2')\nstream.seek(0)\nprint(f'Read from stream:\\n{stream.read()}')",
            "explanation": "Demonstrates stream reading and writing using an in-memory string stream buffer.",
            "expected_output": "Read from stream:\nOpportunityAI File Engine\nLine 2"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Omitting encoding='utf-8' when opening text files.",
                "truth": "Windows defaults to Windows-1252 or CP1252, causing UnicodeDecodeError when reading non-ASCII characters.",
                "correction": "Always write: open('file.txt', 'r', encoding='utf-8')."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "File Stream",
              "Buffer Flushing",
              "UTF-8",
              "StringIO",
              "UnicodeDecodeError"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Always specify explicit UTF-8 encoding when opening text file streams."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d2_context_managers_with",
        "title": "Deterministic Cleanup: Context Managers & the with Statement",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d2_file_streams"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The 'with' statement invokes Python's context management protocol (__enter__ and __exit__).",
              "When exiting the 'with' block, __exit__ executes with guaranteed certainty, closing file descriptors, releasing locks, and settling database transactions even under unhandled exceptions."
            ],
            "analogy": "A context manager is like a high-security badge access room: entering checks your badge (__enter__), and opening the door to leave automatically clicks the lock behind you (__exit__).",
            "key_principles": [
              "__exit__ receives (exc_type, exc_val, exc_tb) and can suppress exceptions by returning True.",
              "contextlib.contextmanager allows creating context managers with generator functions."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "with open(...) as f: guarantees file closure."
              },
              {
                "text": "contextlib.contextmanager simplifies custom resource guards."
              },
              {
                "text": "Guarantees resource release without manual finally boilerplate."
              }
            ]
          },
          {
            "type": "example",
            "title": "Custom Context Manager via Generator",
            "code": "from contextlib import contextmanager\n\n@contextmanager\ndef log_stage(name):\n    print(f'Entering stage: {name}')\n    try:\n        yield\n    finally:\n        print(f'Exited stage: {name}')\n\nwith log_stage('Database Sync'):\n    print('Processing records...')",
            "explanation": "Demonstrates lifecycle entry, yield execution, and guaranteed cleanup.",
            "expected_output": "Entering stage: Database Sync\nProcessing records...\nExited stage: Database Sync"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Relying on garbage collection to close files: f = open(...).",
                "truth": "CPython refcounting may close files, but PyPy or JPython will leak file descriptors until GC runs.",
                "correction": "Always wrap file operations in a 'with' block."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Context Manager",
              "__enter__",
              "__exit__",
              "with statement",
              "contextlib"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use with context managers to guarantee resource cleanup and prevent descriptor leaks."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d2_json_csv_serialization",
        "title": "Structured Data Exchange: JSON and CSV Serialization",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d2_context_managers_with"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Modern applications exchange structured data using JSON (JavaScript Object Notation) and CSV (Comma-Separated Values).",
              "The standard library 'json' and 'csv' modules parse and serialize native Python dictionaries and lists to/from structured text formats."
            ],
            "analogy": "Serialization is like freeze-drying an object for transport: you dehydrate it into compact text for travel, and rehydrate it into a functional object on the other end.",
            "key_principles": [
              "json.dumps(obj) serializes to string; json.loads(s) parses from string.",
              "csv.DictReader and csv.DictWriter map CSV rows directly to Python dictionaries."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "JSON maps dicts, lists, strings, numbers, booleans, and None."
              },
              {
                "text": "datetime objects require custom JSONEncoder serialization."
              },
              {
                "text": "csv.DictWriter ensures fieldname column alignment."
              }
            ]
          },
          {
            "type": "example",
            "title": "JSON Serialization and Deserialization",
            "code": "import json\npayload = {'user_id': 101, 'active': True, 'scores': [95, 88]}\njson_text = json.dumps(payload)\nrestored = json.loads(json_text)\nprint(f'Serialized JSON: {json_text}')\nprint(f'Restored user: {restored[\"user_id\"]}')",
            "explanation": "Serializes a dictionary to JSON string and parses it back into an active Python dictionary.",
            "expected_output": "Serialized JSON: {\"user_id\": 101, \"active\": true, \"scores\": [95, 88]}\nRestored user: 101"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Attempting to serialize datetime or custom objects with json.dumps without custom encoder.",
                "truth": "Default JSON serializer raises TypeError: Object of type datetime is not JSON serializable.",
                "correction": "Pass default=str or write a custom JSONEncoder subclass."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "JSON",
              "CSV",
              "Serialization",
              "json.dumps",
              "csv.DictReader"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Serialize application state reliably using standard JSON and CSV modules."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 10,
    "week_id": 2,
    "day_number": 3,
    "title": "Modular Architecture: Modules, Packages & Virtual Environments",
    "goal": "Master modular Python architecture, sys.path import resolution, package namespaces with __init__.py, absolute vs relative imports, and virtual environment isolation.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Understand operating system PATH and directory structures",
      "Inspect sys.modules and sys.path in Python REPL"
    ],
    "recap_questions": [
      {
        "question": "How does Python find imported modules?",
        "answer": "By searching directories listed in sys.path sequentially (starting with the current script directory, then PYTHONPATH, then standard library and site-packages)."
      },
      {
        "question": "Why are virtual environments necessary in production?",
        "answer": "They isolate package dependencies per project, preventing conflicting package versions in global Python."
      }
    ],
    "concepts": [
      {
        "id": "py_v2_w2d3_modules_import_system",
        "title": "Module Architecture, sys.path & The Import System",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d2_json_csv_serialization"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Any .py file is a module in Python. Importing a module executes its top-level code once and caches the resulting namespace in sys.modules.",
              "Python searches for modules across directories defined in sys.path: current directory, PYTHONPATH environment variable, and standard library/site-packages."
            ],
            "analogy": "The import system is like a library reference desk: when you request a book, the librarian checks if it is already on the desk (sys.modules) before walking the library aisles (sys.path).",
            "key_principles": [
              "Modules are cached in sys.modules; repeated imports execute zero times.",
              "Top-level statements in a module execute on first import."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "import module brings namespace in."
              },
              {
                "text": "from module import func imports specific symbol."
              },
              {
                "text": "sys.modules avoids redundant re-execution."
              }
            ]
          },
          {
            "type": "example",
            "title": "Inspecting sys.modules and Import Caching",
            "code": "import math\nimport sys\nprint(f'Is math cached: {\"math\" in sys.modules}')\nprint(f'Math Pi: {math.pi}')",
            "explanation": "Verifies that the math module is registered in sys.modules after import.",
            "expected_output": "Is math cached: True\nMath Pi: 3.141592653589793"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Creating a file named 'math.py' or 'random.py' in your project directory.",
                "truth": "Shadows standard library modules because current directory comes first in sys.path, causing ImportError.",
                "correction": "Never name project script files after standard library modules."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "sys.path",
              "sys.modules",
              "Module Shadowing",
              "Import System",
              "Namespace"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Understand sys.path to architect clean multi-module applications without namespace collisions."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d3_packages_init_py",
        "title": "Packages, __init__.py & Absolute vs Relative Imports",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d3_modules_import_system"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "A package is a directory containing Python modules. While Python 3.3+ supports namespace packages without __init__.py, explicit __init__.py files remain standard for defining package boundaries and exports via __all__.",
              "Absolute imports (from mypkg.utils import helper) are strongly preferred over implicit relative imports."
            ],
            "analogy": "A package is like a departmental folder in a corporate archive: __init__.py is the front directory page listing approved contacts.",
            "key_principles": [
              "__init__.py executes when the package directory is imported.",
              "__all__ = ['func1', 'ClassA'] defines the public API exported during 'from pkg import *'."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Absolute imports clarify dependency paths."
              },
              {
                "text": "Relative imports (from . import sibling) are allowed within packages."
              },
              {
                "text": "Avoid circular imports by reorganizing architectural boundaries."
              }
            ]
          },
          {
            "type": "example",
            "title": "Package Public API Export (__all__)",
            "code": "# In package __init__.py:\n__all__ = ['core_calc']\ndef core_calc(x):\n    return x * 2\n\nprint(f'Exported API: {__all__}')",
            "explanation": "Demonstrates defining the public export boundary of a package.",
            "expected_output": "Exported API: ['core_calc']"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using circular imports: module A imports B, and B imports A at top-level.",
                "truth": "Triggers ImportError: cannot import name ... partially initialized module.",
                "correction": "Refactor shared logic into a separate common module or import inside functions."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Package",
              "__init__.py",
              "__all__",
              "Circular Import",
              "Absolute Import"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use explicit package boundaries and __all__ exports to maintain clean software architecture."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d3_virtual_environments_pip",
        "title": "Virtual Environments, Dependency Pinning & pyproject.toml",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d3_packages_init_py"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Virtual environments (venv) create isolated Python directory trees with their own Python binary, standard libraries, and site-packages.",
              "Modern Python standards (PEP 517/518/621) utilize pyproject.toml or requirements.txt with pinned versions to ensure reproducible environments across production."
            ],
            "analogy": "A virtual environment is like a cleanroom workstation: any chemicals (packages) installed for this project stay isolated and cannot contaminate other projects.",
            "key_principles": [
              "python -m venv .venv creates an isolated environment.",
              "pip freeze > requirements.txt captures exact pinned dependencies."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Activate: source .venv/bin/activate (Linux/macOS) or .venv\\Scripts\\activate (Windows)."
              },
              {
                "text": "Pinned versions (requests==2.31.0) prevent breaking changes on redeploy."
              },
              {
                "text": "Never commit the .venv directory to git (add to .gitignore)."
              }
            ]
          },
          {
            "type": "example",
            "title": "Virtual Environment CLI Workflow",
            "code": "# Terminal commands for dependency isolation:\n# python -m venv .venv\n# source .venv/bin/activate\n# pip install requests==2.31.0\n# pip freeze > requirements.txt",
            "explanation": "Illustrates the standard lifecycle of isolated dependency management.",
            "expected_output": "# Executed in terminal"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Installing packages globally with sudo pip install.",
                "truth": "Pollutes OS package manager dependencies and causes cross-project version collisions.",
                "correction": "Always work inside an activated virtual environment."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "venv",
              "site-packages",
              "pip",
              "requirements.txt",
              "pyproject.toml"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Isolate all project dependencies inside virtual environments with pinned version contracts."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 11,
    "week_id": 2,
    "day_number": 4,
    "title": "Object-Oriented Python I: Classes, Instances & Methods",
    "goal": "Master object-oriented programming foundations: class definitions, __init__ constructor, instance state, the 'self' reference binding, and instance vs class vs static methods.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review user-defined types and dictionary record schemas",
      "Understand state encapsulation within objects"
    ],
    "recap_questions": [
      {
        "question": "What is 'self' in Python class methods?",
        "answer": "The explicit reference to the current instance of the class passed automatically by Python's descriptor protocol during method invocation."
      },
      {
        "question": "What is the difference between @classmethod and @staticmethod?",
        "answer": "@classmethod receives the class object (cls) as its first argument and can access class state; @staticmethod receives no implicit first argument and behaves like a regular function scoped inside the class."
      }
    ],
    "concepts": [
      {
        "id": "py_v2_w2d4_classes_instances",
        "title": "Classes as Blueprints, Instance Objects & Attributes",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d3_virtual_environments_pip"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Classes in Python are callable blueprint factories that instantiate objects. When a class is called (e.g., Car()), Python invokes __new__ to allocate the instance, then __init__ to initialize its state.",
              "Each instance maintains its own attribute dictionary (__dict__) where instance variables reside."
            ],
            "analogy": "A class is like an architectural cookie cutter: the cutter defines the shape, while each baked cookie is an independent instance with its own sprinkles.",
            "key_principles": [
              "class Car defines a new type; c = Car() creates an instance.",
              "instance.__dict__ stores local instance attributes."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Classes encapsulate data (state) and functions (behavior)."
              },
              {
                "text": "Type checking with isinstance(obj, ClassName)."
              },
              {
                "text": "Dynamic attribute assignment is possible on instances."
              }
            ]
          },
          {
            "type": "example",
            "title": "Class Definition and Instance State",
            "code": "class Account:\n    def __init__(self, owner, balance=0):\n        self.owner = owner\n        self.balance = balance\n\nacc = Account('Alice', 100)\nprint(f'Owner: {acc.owner}, Balance: {acc.balance}')",
            "explanation": "Creates an Account class and initializes instance attributes via __init__.",
            "expected_output": "Owner: Alice, Balance: 100"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Confusing class attributes with instance attributes.",
                "truth": "Attributes defined directly in the class body are shared across all instances; mutating a shared list affects all instances.",
                "correction": "Define instance attributes inside __init__ using self.attr."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "class",
              "Instance",
              "__init__",
              "__dict__",
              "State Encapsulation"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Classes define custom types that bind state and behavior into reusable instance objects."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d4_init_self_mechanics",
        "title": "Constructor Mechanics (__init__) & The self Invariant",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d4_classes_instances"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "In Python, method calls like 'instance.method(arg)' are syntactic sugar for 'Class.method(instance, arg)'.",
              "The parameter name 'self' is a universal Python convention representing the instance receiving the method call, enabling explicit, unambiguous attribute binding."
            ],
            "analogy": "The 'self' keyword is like answering a phone and introducing yourself: 'This is Alice speaking', so the conversation attaches to your specific identity.",
            "key_principles": [
              "self is explicitly declared as the first parameter in instance methods.",
              "Python descriptor protocol binds functions to instances at runtime."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "__init__ initializes state; it must return None."
              },
              {
                "text": "Calling obj.method(x) passes obj as self automatically."
              },
              {
                "text": "Omitting self from method declarations triggers TypeError on invocation."
              }
            ]
          },
          {
            "type": "example",
            "title": "Method Invocation Mechanics (Sugar vs Explicit)",
            "code": "class Speaker:\n    def __init__(self, name):\n        self.name = name\n    def speak(self, text):\n        return f'{self.name}: {text}'\n\ns = Speaker('Bob')\nprint(s.speak('Hello'))\nprint(Speaker.speak(s, 'Explicit self'))",
            "explanation": "Demonstrates both standard method syntax and explicit unbound method invocation.",
            "expected_output": "Bob: Hello\nBob: Explicit self"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Returning a value from __init__: return 42.",
                "truth": "__init__ is an initializer, not a constructor; returning anything other than None raises TypeError.",
                "correction": "Never return values from __init__."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "self",
              "__init__",
              "Method Binding",
              "Descriptor Protocol",
              "Explicit is better than implicit"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Understand how Python passes self to methods to maintain clear object state boundaries."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d4_instance_class_static_methods",
        "title": "Method Types: Instance, @classmethod & @staticmethod",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d4_init_self_mechanics"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Python provides three method types: standard instance methods (bound to self), @classmethod (bound to cls, receiving the class), and @staticmethod (unbound pure functions scoped inside the class).",
              "@classmethod is commonly used as alternative constructors (e.g., from_json, from_dict)."
            ],
            "analogy": "An instance method is like an employee working on their own desk; a class method is the department manager updating team policies; a static method is a desk calculator anyone can use.",
            "key_principles": [
              "Instance methods access self and mutate instance state.",
              "@classmethod receives cls and serves as factory constructor.",
              "@staticmethod has no implicit first argument."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Use @classmethod for alternative factory constructors."
              },
              {
                "text": "Use @staticmethod for utility helpers logically related to the class."
              },
              {
                "text": "Decorators modify method binding behavior."
              }
            ]
          },
          {
            "type": "example",
            "title": "Comparing the Three Method Types",
            "code": "class DateUtil:\n    def __init__(self, year, month, day):\n        self.year = year\n        self.month = month\n        self.day = day\n    \n    @classmethod\n    def from_string(cls, date_str):\n        y, m, d = map(int, date_str.split('-'))\n        return cls(y, m, d)\n    \n    @staticmethod\n    def is_valid_year(year):\n        return 1900 <= year <= 2100\n\nd = DateUtil.from_string('2024-05-18')\nprint(f'Year: {d.year}, Valid: {DateUtil.is_valid_year(d.year)}')",
            "explanation": "Demonstrates alternative constructor via @classmethod and independent utility via @staticmethod.",
            "expected_output": "Year: 2024, Valid: True"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using @staticmethod when the method needs to instantiate or reference the class.",
                "truth": "Static methods have no access to cls, preventing polymorphic subclassing.",
                "correction": "Use @classmethod if the factory must instantiate subclasses correctly."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "@classmethod",
              "@staticmethod",
              "Factory Method",
              "cls",
              "Polymorphism"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Select the appropriate method decorator based on whether instance, class, or no state is accessed."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 12,
    "week_id": 2,
    "day_number": 5,
    "title": "Object-Oriented Python II: Encapsulation, Composition & Dunder Methods",
    "goal": "Master advanced OOP principles: encapsulation with @property getters/setters, composition over inheritance, and special dunder methods (__str__, __repr__, __eq__, __len__).",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review class definitions and instance methods",
      "Understand data hiding conventions (_protected and __mangled) in Python"
    ],
    "recap_questions": [
      {
        "question": "What is the difference between __repr__ and __str__?",
        "answer": "__repr__ provides an unambiguous developer representation ideally matching code to recreate the object; __str__ provides a readable user-friendly string."
      },
      {
        "question": "Why is composition preferred over inheritance in software design?",
        "answer": "Composition ('has-a') provides looser coupling and greater flexibility than deep inheritance hierarchies ('is-a')."
      }
    ],
    "concepts": [
      {
        "id": "py_v2_w2d5_encapsulation_properties",
        "title": "Encapsulation, Name Mangling & @property Decorators",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d4_instance_class_static_methods"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Python relies on public naming conventions: single leading underscore (_name) signals protected internal use, while double leading underscore (__name) triggers private name mangling (_ClassName__name).",
              "The @property decorator provides clean pythonic getters, setters, and deleters, allowing validation without breaking attribute access syntax."
            ],
            "analogy": "The @property decorator is like a security guard behind a revolving door: visitors enter using normal door handles, but the guard checks ID on every entry.",
            "key_principles": [
              "_protected is a polite convention for internal variables.",
              "__private triggers compiler name mangling (_Class__var).",
              "@property allows computed attributes with setter validation."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Use @property for read-only calculated attributes."
              },
              {
                "text": "Use @name.setter to enforce validation rules."
              },
              {
                "text": "Preserve clean dot-notation syntax (obj.temp) without Java-style getTemp()."
              }
            ]
          },
          {
            "type": "example",
            "title": "@property Getter and Setter with Validation",
            "code": "class Temperature:\n    def __init__(self, celsius):\n        self._celsius = celsius\n    @property\n    def celsius(self):\n        return self._celsius\n    @celsius.setter\n    def celsius(self, value):\n        if value < -273.15:\n            raise ValueError('Temperature below absolute zero!')\n        self._celsius = value\n\nt = Temperature(25)\nt.celsius = 30\nprint(f'Updated Celsius: {t.celsius}')",
            "explanation": "Demonstrates attribute validation using clean property setter syntax.",
            "expected_output": "Updated Celsius: 30"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Writing manual get_x() and set_x() methods like in Java or C++.",
                "truth": "Non-pythonic and breaks backwards-compatible public attribute access.",
                "correction": "Expose public attributes directly, and refactor to @property if validation is needed later."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "@property",
              "Setter",
              "Encapsulation",
              "Name Mangling",
              "Private Attributes"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use @property to encapsulate state validation while preserving clean dot-notation access."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d5_composition_vs_inheritance",
        "title": "Composition vs Inheritance & Design Flexibility",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d5_encapsulation_properties"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Inheritance ('is-a') binds a subclass to its parent implementation, creating tight coupling and fragile base class hazards.",
              "Composition ('has-a') constructs complex objects by delegating responsibilities to composed components, delivering modularity and runtime flexibility."
            ],
            "analogy": "Composition is like building a custom sports car with chosen brakes, engine, and tires; deep inheritance is like expecting a sports car to automatically inherit every trait from a 1920 steam wagon.",
            "key_principles": [
              "Favor composition over inheritance (GoF design principle).",
              "Use inheritance only when true polymorphic substitutability (Liskov principle) applies."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Composition embeds component objects as attributes."
              },
              {
                "text": "Delegation calls component methods cleanly."
              },
              {
                "text": "Avoid fragile base class problems and diamond inheritance complexity."
              }
            ]
          },
          {
            "type": "example",
            "title": "Composition in Action: Decoupled Payment Engine",
            "code": "class StripeProcessor:\n    def process(self, amount):\n        return f'Processed ${amount} via Stripe API'\n\nclass CheckoutService:\n    def __init__(self, processor):\n        self.processor = processor\n    def checkout(self, amount):\n        return self.processor.process(amount)\n\nservice = CheckoutService(StripeProcessor())\nprint(service.checkout(150))",
            "explanation": "Demonstrates dependency injection via composition, allowing seamless processor swapping.",
            "expected_output": "Processed $150 via Stripe API"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Subclassing a class just to reuse a single helper method.",
                "truth": "Inherits all unrelated methods and creates fragile coupled hierarchies.",
                "correction": "Inject the helper as a composed component attribute."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Composition",
              "Inheritance",
              "Dependency Injection",
              "Decoupling",
              "Liskov Substitution"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Prefer composition over inheritance to construct adaptable, loosely coupled systems."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d5_dunder_protocols",
        "title": "Python Data Model & Essential Dunder Protocols (__repr__, __str__, __eq__, __len__)",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d5_composition_vs_inheritance"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Python's object behavior is governed by special double-underscore ('dunder') methods that hook directly into language syntax.",
              "Implementing __repr__, __str__, __eq__, and __len__ allows custom classes to seamlessly integrate with print(), repr(), ==, and len()."
            ],
            "analogy": "Dunder methods are like the standard universal sockets on electronic devices: implementing the socket standard allows your device to plug into any charger.",
            "key_principles": [
              "__str__ is for human presentation; __repr__ is for developers and debugging.",
              "__eq__ defines equality comparison; must align with __hash__ if hashable."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "len(obj) invokes obj.__len__()."
              },
              {
                "text": "str(obj) falls back to __repr__ if __str__ is not defined."
              },
              {
                "text": "Dunders enable operator overloading (+ via __add__, [] via __getitem__)."
              }
            ]
          },
          {
            "type": "example",
            "title": "Implementing Core Dunder Protocol",
            "code": "class InventoryItem:\n    def __init__(self, sku, name, qty):\n        self.sku = sku\n        self.name = name\n        self.qty = qty\n    def __repr__(self):\n        return f'InventoryItem(sku={self.sku!r}, name={self.name!r}, qty={self.qty})'\n    def __str__(self):\n        return f'{self.name} ({self.qty} in stock)'\n    def __eq__(self, other):\n        return isinstance(other, InventoryItem) and self.sku == other.sku\n\nitem1 = InventoryItem('A1', 'Cable', 10)\nitem2 = InventoryItem('A1', 'Cable', 10)\nprint(str(item1))\nprint(repr(item1))\nprint(f'Items equal: {item1 == item2}')",
            "explanation": "Demonstrates standard formatting, debugging representation, and equality comparison.",
            "expected_output": "Cable (10 in stock)\nInventoryItem(sku='A1', name='Cable', qty=10)\nItems equal: True"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Omitting __repr__ and defining only __str__.",
                "truth": "Inspecting items inside lists or debugger shows unreadable <__main__.Item object at 0x...>",
                "correction": "Always implement __repr__ first; __str__ is optional and falls back to __repr__."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Dunder Methods",
              "__repr__",
              "__str__",
              "__eq__",
              "__len__",
              "Operator Overloading"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Integrate classes into the native Python ecosystem by implementing standard dunder protocols."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 13,
    "week_id": 2,
    "day_number": 6,
    "title": "Consuming Web APIs & HTTP Requests",
    "goal": "Master HTTP communication fundamentals (GET, POST, headers, status codes), consuming REST APIs using urllib/requests, JSON payload parsing, and defensive timeout/retry policies.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review client-server architecture and HTTP request/response format",
      "Understand JSON payloads and REST endpoint conventions"
    ],
    "recap_questions": [
      {
        "question": "What is the difference between HTTP GET and POST?",
        "answer": "GET requests retrieve resources idempotently without modifying server state; POST submits data to create or mutate server resources."
      },
      {
        "question": "Why is setting an explicit timeout on HTTP requests mandatory in production?",
        "answer": "Without a timeout, a hanging network connection or unresponsive server blocks the Python thread indefinitely."
      }
    ],
    "concepts": [
      {
        "id": "py_v2_w2d6_http_requests",
        "title": "HTTP Protocols, REST Architecture & Request Methods",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d5_dunder_protocols"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The World Wide Web runs on HTTP (HyperText Transfer Protocol), a stateless client-server request-response protocol. REST (Representational State Transfer) architectures use standard HTTP verbs (GET, POST, PUT, DELETE) and status codes (200 OK, 404 Not Found, 500 Server Error).",
              "Clients dispatch requests containing headers (Host, Accept, Authorization) and optional body payloads, receiving structured JSON responses."
            ],
            "analogy": "An HTTP request is like sending a certified business mail order: the envelope has sender/recipient addresses and stamps (headers), a request slip (verb + path), and a parcel inside (body payload).",
            "key_principles": [
              "2xx: Success; 3xx: Redirection; 4xx: Client Error; 5xx: Server Error.",
              "REST APIs communicate resource representations primarily via JSON payloads."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "GET: read resource idempotently."
              },
              {
                "text": "POST: create new resource."
              },
              {
                "text": "Headers carry metadata like Authorization tokens and Content-Type."
              }
            ]
          },
          {
            "type": "example",
            "title": "Simulating HTTP Request / Response Dispatch",
            "code": "def parse_http_response(status_code, body_json):\n    if status_code == 200:\n        return {'status': 'success', 'data': body_json}\n    elif 400 <= status_code < 500:\n        return {'status': 'client_error', 'code': status_code}\n    return {'status': 'server_error', 'code': status_code}\n\nres = parse_http_response(200, {'userId': 42, 'status': 'active'})\nprint(f'Parsed Response: {res[\"data\"][\"userId\"]}')",
            "explanation": "Illustrates handling HTTP status codes and mapping payload responses.",
            "expected_output": "Parsed Response: 42"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Assuming HTTP requests never fail or hang.",
                "truth": "Network connections drop, DNS lookups fail, and remote servers crash.",
                "correction": "Always write defensive network logic with status code checks and error handlers."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "HTTP",
              "REST",
              "Status Codes",
              "Headers",
              "Idempotency"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Master HTTP verbs, status codes, and headers to interact with modern cloud APIs."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d6_rest_json",
        "title": "Consuming APIs, Query Parameters & JSON Response Parsing",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d6_http_requests"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Python applications consume web APIs using urllib.request from the standard library or third-party 'requests'.",
              "Query parameters filter and paginate API queries, while response payloads are deserialized directly into Python dictionaries for processing."
            ],
            "analogy": "Consuming an API is like ordering from a drive-thru menu: you specify options through the microphone (query params), and receive your packaged meal through the window (JSON response).",
            "key_principles": [
              "URL encoding escapes spaces and special characters (?q=python%20api).",
              "response.json() or json.loads(response.read()) deserializes data into dicts."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Construct URLs with parameters."
              },
              {
                "text": "Inspect Content-Type header before parsing."
              },
              {
                "text": "Extract target data fields from nested JSON trees."
              }
            ]
          },
          {
            "type": "example",
            "title": "Parsing JSON API Payloads",
            "code": "import json\nraw_json = '{\"total\": 2, \"users\": [{\"id\": 1, \"name\": \"Alice\"}, {\"id\": 2, \"name\": \"Bob\"}]}'\npayload = json.loads(raw_json)\nnames = [u['name'] for u in payload['users']]\nprint(f'Extracted Users: {names}')",
            "explanation": "Parses multi-user JSON payload and extracts user names using list comprehensions.",
            "expected_output": "Extracted Users: ['Alice', 'Bob']"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Accessing nested API keys directly without checking existence: res['data']['user']['id'].",
                "truth": "If any intermediate key is missing, raises KeyError and crashes.",
                "correction": "Use .get() or validate API contracts with Pydantic."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "REST API",
              "Query Parameters",
              "URL Encoding",
              "JSON Parsing",
              "Pydantic"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Parse and validate API response payloads defensively against schema variations."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d6_api_resilience",
        "title": "Resilient API Engineering: Timeouts, Status Codes & Exponential Backoff",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d6_rest_json"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Production API integrations must be resilient against transient network failures, rate limiting (HTTP 429), and momentary outages.",
              "Resilient clients enforce strict timeouts on every network call, catch timeout exceptions, and retry transient failures using exponential backoff with random jitter."
            ],
            "analogy": "Exponential backoff with jitter is like knocking on a closed office door: if no answer, you wait 1 second, then 2 seconds, then 4 seconds with slight random variation to avoid colliding with other visitors.",
            "key_principles": [
              "Never make network calls without timeout=(connect_timeout, read_timeout).",
              "Only retry idempotent requests and 5xx/429 status codes; never retry 4xx client errors without changes."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Enforce timeout=5.0 on requests."
              },
              {
                "text": "Implement exponential backoff: delay = base * (2 ** attempt)."
              },
              {
                "text": "Add random jitter to prevent thundering herd problem."
              }
            ]
          },
          {
            "type": "example",
            "title": "Exponential Backoff Logic Simulation",
            "code": "def calculate_backoff(attempt, base_delay=1, max_delay=30):\n    return min(max_delay, base_delay * (2 ** attempt))\n\nfor attempt in range(4):\n    print(f'Attempt {attempt}: wait {calculate_backoff(attempt)}s')",
            "explanation": "Calculates exponential delay progression for retry loops.",
            "expected_output": "Attempt 0: wait 1s\nAttempt 1: wait 2s\nAttempt 2: wait 4s\nAttempt 3: wait 8s"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Omitting timeout parameter in requests.get(url).",
                "truth": "Python will wait indefinitely on dead sockets, exhausting thread pools and locking processes.",
                "correction": "Always specify timeout=5.0 (or a tuple of connect and read timeouts)."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Timeout",
              "Exponential Backoff",
              "Jitter",
              "HTTP 429",
              "Thundering Herd"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Enforce timeouts and exponential backoff to build fault-tolerant network consumers."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 14,
    "week_id": 2,
    "day_number": 7,
    "title": "Comprehensive Capstone Project: Personal Finance & Analytics CLI",
    "goal": "Build an end-to-end Object-Oriented Personal Finance CLI application combining classes, file persistence (JSON/CSV), exception handling, and data analytics reporting.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review all 14 days of Python curriculum",
      "Plan architecture: Models, Storage Repository, Analytics Engine, CLI Interface"
    ],
    "recap_questions": [
      {
        "question": "How should financial transactions be modeled?",
        "answer": "Using a Transaction class with unique UUID, timestamp, category, amount, and type (income/expense)."
      },
      {
        "question": "How is financial persistence made atomic and corruption-safe?",
        "answer": "By writing updated data to a temporary file first and atomically replacing the target file using os.replace()."
      }
    ],
    "concepts": [
      {
        "id": "py_v2_w2d7_finance_model",
        "title": "Domain Architecture & Transaction Data Models",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d6_api_resilience"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The Personal Finance CLI capstone requires a clean layered domain model: Transaction entities encapsulate amount, category, date, and description.",
              "Preconditions guarantee that amounts are positive numbers and categories conform to permitted financial classifications."
            ],
            "analogy": "A financial domain model is like a bank deposit ledger: every row has strict validation, a tamper-proof timestamp, and an unalterable transaction ID.",
            "key_principles": [
              "Encapsulate transaction state in domain classes.",
              "Validate positive monetary values and date formats."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Model Transaction with unique ID, amount, category, type."
              },
              {
                "text": "Provide serialization methods (to_dict, from_dict)."
              },
              {
                "text": "Enforce immutability on committed transactions."
              }
            ]
          },
          {
            "type": "example",
            "title": "Transaction Class Implementation",
            "code": "class Transaction:\n    def __init__(self, t_id, amount, category, t_type='expense'):\n        if amount <= 0:\n            raise ValueError('Amount must be positive')\n        self.t_id = t_id\n        self.amount = float(amount)\n        self.category = category\n        self.t_type = t_type\n    def to_dict(self):\n        return {'id': self.t_id, 'amount': self.amount, 'category': self.category, 'type': self.t_type}\n\nt = Transaction('TX101', 45.50, 'Groceries')\nprint(f'Created: {t.to_dict()}')",
            "explanation": "Demonstrates domain model validation and dictionary serialization.",
            "expected_output": "Created: {'id': 'TX101', 'amount': 45.5, 'category': 'Groceries', 'type': 'expense'}"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using raw untyped tuples or dictionaries across the application.",
                "truth": "Lacks input validation and leads to key mismatch bugs.",
                "correction": "Use structured classes or dataclasses for domain entities."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Domain Model",
              "Transaction",
              "Encapsulation",
              "Serialization",
              "Preconditions"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Structure business entities in validated domain classes for maintainability."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d7_cli_engine",
        "title": "Repository Pattern & Atomic File Persistence",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d7_finance_model"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The Repository pattern decouples in-memory business logic from physical filesystem persistence.",
              "To prevent file corruption during power failures or process aborts, updates are written to a temporary sibling file and committed atomically via os.replace()."
            ],
            "analogy": "Atomic replacement is like signing a new lease: you sign the new document on a separate desk, and only swap the master folder once all signatures are complete.",
            "key_principles": [
              "os.replace() is atomic on POSIX and modern Windows systems.",
              "Atomic writes prevent half-written corrupt JSON files."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Repository encapsulates JSON/CSV file reads and writes."
              },
              {
                "text": "Write to temp file then atomic replace."
              },
              {
                "text": "Handle missing or empty files gracefully on startup."
              }
            ]
          },
          {
            "type": "example",
            "title": "Atomic Persistence Engine Pattern",
            "code": "import json\nimport os\n\ndef save_atomic(filepath, data):\n    temp_path = filepath + '.tmp'\n    with open(temp_path, 'w', encoding='utf-8') as f:\n        json.dump(data, f, indent=2)\n    os.replace(temp_path, filepath)\n\nsave_atomic('test_ledger.json', [{'id': 1, 'amount': 100}])\nprint('Ledger saved atomically.')\nif os.path.exists('test_ledger.json'):\n    os.remove('test_ledger.json')",
            "explanation": "Demonstrates temporary file staging and atomic replacement.",
            "expected_output": "Ledger saved atomically."
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Writing directly to production files: with open('ledger.json', 'w'): json.dump(...).",
                "truth": "If the process crashes mid-write, the existing file is truncated and all data is lost.",
                "correction": "Always write to a temporary file and atomically replace."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Repository Pattern",
              "Atomic File Write",
              "os.replace",
              "Data Corruption",
              "Persistence"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Implement atomic file persistence to protect user financial data from corruption."
            ]
          }
        ]
      },
      {
        "id": "py_v2_w2d7_capstone_report",
        "title": "Financial Analytics Engine & Executive CLI Reporting",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "py_v2_w2d7_cli_engine"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The analytics engine aggregates transactions into business insights: monthly cash flow, category spending breakdowns, top expenditure alerts, and savings rates.",
              "The CLI interface formats these analytics into professional ASCII tables with formatted currency values."
            ],
            "analogy": "An analytics report is like a CEO executive briefing: it distills thousands of raw line-item receipts into high-level strategic decisions.",
            "key_principles": [
              "Aggregate spending by category using dictionary accumulation.",
              "Format financial values using currency format specifiers (${val:,.2f})."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Compute total income, total expenses, net savings."
              },
              {
                "text": "Compute percentage breakdown per spending category."
              },
              {
                "text": "Display tabular summaries with aligned column widths."
              }
            ]
          },
          {
            "type": "example",
            "title": "Financial Aggregation Engine",
            "code": "transactions = [\n    {'amount': 1200.0, 'category': 'Salary', 'type': 'income'},\n    {'amount': 45.5, 'category': 'Groceries', 'type': 'expense'},\n    {'amount': 80.0, 'category': 'Utilities', 'type': 'expense'}\n]\n\nincome = sum(t['amount'] for t in transactions if t['type'] == 'income')\nexpense = sum(t['amount'] for t in transactions if t['type'] == 'expense')\nnet = income - expense\nprint(f'Income: ${income:,.2f} | Expense: ${expense:,.2f} | Net Savings: ${net:,.2f}')",
            "explanation": "Calculates net cash flow and prints formatted financial summary.",
            "expected_output": "Income: $1,200.00 | Expense: $125.50 | Net Savings: $1,074.50"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Floating-point accumulation without rounded currency display.",
                "truth": "Outputs values like $1074.5000000000002 to users.",
                "correction": "Format with explicit currency format specifiers: ${val:,.2f}."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Financial Analytics",
              "Aggregation",
              "Cash Flow",
              "Tabular Report",
              "Capstone"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Synthesize full Python capabilities into an end-to-end production-grade CLI project."
            ]
          }
        ]
      }
    ]
  }
]
