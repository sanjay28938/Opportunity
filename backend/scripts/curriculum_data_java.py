"""Phase 2A Curriculum Definitions for Domain 1: Java Developer (14 Days).
Preserves Days 1-5 concept IDs and introduces authored Days 6-14 concepts (java_v2_...).
"""
true = True
false = False
null = None


JAVA_DAYS_DATA = [
  {
    "id": 547,
    "week_id": 79,
    "day_number": 1,
    "title": "Java Ecosystem: JDK, JRE, JVM, Bytecode & First Program",
    "goal": "Master the architectural difference between JDK, JRE, and JVM, understand how javac generates platform-independent bytecode (.class), and analyze the public static void main execution entry point.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Open terminal and verify JDK 21 installation with javac -version and java -version",
      "Understand that Java source code (.java) compiles to bytecode (.class), not native machine binary"
    ],
    "recap_questions": [
      {
        "question": "Why is Java considered platform independent?",
        "answer": "Java source code compiles to intermediate bytecode (.class) which runs on any JVM, regardless of operating system or hardware."
      },
      {
        "question": "What is the difference between JDK and JRE?",
        "answer": "The JDK contains development tools including javac compiler and debugger, while the JRE contains only the runtime libraries and JVM to execute already-compiled bytecode."
      }
    ],
    "concepts": [
      {
        "id": "d1_w1d1_c1",
        "title": "JDK vs JRE vs JVM: The Java Architecture Ecosystem",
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
              "The Java execution architecture is built upon a layered containment model designed to decouple application code from underlying host operating systems.",
              "At the outer layer is JDK (tools + compiler), within it sits JRE (class libraries), and at the center is JVM executing bytecode."
            ],
            "analogy": "Think of Java bytecode as sheet music, the JVM as a trained pianist, and the host machine as an auditorium.",
            "key_principles": [
              "Write Once, Run Anywhere (WORA) is achieved via intermediate bytecode.",
              "The JVM is platform-dependent; compiled bytecode is platform-independent."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "JDK = JRE + Tools (javac, jar, jdb)."
              },
              {
                "text": "JRE = JVM + Core Java Class Libraries."
              },
              {
                "text": "JVM translates bytecode to native CPU instructions."
              }
            ]
          },
          {
            "type": "example",
            "title": "Verifying Java Runtime Environment via CLI",
            "code": "javac -version\njava -version",
            "explanation": "Verifies both the javac compiler and JVM execution runtime are present.",
            "expected_output": "openjdk version \"21.0.2\""
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Installing JRE is sufficient to write and compile Java programs.",
                "truth": "The JRE lacks the javac compiler. Developers need JDK.",
                "correction": "Install OpenJDK or Temurin JDK 21+."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "JDK",
              "JRE",
              "JVM",
              "WORA",
              "HotSpot"
            ]
          },
          {
            "type": "summary",
            "items": [
              "JDK contains tools, JRE contains libraries, JVM executes bytecode."
            ]
          }
        ]
      },
      {
        "id": "d1_w1d1_c2",
        "title": "Bytecode Compilation (javac) and Platform Independence (WORA)",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d1_c1"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "When you run 'javac App.java', the compiler parses syntax, enforces static types, and translates instructions into portable bytecode stored in 'App.class'.",
              "The JVM loads bytecode and dynamically compiles hot paths to native machine instructions using Just-In-Time (JIT) compilation."
            ],
            "analogy": "Translating a novel from English to Esperanto once, allowing local Esperanto speakers everywhere to read it.",
            "key_principles": [
              "javac produces portable bytecode with magic identifier 0xCAFEBABE.",
              "HotSpot combines interpreter with tiered JIT compilation."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Source (.java) compiles to bytecode (.class)."
              },
              {
                "text": "javap disassembles compiled bytecode."
              },
              {
                "text": "JIT compilation optimizes frequently called methods."
              }
            ]
          },
          {
            "type": "example",
            "title": "Compiling and Inspecting Bytecode with javap",
            "code": "public class Hello {\n    public static void main(String[] args) {\n        System.out.println(\"Hello Bytecode\");\n    }\n}",
            "explanation": "Compiles to Hello.class which can be inspected with javap -c Hello.",
            "expected_output": "Hello Bytecode"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Executing 'java Hello.class' in terminal.",
                "truth": "The java command takes the class name without extension.",
                "correction": "Execute 'java Hello', never 'java Hello.class'."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "javac",
              "Bytecode",
              "javap",
              "HotSpot JIT",
              "0xCAFEBABE"
            ]
          },
          {
            "type": "summary",
            "items": [
              "javac produces bytecode executed platform-independently by the JVM."
            ]
          }
        ]
      },
      {
        "id": "d1_w1d1_c3",
        "title": "Anatomical Breakdown of public static void main(String[] args)",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d1_c2"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Every standalone Java application requires an exact entry point method signature: 'public static void main(String[] args)'.",
              "Each keyword fulfills an essential contract: public allows classloader invocation, static permits invocation without instantiation, void returns nothing, and args accepts CLI parameters."
            ],
            "analogy": "The main method is like the emergency power switch on an industrial machine: accessible from outside, wired directly, and takes startup dials.",
            "key_principles": [
              "Signature must match exactly: public static void main(String[] args).",
              "Varargs syntax (String... args) is also legally accepted."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "public: accessible globally."
              },
              {
                "text": "static: invoked without object instance."
              },
              {
                "text": "void: no return value."
              },
              {
                "text": "String[] args: CLI parameters array."
              }
            ]
          },
          {
            "type": "example",
            "title": "Complete First Java Program with CLI Arguments",
            "code": "public class Main {\n    public static void main(String[] args) {\n        System.out.println(\"OpportunityAI Java Kernel Initialized!\");\n        if (args.length > 0) System.out.println(\"Arg: \" + args[0]);\n    }\n}",
            "explanation": "Compiles and executes printing greeting and command line argument if present.",
            "expected_output": "OpportunityAI Java Kernel Initialized!"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Omitting 'static' from main method declaration.",
                "truth": "The JVM launcher refuses to run the class without static.",
                "correction": "Always declare public static void main."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "public",
              "static",
              "void",
              "main",
              "String[] args"
            ]
          },
          {
            "type": "summary",
            "items": [
              "public static void main is the mandatory entry contract for Java programs."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 548,
    "week_id": 79,
    "day_number": 2,
    "title": "Data Types, Memory Layout (Stack vs Heap) & Operators",
    "goal": "Differentiate primitive types from reference types, understand two's complement integer representation, IEEE 754 floating-point precision, and stack vs heap allocation.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review 8 primitive Java types",
      "Understand that primitives live on stack frames while objects live on heap"
    ],
    "recap_questions": [
      {
        "question": "Where are local primitive variables allocated?",
        "answer": "Directly inside stack frames on the executing thread's call stack."
      },
      {
        "question": "Why should double/float not be used for currency in Java?",
        "answer": "Binary floating-point cannot accurately represent decimal fractions, causing rounding errors; use BigDecimal."
      }
    ],
    "concepts": [
      {
        "id": "d1_w1d2_c1",
        "title": "Integer Types (byte, short, int, long) and Two's Complement Storage",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d1_c3"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Java defines four signed integer primitives: byte (8-bit), short (16-bit), int (32-bit), long (64-bit). All use two's complement binary representation.",
              "Integer overflow wraps around silently without exception. Math.addExact() in Java 8+ can be used to detect overflow."
            ],
            "analogy": "Two's complement is like an automotive mechanical odometer: driving past 999,999 wraps to 000,000.",
            "key_principles": [
              "All integer types in Java are signed.",
              "Integer overflow silently wraps unless guarded."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "byte (-128 to 127), short, int, long."
              },
              {
                "text": "Long literals require 'L' suffix."
              },
              {
                "text": "Math.addExact() throws ArithmeticException on overflow."
              }
            ]
          },
          {
            "type": "example",
            "title": "Demonstrating Two's Complement Overflow and Defensive Arithmetic",
            "code": "public class Integers {\n    public static void main(String[] args) {\n        int max = Integer.MAX_VALUE;\n        System.out.println(\"Max: \" + max);\n        System.out.println(\"Wrapped: \" + (max + 1));\n    }\n}",
            "explanation": "Illustrates silent wrap-around from Integer.MAX_VALUE to Integer.MIN_VALUE.",
            "expected_output": "Max: 2147483647\nWrapped: -2147483648"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Writing long val = 5000000000; without 'L' suffix.",
                "truth": "Numeric literals default to 32-bit int and fail to compile if exceeding int limits.",
                "correction": "Append 'L': long val = 5000000000L;"
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "byte",
              "short",
              "int",
              "long",
              "Two's Complement",
              "Overflow"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Java integer types use signed two's complement representation."
            ]
          }
        ]
      },
      {
        "id": "d1_w1d2_c2",
        "title": "Floating-Point IEEE 754 Precision (float vs double) and Rounding Errors",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d2_c1"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Java implements IEEE 754 floating-point standards via float (32-bit) and double (64-bit default). Decimal fractions cannot be represented exactly in binary.",
              "In banking or billing, float and double must never be used. Use java.math.BigDecimal instead."
            ],
            "analogy": "Trying to write 1/3 in base-10 gives 0.33333 recurring; in base-2 binary, 1/10 produces an infinite repeating binary sequence.",
            "key_principles": [
              "double provides ~15-17 significant digits; float provides ~6-9.",
              "Never compare floats with ==; use epsilon tolerance or BigDecimal."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "float requires 'f' suffix: float x = 3.14f."
              },
              {
                "text": "double is the default floating literal."
              },
              {
                "text": "BigDecimal requires String constructor: new BigDecimal(\"0.1\")."
              }
            ]
          },
          {
            "type": "example",
            "title": "Floating Point Imprecision vs BigDecimal",
            "code": "import java.math.BigDecimal;\npublic class FloatTest {\n    public static void main(String[] args) {\n        System.out.println(\"double sum: \" + (0.1 + 0.2));\n        BigDecimal b1 = new BigDecimal(\"0.1\");\n        BigDecimal b2 = new BigDecimal(\"0.2\");\n        System.out.println(\"BigDecimal sum: \" + b1.add(b2));\n    }\n}",
            "explanation": "Shows double imprecision and exact arithmetic with BigDecimal.",
            "expected_output": "double sum: 0.30000000000000004\nBigDecimal sum: 0.3"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Initializing BigDecimal with double: new BigDecimal(0.1).",
                "truth": "Passing 0.1 as double passes the already-imprecise binary float value.",
                "correction": "Always use String constructor: new BigDecimal(\"0.1\")."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "float",
              "double",
              "IEEE 754",
              "BigDecimal",
              "Rounding Error"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use BigDecimal for monetary arithmetic to eliminate floating-point rounding errors."
            ]
          }
        ]
      },
      {
        "id": "d1_w1d2_c3",
        "title": "Character Representation (char, UTF-16 Unicode) and Boolean Logic",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d2_c2"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "char is a 16-bit unsigned integer type (0 to 65,535) storing a UTF-16 code unit.",
              "boolean represents true or false and cannot be cast to or from numeric integers."
            ],
            "analogy": "A char is like a locker number that maps to a specific symbol in the international Unicode catalog.",
            "key_principles": [
              "char stores 16-bit unsigned UTF-16 code units.",
              "boolean has no numeric conversion in Java."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "char literals use single quotes: 'A'."
              },
              {
                "text": "Unicode escapes: '\\u2713'."
              },
              {
                "text": "Logical operators (&&, ||, !) short-circuit."
              }
            ]
          },
          {
            "type": "example",
            "title": "Unicode Characters and Boolean Logic",
            "code": "public class CharBool {\n    public static void main(String[] args) {\n        char letter = 'A';\n        char symbol = '\\u2713';\n        boolean isPass = true;\n        System.out.println(letter + \" \" + symbol + \" \" + isPass);\n    }\n}",
            "explanation": "Demonstrates unicode char output and boolean evaluation.",
            "expected_output": "A \u2713 true"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Attempting to cast boolean to int: (int) true.",
                "truth": "Java forbids any conversion between boolean and numeric types.",
                "correction": "Use ternary operator: isTrue ? 1 : 0."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "char",
              "UTF-16",
              "Unicode",
              "boolean",
              "Short-Circuit"
            ]
          },
          {
            "type": "summary",
            "items": [
              "char represents UTF-16 characters; boolean is strongly typed and non-numeric."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 549,
    "week_id": 79,
    "day_number": 3,
    "title": "Control Flow: Branching, Modern Switch Expressions & Iteration Loops",
    "goal": "Master if/else branching, modern Java 14+ switch expressions with arrow syntax, and while/do-while/for loop iteration control.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review conditional truth tables",
      "Understand fall-through semantics in traditional switch vs arrow switch"
    ],
    "recap_questions": [
      {
        "question": "How do modern arrow switch expressions prevent fall-through bugs?",
        "answer": "Arrow syntax (case X ->) does not fall through; it executes only the matched arm and can return a value directly."
      },
      {
        "question": "What is the difference between while and do-while loops?",
        "answer": "A while loop tests condition before executing; a do-while executes the loop body at least once before testing condition."
      }
    ],
    "concepts": [
      {
        "id": "d1_w1d3_c1",
        "title": "Arithmetic Operators, Integer Division and Modulo Arithmetic",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d2_c3"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Java provides arithmetic operators +, -, *, /, and %. When both operands are integers, / performs truncating integer division.",
              "Modulo (%) returns the remainder of division; in Java, the sign of the remainder matches the sign of the dividend (numerator)."
            ],
            "analogy": "Integer division is like cutting whole slices of bread; loose crumbs are discarded unless captured by modulo.",
            "key_principles": [
              "Integer division truncates towards zero (unlike Python which floors).",
              "Sign of a % b matches the sign of a."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "7 / 2 evaluates to 3."
              },
              {
                "text": "-7 / 2 evaluates to -3."
              },
              {
                "text": "Cast operand to double for decimal division: (double) 7 / 2."
              }
            ]
          },
          {
            "type": "example",
            "title": "Integer Division and Modulo Mechanics",
            "code": "public class Arithmetic {\n    public static void main(String[] args) {\n        System.out.println(\"7 / 2 = \" + (7 / 2));\n        System.out.println(\"7 % 2 = \" + (7 % 2));\n        System.out.println(\"-7 / 2 = \" + (-7 / 2));\n    }\n}",
            "explanation": "Shows truncating integer division and remainder evaluation.",
            "expected_output": "7 / 2 = 3\n7 % 2 = 1\n-7 / 2 = -3"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Expecting 7 / 2 to equal 3.5.",
                "truth": "Integer division drops the fractional part entirely.",
                "correction": "Cast at least one operand: (double) 7 / 2."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Integer Division",
              "Truncation",
              "Modulo",
              "Remainder",
              "Type Promotion"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Integer division truncates towards zero in Java."
            ]
          }
        ]
      },
      {
        "id": "d1_w1d3_c2",
        "title": "Relational and Logical Operators with Short-Circuit Evaluation",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d3_c1"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Relational operators (==, !=, <, <=, >, >=) evaluate numeric conditions to boolean.",
              "Logical AND (&&) and OR (||) evaluate with short-circuit semantics: if left operand determines result, right operand is never executed."
            ],
            "analogy": "Short-circuit evaluation is like an emergency stop button: if an alarm triggers, the shutdown sequence halts further checks immediately.",
            "key_principles": [
              "&& stops at first false; || stops at first true.",
              "Guards against NullPointerException: if (obj != null && obj.isValid())."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Use && and || for short-circuiting logic."
              },
              {
                "text": "Single & and | evaluate both sides regardless of truth value."
              },
              {
                "text": "! negates boolean conditions."
              }
            ]
          },
          {
            "type": "example",
            "title": "Short-Circuit Evaluation Preventing NullPointerException",
            "code": "public class ShortCircuit {\n    public static void main(String[] args) {\n        String text = null;\n        if (text != null && text.length() > 0) {\n            System.out.println(\"Non-empty\");\n        } else {\n            System.out.println(\"Safely guarded null\");\n        }\n    }\n}",
            "explanation": "Demonstrates null guard with short-circuit &&.",
            "expected_output": "Safely guarded null"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using single & in null checks: if (obj != null & obj.method()).",
                "truth": "Single & evaluates both sides, calling method() on null and throwing NullPointerException.",
                "correction": "Always use && for short-circuit null guards."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Relational Operators",
              "Short-Circuit",
              "Logical AND",
              "Logical OR",
              "Null Guard"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use short-circuit && and || to write safe compound conditional checks."
            ]
          }
        ]
      },
      {
        "id": "d1_w1d3_c3",
        "title": "Modern Switch Expressions (Java 14+) vs Traditional Switch",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d3_c2"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Java 14 introduced modern switch expressions featuring arrow syntax (case X ->) that eliminate fall-through errors and allow switch to return values directly.",
              "The yield keyword returns a value from multi-statement blocks inside switch expressions."
            ],
            "analogy": "Modern switch is like a vending machine with labeled buttons: press button A, receive item A directly without leaking adjacent sodas.",
            "key_principles": [
              "Arrow switch (case X ->) does not fall through; no break statements needed.",
              "Switch can be used as an expression assigning to variables."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Supports Strings, enums, byte, short, char, int."
              },
              {
                "text": "yield returns values from block arms."
              },
              {
                "text": "Exhaustiveness is enforced by compiler when switching on enums."
              }
            ]
          },
          {
            "type": "example",
            "title": "Modern Arrow Switch Expression",
            "code": "public class SwitchDemo {\n    public static void main(String[] args) {\n        String day = \"MONDAY\";\n        int dayNum = switch (day) {\n            case \"MONDAY\" -> 1;\n            case \"TUESDAY\" -> 2;\n            default -> 0;\n        };\n        System.out.println(\"Day number: \" + dayNum);\n    }\n}",
            "explanation": "Demonstrates assigning switch expression result directly to variable without break.",
            "expected_output": "Day number: 1"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Forgetting break in traditional colon switch.",
                "truth": "Causes unintended fall-through to subsequent case blocks.",
                "correction": "Use modern arrow syntax: case X ->."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Switch Expression",
              "Arrow Syntax",
              "yield",
              "Fall-through",
              "Exhaustiveness"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Modern switch expressions eliminate fall-through bugs and return values directly."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 550,
    "week_id": 79,
    "day_number": 4,
    "title": "Strings, String Constant Pool, Immutability & StringBuilder",
    "goal": "Understand String immutability in Java, the String Constant Pool inside heap memory, == identity vs .equals() value equality, and high-performance StringBuilder concatenation.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review heap memory allocation",
      "Understand why string concatenation inside loops creates memory garbage"
    ],
    "recap_questions": [
      {
        "question": "What is the String Constant Pool?",
        "answer": "A dedicated memory region inside the Java heap where unique string literals are cached to conserve memory."
      },
      {
        "question": "Why should you use StringBuilder instead of + in loops?",
        "answer": "Repeated + concatenation in loops creates intermediate String objects on every iteration, yielding O(N^2) memory allocations."
      }
    ],
    "concepts": [
      {
        "id": "d1_w1d4_c1",
        "title": "String Immutability and the String Constant Pool",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d3_c3"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "In Java, String objects are strictly immutable: once constructed on the heap, their internal char/byte array cannot be modified.",
              "The JVM optimizes memory through the String Constant Pool: literal strings are interned, allowing identical literals to share the exact same heap memory reference."
            ],
            "analogy": "The String Constant Pool is like a library reference desk where everyone sharing the same title reads the same physical book rather than printing a new copy for each reader.",
            "key_principles": [
              "String immutability provides thread-safety and security (e.g. database URLs, network sockets).",
              "String literals share references in the pool; 'new String()' forces a new heap object."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "String literal: String s = \"abc\" (pooled)."
              },
              {
                "text": "Explicit object: new String(\"abc\") (unpooled heap)."
              },
              {
                "text": "s.intern() returns reference from the pool."
              }
            ]
          },
          {
            "type": "example",
            "title": "String Constant Pool Demonstration",
            "code": "public class StringPool {\n    public static void main(String[] args) {\n        String s1 = \"hello\";\n        String s2 = \"hello\";\n        String s3 = new String(\"hello\");\n        System.out.println(\"s1 == s2: \" + (s1 == s2));\n        System.out.println(\"s1 == s3: \" + (s1 == s3));\n        System.out.println(\"s1.equals(s3): \" + s1.equals(s3));\n    }\n}",
            "explanation": "Shows pointer equality for pooled literals vs new object allocation, and value equality via .equals().",
            "expected_output": "s1 == s2: true\ns1 == s3: false\ns1.equals(s3): true"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Comparing Strings using == instead of .equals().",
                "truth": "== compares memory addresses, not string character content.",
                "correction": "Always compare Strings using .equals()."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "String Pool",
              "Immutability",
              "intern()",
              "Thread Safety",
              "Heap Allocation"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Strings are immutable and cached in the Constant Pool; compare using .equals()."
            ]
          }
        ]
      },
      {
        "id": "d1_w1d4_c2",
        "title": "String Methods and Memory Inspection",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d4_c1"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The String class provides a rich set of manipulation methods: length(), charAt(), substring(), indexOf(), split(), toLowerCase(), and replace().",
              "Because Strings are immutable, every manipulation method returns a brand-new String object without altering the original."
            ],
            "analogy": "Calling a string method is like editing a photo with a filter app: the original camera picture remains untouched on disk while a new filtered copy is exported.",
            "key_principles": [
              "Methods return new String objects; original remains unchanged.",
              "Compact Strings in Java 9+ use byte[] with LATIN1/UTF16 encoding flags to save 50% memory."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "substring(begin, end): end index is exclusive."
              },
              {
                "text": "split(regex): splits on regular expression."
              },
              {
                "text": "strip() in Java 11+ removes unicode whitespaces."
              }
            ]
          },
          {
            "type": "example",
            "title": "String Methods and Immutability Verification",
            "code": "public class StringOps {\n    public static void main(String[] args) {\n        String original = \" OpportunityAI \";\n        String cleaned = original.strip().toUpperCase();\n        System.out.println(\"Original: '\" + original + \"'\");\n        System.out.println(\"Cleaned: '\" + cleaned + \"'\");\n    }\n}",
            "explanation": "Verifies that calling strip() and toUpperCase() leaves the original string unmodified.",
            "expected_output": "Original: ' OpportunityAI '\nCleaned: 'OPPORTUNITYAI'"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Assuming original.toUpperCase() changes the original string in place.",
                "truth": "String methods never modify the calling object.",
                "correction": "Assign the returned string: str = str.toUpperCase()."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "String Methods",
              "substring",
              "strip",
              "Compact Strings",
              "Immutability"
            ]
          },
          {
            "type": "summary",
            "items": [
              "String methods return new strings; originals remain unmodified."
            ]
          }
        ]
      },
      {
        "id": "d1_w1d4_c3",
        "title": "High-Performance Concatenation: StringBuilder vs StringBuffer",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d4_c2"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Repeatedly concatenating Strings with '+' inside loops creates intermediate String allocations and copies characters repeatedly, leading to O(N^2) time complexity.",
              "StringBuilder provides a mutable character buffer that resizes dynamically, delivering amortized O(1) appends and O(N) total construction time."
            ],
            "analogy": "StringBuilder is like a whiteboard where you can write and append text instantly; using String '+' is like buying a brand new whiteboard every time you add a word.",
            "key_principles": [
              "StringBuilder is unsynchronized and fast; ideal for single-threaded usage.",
              "StringBuffer is synchronized and thread-safe, but incurs locking overhead."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Use StringBuilder for loops and multi-step string building."
              },
              {
                "text": "Pre-size StringBuilder capacity if size is known: new StringBuilder(1024)."
              },
              {
                "text": "Compiler optimizes simple single-line '+' using StringConcatFactory."
              }
            ]
          },
          {
            "type": "example",
            "title": "Benchmarking StringBuilder in Loops",
            "code": "public class BuilderDemo {\n    public static void main(String[] args) {\n        StringBuilder sb = new StringBuilder();\n        for (int i = 0; i < 5; i++) {\n            sb.append(\"Item-\").append(i).append(\" \");\n        }\n        System.out.println(\"Result: \" + sb.toString().trim());\n    }\n}",
            "explanation": "Constructs string efficiently using chained append calls.",
            "expected_output": "Result: Item-0 Item-1 Item-2 Item-3 Item-4"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using '+' concatenation inside large for loops.",
                "truth": "Creates thousands of ephemeral String objects, degrading GC performance.",
                "correction": "Always use StringBuilder inside loops."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "StringBuilder",
              "StringBuffer",
              "Mutable Buffer",
              "StringConcatFactory",
              "O(N) Complexity"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use StringBuilder for high-performance string accumulation in loops."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 551,
    "week_id": 79,
    "day_number": 5,
    "title": "Array Fundamentals: 1D & 2D Contiguous Memory Allocation",
    "goal": "Master 1D and multidimensional array memory layouts in Java, array initialization syntaxes, index bounds checking (ArrayIndexOutOfBoundsException), and deep copying with System.arraycopy.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review contiguous memory allocation",
      "Understand that arrays in Java are first-class heap objects with length field"
    ],
    "recap_questions": [
      {
        "question": "How are arrays allocated in Java memory?",
        "answer": "Arrays are objects allocated on the heap; the array variable holds a reference pointer to contiguous heap memory."
      },
      {
        "question": "Are multidimensional arrays in Java true matrices?",
        "answer": "No, Java multidimensional arrays are 'arrays of arrays' (ragged arrays), where each row is an independent heap array object."
      }
    ],
    "concepts": [
      {
        "id": "d1_w1d5_c1",
        "title": "1D Array Allocation, Indexing & Length Field",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d4_c3"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Arrays in Java are homogeneous, fixed-size heap objects storing elements in contiguous memory. Once allocated, an array's length cannot change.",
              "Arrays feature an immutable 'length' field and enforce strict bounds checking, throwing ArrayIndexOutOfBoundsException on illegal index access."
            ],
            "analogy": "An array is like a physical pill organizer with 7 labeled compartments: it has fixed capacity, contiguous slots, and direct access by day number.",
            "key_principles": [
              "Array size is fixed at allocation time.",
              "Default values: 0 for numeric types, false for boolean, null for object references."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Declaration: int[] arr = new int[5];"
              },
              {
                "text": "Array length: arr.length (field, not method)."
              },
              {
                "text": "Direct index access: arr[0]."
              }
            ]
          },
          {
            "type": "example",
            "title": "1D Array Allocation and Traversal",
            "code": "public class Array1D {\n    public static void main(String[] args) {\n        int[] numbers = {10, 20, 30};\n        System.out.println(\"Length: \" + numbers.length);\n        for (int i = 0; i < numbers.length; i++) {\n            System.out.println(\"Index \" + i + \": \" + numbers[i]);\n        }\n    }\n}",
            "explanation": "Initializes an array with literal syntax and traverses via standard index loop.",
            "expected_output": "Length: 3\nIndex 0: 10\nIndex 1: 20\nIndex 2: 30"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Writing array.length() with parentheses.",
                "truth": "length is a public final field on arrays, not a method.",
                "correction": "Write array.length without parentheses."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Array",
              "Contiguous Memory",
              "length field",
              "ArrayIndexOutOfBoundsException",
              "Default Values"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Java arrays are fixed-length heap objects with contiguous memory allocation."
            ]
          }
        ]
      },
      {
        "id": "d1_w1d5_c2",
        "title": "Multidimensional Arrays and Ragged Array Memory Layout",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "d1_w1d5_c1"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "In Java, multidimensional arrays are implemented as arrays of arrays. A 2D array (int[][]) is an array of object references pointing to independent 1D array instances.",
              "Because rows are independent heap objects, Java supports ragged (jagged) arrays where each row can have a different length."
            ],
            "analogy": "A ragged array is like a bookshelf where each shelf has a different number of book dividers.",
            "key_principles": [
              "2D arrays are arrays of array references.",
              "Each row can have different column lengths."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Matrix allocation: int[][] grid = new int[3][3];"
              },
              {
                "text": "Ragged allocation: int[][] ragged = new int[3][]; ragged[0] = new int[2];"
              },
              {
                "text": "Traversal via nested loops."
              }
            ]
          },
          {
            "type": "example",
            "title": "Ragged 2D Array Allocation",
            "code": "public class RaggedArray {\n    public static void main(String[] args) {\n        int[][] ragged = new int[2][];\n        ragged[0] = new int[]{1, 2};\n        ragged[1] = new int[]{3, 4, 5};\n        System.out.println(\"Row 0 length: \" + ragged[0].length);\n        System.out.println(\"Row 1 length: \" + ragged[1].length);\n    }\n}",
            "explanation": "Allocates rows with differing capacities.",
            "expected_output": "Row 0 length: 2\nRow 1 length: 3"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Assuming 2D arrays in Java occupy contiguous memory like in C/C++.",
                "truth": "Java 2D arrays are pointer trees; rows are scattered across heap memory.",
                "correction": "Account for cache-miss implications in high-performance computing."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Multidimensional Array",
              "Ragged Array",
              "Array of Arrays",
              "Heap References",
              "Cache Locality"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Java multidimensional arrays are flexible arrays of references supporting ragged row structures."
            ]
          }
        ]
      },
      {
        "id": "d1_w1d5_c3",
        "title": "Array Utilities: System.arraycopy, Arrays.copyOf & Sorting",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d5_c2"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The java.util.Arrays class provides essential utilities: toString(), equals(), deepEquals(), sort(), and binarySearch().",
              "System.arraycopy() is a high-performance JVM native method that copies array elements via direct memory block transfers."
            ],
            "analogy": "System.arraycopy is like an industrial forklift moving an entire pallet of boxes in a single lift rather than carrying boxes one by one.",
            "key_principles": [
              "System.arraycopy() is a fast C-level native memory copy.",
              "Arrays.sort() uses Dual-Pivot Quicksort for primitives and Timsort for objects."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Arrays.toString(arr) prints array contents cleanly."
              },
              {
                "text": "Arrays.copyOf(arr, newLength) creates a resized copy."
              },
              {
                "text": "Arrays.binarySearch() requires sorted array."
              }
            ]
          },
          {
            "type": "example",
            "title": "Array Utilities and Native Copying",
            "code": "import java.util.Arrays;\npublic class ArrayUtils {\n    public static void main(String[] args) {\n        int[] src = {5, 2, 8, 1};\n        Arrays.sort(src);\n        System.out.println(\"Sorted: \" + Arrays.toString(src));\n        int[] dest = new int[4];\n        System.arraycopy(src, 0, dest, 0, 4);\n        System.out.println(\"Copied: \" + Arrays.toString(dest));\n    }\n}",
            "explanation": "Sorts primitive array and copies memory via native System.arraycopy.",
            "expected_output": "Sorted: [1, 2, 5, 8]\nCopied: [1, 2, 5, 8]"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using System.out.println(arr) to print array contents.",
                "truth": "Prints internal object hash like [I@1b6d3586 rather than elements.",
                "correction": "Always use Arrays.toString(arr)."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "System.arraycopy",
              "Arrays.sort",
              "Arrays.toString",
              "Dual-Pivot Quicksort",
              "Native Method"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Utilize standard library Arrays utilities and System.arraycopy for array manipulation."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 552,
    "week_id": 79,
    "day_number": 6,
    "title": "Java Collections Framework I: ArrayList vs Arrays & Iterators",
    "goal": "Master the Java Collections Framework architecture, dynamic resizing in ArrayList, generic type parameters, and safe iteration via Iterator to prevent ConcurrentModificationException.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review fixed-size arrays from Day 5",
      "Understand wrapper classes (Integer, Double) used with Generics"
    ],
    "recap_questions": [
      {
        "question": "How does ArrayList achieve dynamic resizing?",
        "answer": "When full, it allocates a new internal array at 1.5x capacity (oldCapacity + (oldCapacity >> 1)) and copies elements via System.arraycopy."
      },
      {
        "question": "What causes ConcurrentModificationException?",
        "answer": "Modifying a collection directly while iterating over it with a for-each loop; use Iterator.remove() instead."
      }
    ],
    "concepts": [
      {
        "id": "java_v2_w1d6_arraylist",
        "title": "ArrayList Architecture & 1.5x Dynamic Resizing",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d1_w1d5_c3"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "ArrayList<E> is a resizable array implementation of the List interface. It provides fast O(1) random access by index.",
              "When capacity is exceeded, ArrayList allocates a new array at 1.5x the previous capacity using bit-shift growth (newCapacity = oldCapacity + (oldCapacity >> 1)) and transfers elements natively."
            ],
            "analogy": "An ArrayList is like an expanding accordion folder: when you run out of pockets, you buy an upgraded folder with 50% more slots and transfer your documents.",
            "key_principles": [
              "get(index) and set(index, val) are O(1).",
              "add(element) is amortized O(1); add(index, element) is O(N) due to shifting."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Dynamic resizing: 1.5x growth factor."
              },
              {
                "text": "Pre-size with new ArrayList<>(initialCapacity) to avoid reallocations."
              },
              {
                "text": "Stores object references; primitives require autoboxing (List<Integer>)."
              }
            ]
          },
          {
            "type": "example",
            "title": "ArrayList Growth and Manipulation",
            "code": "import java.util.ArrayList;\nimport java.util.List;\npublic class ListDemo {\n    public static void main(String[] args) {\n        List<String> items = new ArrayList<>();\n        items.add(\"Java\");\n        items.add(\"Python\");\n        System.out.println(\"Size: \" + items.size() + \", Item 0: \" + items.get(0));\n    }\n}",
            "explanation": "Demonstrates interface polymorphism (List = ArrayList) and element access.",
            "expected_output": "Size: 2, Item 0: Java"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using ArrayList<int> with primitive types.",
                "truth": "Java generics do not support primitives directly; type parameters must be reference types.",
                "correction": "Use wrapper types: ArrayList<Integer>."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "ArrayList",
              "List Interface",
              "1.5x Growth",
              "Amortized O(1)",
              "Autoboxing"
            ]
          },
          {
            "type": "summary",
            "items": [
              "ArrayList provides dynamic resizable array storage with O(1) index access."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w1d6_generics",
        "title": "Generics Fundamentals & Compile-Time Type Safety",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w1d6_arraylist"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Generics enable parameterized types, allowing classes, interfaces, and methods to operate on typed objects while providing compile-time type safety.",
              "Java implements generics via Type Erasure: generic type arguments exist for compiler verification, but are erased to raw Object (or bound types) in generated bytecode for backward compatibility."
            ],
            "analogy": "Generics are like prescription medicine labels: the label specifies the exact medicine inside the bottle so you never accidentally take the wrong pill.",
            "key_principles": [
              "Generics eliminate ClassCastException at runtime.",
              "Type erasure replaces type parameters with Object in compiled .class bytecode."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Diamond operator (<>): List<String> list = new ArrayList<>();."
              },
              {
                "text": "Generic methods: public <T> void print(T item)."
              },
              {
                "text": "Bounded wildcards: <? extends Number>."
              }
            ]
          },
          {
            "type": "example",
            "title": "Generic Type Safety Demonstration",
            "code": "import java.util.ArrayList;\nimport java.util.List;\npublic class GenericsDemo {\n    public static void main(String[] args) {\n        List<String> words = new ArrayList<>();\n        words.add(\"OpportunityAI\");\n        String item = words.get(0);\n        System.out.println(\"Retrieved: \" + item);\n    }\n}",
            "explanation": "Demonstrates compile-time type validation without manual casting.",
            "expected_output": "Retrieved: OpportunityAI"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using raw types like List list = new ArrayList().",
                "truth": "Raw types bypass compiler checks and lead to ClassCastException at runtime.",
                "correction": "Always parameterize collections: List<String> list = new ArrayList<>()"
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Generics",
              "Type Erasure",
              "Diamond Operator",
              "Compile-Time Safety",
              "ClassCastException"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use generics to enforce strict compile-time type safety on collections."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w1d6_iterators",
        "title": "Iterators & ConcurrentModificationException Prevention",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w1d6_generics"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The Iterable<T> and Iterator<T> interfaces provide standard cursor-based traversal across all collections. An iterator maintains modCount tracking.",
              "If a collection is structurally modified during iteration through means other than Iterator.remove(), the iterator detects the modCount mismatch and immediately throws ConcurrentModificationException."
            ],
            "analogy": "An iterator is like a museum tour guide: if a visitor rearranges the exhibits behind the guide's back, the tour halts immediately for security.",
            "key_principles": [
              "for-each loop is syntactic sugar for Iterator.",
              "Collection.remove() inside for-each triggers ConcurrentModificationException."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "hasNext(): checks for more elements."
              },
              {
                "text": "next(): returns current element and advances cursor."
              },
              {
                "text": "remove(): safely removes current element during traversal."
              }
            ]
          },
          {
            "type": "example",
            "title": "Safe Element Removal via Iterator",
            "code": "import java.util.ArrayList;\nimport java.util.Iterator;\nimport java.util.List;\npublic class SafeRemove {\n    public static void main(String[] args) {\n        List<String> list = new ArrayList<>(List.of(\"A\", \"DELETE\", \"B\"));\n        Iterator<String> it = list.iterator();\n        while (it.hasNext()) {\n            if (it.next().equals(\"DELETE\")) it.remove();\n        }\n        System.out.println(\"Remaining: \" + list);\n    }\n}",
            "explanation": "Removes elements safely during traversal using Iterator.remove().",
            "expected_output": "Remaining: [A, B]"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Calling list.remove() inside a for-each loop.",
                "truth": "Triggers ConcurrentModificationException due to unexpected modCount change.",
                "correction": "Use Iterator.remove() or list.removeIf(predicate)."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Iterator",
              "ConcurrentModificationException",
              "modCount",
              "Fail-Fast",
              "removeIf"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use Iterator.remove() or removeIf() to safely mutate collections during traversal."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 553,
    "week_id": 79,
    "day_number": 7,
    "title": "Week 1 Assessment & Project: CLI Transaction Ledger",
    "goal": "Consolidate Week 1 Java fundamentals by architecting a structured command-line financial transaction ledger with validated record storage and analytical balance reporting.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review Week 1: JVM architecture, primitive types, operators, strings, arrays, and ArrayList",
      "Prepare modular class design"
    ],
    "recap_questions": [
      {
        "question": "How should a financial ledger record be stored in memory?",
        "answer": "Using a dedicated record class or structured object held inside a List<Transaction> with defensive validation."
      },
      {
        "question": "How are balances accurately tracked without rounding bugs?",
        "answer": "Using long for cents or BigDecimal for high-precision arithmetic."
      }
    ],
    "concepts": [
      {
        "id": "java_v2_w1d7_ledger_model",
        "title": "Transaction Record Architecture & Data Validation",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w1d6_iterators"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "A reliable transaction ledger requires structured record modeling. Each transaction records an ID, timestamp, description, category, and monetary amount.",
              "Preconditions enforce that transaction IDs are non-null and amounts are valid numbers, rejecting malformed records at ingestion."
            ],
            "analogy": "A ledger model is like a physical banking deposit slip: each field must be filled cleanly before the teller stamps approval.",
            "key_principles": [
              "Validate amounts and non-null descriptions at ingestion.",
              "Represent monetary amounts in cents (long) or BigDecimal to eliminate rounding errors."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Store transaction records in ArrayList collections."
              },
              {
                "text": "Enforce validation in constructors."
              },
              {
                "text": "Provide immutable getter access."
              }
            ]
          },
          {
            "type": "example",
            "title": "Transaction Record Representation",
            "code": "public class RecordDemo {\n    public static void main(String[] args) {\n        String id = \"TX-001\";\n        long amountCents = 1500; // $15.00\n        System.out.println(\"Transaction \" + id + \": $\" + (amountCents / 100.0));\n    }\n}",
            "explanation": "Models monetary values using integer cents to prevent floating-point inaccuracies.",
            "expected_output": "Transaction TX-001: $15.0"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using double to represent monetary balances.",
                "truth": "Accumulates binary rounding errors ($0.1 + $0.2 = $0.30000000000000004).",
                "correction": "Use integer cents (long) or BigDecimal for all financial amounts."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Ledger Model",
              "Cents Representation",
              "Data Validation",
              "Monetary Accuracy",
              "Preconditions"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Model financial transactions with exact monetary types and strict input validation."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w1d7_ledger_engine",
        "title": "Ledger Balance Calculation & Category Filtering",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w1d7_ledger_model"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The ledger engine processes transactions to calculate running balances, total income, total expenditures, and category breakdowns.",
              "Using loops or collection streams yields concise, maintainable reporting logic."
            ],
            "analogy": "The ledger engine is like a corporate auditor: it reviews every line item in the book and produces certified summaries.",
            "key_principles": [
              "Running balance = sum of credits - sum of debits.",
              "Filter transactions by category to report departmental spending."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Iterate transaction collections to accumulate sums."
              },
              {
                "text": "Format currency output cleanly."
              },
              {
                "text": "Handle empty ledger state gracefully."
              }
            ]
          },
          {
            "type": "example",
            "title": "Calculating Ledger Balance",
            "code": "import java.util.List;\npublic class LedgerCalc {\n    public static void main(String[] args) {\n        List<Long> txs = List.of(5000L, -1200L, -800L);\n        long balance = 0;\n        for (long tx : txs) balance += tx;\n        System.out.println(\"Final Balance: $\" + (balance / 100.0));\n    }\n}",
            "explanation": "Calculates balance from credits and debits stored in cents.",
            "expected_output": "Final Balance: $30.0"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Failing to handle negative debit transactions properly.",
                "truth": "Leads to inverted balance calculations.",
                "correction": "Standardize credit as positive and debit as negative values."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Ledger Engine",
              "Running Balance",
              "Category Filtering",
              "Debits",
              "Credits"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Aggregate ledger transactions accurately to generate financial balance summaries."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w1d7_cli_audit",
        "title": "CLI Menu Loop & Audit Trail Reporting",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "java_v2_w1d7_ledger_engine"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The CLI interface provides an interactive console loop allowing users to record transactions, view history, and export audit trails.",
              "A robust command loop validates user inputs, handles invalid choices, and guarantees clean process termination."
            ],
            "analogy": "The CLI loop is like an ATM interface: it greets the user, presents choices, executes verified operations, and prints a final receipt upon card return.",
            "key_principles": [
              "Process CLI inputs defensively with Scanner.",
              "Log every transaction to maintain an immutable audit trail."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Menu loop using while and modern switch."
              },
              {
                "text": "Validate user numbers before parsing."
              },
              {
                "text": "Graceful exit option."
              }
            ]
          },
          {
            "type": "example",
            "title": "Interactive CLI Command Processing",
            "code": "public class CLIDemo {\n    public static void main(String[] args) {\n        String command = \"BALANCE\";\n        switch (command) {\n            case \"BALANCE\" -> System.out.println(\"Current Balance: $30.00\");\n            case \"EXIT\" -> System.out.println(\"Goodbye!\");\n            default -> System.out.println(\"Unknown command\");\n        }\n    }\n}",
            "explanation": "Demonstrates command dispatching using modern switch.",
            "expected_output": "Current Balance: $30.00"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using Scanner.nextInt() followed by Scanner.nextLine() without consuming the newline.",
                "truth": "Leaves trailing newline in the buffer, causing nextLine() to read empty string.",
                "correction": "Call scanner.nextLine() after nextInt() to clear the buffer."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "CLI Loop",
              "Scanner Buffer",
              "Audit Trail",
              "Command Dispatch",
              "Interactive Console"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Build robust interactive console applications with clean command dispatching and input clearing."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 554,
    "week_id": 80,
    "day_number": 1,
    "title": "OOP Foundations: Classes, Objects, Fields, Constructors & this",
    "goal": "Master Object-Oriented Programming foundations: class definitions, constructor overloading, object instantiation on the JVM heap, and the 'this' keyword reference.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review JVM heap vs stack memory",
      "Understand how object references point to heap instances"
    ],
    "recap_questions": [
      {
        "question": "What is the purpose of a constructor in Java?",
        "answer": "To initialize the state of a newly allocated heap object when instantiated with 'new'."
      },
      {
        "question": "What are the two distinct uses of the 'this' keyword in Java?",
        "answer": "1) Referring to the current instance fields/methods (this.name = name), and 2) Invoking an overloaded constructor from another constructor (this())."
      }
    ],
    "concepts": [
      {
        "id": "java_v2_w2d1_classes_objects",
        "title": "Classes as Type Blueprints & Object State on Heap",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w1d7_cli_audit"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "A class defines a blueprint for a custom reference type. Instantiating a class with 'new' allocates memory on the JVM heap and returns a reference.",
              "Instance variables represent the unique state of each object, stored inside the heap-allocated instance."
            ],
            "analogy": "A class is like an architectural blueprint for a house; each house constructed from that blueprint is an independent object with its own painted walls.",
            "key_principles": [
              "Classes encapsulate state (fields) and behavior (methods).",
              "Objects live in the JVM heap; reference variables live in stack frames."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Declaration: class Account { ... }."
              },
              {
                "text": "Instantiation: Account acc = new Account();."
              },
              {
                "text": "Field access: acc.balance."
              }
            ]
          },
          {
            "type": "example",
            "title": "Class Definition and Heap Allocation",
            "code": "public class Account {\n    String owner;\n    double balance;\n    public static void main(String[] args) {\n        Account acc = new Account();\n        acc.owner = \"Alice\";\n        acc.balance = 500.0;\n        System.out.println(\"Owner: \" + acc.owner + \", Balance: $\" + acc.balance);\n    }\n}",
            "explanation": "Creates an Account instance on the heap and populates fields.",
            "expected_output": "Owner: Alice, Balance: $500.0"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Confusing a reference variable with the object itself.",
                "truth": "Multiple reference variables can point to the same heap object; mutating through one affects all.",
                "correction": "Understand reference semantics."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Class",
              "Object",
              "Heap Allocation",
              "Reference Variable",
              "Instance State"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Classes define reference types; instances live on the JVM heap."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d1_constructors_this",
        "title": "Constructor Overloading, Default Constructors & this() Chaining",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d1_classes_objects"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Constructors initialize new object instances. If no constructor is declared, Java provides a default no-argument constructor.",
              "Constructor overloading allows multiple initialization signatures. 'this()' constructor chaining allows one constructor to invoke another in the same class, eliminating duplicated initialization code."
            ],
            "analogy": "Constructor overloading is like ordering a meal: you can choose the basic combo (default), or customize with extra drinks and sides (overloaded constructor).",
            "key_principles": [
              "If any custom constructor is declared, Java removes the default no-arg constructor.",
              "'this()' must be the very first statement in a constructor body."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Constructor name must match class name exactly."
              },
              {
                "text": "No return type (not even void)."
              },
              {
                "text": "Use this() to delegate to a canonical master constructor."
              }
            ]
          },
          {
            "type": "example",
            "title": "Constructor Overloading and this() Chaining",
            "code": "public class Customer {\n    String name;\n    int tier;\n    public Customer(String name) {\n        this(name, 1); // Delegate to two-arg constructor\n    }\n    public Customer(String name, int tier) {\n        this.name = name;\n        this.tier = tier;\n    }\n    public static void main(String[] args) {\n        Customer c = new Customer(\"Bob\");\n        System.out.println(c.name + \" Tier: \" + c.tier);\n    }\n}",
            "explanation": "Demonstrates constructor chaining via this() to supply default values.",
            "expected_output": "Bob Tier: 1"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Placing this() after other statements in a constructor.",
                "truth": "Java compiler strictly enforces that this() must be the very first statement.",
                "correction": "Ensure this() is always on line 1 of the constructor body."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Constructor",
              "Constructor Overloading",
              "this()",
              "Default Constructor",
              "Chaining"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use constructor overloading and this() chaining to eliminate redundant initialization logic."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d1_heap_references",
        "title": "Object Reference Semantics & Garbage Collection Basics",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d1_constructors_this"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "In Java, variables of reference types store memory addresses pointing to objects on the heap, never the object bytes themselves.",
              "When an object has no remaining live references reachable from GC roots (active threads, static references, stack frames), it becomes eligible for automatic garbage collection."
            ],
            "analogy": "Heap references are like hotel room keycards: when all guests surrender their keycards (no live references), the cleaning staff (Garbage Collector) reclaims the room.",
            "key_principles": [
              "Assignment copies the reference pointer, not the object data.",
              "NullPointerException occurs when dereferencing a variable containing null."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Two references pointing to same object share state."
              },
              {
                "text": "Setting variable = null releases the reference."
              },
              {
                "text": "JVM GC automatically reclaims unreachable heap objects."
              }
            ]
          },
          {
            "type": "example",
            "title": "Reference Aliasing Demonstration",
            "code": "public class Aliasing {\n    int value = 10;\n    public static void main(String[] args) {\n        Aliasing a1 = new Aliasing();\n        Aliasing a2 = a1; // Both reference same heap object\n        a2.value = 99;\n        System.out.println(\"a1.value: \" + a1.value);\n    }\n}",
            "explanation": "Shows that modifying state through a2 directly affects a1 because both alias the same heap memory.",
            "expected_output": "a1.value: 99"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Assuming a2 = a1 creates an independent clone.",
                "truth": "Assignment in Java only copies the 64-bit reference address.",
                "correction": "To create an independent clone, explicitly construct a new object."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Reference Semantics",
              "Garbage Collection",
              "GC Roots",
              "Aliasing",
              "NullPointerException"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Java passes references by value; multiple variables can point to the same heap object."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 555,
    "week_id": 80,
    "day_number": 2,
    "title": "OOP Encapsulation, Access Modifiers & Java Packages",
    "goal": "Master encapsulation principles: access modifiers (private, package-private, protected, public), defensive getter/setter methods, and Java package organization.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review class fields and method definitions",
      "Understand the concept of information hiding in enterprise systems"
    ],
    "recap_questions": [
      {
        "question": "What are the four access levels in Java from most restrictive to least?",
        "answer": "private, default (package-private), protected, public."
      },
      {
        "question": "Why should class fields almost always be declared private?",
        "answer": "To protect internal state from unauthorized external mutation and enforce validation through methods."
      }
    ],
    "concepts": [
      {
        "id": "java_v2_w2d2_access_modifiers",
        "title": "Access Modifiers: private, default, protected, public",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d1_heap_references"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Java provides four access modifiers controlling visibility: private (class only), package-private (no modifier, package only), protected (package + subclasses), and public (everywhere).",
              "Encapsulation enforces data hiding by restricting field access to private and exposing controlled public methods."
            ],
            "analogy": "Access modifiers are like security clearance levels in an embassy: public lobby, embassy staff offices (package), diplomatic couriers (protected), and the ambassador's private safe (private).",
            "key_principles": [
              "private: visible only within declared class.",
              "default: visible within declared package.",
              "protected: visible in package and derived subclasses.",
              "public: visible globally."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Keep all fields private by default."
              },
              {
                "text": "Expose behavior through public methods."
              },
              {
                "text": "Package-private is ideal for internal module utilities."
              }
            ]
          },
          {
            "type": "example",
            "title": "Encapsulated Bank Account with Access Modifiers",
            "code": "public class BankAccount {\n    private double balance;\n    public BankAccount(double initial) {\n        if (initial >= 0) this.balance = initial;\n    }\n    public double getBalance() { return this.balance; }\n    public static void main(String[] args) {\n        BankAccount b = new BankAccount(200.0);\n        System.out.println(\"Balance: $\" + b.getBalance());\n    }\n}",
            "explanation": "Encapsulates balance field as private, exposed only through public getter.",
            "expected_output": "Balance: $200.0"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Declaring entity fields public for convenience: public double balance.",
                "truth": "Allows external classes to set invalid states (e.g. negative balances).",
                "correction": "Always declare fields private and provide validated methods."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "private",
              "public",
              "protected",
              "package-private",
              "Encapsulation"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Enforce information hiding by declaring fields private and exposing validated public methods."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d2_getters_setters",
        "title": "Defensive Getters, Setters & Mutable Object Leakage",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d2_access_modifiers"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Getters and setters provide controlled read and write access to private fields. Setters enforce business invariant validation.",
              "When dealing with mutable objects (such as Date, arrays, or List), getters must return defensive copies to prevent callers from mutating internal state from outside."
            ],
            "analogy": "Defensive copying is like providing a customer a certified photocopy of an original deed: they can mark up the copy without defacing the master archives.",
            "key_principles": [
              "Setters reject invalid states by throwing IllegalArgumentException.",
              "Returning mutable internal references directly leaks encapsulation."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Getters: public T getField()."
              },
              {
                "text": "Setters: public void setField(T val) with checks."
              },
              {
                "text": "Defensive copy: return new ArrayList<>(this.items)."
              }
            ]
          },
          {
            "type": "example",
            "title": "Defensive Copying in Getters and Setters",
            "code": "import java.util.ArrayList;\nimport java.util.List;\npublic class Team {\n    private final List<String> members = new ArrayList<>();\n    public List<String> getMembers() {\n        return new ArrayList<>(this.members); // Defensive copy\n    }\n    public void addMember(String name) {\n        if (name != null) this.members.add(name);\n    }\n    public static void main(String[] args) {\n        Team t = new Team();\n        t.addMember(\"Alice\");\n        t.getMembers().clear(); // Attempt external mutation\n        System.out.println(\"Protected members count: \" + t.getMembers().size());\n    }\n}",
            "explanation": "Demonstrates that external mutation on the returned copy does not alter the internal team list.",
            "expected_output": "Protected members count: 1"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Returning a direct reference to a private mutable list: return this.items.",
                "truth": "Allows external code to clear or corrupt the internal list without setter validation.",
                "correction": "Return unmodifiable view (Collections.unmodifiableList) or defensive copy."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Getter",
              "Setter",
              "Defensive Copy",
              "Encapsulation Leak",
              "Immutable View"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Protect mutable internal state by returning defensive copies from getter methods."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d2_package_namespaces",
        "title": "Package Declarations, Import Statements & Directory Parity",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d2_getters_setters"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Java packages provide modular namespaces that prevent naming collisions and group related classes. Packages map directly to directory paths on disk.",
              "The 'package' statement must be the very first line of a Java source file. Classes in other packages are imported with 'import com.app.models.User;'."
            ],
            "analogy": "Packages are like postal zip codes: they ensure that a street named 'Main Street' in Chicago is not confused with 'Main Street' in Boston.",
            "key_principles": [
              "Package declaration must match filesystem directory hierarchy exactly.",
              "java.lang package is imported automatically into every Java class."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Reverse domain convention: package com.opportunity.models;."
              },
              {
                "text": "import brings foreign classes into scope."
              },
              {
                "text": "Fully qualified class names resolve collisions: java.util.Date vs java.sql.Date."
              }
            ]
          },
          {
            "type": "example",
            "title": "Package Declaration Syntax",
            "code": "// File: com/opportunity/core/App.java\npackage com.opportunity.core;\npublic class App {\n    public static void main(String[] args) {\n        System.out.println(\"Running inside package com.opportunity.core\");\n    }\n}",
            "explanation": "Shows standard package declaration matching directory path.",
            "expected_output": "Running inside package com.opportunity.core"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Mismatched directory path and package declaration.",
                "truth": "Throws compiler error: 'The declared package does not match the expected package'.",
                "correction": "Ensure directory structure matches package name exactly."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "package",
              "import",
              "Namespace",
              "Directory Parity",
              "java.lang"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Organize code into clean domain packages matching the filesystem directory structure."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 556,
    "week_id": 80,
    "day_number": 3,
    "title": "OOP Inheritance (extends, super) & Method Overriding",
    "goal": "Master class inheritance using 'extends', constructor chaining via 'super()', method overriding with '@Override', dynamic method dispatch, and Object root class methods.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review classes, constructors, and access modifiers",
      "Understand the 'is-a' relationship in software modeling"
    ],
    "recap_questions": [
      {
        "question": "How many direct superclasses can a Java class extend?",
        "answer": "Exactly one; Java supports single class inheritance to prevent diamond inheritance ambiguity."
      },
      {
        "question": "What is the purpose of the @Override annotation?",
        "answer": "It informs the compiler that the method is intended to override a superclass method, catching misspelled method names at compile time."
      }
    ],
    "concepts": [
      {
        "id": "java_v2_w2d3_extends_super",
        "title": "Class Inheritance (extends) & super() Constructor Chaining",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d2_package_namespaces"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Inheritance allows a subclass to inherit fields and methods from a superclass using the 'extends' keyword. Java supports single class inheritance.",
              "When a subclass is instantiated, its constructor must invoke a superclass constructor via 'super()'. If omitted, Java implicitly inserts super() to call the superclass no-arg constructor."
            ],
            "analogy": "Inheritance is like genetic inheritance: a child inherits physical traits from a parent, but can develop specialized talents.",
            "key_principles": [
              "Single inheritance: a class can only extend one superclass directly.",
              "'super()' must be the very first statement in the subclass constructor."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Subclasses inherit public and protected members."
              },
              {
                "text": "super.method() invokes superclass implementation."
              },
              {
                "text": "All Java classes inherit from java.lang.Object."
              }
            ]
          },
          {
            "type": "example",
            "title": "Inheritance and super() Constructor Delegation",
            "code": "class Employee {\n    String name;\n    public Employee(String name) { this.name = name; }\n}\nclass Manager extends Employee {\n    String dept;\n    public Manager(String name, String dept) {\n        super(name);\n        this.dept = dept;\n    }\n    public static void main(String[] args) {\n        Manager m = new Manager(\"Diana\", \"Engineering\");\n        System.out.println(m.name + \" manages \" + m.dept);\n    }\n}",
            "explanation": "Demonstrates subclassing with extends and super() constructor chaining.",
            "expected_output": "Diana manages Engineering"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Forgetting to call super() when superclass has no default no-arg constructor.",
                "truth": "Triggers compiler error: 'Implicit super constructor is undefined'.",
                "correction": "Explicitly call super(args) with required superclass arguments."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "extends",
              "super",
              "Inheritance",
              "Subclass",
              "Superclass"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Subclasses extend superclasses and chain constructors via super()."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d3_override_annotation",
        "title": "Method Overriding, @Override & Dynamic Method Dispatch",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d3_extends_super"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Method overriding occurs when a subclass defines a method with the exact same name, return type, and parameters as a method in its superclass.",
              "The @Override annotation is a compiler directive verifying that a superclass method is indeed being overridden. At runtime, the JVM uses dynamic method dispatch (vtable) to invoke the subclass implementation."
            ],
            "analogy": "Method overriding is like updating a software driver: the interface command remains identical, but the specialized driver executes modernized hardware steps.",
            "key_principles": [
              "Overridden method must have matching signature and compatible return type.",
              "Dynamic method dispatch executes the runtime object's method, not the reference type's."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Use @Override to catch signature typos."
              },
              {
                "text": "Access modifier cannot be more restrictive than superclass."
              },
              {
                "text": "static methods cannot be overridden (they are hidden)."
              }
            ]
          },
          {
            "type": "example",
            "title": "Dynamic Method Dispatch with @Override",
            "code": "class Vehicle {\n    public void start() { System.out.println(\"Vehicle starting\"); }\n}\nclass ElectricCar extends Vehicle {\n    @Override\n    public void start() { System.out.println(\"Electric silent start\"); }\n    public static void main(String[] args) {\n        Vehicle v = new ElectricCar(); // Polymorphic reference\n        v.start(); // Dynamic dispatch invokes ElectricCar.start()\n    }\n}",
            "explanation": "Demonstrates dynamic method dispatch: JVM invokes ElectricCar's start method at runtime.",
            "expected_output": "Electric silent start"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Misspelling an overridden method name without @Override.",
                "truth": "Creates a brand-new method instead of overriding, breaking polymorphic behavior silently.",
                "correction": "Always decorate overridden methods with @Override."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "@Override",
              "Method Overriding",
              "Dynamic Dispatch",
              "vtable",
              "Polymorphic Reference"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use @Override to safely override superclass behavior with dynamic runtime dispatch."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d3_polymorphic_dispatch",
        "title": "The java.lang.Object Root Class: toString() & equals()",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d3_override_annotation"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Every class in Java implicitly subclasses java.lang.Object, inheriting methods such as toString(), equals(), hashCode(), and getClass().",
              "Overriding toString() provides readable debug representations, while overriding equals() defines logical content equality instead of default reference identity."
            ],
            "analogy": "java.lang.Object is like the foundational international standard for passports: every citizen has one, and custom stamps can be added.",
            "key_principles": [
              "All classes inherit from Object.",
              "Default equals() checks reference identity (==); override for value equality."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "toString() is called automatically in System.out.println()."
              },
              {
                "text": "getClass() returns runtime class token."
              },
              {
                "text": "Always override hashCode() when overriding equals()."
              }
            ]
          },
          {
            "type": "example",
            "title": "Overriding toString() and equals() from Object",
            "code": "class Product {\n    String sku;\n    public Product(String sku) { this.sku = sku; }\n    @Override\n    public String toString() { return \"Product[\" + sku + \"]\"; }\n    @Override\n    public boolean equals(Object o) {\n        return (o instanceof Product p) && this.sku.equals(p.sku);\n    }\n    public static void main(String[] args) {\n        Product p1 = new Product(\"A1\");\n        Product p2 = new Product(\"A1\");\n        System.out.println(p1);\n        System.out.println(\"Equals: \" + p1.equals(p2));\n    }\n}",
            "explanation": "Demonstrates custom toString formatting and content equality comparison.",
            "expected_output": "Product[A1]\nEquals: true"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Overriding equals with concrete type parameter: public boolean equals(Product p).",
                "truth": "Overloads equals instead of overriding Object.equals(Object o), breaking collections.",
                "correction": "Always accept Object as parameter: public boolean equals(Object o)."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Object",
              "toString",
              "equals",
              "hashCode",
              "Pattern Matching instanceof"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Override toString() and equals(Object) to integrate cleanly with Java standard libraries."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 557,
    "week_id": 80,
    "day_number": 4,
    "title": "Polymorphism, Abstraction & Interfaces (implements)",
    "goal": "Master abstraction principles: abstract classes with abstract methods, interface contracts using 'implements', multiple interface implementation, and modern default methods.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review class inheritance and method overriding",
      "Understand the difference between abstract templates and pure behavioral contracts"
    ],
    "recap_questions": [
      {
        "question": "What is the key difference between an abstract class and an interface?",
        "answer": "An abstract class can hold instance state and constructor logic; an interface defines a pure contract and supports multiple implementation."
      },
      {
        "question": "Can an abstract class be instantiated directly with 'new'?",
        "answer": "No, abstract classes cannot be instantiated; they can only be subclassed by concrete classes."
      }
    ],
    "concepts": [
      {
        "id": "java_v2_w2d4_abstract_classes",
        "title": "Abstract Classes & Template Method Pattern",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d3_polymorphic_dispatch"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "An abstract class is declared with 'abstract' and cannot be directly instantiated. It can contain abstract methods (signatures without bodies) that subclasses must implement.",
              "Abstract classes serve as template skeletons: common workflow logic is implemented in concrete methods, while specialized steps are left abstract."
            ],
            "analogy": "An abstract class is like an incomplete tax form: the common guidelines and formulas are printed, but you must fill in your specific income numbers.",
            "key_principles": [
              "Abstract classes cannot be instantiated directly with 'new'.",
              "If a class contains an abstract method, the class itself must be declared abstract."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "abstract keyword defines uninstantiable classes."
              },
              {
                "text": "Concrete methods provide shared base logic."
              },
              {
                "text": "Subclasses must implement all abstract methods or remain abstract."
              }
            ]
          },
          {
            "type": "example",
            "title": "Abstract Class Template Pattern",
            "code": "abstract class Payment {\n    abstract void process(double amount);\n    public void execute(double amount) {\n        System.out.println(\"Audit logging payment...\");\n        process(amount);\n    }\n}\nclass CashPayment extends Payment {\n    @Override\n    void process(double amount) { System.out.println(\"Cash received: $\" + amount); }\n    public static void main(String[] args) {\n        Payment p = new CashPayment();\n        p.execute(50.0);\n    }\n}",
            "explanation": "Demonstrates template workflow: execute handles audit logging while calling abstract process.",
            "expected_output": "Audit logging payment...\nCash received: $50.0"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Attempting to instantiate an abstract class: new Payment().",
                "truth": "Compiler error: 'Payment is abstract; cannot be instantiated'.",
                "correction": "Instantiate a concrete subclass instead."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "abstract",
              "Abstract Method",
              "Template Pattern",
              "Concrete Class",
              "Inheritance"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use abstract classes to define shared template workflows with specialized steps."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d4_interfaces_contracts",
        "title": "Interfaces (implements) as Pure Behavioral Contracts",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d4_abstract_classes"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "An interface defines a public contract of behavior that implementing classes agree to fulfill using the 'implements' keyword.",
              "All methods in an interface are implicitly 'public abstract' (unless declared default or static), and all fields are implicitly 'public static final' constants."
            ],
            "analogy": "An interface is like a USB port specification: any device (mouse, keyboard, drive) that implements the standard USB pins can plug in and function.",
            "key_principles": [
              "A class can implement multiple interfaces (overcoming single inheritance limits).",
              "Interface methods are public abstract by default."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "interface keyword defines contracts."
              },
              {
                "text": "implements keyword binds class to interface."
              },
              {
                "text": "Polymorphic typing: Storage s = new S3Storage();."
              }
            ]
          },
          {
            "type": "example",
            "title": "Interface Contract and Polymorphic Implementation",
            "code": "interface Notifier {\n    void notify(String message);\n}\nclass EmailNotifier implements Notifier {\n    @Override\n    public void notify(String msg) { System.out.println(\"Email sent: \" + msg); }\n    public static void main(String[] args) {\n        Notifier n = new EmailNotifier();\n        n.notify(\"Server online\");\n    }\n}",
            "explanation": "Defines Notifier interface and verifies polymorphic message delivery.",
            "expected_output": "Email sent: Server online"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Reducing visibility when implementing interface methods: void notify(String msg).",
                "truth": "Interface methods are public by default; omitting public makes it package-private, causing compiler error.",
                "correction": "Always declare implemented interface methods public."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "interface",
              "implements",
              "Contract",
              "Polymorphism",
              "public abstract"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Interfaces specify decoupled behavioral contracts implemented by concrete classes."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d4_multiple_interfaces",
        "title": "Multiple Interface Implementation & Modern default Methods",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d4_interfaces_contracts"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Java allows a class to implement multiple interfaces simultaneously (e.g. class Task implements Runnable, Serializable).",
              "Java 8 introduced 'default' methods in interfaces, allowing API designers to add new method implementations without breaking existing implementing classes."
            ],
            "analogy": "Multiple interfaces are like an employee holding multiple certifications: a developer can be both an AWS Certified Architect and a Scrum Master.",
            "key_principles": [
              "Classes can implement comma-separated interfaces: implements A, B, C.",
              "default methods provide backward-compatible fallback implementations."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Multiple interface implementation enables rich polymorphic behavior."
              },
              {
                "text": "default keyword declares method with body in interface."
              },
              {
                "text": "Conflict resolution: if two interfaces share default method, subclass must override."
              }
            ]
          },
          {
            "type": "example",
            "title": "Multiple Interfaces and Default Method",
            "code": "interface Printable {\n    void print();\n}\ninterface Loggable {\n    default void log() { System.out.println(\"Default log event\"); }\n}\nclass Report implements Printable, Loggable {\n    @Override\n    public void print() { System.out.println(\"Printing quarterly report\"); }\n    public static void main(String[] args) {\n        Report r = new Report();\n        r.print();\n        r.log();\n    }\n}",
            "explanation": "Implements two interfaces simultaneously and inherits default log method.",
            "expected_output": "Printing quarterly report\nDefault log event"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Confusing interface default methods with default package-private visibility.",
                "truth": "The 'default' keyword in interfaces specifies an implemented method, not visibility.",
                "correction": "Recognize interface default methods as backward-compatibility tools."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Multiple Interfaces",
              "default methods",
              "Backward Compatibility",
              "Interface Evolution",
              "Diamond Problem"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Implement multiple interfaces to compose rich behaviors while leveraging default methods."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 558,
    "week_id": 80,
    "day_number": 5,
    "title": "Java Collections Framework II: HashMap & HashSet",
    "goal": "Master hash-based collections in Java: HashMap bucket array internals, collision handling via linked lists and red-black trees (Java 8+), hashCode()/equals() contract, and HashSet deduplication.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review hash table fundamentals",
      "Understand why overriding equals() requires overriding hashCode()"
    ],
    "recap_questions": [
      {
        "question": "How does Java 8 HashMap handle severe hash collisions in a single bucket?",
        "answer": "When a bucket linked list exceeds TREEIFY_THRESHOLD (8 entries) and table capacity >= 64, it converts the linked list to a Red-Black Tree, reducing lookup from O(N) to O(log N)."
      },
      {
        "question": "What happens if two equal objects return different hashCode() values?",
        "answer": "They will land in different hash buckets, causing HashMap to fail to find an existing key, violating map invariants."
      }
    ],
    "concepts": [
      {
        "id": "java_v2_w2d5_hashmap_internals",
        "title": "HashMap Internals: Buckets, Treeification & Load Factor",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d4_multiple_interfaces"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "HashMap<K,V> provides O(1) key-value storage backed by a table array of Node<K,V> buckets.",
              "Keys are hashed using key.hashCode() ^ (h >>> 16) and mapped to bucket indexes via (n - 1) & hash. Since Java 8, if a bucket exceeds 8 entries, it treeifies into a Red-Black Tree, guaranteeing O(log N) worst-case lookups."
            ],
            "analogy": "A HashMap is like a mail sorting room with numbered bins: letters are sorted into bins by postal code hash, and overflowing bins are split into indexed filing drawers.",
            "key_principles": [
              "Default initial capacity is 16; default load factor is 0.75.",
              "Resizes by doubling table size when entries exceed capacity * loadFactor."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "put(k, v) inserts or updates entry."
              },
              {
                "text": "get(k) retrieves value in O(1) average time."
              },
              {
                "text": "Treeification converts linked lists to Red-Black trees at threshold 8."
              }
            ]
          },
          {
            "type": "example",
            "title": "HashMap Operations and Ordering",
            "code": "import java.util.HashMap;\nimport java.util.Map;\npublic class MapDemo {\n    public static void main(String[] args) {\n        Map<String, Integer> stock = new HashMap<>();\n        stock.put(\"Apples\", 50);\n        stock.put(\"Oranges\", 30);\n        System.out.println(\"Apples: \" + stock.get(\"Apples\"));\n        System.out.println(\"Contains Pears: \" + stock.containsKey(\"Pears\"));\n    }\n}",
            "explanation": "Demonstrates put, get, and containsKey operations on a HashMap.",
            "expected_output": "Apples: 50\nContains Pears: false"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Assuming HashMap preserves key insertion order.",
                "truth": "HashMap makes no order guarantees; buckets depend on hash codes.",
                "correction": "Use LinkedHashMap if insertion order or access order is required."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "HashMap",
              "Buckets",
              "Treeification",
              "Load Factor",
              "Red-Black Tree"
            ]
          },
          {
            "type": "summary",
            "items": [
              "HashMap delivers O(1) lookups via bucket arrays and treeification under heavy collisions."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d5_hashcode_equals",
        "title": "The hashCode() and equals() Contract",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d5_hashmap_internals"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The contract between equals() and hashCode() is mandatory in Java: if two objects are equal according to equals(), they must produce identical hashCode() values.",
              "If this contract is violated, equal objects land in different hash buckets, causing get() to return null for an existing key."
            ],
            "analogy": "The contract is like two twins having identical home addresses: if two people are legally identical, mail carriers must look in the exact same mailbox.",
            "key_principles": [
              "If a.equals(b) is true, a.hashCode() == b.hashCode() MUST be true.",
              "If a.hashCode() == b.hashCode() is true, objects are not necessarily equal (collision)."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Always override hashCode() whenever equals() is overridden."
              },
              {
                "text": "Use Objects.hash(field1, field2) for clean hash generation."
              },
              {
                "text": "Keys should be immutable to prevent hash changes after insertion."
              }
            ]
          },
          {
            "type": "example",
            "title": "Implementing the hashCode and equals Contract",
            "code": "import java.util.Objects;\nclass CustomerKey {\n    int id;\n    public CustomerKey(int id) { this.id = id; }\n    @Override\n    public boolean equals(Object o) {\n        return (o instanceof CustomerKey k) && this.id == k.id;\n    }\n    @Override\n    public int hashCode() { return Objects.hash(id); }\n    public static void main(String[] args) {\n        CustomerKey k1 = new CustomerKey(101);\n        CustomerKey k2 = new CustomerKey(101);\n        System.out.println(\"Equals: \" + k1.equals(k2) + \", Hash match: \" + (k1.hashCode() == k2.hashCode()));\n    }\n}",
            "explanation": "Verifies identical hash codes for two logically equal object instances.",
            "expected_output": "Equals: true, Hash match: true"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Overriding equals() but failing to override hashCode().",
                "truth": "Equal keys produce different hash codes and get lost in different buckets.",
                "correction": "Always override both methods together using Objects.equals and Objects.hash."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "hashCode",
              "equals",
              "Contract",
              "Objects.hash",
              "Hash Invariant"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Always override equals() and hashCode() together to maintain hash collection integrity."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d5_hashset_dedup",
        "title": "HashSet Implementation & Deduplication Mechanics",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d5_hashcode_equals"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "HashSet<E> implements the Set interface, guaranteeing an unordered collection of unique elements with no duplicates.",
              "Under the hood, HashSet is backed entirely by an internal HashMap instance, where set elements are stored as map keys with a dummy constant Object (PRESENT) as the value."
            ],
            "analogy": "A HashSet is like a digital bouncer at a VIP club: it checks each guest's ID card against the list, instantly waving through newcomers and rejecting duplicates.",
            "key_principles": [
              "add(e) returns false if element is already present.",
              "Contains lookups ('set.contains(x)') run in O(1) time."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Backed by HashMap with dummy PRESENT value."
              },
              {
                "text": "Deduplicates collections in O(N) time: new HashSet<>(list)."
              },
              {
                "text": "Preserves no ordering; use LinkedHashSet for insertion order."
              }
            ]
          },
          {
            "type": "example",
            "title": "Deduplicating Collections with HashSet",
            "code": "import java.util.HashSet;\nimport java.util.List;\nimport java.util.Set;\npublic class SetDemo {\n    public static void main(String[] args) {\n        List<String> raw = List.of(\"Java\", \"Python\", \"Java\", \"C++\");\n        Set<String> unique = new HashSet<>(raw);\n        System.out.println(\"Unique count: \" + unique.size() + \" -> \" + unique);\n    }\n}",
            "explanation": "Deduplicates a list into unique set elements.",
            "expected_output": "Unique count: 3 -> [Java, C++, Python]"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using a List to check for unique items inside a loop.",
                "truth": "List.contains() is O(N), creating O(N^2) total execution time.",
                "correction": "Use HashSet.contains() for O(1) membership checks."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "HashSet",
              "Deduplication",
              "Set Interface",
              "PRESENT Constant",
              "O(1) Membership"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use HashSet for fast O(1) unique element storage and deduplication."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 559,
    "week_id": 80,
    "day_number": 6,
    "title": "Robust Systems: Exception Handling (try, catch, finally, Custom Exceptions)",
    "goal": "Master Java exception architecture: Throwable hierarchy, Checked exceptions (IOException, SQLException) vs Unchecked runtime exceptions (NullPointerException), try-catch-finally, try-with-resources (AutoCloseable), and custom exceptions.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review call stack execution and method invocation frames",
      "Understand the difference between checked compile-time exceptions and unchecked runtime exceptions"
    ],
    "recap_questions": [
      {
        "question": "What is the difference between checked and unchecked exceptions in Java?",
        "answer": "Checked exceptions (subclasses of Exception except RuntimeException) are checked at compile time and must be handled or declared with throws; unchecked exceptions (RuntimeException) represent programming errors."
      },
      {
        "question": "How does try-with-resources prevent resource leaks?",
        "answer": "It automatically invokes .close() on any resource implementing AutoCloseable upon leaving the try block, even under exceptions."
      }
    ],
    "concepts": [
      {
        "id": "java_v2_w2d6_checked_unchecked",
        "title": "Throwable Hierarchy: Checked vs Unchecked Exceptions",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d5_hashset_dedup"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "All errors in Java derive from java.lang.Throwable, split into Error (serious JVM failures like OutOfMemoryError) and Exception.",
              "Exceptions are divided into Checked exceptions (compile-time checked, must be caught or declared with 'throws') and Unchecked exceptions (subclasses of RuntimeException like NullPointerException, indicating logic bugs)."
            ],
            "analogy": "Checked exceptions are like a passport check before international travel: you cannot board the plane without declaring or holding a passport; unchecked exceptions are slipping on an unexpected banana peel.",
            "key_principles": [
              "Error represents severe JVM conditions applications should not catch.",
              "Checked: must be caught or declared with throws in method signature.",
              "Unchecked: RuntimeException subclasses, no mandatory throws."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Checked: IOException, SQLException, ClassNotFoundException."
              },
              {
                "text": "Unchecked: NullPointerException, IllegalArgumentException, IndexOutOfBoundsException."
              },
              {
                "text": "Document exceptions with @throws javadoc."
              }
            ]
          },
          {
            "type": "example",
            "title": "Checked Exception Handling and Throws Declaration",
            "code": "import java.io.IOException;\npublic class ExceptionDemo {\n    public static void checkFile(String path) throws IOException {\n        if (path == null) throw new IOException(\"File path cannot be null\");\n    }\n    public static void main(String[] args) {\n        try {\n            checkFile(null);\n        } catch (IOException ex) {\n            System.out.println(\"Caught checked exception: \" + ex.getMessage());\n        }\n    }\n}",
            "explanation": "Declares checked IOException with throws and catches it in caller.",
            "expected_output": "Caught checked exception: File path cannot be null"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Catching Throwable or Error in standard application code.",
                "truth": "Intercepts OutOfMemoryError and ThreadDeath, preventing the JVM from shutting down safely.",
                "correction": "Catch specific Exception subclasses."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Throwable",
              "Exception",
              "Error",
              "Checked Exception",
              "RuntimeException"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Distinguish checked compile-time exceptions from unchecked runtime exceptions."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d6_try_catch_finally",
        "title": "try-catch-finally Flow & try-with-resources (AutoCloseable)",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d6_checked_unchecked"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The try-catch-finally construct catches exceptions and settles resources. The finally block executes with certainty regardless of whether an exception occurred or return was executed.",
              "Java 7 introduced try-with-resources: any class implementing AutoCloseable placed in 'try (Resource r = ...)' is closed automatically, eliminating finally boilerplate."
            ],
            "analogy": "try-with-resources is like an automatic pneumatic door: as soon as you step through the doorway (exit block), the door seals itself shut without manual effort.",
            "key_principles": [
              "finally block executes even if return is called in try/catch.",
              "try-with-resources closes resources in reverse order of declaration."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Catch blocks order: specific subclasses before broader superclasses."
              },
              {
                "text": "AutoCloseable interface requires close() method."
              },
              {
                "text": "Suppressed exceptions are captured during resource cleanup."
              }
            ]
          },
          {
            "type": "example",
            "title": "AutoCloseable Resource in try-with-resources",
            "code": "class DatabaseConnection implements AutoCloseable {\n    public void query() { System.out.println(\"Executing query...\"); }\n    @Override\n    public void close() { System.out.println(\"Database connection closed.\"); }\n}\npublic class ResourceDemo {\n    public static void main(String[] args) {\n        try (DatabaseConnection db = new DatabaseConnection()) {\n            db.query();\n        }\n    }\n}",
            "explanation": "Demonstrates automatic resource closure upon exiting try block.",
            "expected_output": "Executing query...\nDatabase connection closed."
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Ordering catch blocks from superclass to subclass: catch (Exception) before catch (IOException).",
                "truth": "Compiler error: unreachable code because Exception catches everything first.",
                "correction": "Always order catch blocks from most specific to most general."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "try-catch-finally",
              "try-with-resources",
              "AutoCloseable",
              "Resource Leak",
              "close()"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use try-with-resources to guarantee deterministic cleanup of database and file connections."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d6_custom_exceptions",
        "title": "Custom Domain Exceptions & Exception Chaining",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d6_try_catch_finally"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Enterprise architectures define custom application exceptions subclassing Exception (for recoverable checked issues) or RuntimeException (for unrecoverable business errors).",
              "Exception chaining passes the root cause exception into the constructor ('super(message, cause)'), preserving the complete original stack trace for debugging."
            ],
            "analogy": "A custom exception is like a hospital incident report: it carries the exact patient and room details, while attaching the original lab test results.",
            "key_principles": [
              "Subclass RuntimeException for business rule violations.",
              "Always pass the cause exception to preserve the original stack trace."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Define custom constructors: (message) and (message, cause)."
              },
              {
                "text": "Add diagnostic fields (accountId, errorCode)."
              },
              {
                "text": "Enhances application observability in production."
              }
            ]
          },
          {
            "type": "example",
            "title": "Custom Banking Exception with Chaining",
            "code": "class AccountNotFoundException extends RuntimeException {\n    public AccountNotFoundException(String msg, Throwable cause) {\n        super(msg, cause);\n    }\n}\npublic class CustomExDemo {\n    public static void main(String[] args) {\n        try {\n            throw new IllegalArgumentException(\"Bad ID\");\n        } catch (IllegalArgumentException ex) {\n            AccountNotFoundException wrapped = new AccountNotFoundException(\"Account lookup failed\", ex);\n            System.out.println(wrapped.getMessage() + \" caused by \" + wrapped.getCause().getMessage());\n        }\n    }\n}",
            "explanation": "Wraps lower-level argument exception inside domain-specific AccountNotFoundException.",
            "expected_output": "Account lookup failed caused by Bad ID"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Swallowing exceptions with empty catch blocks: catch (Exception e) { }.",
                "truth": "Silently hides critical errors, making system debugging impossible.",
                "correction": "Log the exception or re-throw as a custom domain exception."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Custom Exception",
              "Exception Chaining",
              "getCause()",
              "Root Cause",
              "Observability"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Create custom domain exceptions with exception chaining to preserve diagnostic context."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 560,
    "week_id": 80,
    "day_number": 7,
    "title": "Week 2 Assessment & Project: OOP Banking & Payment Processing System",
    "goal": "Build an enterprise Object-Oriented Banking & Payment Processing System synthesizing abstract account classes, multiple account types, polymorphic fee processors, and robust exception handling.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review all 14 days of Java curriculum: JVM, types, control flow, strings, arrays, ArrayList, OOP, inheritance, polymorphism, HashMap, and exceptions"
    ],
    "recap_questions": [
      {
        "question": "How does polymorphism simplify payment processing in banking?",
        "answer": "The banking engine interacts with an Account or PaymentProcessor interface, executing specialized deposit/withdraw/fee logic without needing switch/if checks."
      },
      {
        "question": "How are overdraft limits enforced safely?",
        "answer": "By validating withdrawal amounts against balance + overdraft limit and throwing an InsufficientFundsException on violations."
      }
    ],
    "concepts": [
      {
        "id": "java_v2_w2d7_bank_domain_models",
        "title": "Banking Domain Model & Abstract Account Hierarchy",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d6_custom_exceptions"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The banking domain model establishes an abstract Account base class defining common state (accountNumber, balance, holderName) and abstract transaction methods.",
              "Concrete subclasses (SavingsAccount, CheckingAccount) implement specialized business rules (interest accrual vs overdraft credit limits)."
            ],
            "analogy": "An abstract banking hierarchy is like standard bank account terms: all accounts hold money and print statements, but checking accounts allow overdrafts while savings accounts pay monthly interest.",
            "key_principles": [
              "Abstract Account defines state and abstract withdraw/deposit rules.",
              "Encapsulate balance with protected getter/setter."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Model CheckingAccount with overdraft limit."
              },
              {
                "text": "Model SavingsAccount with interest rate."
              },
              {
                "text": "Enforce atomic balance updates."
              }
            ]
          },
          {
            "type": "example",
            "title": "Abstract Account Hierarchy Implementation",
            "code": "abstract class BankAcc {\n    String id;\n    double balance;\n    public BankAcc(String id, double balance) { this.id = id; this.balance = balance; }\n    public abstract void withdraw(double amount);\n}\nclass CheckingAcc extends BankAcc {\n    double overdraft = 500.0;\n    public CheckingAcc(String id, double bal) { super(id, bal); }\n    @Override\n    public void withdraw(double amount) {\n        if (balance + overdraft >= amount) balance -= amount;\n        else throw new RuntimeException(\"Overdraft exceeded\");\n    }\n    public static void main(String[] args) {\n        CheckingAcc c = new CheckingAcc(\"CHK-1\", 100.0);\n        c.withdraw(300.0);\n        System.out.println(\"Remaining balance: $\" + c.balance);\n    }\n}",
            "explanation": "Demonstrates abstract account with specialized checking overdraft logic.",
            "expected_output": "Remaining balance: $-200.0"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using a single monolithic Account class with dozens of boolean flags (isChecking, isSavings).",
                "truth": "Violates Open-Closed Principle and creates spaghetti conditional logic.",
                "correction": "Use an abstract class with polymorphic subclasses."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Domain Model",
              "Abstract Class",
              "CheckingAccount",
              "SavingsAccount",
              "Overdraft"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Model banking systems using clean abstract account hierarchies and specialized subclasses."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d7_polymorphic_accounts",
        "title": "Polymorphic Payment Processors & Interface Contracts",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d7_bank_domain_models"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Payment processing is decoupled through a PaymentProcessor interface defining 'processPayment(Account from, Account to, double amount)'.",
              "Concrete processors (ACHProcessor, WireTransferProcessor, CardProcessor) apply different transaction fees and settlement timings polymorphically."
            ],
            "analogy": "A polymorphic payment processor is like a checkout terminal: whether you tap a credit card, insert a debit card, or scan a phone, the merchant system processes the charge.",
            "key_principles": [
              "Decouple account transactions from payment routing via interfaces.",
              "Polymorphic processors apply dynamic fee calculation rules."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "PaymentProcessor interface contract."
              },
              {
                "text": "WireTransfer charges flat fee; ACH is free."
              },
              {
                "text": "Atomic balance transfers."
              }
            ]
          },
          {
            "type": "example",
            "title": "Polymorphic Payment Processor Execution",
            "code": "interface Processor {\n    void transfer(double amount);\n}\nclass WireProcessor implements Processor {\n    @Override\n    public void transfer(double amount) {\n        double fee = 15.0;\n        System.out.println(\"Transferred $\" + amount + \" with $\" + fee + \" wire fee\");\n    }\n    public static void main(String[] args) {\n        Processor p = new WireProcessor();\n        p.transfer(1000.0);\n    }\n}",
            "explanation": "Executes transfer through polymorphic Processor interface.",
            "expected_output": "Transferred $1000.0 with $15.0 wire fee"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Hardcoding payment fee calculations directly into Account methods.",
                "truth": "Tightly couples accounts to external payment rails.",
                "correction": "Decouple payment mechanics into dedicated processor classes."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "PaymentProcessor",
              "Polymorphism",
              "Interface Decoupling",
              "WireTransfer",
              "ACH"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Decouple payment execution through polymorphic processor interface contracts."
            ]
          }
        ]
      },
      {
        "id": "java_v2_w2d7_capstone_payment_engine",
        "title": "Banking Transaction Engine & Exception-Safe Settlement",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "java_v2_w2d7_polymorphic_accounts"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The core Banking Engine manages account registries in HashMaps and coordinates multi-step fund transfers.",
              "If a withdrawal fails or network timeout occurs during transfer, the engine rolls back partial state changes and raises InsufficientFundsException, ensuring transactional consistency."
            ],
            "analogy": "A banking settlement engine is like an automated escrow agent: money is only released to the recipient once the sender's account has been successfully debited and verified.",
            "key_principles": [
              "Store active accounts in a Map<String, Account> registry.",
              "Enforce all-or-nothing transactional settlement (debit succeeds before credit executes)."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Validate sender and receiver accounts exist in registry."
              },
              {
                "text": "Handle InsufficientFundsException gracefully."
              },
              {
                "text": "Generate immutable transaction receipt records."
              }
            ]
          },
          {
            "type": "example",
            "title": "Complete Bank Fund Transfer Settlement",
            "code": "import java.util.HashMap;\nimport java.util.Map;\npublic class BankEngine {\n    public static void main(String[] args) {\n        Map<String, Double> accounts = new HashMap<>();\n        accounts.put(\"A\", 500.0);\n        accounts.put(\"B\", 200.0);\n        double transfer = 150.0;\n        if (accounts.get(\"A\") >= transfer) {\n            accounts.put(\"A\", accounts.get(\"A\") - transfer);\n            accounts.put(\"B\", accounts.get(\"B\") + transfer);\n            System.out.println(\"Transfer successful. A: $\" + accounts.get(\"A\") + \", B: $\" + accounts.get(\"B\"));\n        }\n    }\n}",
            "explanation": "Simulates atomic fund transfer settlement between accounts in registry.",
            "expected_output": "Transfer successful. A: $350.0, B: $350.0"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Crediting the receiver account before verifying sender withdrawal.",
                "truth": "If sender withdrawal fails, receiver gets free money and balances are corrupted.",
                "correction": "Always execute and verify the debit step first."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Bank Engine",
              "Atomic Settlement",
              "Transaction Rollback",
              "Registry Pattern",
              "Capstone"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Synthesize full Java OOP, collections, and exception handling into an enterprise banking capstone."
            ]
          }
        ]
      }
    ]
  }
]
