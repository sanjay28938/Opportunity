"""Seed script for OpportunityAI Phase 3 Question Bank & Test Sets.

Creates 1 draft test set per domain with 30 sample draft questions each (120 total),
strictly conforming to the composition matrix:
- Basic (10): 4 concept_mcq, 3 output_prediction, 2 spot_the_error, 1 complete_the_code
- Intermediate (10): 3 concept_mcq, 3 output_prediction, 2 spot_the_error, 2 complete_the_code
- Advanced (10): 3 concept_mcq, 4 output_prediction, 1 spot_the_error, 2 complete_the_code

All questions are initialized with status='draft' and reviewer_note='NEEDS HUMAN REVIEW'.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.domain import Domain, Skill
from app.models.question import Question, TestSet, TestSetQuestion


# -------------------------------------------------------------
# Domain 1: Java Developer (30 Questions)
# -------------------------------------------------------------
JAVA_QUESTIONS = [
    # Basic - 4 concept_mcq
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "Java",
        "text": "What is the default value of an uninitialized boolean instance variable in Java?",
        "options": ["false", "true", "null", "0"],
        "correct": "false",
        "explanation": "Instance variables of boolean primitive type are automatically initialized to false by the JVM."
    },
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "OOP",
        "text": "Which object-oriented principle is directly demonstrated by method overloading in Java?",
        "options": ["Compile-time Polymorphism", "Encapsulation", "Multiple Inheritance", "Runtime Dynamic Dispatch"],
        "correct": "Compile-time Polymorphism",
        "explanation": "Method overloading resolves method signatures at compile time, demonstrating static polymorphism."
    },
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "Collections",
        "text": "Which Java Collections Framework interface does NOT allow duplicate elements?",
        "options": ["Set", "List", "Queue", "ArrayList"],
        "correct": "Set",
        "explanation": "The Set interface models mathematical sets and forbids duplicate elements."
    },
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "SQL",
        "text": "Which SQL clause is used to eliminate duplicate rows from a query result set?",
        "options": ["DISTINCT", "UNIQUE", "GROUP BY ONLY", "FILTER"],
        "correct": "DISTINCT",
        "explanation": "The DISTINCT keyword returns only unique rows from the selected column projection."
    },
    # Basic - 3 output_prediction
    {
        "pattern": "output_prediction", "difficulty": "basic", "skill": "Java",
        "text": "What is the output of the following Java snippet?\n\nint x = 5;\nSystem.out.println(x++ + ++x);",
        "options": ["12", "11", "10", "13"],
        "correct": "12",
        "explanation": "x++ evaluates to 5 (x becomes 6). Then ++x increments x to 7 and evaluates to 7. 5 + 7 = 12."
    },
    {
        "pattern": "output_prediction", "difficulty": "basic", "skill": "Java",
        "text": "What will be printed by the following code?\n\nString s1 = \"hello\";\nString s2 = new String(\"hello\");\nSystem.out.println(s1 == s2);",
        "options": ["false", "true", "Compilation Error", "NullPointerException"],
        "correct": "false",
        "explanation": "s1 refers to the string constant pool, while s2 allocates a distinct heap object. '==' checks reference equality."
    },
    {
        "pattern": "output_prediction", "difficulty": "basic", "skill": "Collections",
        "text": "What is printed by this ArrayList snippet?\n\nList<Integer> list = new ArrayList<>();\nlist.add(10);\nlist.add(20);\nlist.remove(1);\nSystem.out.println(list);",
        "options": ["[10]", "[20]", "[]", "[10, 20]"],
        "correct": "[10]",
        "explanation": "remove(1) removes the element at index 1, which is 20, leaving [10]."
    },
    # Basic - 2 spot_the_error
    {
        "pattern": "spot_the_error", "difficulty": "basic", "skill": "Java",
        "text": "Identify the compile-time error in this class:\n\nclass Sample {\n    final int MAX;\n    void setMax(int val) {\n        MAX = val;\n    }\n}",
        "options": [
            "Cannot assign a value to final variable MAX outside constructor or initializer",
            "Variable MAX must be declared static",
            "Sample class must be declared abstract",
            "setMax cannot accept an integer parameter"
        ],
        "correct": "Cannot assign a value to final variable MAX outside constructor or initializer",
        "explanation": "Blank final fields must be initialized at declaration, in an instance initializer, or in the constructor."
    },
    {
        "pattern": "spot_the_error", "difficulty": "basic", "skill": "Java",
        "text": "What runtime exception occurs here?\n\nString text = null;\nif (text.length() == 0) {\n    System.out.println(\"Empty\");\n}",
        "options": ["NullPointerException", "IllegalArgumentException", "IndexOutOfBoundsException", "No error: prints Empty"],
        "correct": "NullPointerException",
        "explanation": "Invoking .length() on a null reference immediately raises a NullPointerException."
    },
    # Basic - 1 complete_the_code
    {
        "pattern": "complete_the_code", "difficulty": "basic", "skill": "Java",
        "text": "Complete the loop header to iterate over the array 'arr':\n\nint[] arr = {1, 2, 3};\nfor (______) {\n    System.out.println(n);\n}",
        "options": ["int n : arr", "int n in arr", "var n -> arr", "n = arr.next()"],
        "correct": "int n : arr",
        "explanation": "Java enhanced for-loop syntax uses 'Type variable : collectionOrArray'."
    },

    # Intermediate - 3 concept_mcq
    {
        "pattern": "concept_mcq", "difficulty": "intermediate", "skill": "Collections",
        "text": "What is the primary operational difference between Comparable and Comparator in Java?",
        "options": [
            "Comparable imposes natural ordering within the class; Comparator allows external multiple sorting strategies",
            "Comparable works only on primitives; Comparator works on classes",
            "Comparable is located in java.util; Comparator is in java.lang",
            "Comparator does not support generic type parameters"
        ],
        "correct": "Comparable imposes natural ordering within the class; Comparator allows external multiple sorting strategies",
        "explanation": "Comparable defines compareTo() inside the object, while Comparator defines compare() externally."
    },
    {
        "pattern": "concept_mcq", "difficulty": "intermediate", "skill": "Spring Boot",
        "text": "In Spring Boot, what is the default bean scope of a component declared with @Service?",
        "options": ["singleton", "prototype", "request", "session"],
        "correct": "singleton",
        "explanation": "Spring components default to singleton scope, where one instance is shared across the entire ApplicationContext."
    },
    {
        "pattern": "concept_mcq", "difficulty": "intermediate", "skill": "Data Structures",
        "text": "What is the worst-case time complexity of inserting an element into a standard Binary Search Tree?",
        "options": ["O(N)", "O(log N)", "O(1)", "O(N log N)"],
        "correct": "O(N)",
        "explanation": "When an un-balanced BST degrades into a linear linked list (skewed tree), search and insert take O(N)."
    },
    # Intermediate - 3 output_prediction
    {
        "pattern": "output_prediction", "difficulty": "intermediate", "skill": "Java",
        "text": "What is printed by this string manipulation snippet?\n\nString str = \"Java\";\nstr.concat(\" SE\");\nSystem.out.println(str);",
        "options": ["Java", "Java SE", "null", "Compilation Error"],
        "correct": "Java",
        "explanation": "Strings are immutable. concat() returns a new string; without reassigning 'str = str.concat(...)', 'str' remains 'Java'."
    },
    {
        "pattern": "output_prediction", "difficulty": "intermediate", "skill": "Collections",
        "text": "What is printed by this Stream pipeline?\n\nList<Integer> nums = List.of(1, 2, 3, 4, 5);\nlong count = nums.stream().filter(n -> n % 2 == 0).map(n -> n * 2).count();\nSystem.out.println(count);",
        "options": ["2", "4", "5", "6"],
        "correct": "2",
        "explanation": "The filter retains even numbers [2, 4] (2 items). The map doubles them to [4, 8], and count() counts 2 items."
    },
    {
        "pattern": "output_prediction", "difficulty": "intermediate", "skill": "OOP",
        "text": "What is printed?\n\nclass Parent { void show() { System.out.print(\"P \"); } }\nclass Child extends Parent { void show() { System.out.print(\"C \"); } }\nParent obj = new Child();\nobj.show();",
        "options": ["C ", "P ", "P C ", "Compilation Error"],
        "correct": "C ",
        "explanation": "Instance methods in Java are virtual by default; dynamic method dispatch executes the runtime Child class implementation."
    },
    # Intermediate - 2 spot_the_error
    {
        "pattern": "spot_the_error", "difficulty": "intermediate", "skill": "Collections",
        "text": "What exception will occur during execution of this loop?\n\nList<String> list = new ArrayList<>(List.of(\"a\", \"b\", \"c\"));\nfor (String item : list) {\n    if (item.equals(\"b\")) list.remove(item);\n}",
        "options": ["ConcurrentModificationException", "IndexOutOfBoundsException", "UnsupportedOperationException", "No exception occurs"],
        "correct": "ConcurrentModificationException",
        "explanation": "Modifying an ArrayList structurally during an enhanced for-loop without using an Iterator causes ConcurrentModificationException."
    },
    {
        "pattern": "spot_the_error", "difficulty": "intermediate", "skill": "Spring Boot",
        "text": "Spot the issue in this Spring REST controller method:\n\n@PostMapping(\"/users\")\npublic User createUser(@RequestParam User user) {\n    return userService.save(user);\n}",
        "options": [
            "Should use @RequestBody instead of @RequestParam for JSON body deserialization",
            "@PostMapping cannot return a custom object",
            "@RequestParam requires a default value",
            "userService must be passed as an argument"
        ],
        "correct": "Should use @RequestBody instead of @RequestParam for JSON body deserialization",
        "explanation": "To parse incoming JSON payload into a Java POJO, @RequestBody is required."
    },
    # Intermediate - 2 complete_the_code
    {
        "pattern": "complete_the_code", "difficulty": "intermediate", "skill": "Java",
        "text": "Complete the try-with-resources statement to auto-close the reader:\n\n______ (BufferedReader br = new BufferedReader(new FileReader(\"data.txt\"))) {\n    System.out.println(br.readLine());\n}",
        "options": ["try", "using", "with", "autoclose"],
        "correct": "try",
        "explanation": "Java 7+ try-with-resources uses 'try (Resource res = ...) { ... }' to auto-close AutoCloseable resources."
    },
    {
        "pattern": "complete_the_code", "difficulty": "intermediate", "skill": "SQL",
        "text": "Complete the SQL query to find departments with more than 5 employees:\n\nSELECT dept_id, COUNT(*) FROM employees\nGROUP BY dept_id\n______ COUNT(*) > 5;",
        "options": ["HAVING", "WHERE", "FILTER", "LIMIT"],
        "correct": "HAVING",
        "explanation": "HAVING filters aggregated grouped results, whereas WHERE filters individual rows before grouping."
    },

    # Advanced - 3 concept_mcq
    {
        "pattern": "concept_mcq", "difficulty": "advanced", "skill": "Java",
        "text": "In the Java Memory Model, where are metadata definitions of loaded classes stored in Java 8 and beyond?",
        "options": ["Metaspace (native memory)", "PermGen (heap)", "Eden Space", "Thread Stack"],
        "correct": "Metaspace (native memory)",
        "explanation": "Java 8 removed Permanent Generation (PermGen) and moved class metadata to native memory called Metaspace."
    },
    {
        "pattern": "concept_mcq", "difficulty": "advanced", "skill": "Spring Boot",
        "text": "What does @Transactional(isolation = Isolation.READ_COMMITTED) prevent in database transactions?",
        "options": ["Dirty Reads", "Phantom Reads", "Non-repeatable Reads", "Deadlocks"],
        "correct": "Dirty Reads",
        "explanation": "READ_COMMITTED prevents reading uncommitted changes from concurrent transactions, thereby eliminating dirty reads."
    },
    {
        "pattern": "concept_mcq", "difficulty": "advanced", "skill": "Data Structures",
        "text": "Which concurrency mechanism in java.util.concurrent.ConcurrentHashMap allows high throughput during read operations without locking the entire map?",
        "options": [
            "Volatile node reads with synchronized locks only on table bucket heads",
            "Read-write locks across the whole table",
            "CopyOnWrite backing arrays",
            "ThreadLocal partition caches"
        ],
        "correct": "Volatile node reads with synchronized locks only on table bucket heads",
        "explanation": "ConcurrentHashMap uses volatile reads without locking for lookups and locks individual bucket bins only on structural writes."
    },
    # Advanced - 4 output_prediction
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "Java",
        "text": "What is printed?\n\nclass A {\n    static void print() { System.out.print(\"A \"); }\n}\nclass B extends A {\n    static void print() { System.out.print(\"B \"); }\n}\nA obj = new B();\nobj.print();",
        "options": ["A ", "B ", "Compilation Error", "A B "],
        "correct": "A ",
        "explanation": "Static methods are hidden, not overridden. The method call is resolved at compile time based on reference type A."
    },
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "Java",
        "text": "What will be printed by this Stream reduction?\n\nint res = List.of(1, 2, 3, 4)\n    .stream()\n    .reduce(10, (a, b) -> a + b);\nSystem.out.println(res);",
        "options": ["20", "10", "14", "24"],
        "correct": "20",
        "explanation": "Initial identity accumulator is 10. 10 + 1 + 2 + 3 + 4 = 20."
    },
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "Collections",
        "text": "What does this snippet print?\n\nMap<String, Integer> map = new HashMap<>();\nmap.put(\"alpha\", 1);\nmap.computeIfPresent(\"alpha\", (k, v) -> v + 10);\nmap.computeIfAbsent(\"beta\", k -> 20);\nSystem.out.println(map.get(\"alpha\") + map.get(\"beta\"));",
        "options": ["31", "21", "11", "NullPointerException"],
        "correct": "31",
        "explanation": "alpha is present -> updated to 1 + 10 = 11. beta is absent -> inserted with 20. 11 + 20 = 31."
    },
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "Java",
        "text": "What is the output?\n\nOptional<String> opt = Optional.ofNullable(null);\nSystem.out.println(opt.orElseGet(() -> \"fallback\"));",
        "options": ["fallback", "null", "NoSuchElementException", "Optional.empty"],
        "correct": "fallback",
        "explanation": "orElseGet() executes the supplier when the Optional is empty, returning 'fallback'."
    },
    # Advanced - 1 spot_the_error
    {
        "pattern": "spot_the_error", "difficulty": "advanced", "skill": "Java",
        "text": "Spot the fatal deadlock potential in this multi-threaded code:\n\nvoid transfer(Account from, Account to, int amt) {\n    synchronized(from) {\n        synchronized(to) {\n            from.debit(amt);\n            to.credit(amt);\n        }\n    }\n}",
        "options": [
            "Lock acquisition order depends on method arguments; inverted order in concurrent transfers causes deadlock",
            "Synchronized cannot be nested in Java",
            "Account objects must implement Comparable",
            "Debit and credit must be volatile methods"
        ],
        "correct": "Lock acquisition order depends on method arguments; inverted order in concurrent transfers causes deadlock",
        "explanation": "If Thread 1 calls transfer(A, B) and Thread 2 calls transfer(B, A), they will acquire locks in reverse order, creating a classic circular wait deadlock."
    },
    # Advanced - 2 complete_the_code
    {
        "pattern": "complete_the_code", "difficulty": "advanced", "skill": "Java",
        "text": "Complete the generic wildcard signature to accept any list whose elements are Number or its subclasses:\n\npublic static void process(List<______> list) { ... }",
        "options": ["? extends Number", "? super Number", "* is Number", "T : Number"],
        "correct": "? extends Number",
        "explanation": "'? extends Number' defines an upper-bounded wildcard allowing Number and any sub-types (Integer, Double, etc.)."
    },
    {
        "pattern": "complete_the_code", "difficulty": "advanced", "skill": "Spring Boot",
        "text": "Complete the annotation to mark a Spring Data JPA repository method as a bulk update query:\n\n______\n@Query(\"UPDATE User u SET u.active = false WHERE u.lastLogin < :date\")\nint deactivateInactiveUsers(LocalDate date);",
        "options": ["@Modifying", "@Mutating", "@TransactionUpdate", "@ExecuteUpdate"],
        "correct": "@Modifying",
        "explanation": "Spring Data JPA requires @Modifying on queries that execute DML (UPDATE, DELETE) statements."
    },
]


# -------------------------------------------------------------
# Domain 2: Python Developer (30 Questions)
# -------------------------------------------------------------
PYTHON_QUESTIONS = [
    # Basic - 4 concept_mcq
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "Python",
        "text": "Which of the following data types in Python is immutable?",
        "options": ["tuple", "list", "dict", "set"],
        "correct": "tuple",
        "explanation": "Tuples cannot be altered after creation, making them immutable in Python."
    },
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "OOP",
        "text": "In Python, which special method is invoked automatically when an object is instantiated?",
        "options": ["__init__", "__new__", "__construct__", "__start__"],
        "correct": "__init__",
        "explanation": "__init__ serves as the instance initializer method in Python classes."
    },
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "Data Structures",
        "text": "What is the average time complexity of checking membership ('x in s') for a Python set?",
        "options": ["O(1)", "O(N)", "O(log N)", "O(N^2)"],
        "correct": "O(1)",
        "explanation": "Python sets are implemented using hash tables, providing O(1) average lookup time."
    },
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "SQL",
        "text": "Which SQL statement is used to remove an existing table and all its structural data permanently?",
        "options": ["DROP TABLE", "DELETE TABLE", "REMOVE TABLE", "TRUNCATE SCHEMA"],
        "correct": "DROP TABLE",
        "explanation": "DROP TABLE deletes both the data and the table definition permanently from the schema."
    },
    # Basic - 3 output_prediction
    {
        "pattern": "output_prediction", "difficulty": "basic", "skill": "Python",
        "text": "What is the output of this Python slicing snippet?\n\nnums = [10, 20, 30, 40, 50]\nprint(nums[1:4])",
        "options": ["[20, 30, 40]", "[10, 20, 30]", "[20, 30, 40, 50]", "[10, 20, 30, 40]"],
        "correct": "[20, 30, 40]",
        "explanation": "Slice [1:4] takes indices 1, 2, and 3 (up to but not including 4), resulting in [20, 30, 40]."
    },
    {
        "pattern": "output_prediction", "difficulty": "basic", "skill": "Python",
        "text": "What does this dictionary comprehension produce?\n\nd = {x: x**2 for x in (1, 2, 3)}\nprint(d[2])",
        "options": ["4", "2", "8", "KeyError"],
        "correct": "4",
        "explanation": "Key 2 maps to 2**2 = 4."
    },
    {
        "pattern": "output_prediction", "difficulty": "basic", "skill": "Python",
        "text": "What is printed?\n\na = [1, 2]\nb = a\nb.append(3)\nprint(len(a))",
        "options": ["3", "2", "1", "AttributeError"],
        "correct": "3",
        "explanation": "b and a reference the same underlying list object in memory, so appending to b affects a."
    },
    # Basic - 2 spot_the_error
    {
        "pattern": "spot_the_error", "difficulty": "basic", "skill": "Python",
        "text": "What error occurs when executing this function call?\n\ndef greet(name, msg=\"Hello\"):\n    return f\"{msg}, {name}\"\n\nprint(greet(msg=\"Hi\", \"Alice\"))",
        "options": [
            "SyntaxError: positional argument follows keyword argument",
            "TypeError: missing required argument",
            "ValueError: cannot reorder parameters",
            "No error: prints Hi, Alice"
        ],
        "correct": "SyntaxError: positional argument follows keyword argument",
        "explanation": "Python requires all positional arguments to precede any keyword arguments in a call."
    },
    {
        "pattern": "spot_the_error", "difficulty": "basic", "skill": "Python",
        "text": "Spot the bug in this variable check:\n\ncount = \"5\"\nif count + 1 > 5:\n    print(\"High\")",
        "options": [
            "TypeError: can only concatenate str to str, not int",
            "ValueError: invalid comparison",
            "SyntaxError: missing colon",
            "NameError: count is undefined"
        ],
        "correct": "TypeError: can only concatenate str to str, not int",
        "explanation": "count is a string; adding integer 1 to a string without int(count) causes a TypeError."
    },
    # Basic - 1 complete_the_code
    {
        "pattern": "complete_the_code", "difficulty": "basic", "skill": "Python",
        "text": "Complete the statement to safely read an entire file and auto-close it:\n\n______ open(\"info.txt\") as f:\n    content = f.read()",
        "options": ["with", "using", "try", "open_with"],
        "correct": "with",
        "explanation": "The 'with' statement invokes Python context managers to ensure safe resource cleanup."
    },

    # Intermediate - 3 concept_mcq
    {
        "pattern": "concept_mcq", "difficulty": "intermediate", "skill": "FastAPI",
        "text": "How does FastAPI achieve automatic request validation and serialization?",
        "options": [
            "Using Pydantic models and Python type hints",
            "Using Marshmallow schemas and reflection",
            "Via Django ORM models",
            "Using manual regex parsing"
        ],
        "correct": "Using Pydantic models and Python type hints",
        "explanation": "FastAPI relies on Pydantic and native Python type annotations for data validation and OpenAPI generation."
    },
    {
        "pattern": "concept_mcq", "difficulty": "intermediate", "skill": "Python",
        "text": "What is the primary role of Python's Global Interpreter Lock (GIL)?",
        "options": [
            "It synchronizes thread execution so only one native thread runs Python bytecode at a time",
            "It protects the file system from unauthorized script writes",
            "It automatically garbage collects circular references",
            "It prevents infinite recursion in generators"
        ],
        "correct": "It synchronizes thread execution so only one native thread runs Python bytecode at a time",
        "explanation": "The GIL ensures thread-safety in CPython's memory management by restricting bytecode execution to one thread per process."
    },
    {
        "pattern": "concept_mcq", "difficulty": "intermediate", "skill": "OOP",
        "text": "What does Python's @classmethod decorator pass as the automatic first parameter to the method?",
        "options": ["cls (the class itself)", "self (the instance)", "args (tuple of parameters)", "none"],
        "correct": "cls (the class itself)",
        "explanation": "@classmethod receives the class object 'cls' rather than the instance 'self'."
    },
    # Intermediate - 3 output_prediction
    {
        "pattern": "output_prediction", "difficulty": "intermediate", "skill": "Python",
        "text": "What is the output of this generator expression?\n\ngen = (x * 2 for x in range(3))\nprint(list(gen))\nprint(list(gen))",
        "options": ["[0, 2, 4]\n[]", "[0, 2, 4]\n[0, 2, 4]", "[]\n[]", "Error on second call"],
        "correct": "[0, 2, 4]\n[]",
        "explanation": "Generators can only be consumed once. The second list() call on the exhausted generator returns []."
    },
    {
        "pattern": "output_prediction", "difficulty": "intermediate", "skill": "Python",
        "text": "What does this default parameter code output?\n\ndef add_item(item, basket=[]):\n    basket.append(item)\n    return basket\n\nadd_item(\"apple\")\nprint(add_item(\"banana\"))",
        "options": ["['apple', 'banana']", "['banana']", "['apple']", "TypeError"],
        "correct": "['apple', 'banana']",
        "explanation": "Default parameter values are evaluated once at function definition time. The mutable list is shared across invocations."
    },
    {
        "pattern": "output_prediction", "difficulty": "intermediate", "skill": "Python",
        "text": "What is printed?\n\nfunc = lambda a, b=2: a * b\nprint(func(4))",
        "options": ["8", "4", "2", "TypeError"],
        "correct": "8",
        "explanation": "When called with 4, 'a' takes 4 and 'b' uses its default value 2. 4 * 2 = 8."
    },
    # Intermediate - 2 spot_the_error
    {
        "pattern": "spot_the_error", "difficulty": "intermediate", "skill": "FastAPI",
        "text": "Spot the bug in this asynchronous FastAPI endpoint definition:\n\n@app.get(\"/data\")\ndef fetch_data():\n    result = await database.query()\n    return result",
        "options": [
            "Cannot use 'await' inside a synchronous function; must declare with 'async def'",
            "@app.get cannot return database results",
            "database.query() requires arguments",
            "Must return JSONResponse object"
        ],
        "correct": "Cannot use 'await' inside a synchronous function; must declare with 'async def'",
        "explanation": "'await' is only valid syntactically inside asynchronous functions ('async def')."
    },
    {
        "pattern": "spot_the_error", "difficulty": "intermediate", "skill": "Python",
        "text": "What exception occurs when modifying a set during iteration?\n\ns = {1, 2, 3}\nfor x in s:\n    if x == 2:\n        s.add(4)",
        "options": ["RuntimeError: Set changed size during iteration", "KeyError", "IndexError", "No error"],
        "correct": "RuntimeError: Set changed size during iteration",
        "explanation": "Mutating a set or dictionary while iterating directly over it raises a RuntimeError."
    },
    # Intermediate - 2 complete_the_code
    {
        "pattern": "complete_the_code", "difficulty": "intermediate", "skill": "FastAPI",
        "text": "Complete the route parameter declaration so FastAPI extracts 'user_id' as an integer:\n\n@app.get(\"/users/{user_id}\")\nasync def get_user(user_id: ______):",
        "options": ["int", "Integer", "Number", "Path(int) only"],
        "correct": "int",
        "explanation": "FastAPI leverages Python's built-in 'int' type hint to automatically parse and validate URL path parameters."
    },
    {
        "pattern": "complete_the_code", "difficulty": "intermediate", "skill": "Unit Testing",
        "text": "Complete the pytest statement to assert that an exception is raised:\n\nwith pytest.______(ValueError):\n    int(\"invalid_number\")",
        "options": ["raises", "throws", "catch", "assert_error"],
        "correct": "raises",
        "explanation": "pytest.raises(ExpectedException) is the standard context manager to verify expected exceptions."
    },

    # Advanced - 3 concept_mcq
    {
        "pattern": "concept_mcq", "difficulty": "advanced", "skill": "Python",
        "text": "How do Python descriptors (__get__, __set__, __delete__) differ from simple properties?",
        "options": [
            "Descriptors encapsulate reusable attribute access logic across multiple classes and attributes",
            "Descriptors only work on module-level globals",
            "Descriptors cannot intercept attribute assignment",
            "Descriptors bypass class dunder methods"
        ],
        "correct": "Descriptors encapsulate reusable attribute access logic across multiple classes and attributes",
        "explanation": "Descriptors allow defining reusable custom attribute binding protocol logic for multiple class attributes."
    },
    {
        "pattern": "concept_mcq", "difficulty": "advanced", "skill": "FastAPI",
        "text": "In FastAPI and Starlette, what is the key difference between Depends() and middleware for request handling?",
        "options": [
            "Dependencies can yield values, share DB sessions, and run per-route; middleware wraps every incoming HTTP request globally",
            "Dependencies only work for authentication",
            "Middleware runs after endpoint execution only",
            "Depends() blocks the asyncio event loop"
        ],
        "correct": "Dependencies can yield values, share DB sessions, and run per-route; middleware wraps every incoming HTTP request globally",
        "explanation": "FastAPI's dependency injection system executes fine-grained per-endpoint logic, while middleware is applied globally."
    },
    {
        "pattern": "concept_mcq", "difficulty": "advanced", "skill": "Python",
        "text": "What happens when an asyncio event loop encounters a blocking CPU-bound call without run_in_executor?",
        "options": [
            "The event loop freezes and cannot process any other concurrent coroutines or I/O events",
            "Python automatically spins up background threads",
            "The loop throws a BlockingIOError immediately",
            "The coroutine is demoted to low priority"
        ],
        "correct": "The event loop freezes and cannot process any other concurrent coroutines or I/O events",
        "explanation": "Cooperative multitasking requires coroutines to yield control; a synchronous CPU-bound task blocks the entire loop thread."
    },
    # Advanced - 4 output_prediction
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "Python",
        "text": "What is printed?\n\ndef deco(func):\n    def wrapper(*args):\n        return func(*args) * 2\n    return wrapper\n\n@deco\ndef calc(x):\n    return x + 1\n\nprint(calc(3))",
        "options": ["8", "7", "6", "4"],
        "correct": "8",
        "explanation": "calc(3) returns 3 + 1 = 4. The wrapper multiplies the result by 2, yielding 8."
    },
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "Python",
        "text": "What does this metaclass/MRO code output?\n\nclass A: pass\nclass B(A): pass\nclass C(A): pass\nclass D(B, C): pass\nprint([cls.__name__ for cls in D.__mro__[:4]])",
        "options": [
            "['D', 'B', 'C', 'A']",
            "['D', 'A', 'B', 'C']",
            "['D', 'C', 'B', 'A']",
            "['A', 'B', 'C', 'D']"
        ],
        "correct": "['D', 'B', 'C', 'A']",
        "explanation": "Under C3 Linearization, class D searches D -> B -> C -> A."
    },
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "Python",
        "text": "What is the output?\n\nimport copy\na = [[1, 2], [3, 4]]\nb = copy.deepcopy(a)\nb[0][0] = 99\nprint(a[0][0])",
        "options": ["1", "99", "[99, 2]", "AttributeError"],
        "correct": "1",
        "explanation": "deepcopy creates a fully independent recursive clone, so mutating b has zero effect on a."
    },
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "Python",
        "text": "What is printed by this variable scope snippet?\n\nx = 10\ndef outer():\n    x = 20\n    def inner():\n        nonlocal x\n        x += 5\n    inner()\n    return x\nprint(outer())",
        "options": ["25", "15", "10", "UnboundLocalError"],
        "correct": "25",
        "explanation": "nonlocal rebinds 'x' in outer's scope, modifying 20 to 25."
    },
    # Advanced - 1 spot_the_error
    {
        "pattern": "spot_the_error", "difficulty": "advanced", "skill": "Python",
        "text": "Spot the critical memory leak risk in this Python cache implementation:\n\n_CACHE = {}\ndef cache_result(key, data):\n    _CACHE[key] = data",
        "options": [
            "Unbounded dictionary growth without TTL or LRU eviction will consume memory indefinitely",
            "_CACHE cannot store complex objects",
            "Global dictionaries cannot be accessed from functions",
            "Must use SQLite for in-memory caching"
        ],
        "correct": "Unbounded dictionary growth without TTL or LRU eviction will consume memory indefinitely",
        "explanation": "An unbounded global cache that never evicts stale keys causes continuous memory bloat."
    },
    # Advanced - 2 complete_the_code
    {
        "pattern": "complete_the_code", "difficulty": "advanced", "skill": "FastAPI",
        "text": "Complete the dependency parameter to run a database transaction cleanup after yielding:\n\ndef get_db():\n    db = SessionLocal()\n    ______:\n        yield db\n    finally:\n        db.close()",
        "options": ["try", "with", "begin", "transaction"],
        "correct": "try",
        "explanation": "'try ... yield ... finally' enables context teardown in FastAPI dependency providers."
    },
    {
        "pattern": "complete_the_code", "difficulty": "advanced", "skill": "Python",
        "text": "Complete the context manager protocol method to handle exit cleanup:\n\nclass ManagedResource:\n    def __enter__(self): return self\n    def ______(self, exc_type, exc_val, exc_tb): pass",
        "options": ["__exit__", "__close__", "__del__", "__cleanup__"],
        "correct": "__exit__",
        "explanation": "The standard Python context manager protocol defines __enter__ and __exit__."
    },
]


# -------------------------------------------------------------
# Domain 3: Full Stack Web Developer (30 Questions)
# -------------------------------------------------------------
FULLSTACK_QUESTIONS = [
    # Basic - 4 concept_mcq
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "JavaScript",
        "text": "Which JavaScript keyword declares a block-scoped variable that cannot be reassigned?",
        "options": ["const", "let", "var", "immutable"],
        "correct": "const",
        "explanation": "'const' creates block-scoped read-only references to values."
    },
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "HTML/CSS",
        "text": "Which CSS display property arranges child elements into a flexible single-direction or wrap layout?",
        "options": ["flex", "inline", "block", "static"],
        "correct": "flex",
        "explanation": "'display: flex' activates the Flexible Box layout model for dynamic element alignment."
    },
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "React",
        "text": "In React, which Hook is used to maintain local component state across re-renders?",
        "options": ["useState", "useEffect", "useMemo", "useContext"],
        "correct": "useState",
        "explanation": "useState declares state variables that preserve values between render cycles."
    },
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "SQL",
        "text": "In relational databases, which constraint guarantees that every record in a table has a unique, non-null identifier?",
        "options": ["PRIMARY KEY", "FOREIGN KEY", "CHECK", "INDEX"],
        "correct": "PRIMARY KEY",
        "explanation": "A PRIMARY KEY uniquely identifies each record and strictly forbids NULL values."
    },
    # Basic - 3 output_prediction
    {
        "pattern": "output_prediction", "difficulty": "basic", "skill": "JavaScript",
        "text": "What does the following JavaScript expression evaluate to?\n\nconsole.log(typeof NaN);",
        "options": ["\"number\"", "\"NaN\"", "\"undefined\"", "\"object\""],
        "correct": "\"number\"",
        "explanation": "In IEEE 754 floating-point standards and JavaScript specifications, NaN is of type 'number'."
    },
    {
        "pattern": "output_prediction", "difficulty": "basic", "skill": "JavaScript",
        "text": "What is the output of this array operation?\n\nconst nums = [1, 2, 3];\nconst res = nums.map(n => n * 2);\nconsole.log(res);",
        "options": ["[2, 4, 6]", "[1, 2, 3]", "[2, 3, 4]", "undefined"],
        "correct": "[2, 4, 6]",
        "explanation": "Array.prototype.map() returns a new array with every element multiplied by 2."
    },
    {
        "pattern": "output_prediction", "difficulty": "basic", "skill": "JavaScript",
        "text": "What is printed?\n\nconsole.log(1 + \"2\" + 3);",
        "options": ["\"123\"", "\"6\"", "\"15\"", "NaN"],
        "correct": "\"123\"",
        "explanation": "1 + '2' coerces 1 into string '12'. Then '12' + 3 coerces 3 into '123'."
    },
    # Basic - 2 spot_the_error
    {
        "pattern": "spot_the_error", "difficulty": "basic", "skill": "React",
        "text": "Spot the rule violation in this React functional component:\n\nfunction Profile({ isLoggedIn }) {\n    if (isLoggedIn) {\n        const [user] = useState(\"John\");\n    }\n    return <div>Profile</div>;\n}",
        "options": [
            "Hooks cannot be called inside conditional statements or loops",
            "Component names must be lowercase",
            "useState must take two arguments",
            "div tags cannot be returned without a fragment"
        ],
        "correct": "Hooks cannot be called inside conditional statements or loops",
        "explanation": "React's Rules of Hooks mandate that Hooks must always be called at the top level of the component."
    },
    {
        "pattern": "spot_the_error", "difficulty": "basic", "skill": "JavaScript",
        "text": "What error occurs here?\n\nconst person = { name: \"Alex\" };\nperson = { name: \"Sam\" };",
        "options": [
            "TypeError: Assignment to constant variable",
            "ReferenceError: person is not defined",
            "SyntaxError: duplicate declaration",
            "No error: object properties mutate"
        ],
        "correct": "TypeError: Assignment to constant variable",
        "explanation": "A 'const' identifier cannot be reassigned to a new memory reference."
    },
    # Basic - 1 complete_the_code
    {
        "pattern": "complete_the_code", "difficulty": "basic", "skill": "React",
        "text": "Complete the JSX property to pass an event handler when a button is clicked:\n\n<button ______={handleClick}>Click Me</button>",
        "options": ["onClick", "onclick", "handleClick", "action"],
        "correct": "onClick",
        "explanation": "React uses camelCase convention ('onClick') for event handler props in JSX."
    },

    # Intermediate - 3 concept_mcq
    {
        "pattern": "concept_mcq", "difficulty": "intermediate", "skill": "React",
        "text": "What is the primary purpose of the 'key' prop when rendering lists of elements in React?",
        "options": [
            "It gives elements a stable identity so React can reconcile DOM additions, mutations, and deletions efficiently",
            "It automatically sorts list items alphabetically",
            "It connects elements to CSS grid columns",
            "It acts as a secure cryptographic token"
        ],
        "correct": "It gives elements a stable identity so React can reconcile DOM additions, mutations, and deletions efficiently",
        "explanation": "Keys help React's virtual DOM reconciliation algorithm match array items across renders without re-rendering all nodes."
    },
    {
        "pattern": "concept_mcq", "difficulty": "intermediate", "skill": "Next.js",
        "text": "In Next.js App Router, how do you designate a component as a Client Component?",
        "options": [
            "Add the 'use client' directive at the very top of the file",
            "Name the file with a .client.tsx suffix",
            "Export a ClientWrapper higher-order component",
            "Set client: true in next.config.js"
        ],
        "correct": "Add the 'use client' directive at the very top of the file",
        "explanation": "The 'use client' directive at the top of a file flags the boundary where React shifts to client-side rendering."
    },
    {
        "pattern": "concept_mcq", "difficulty": "intermediate", "skill": "TypeScript",
        "text": "In TypeScript, what is the main functional difference between an 'interface' and a 'type' alias?",
        "options": [
            "Interfaces can be augmented via declaration merging; type aliases cannot be reopened",
            "Interfaces cannot define object shapes",
            "Types are evaluated at runtime whereas interfaces are stripped",
            "Interfaces cannot be implemented by classes"
        ],
        "correct": "Interfaces can be augmented via declaration merging; type aliases cannot be reopened",
        "explanation": "Multiple interface declarations with the same identifier automatically merge declarations, while type aliases cannot."
    },
    # Intermediate - 3 output_prediction
    {
        "pattern": "output_prediction", "difficulty": "intermediate", "skill": "JavaScript",
        "text": "What is printed by the JavaScript event loop snippet?\n\nconsole.log(\"1\");\nsetTimeout(() => console.log(\"2\"), 0);\nPromise.resolve().then(() => console.log(\"3\"));\nconsole.log(\"4\");",
        "options": ["1, 4, 3, 2", "1, 2, 3, 4", "1, 4, 2, 3", "1, 3, 4, 2"],
        "correct": "1, 4, 3, 2",
        "explanation": "Synchronous code runs first ('1', '4'). Microtasks (Promise then) execute before macrotasks (setTimeout), logging '3' then '2'."
    },
    {
        "pattern": "output_prediction", "difficulty": "intermediate", "skill": "JavaScript",
        "text": "What is the output?\n\nconst a = [1, 2];\nconst b = [3, 4];\nconst combined = [...a, ...b];\nconsole.log(combined.length);",
        "options": ["4", "2", "1", "undefined"],
        "correct": "4",
        "explanation": "Spread operator combines both arrays into [1, 2, 3, 4] with length 4."
    },
    {
        "pattern": "output_prediction", "difficulty": "intermediate", "skill": "JavaScript",
        "text": "What does this closure print?\n\nfunction counter() {\n    let count = 0;\n    return () => ++count;\n}\nconst c = counter();\nc();\nconsole.log(c());",
        "options": ["2", "1", "0", "undefined"],
        "correct": "2",
        "explanation": "The inner function retains closure over 'count'. First call increments 0 to 1, second call increments 1 to 2."
    },
    # Intermediate - 2 spot_the_error
    {
        "pattern": "spot_the_error", "difficulty": "intermediate", "skill": "React",
        "text": "Spot the dangerous bug causing an infinite re-render loop:\n\nuseEffect(() => {\n    fetchData().then(data => setData(data));\n});",
        "options": [
            "Missing dependency array causes the effect to run on every single render",
            "fetchData cannot return a promise inside useEffect",
            "setData cannot accept parameters",
            "useEffect must return a boolean"
        ],
        "correct": "Missing dependency array causes the effect to run on every single render",
        "explanation": "Without a dependency array, useEffect executes after every render. Updating state inside triggers an immediate re-render loop."
    },
    {
        "pattern": "spot_the_error", "difficulty": "intermediate", "skill": "TypeScript",
        "text": "Identify the TypeScript compile error:\n\ninterface User {\n    readonly id: number;\n    name: string;\n}\nconst u: User = { id: 1, name: \"A\" };\nu.id = 2;",
        "options": [
            "Cannot assign to 'id' because it is a read-only property",
            "User interface cannot define numbers",
            "Constant object fields cannot be declared with types",
            "name must be marked optional"
        ],
        "correct": "Cannot assign to 'id' because it is a read-only property",
        "explanation": "TypeScript flags attempts to write to 'readonly' properties with a compile error."
    },
    # Intermediate - 2 complete_the_code
    {
        "pattern": "complete_the_code", "difficulty": "intermediate", "skill": "React",
        "text": "Complete the Hook invocation to execute cleanup when the component unmounts:\n\nuseEffect(() => {\n    const timer = setInterval(tick, 1000);\n    return () => ______;\n}, []);",
        "options": ["clearInterval(timer)", "timer.stop()", "delete timer", "timer = null"],
        "correct": "clearInterval(timer)",
        "explanation": "Returning a cleanup function that calls clearInterval(timer) prevents memory leaks when the component unmounts."
    },
    {
        "pattern": "complete_the_code", "difficulty": "intermediate", "skill": "JavaScript",
        "text": "Complete the fetch request options to send a JSON POST request:\n\nfetch(\"/api/items\", {\n    method: \"POST\",\n    headers: { \"Content-Type\": \"______\" },\n    body: JSON.stringify(payload)\n});",
        "options": ["application/json", "text/json", "json/plain", "multipart/json"],
        "correct": "application/json",
        "explanation": "'application/json' is the standard MIME type for JSON payloads."
    },

    # Advanced - 3 concept_mcq
    {
        "pattern": "concept_mcq", "difficulty": "advanced", "skill": "Next.js",
        "text": "What is the primary architectural advantage of React Server Components (RSC) in Next.js?",
        "options": [
            "They execute exclusively on the server, keeping large dependencies out of the client JavaScript bundle",
            "They run offline without any web server",
            "They replace CSS with native server styles",
            "They allow client state to bypass React entirely"
        ],
        "correct": "They execute exclusively on the server, keeping large dependencies out of the client JavaScript bundle",
        "explanation": "RSCs render on the server and stream serialized UI structures to the client without sending component code to the browser."
    },
    {
        "pattern": "concept_mcq", "difficulty": "advanced", "skill": "JavaScript",
        "text": "In browser security, why can JavaScript code running in the DOM NOT read an 'HttpOnly' session cookie?",
        "options": [
            "HttpOnly cookies are restricted by the browser to HTTP request headers to mitigate Cross-Site Scripting (XSS) token theft",
            "HttpOnly cookies are encrypted using asymmetric RSA keys on the client",
            "HttpOnly cookies are discarded after page load",
            "JavaScript only has access to LocalStorage"
        ],
        "correct": "HttpOnly cookies are restricted by the browser to HTTP request headers to mitigate Cross-Site Scripting (XSS) token theft",
        "explanation": "HttpOnly flags instruct the browser to hide the cookie from document.cookie, neutralizing XSS credential exfiltration."
    },
    {
        "pattern": "concept_mcq", "difficulty": "advanced", "skill": "SQL",
        "text": "In PostgreSQL, what is the primary purpose of a database Connection Pool (e.g. PgBouncer)?",
        "options": [
            "Reusing existing established backend process connections to avoid high per-connection process fork and SSL overhead",
            "Automatically backing up tables to S3",
            "Encrypting tables at rest",
            "Converting SQL queries to GraphQL"
        ],
        "correct": "Reusing existing established backend process connections to avoid high per-connection process fork and SSL overhead",
        "explanation": "PostgreSQL allocates a dedicated OS process per connection; connection pooling reuses processes to maintain low latency under high concurrency."
    },
    # Advanced - 4 output_prediction
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "JavaScript",
        "text": "What is logged?\n\nconst obj = {\n    val: 42,\n    getVal: () => this.val\n};\nconsole.log(obj.getVal());",
        "options": ["undefined", "42", "TypeError", "null"],
        "correct": "undefined",
        "explanation": "Arrow functions do not bind their own 'this'. In non-browser/module scopes, 'this' refers to the surrounding lexical scope, where val is undefined."
    },
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "TypeScript",
        "text": "What is the inferred type of result in this conditional type snippet?\n\ntype IsString<T> = T extends string ? true : false;\ntype Result = IsString<42>;",
        "options": ["false", "true", "boolean", "never"],
        "correct": "false",
        "explanation": "42 does not extend type string, so the conditional type resolves to literal false."
    },
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "JavaScript",
        "text": "What is the output?\n\nlet a = { n: 1 };\nlet b = a;\na.x = a = { n: 2 };\nconsole.log(a.x);\nconsole.log(b.x);",
        "options": ["undefined\n{ n: 2 }", "{ n: 2 }\nundefined", "{ n: 2 }\n{ n: 2 }", "undefined\nundefined"],
        "correct": "undefined\n{ n: 2 }",
        "explanation": "Member access 'a.x' is resolved before assignment to the original object referenced by b. Then 'a' is reassigned to { n: 2 }, which has no 'x'."
    },
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "React",
        "text": "What will be printed to console on initial mount?\n\nuseEffect(() => {\n    console.log(\"A\");\n    return () => console.log(\"B\");\n}, []);",
        "options": ["A", "B", "A then B", "Nothing"],
        "correct": "A",
        "explanation": "On mount, the effect callback runs once ('A'). The cleanup function ('B') only runs on component unmount."
    },
    # Advanced - 1 spot_the_error
    {
        "pattern": "spot_the_error", "difficulty": "advanced", "skill": "React",
        "text": "Spot the race condition in this asynchronous state update:\n\nconst [count, setCount] = useState(0);\nconst incrementTwice = () => {\n    setCount(count + 1);\n    setCount(count + 1);\n};",
        "options": [
            "Both updates capture the same stale 'count' value; must use functional updater setCount(prev => prev + 1)",
            "setCount cannot be called twice in the same function",
            "useState does not support integers",
            "incrementTwice must be declared async"
        ],
        "correct": "Both updates capture the same stale 'count' value; must use functional updater setCount(prev => prev + 1)",
        "explanation": "React batches updates; both calls read the same snapshot of 'count'. Using the updater function ensures sequential evaluation."
    },
    # Advanced - 2 complete_the_code
    {
        "pattern": "complete_the_code", "difficulty": "advanced", "skill": "TypeScript",
        "text": "Complete the utility type to create a type with all properties of User set to optional:\n\ntype PartialUser = ______<User>;",
        "options": ["Partial", "Optional", "Nullable", "Draft"],
        "correct": "Partial",
        "explanation": "TypeScript's built-in Partial<T> utility transforms all fields of type T into optional properties."
    },
    {
        "pattern": "complete_the_code", "difficulty": "advanced", "skill": "React",
        "text": "Complete the Hook to memoize an expensive calculation until dependencies change:\n\nconst result = ______(() => computeExpensiveValue(a, b), [a, b]);",
        "options": ["useMemo", "useCallback", "useRef", "useEffect"],
        "correct": "useMemo",
        "explanation": "useMemo caches the result of a calculation between renders until its dependencies change."
    },
]


# -------------------------------------------------------------
# Domain 4: Data Analyst (30 Questions)
# -------------------------------------------------------------
DATA_ANALYST_QUESTIONS = [
    # Basic - 4 concept_mcq
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "Statistics",
        "text": "Which measure of central tendency is least sensitive to extreme outliers in a skewed dataset?",
        "options": ["Median", "Mean", "Standard Deviation", "Variance"],
        "correct": "Median",
        "explanation": "The median represents the 50th percentile rank and is unaffected by extreme outlier magnitudes."
    },
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "SQL",
        "text": "Which SQL aggregate function computes the total number of rows matching the query condition?",
        "options": ["COUNT()", "SUM()", "TOTAL()", "ROWS()"],
        "correct": "COUNT()",
        "explanation": "COUNT() tallies the number of rows matching the query criteria."
    },
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "Pandas",
        "text": "In Pandas, what is the two-dimensional tabular data structure with labeled axes called?",
        "options": ["DataFrame", "Series", "Panel", "Tensor"],
        "correct": "DataFrame",
        "explanation": "A pandas DataFrame is a 2D labeled data structure with columns of potentially different types."
    },
    {
        "pattern": "concept_mcq", "difficulty": "basic", "skill": "Excel/Spreadsheets",
        "text": "In spreadsheets, which function searches for a value in the first column of a range and returns a value in the same row from a specified column?",
        "options": ["VLOOKUP", "HLOOKUP", "CONCATENATE", "COUNTIF"],
        "correct": "VLOOKUP",
        "explanation": "VLOOKUP performs a vertical lookup across the leftmost column of a spreadsheet range."
    },
    # Basic - 3 output_prediction
    {
        "pattern": "output_prediction", "difficulty": "basic", "skill": "Pandas",
        "text": "What does this Pandas code output?\n\nimport pandas as pd\ns = pd.Series([10, 20, 30])\nprint(s.shape)",
        "options": ["(3,)", "(3, 1)", "3", "[3]"],
        "correct": "(3,)",
        "explanation": "A one-dimensional Pandas Series of length 3 has shape tuple (3,)."
    },
    {
        "pattern": "output_prediction", "difficulty": "basic", "skill": "NumPy",
        "text": "What is the result of multiplying this NumPy array?\n\nimport numpy as np\narr = np.array([1, 2, 3])\nprint(arr * 2)",
        "options": ["[2, 4, 6]", "[1, 2, 3, 1, 2, 3]", "[2, 2, 2]", "Error"],
        "correct": "[2, 4, 6]",
        "explanation": "NumPy performs vectorized element-wise multiplication on arrays."
    },
    {
        "pattern": "output_prediction", "difficulty": "basic", "skill": "SQL",
        "text": "What is the result of 'SELECT 10 / 4;' in standard SQL integer arithmetic?",
        "options": ["2", "2.5", "2.0", "Error"],
        "correct": "2",
        "explanation": "In standard relational databases (SQLite, Postgres default int arithmetic), dividing two integers truncates toward zero, yielding 2."
    },
    # Basic - 2 spot_the_error
    {
        "pattern": "spot_the_error", "difficulty": "basic", "skill": "Pandas",
        "text": "What error occurs when accessing an unquoted column name in a DataFrame?\n\ndf = pd.DataFrame({'sales': [100, 200]})\nprint(df[sales])",
        "options": [
            "NameError: name 'sales' is not defined",
            "KeyError: 'sales'",
            "IndexError: invalid column index",
            "AttributeError: DataFrame has no column sales"
        ],
        "correct": "NameError: name 'sales' is not defined",
        "explanation": "Without quotes, Python interprets 'sales' as an unassigned variable, raising a NameError."
    },
    {
        "pattern": "spot_the_error", "difficulty": "basic", "skill": "SQL",
        "text": "Spot the syntax error in this query:\n\nSELECT dept, AVG(salary) FROM employees WHERE AVG(salary) > 50000 GROUP BY dept;",
        "options": [
            "Aggregate function AVG() cannot appear in WHERE clause; must use HAVING",
            "GROUP BY must come before WHERE",
            "SELECT cannot combine column names with aggregate functions",
            "AVG() only works on integer columns"
        ],
        "correct": "Aggregate function AVG() cannot appear in WHERE clause; must use HAVING",
        "explanation": "WHERE filters before aggregation; aggregate conditions must be specified in the HAVING clause."
    },
    # Basic - 1 complete_the_code
    {
        "pattern": "complete_the_code", "difficulty": "basic", "skill": "Pandas",
        "text": "Complete the code to inspect the first 5 rows of a DataFrame:\n\ndf = pd.read_csv(\"sales.csv\")\nprint(df.______(5))",
        "options": ["head", "top", "first", "peek"],
        "correct": "head",
        "explanation": "df.head(N) displays the first N rows of a Pandas DataFrame."
    },

    # Intermediate - 3 concept_mcq
    {
        "pattern": "concept_mcq", "difficulty": "intermediate", "skill": "Data Visualization",
        "text": "Which chart type is best suited for visualizing the distribution and five-number summary (quartiles, median) of a continuous numerical variable?",
        "options": ["Box Plot", "Pie Chart", "Line Chart", "Donut Chart"],
        "correct": "Box Plot",
        "explanation": "A box-and-whisker plot displays median, quartiles, IQR, and outliers."
    },
    {
        "pattern": "concept_mcq", "difficulty": "intermediate", "skill": "Statistics",
        "text": "In hypothesis testing, what does a p-value less than alpha (e.g. p < 0.05) indicate?",
        "options": [
            "Reject the null hypothesis in favor of the alternative hypothesis",
            "Fail to reject the null hypothesis",
            "The sample size is insufficient",
            "The test statistic was calculated incorrectly"
        ],
        "correct": "Reject the null hypothesis in favor of the alternative hypothesis",
        "explanation": "When the p-value is less than the significance threshold alpha, the observed effect is statistically significant."
    },
    {
        "pattern": "concept_mcq", "difficulty": "intermediate", "skill": "SQL",
        "text": "What is the difference between an INNER JOIN and a LEFT JOIN in SQL?",
        "options": [
            "INNER JOIN returns only matching rows from both tables; LEFT JOIN returns all rows from the left table and matched rows from the right",
            "INNER JOIN works only on primary keys",
            "LEFT JOIN drops rows with NULL values",
            "INNER JOIN requires identical table schemas"
        ],
        "correct": "INNER JOIN returns only matching rows from both tables; LEFT JOIN returns all rows from the left table and matched rows from the right",
        "explanation": "A LEFT JOIN preserves every row from the left relation, filling missing right-side values with NULLs."
    },
    # Intermediate - 3 output_prediction
    {
        "pattern": "output_prediction", "difficulty": "intermediate", "skill": "Pandas",
        "text": "What is the output?\n\nimport pandas as pd\ndf = pd.DataFrame({'A': [1, None, 3]})\nprint(df['A'].dropna().count())",
        "options": ["2", "3", "1", "None"],
        "correct": "2",
        "explanation": "dropna() removes the null row, leaving [1, 3] with count 2."
    },
    {
        "pattern": "output_prediction", "difficulty": "intermediate", "skill": "NumPy",
        "text": "What does this 2D NumPy array slice output?\n\nimport numpy as np\nm = np.array([[10, 20], [30, 40]])\nprint(m[:, 1])",
        "options": ["[20, 40]", "[10, 20]", "[30, 40]", "20"],
        "correct": "[20, 40]",
        "explanation": "The slice '[:, 1]' selects all rows for column index 1, yielding [20, 40]."
    },
    {
        "pattern": "output_prediction", "difficulty": "intermediate", "skill": "Pandas",
        "text": "What is printed?\n\nimport pandas as pd\ndf = pd.DataFrame({'grp': ['a', 'a', 'b'], 'val': [10, 20, 30]})\nprint(df.groupby('grp')['val'].mean()['a'])",
        "options": ["15.0", "30.0", "20.0", "10.0"],
        "correct": "15.0",
        "explanation": "For group 'a', the values are 10 and 20. The mean is (10 + 20) / 2 = 15.0."
    },
    # Intermediate - 2 spot_the_error
    {
        "pattern": "spot_the_error", "difficulty": "intermediate", "skill": "Pandas",
        "text": "Spot the pandas indexing error:\n\ndf = pd.DataFrame({'x': [1, 2, 3]}, index=['a', 'b', 'c'])\nprint(df.iloc['a'])",
        "options": [
            "iloc requires integer-based indexing; must use loc for label-based indexing",
            "iloc does not work on DataFrames",
            "index labels cannot be strings",
            "print cannot output iloc results"
        ],
        "correct": "iloc requires integer-based indexing; must use loc for label-based indexing",
        "explanation": "df.iloc strictly accepts integer position indices; df.loc is used for label lookups."
    },
    {
        "pattern": "spot_the_error", "difficulty": "intermediate", "skill": "SQL",
        "text": "Identify the bug in this correlated subquery:\n\nSELECT name, salary FROM employees e WHERE salary > (SELECT AVG(salary) FROM employees WHERE dept = e.department GROUP BY dept);",
        "options": [
            "GROUP BY inside single-row scalar subquery causes runtime subquery returns more than 1 row error if multiple rows emerge",
            "WHERE dept = e.department is illegal",
            "Correlated subqueries cannot compute averages",
            "SELECT cannot reference outer table aliases"
        ],
        "correct": "GROUP BY inside single-row scalar subquery causes runtime subquery returns more than 1 row error if multiple rows emerge",
        "explanation": "Scalar subqueries must return exactly one value; adding GROUP BY risk returning multiple rows."
    },
    # Intermediate - 2 complete_the_code
    {
        "pattern": "complete_the_code", "difficulty": "intermediate", "skill": "Pandas",
        "text": "Complete the code to fill missing values in a DataFrame column with 0:\n\ndf['score'] = df['score'].______(0)",
        "options": ["fillna", "replace_na", "impute", "clean_na"],
        "correct": "fillna",
        "explanation": "fillna(value) fills NaN values in Pandas Series or DataFrames."
    },
    {
        "pattern": "complete_the_code", "difficulty": "intermediate", "skill": "SQL",
        "text": "Complete the SQL window function to rank employees by salary within each department:\n\nSELECT name, dept, RANK() OVER (______ dept ORDER BY salary DESC) as rk\nFROM employees;",
        "options": ["PARTITION BY", "GROUP BY", "ORDER BY", "SPLIT BY"],
        "correct": "PARTITION BY",
        "explanation": "PARTITION BY divides query result sets into windows over which window functions execute."
    },

    # Advanced - 3 concept_mcq
    {
        "pattern": "concept_mcq", "difficulty": "advanced", "skill": "Statistics",
        "text": "What is multicollinearity in a multiple linear regression model?",
        "options": [
            "High linear correlation between two or more independent predictor variables, inflating standard errors",
            "Non-linear relationship between predictors and response",
            "Heteroscedasticity of residuals",
            "Insufficient training sample observations"
        ],
        "correct": "High linear correlation between two or more independent predictor variables, inflating standard errors",
        "explanation": "Multicollinearity occurs when independent variables are highly collinear, distorting regression coefficient estimation."
    },
    {
        "pattern": "concept_mcq", "difficulty": "advanced", "skill": "Pandas",
        "text": "Why is df.apply() often significantly slower than vectorized Pandas/NumPy operations?",
        "options": [
            "apply() loops through rows in Python bytecode rather than utilizing pre-compiled C/Fortran SIMD vectorization",
            "apply() copies the entire dataset to disk",
            "apply() only operates on string data",
            "apply() launches subprocesses"
        ],
        "correct": "apply() loops through rows in Python bytecode rather than utilizing pre-compiled C/Fortran SIMD vectorization",
        "explanation": "Pandas vectorized operations run inside optimized low-level C routines, whereas apply() iterates in pure Python."
    },
    {
        "pattern": "concept_mcq", "difficulty": "advanced", "skill": "SQL",
        "text": "In analytical SQL, how does DENSE_RANK() differ from RANK() when encountering tied values?",
        "options": [
            "DENSE_RANK() leaves no gaps in the ranking sequence after ties, whereas RANK() skips subsequent rank numbers",
            "DENSE_RANK() only works on unique values",
            "RANK() does not support descending order",
            "DENSE_RANK() returns floating-point values"
        ],
        "correct": "DENSE_RANK() leaves no gaps in the ranking sequence after ties, whereas RANK() skips subsequent rank numbers",
        "explanation": "If two items tie for rank 1, RANK() gives the next item rank 3, while DENSE_RANK() gives it rank 2."
    },
    # Advanced - 4 output_prediction
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "Pandas",
        "text": "What is the result?\n\nimport pandas as pd\ndf1 = pd.DataFrame({'k': ['a', 'b'], 'v1': [1, 2]})\ndf2 = pd.DataFrame({'k': ['b', 'c'], 'v2': [3, 4]})\nmerged = pd.merge(df1, df2, on='k', how='inner')\nprint(len(merged))",
        "options": ["1", "2", "3", "4"],
        "correct": "1",
        "explanation": "Inner join on 'k' matches only 'b'. Length of merged DataFrame is 1."
    },
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "NumPy",
        "text": "What does NumPy broadcasting produce for this operation?\n\nimport numpy as np\na = np.array([1, 2, 3])\nb = np.array([[10], [20]])\nprint((a + b).shape)",
        "options": ["(2, 3)", "(3, 2)", "(2,)", "ValueError"],
        "correct": "(2, 3)",
        "explanation": "Shape (3,) expands to (1, 3). Combined with (2, 1), broadcasting aligns to output shape (2, 3)."
    },
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "Statistics",
        "text": "If a fair coin is tossed 3 times, what is the exact probability of obtaining at least 2 heads?",
        "options": ["0.50 (4/8)", "0.25 (2/8)", "0.375 (3/8)", "0.625 (5/8)"],
        "correct": "0.50 (4/8)",
        "explanation": "Sample space has 8 outcomes. Outcomes with &ge; 2 heads: HHT, HTH, THH, HHH (4 outcomes). 4/8 = 0.50."
    },
    {
        "pattern": "output_prediction", "difficulty": "advanced", "skill": "Pandas",
        "text": "What is the output?\n\nimport pandas as pd\ns = pd.Series([10, 20, 30], index=['a', 'b', 'c'])\nprint(s.loc['b':'c'].sum())",
        "options": ["50", "20", "30", "60"],
        "correct": "50",
        "explanation": "In Pandas .loc, label slices are inclusive of both start and end labels. 'b' (20) + 'c' (30) = 50."
    },
    # Advanced - 1 spot_the_error
    {
        "pattern": "spot_the_error", "difficulty": "advanced", "skill": "Statistics",
        "text": "Spot the common data leakage flaw in this data preprocessing pipeline:\n\nscaler = StandardScaler()\nX_scaled = scaler.fit_transform(X)\nX_train, X_test, y_train, y_test = train_test_split(X_scaled, y)",
        "options": [
            "Fitting the scaler on the entire dataset leaks distribution parameters (mean, variance) of the test set into training",
            "StandardScaler cannot take 2D arrays",
            "train_test_split must be run before importing StandardScaler",
            "Target y must also be scaled"
        ],
        "correct": "Fitting the scaler on the entire dataset leaks distribution parameters (mean, variance) of the test set into training",
        "explanation": "To prevent data leakage, scalers must be fit solely on X_train, then used to transform X_train and X_test."
    },
    # Advanced - 2 complete_the_code
    {
        "pattern": "complete_the_code", "difficulty": "advanced", "skill": "Pandas",
        "text": "Complete the pivot table command to calculate total sales by region and category:\n\npd.pivot_table(df, values='sales', index='region', columns='category', aggfunc='______')",
        "options": ["sum", "total", "aggregate", "add"],
        "correct": "sum",
        "explanation": "'sum' is the standard string alias for summation in Pandas pivot_table aggfunc."
    },
    {
        "pattern": "complete_the_code", "difficulty": "advanced", "skill": "SQL",
        "text": "Complete the Common Table Expression (CTE) declaration:\n\n______ high_sales AS (\n    SELECT * FROM orders WHERE total > 1000\n)\nSELECT customer_id, COUNT(*) FROM high_sales GROUP BY customer_id;",
        "options": ["WITH", "LET", "DEFINE", "DECLARE"],
        "correct": "WITH",
        "explanation": "Common Table Expressions begin with the 'WITH' keyword in standard SQL."
    },
]


def seed_domain_test_set(
    db: Session,
    domain_id: int,
    set_name: str,
    questions_data: list[dict],
) -> TestSet:
    """Creates questions and attaches them to a single draft test set for the domain."""
    domain = db.execute(select(Domain).where(Domain.id == domain_id)).scalar_one_or_none()
    if not domain:
        raise ValueError(f"Domain ID {domain_id} not found in database.")

    # Map skill names to skill_id
    skills = db.execute(select(Skill).where(Skill.domain_id == domain_id)).scalars().all()
    skill_map = {s.name.lower(): s.id for s in skills}
    default_skill_id = skills[0].id if skills else 1

    # Check if test set already exists
    existing_set = db.execute(
        select(TestSet).where(TestSet.domain_id == domain_id, TestSet.version == 1)
    ).scalar_one_or_none()

    if existing_set:
        print(f"Test set for domain {domain.name} already exists (ID: {existing_set.id}). Skipping.")
        return existing_set

    # Create TestSet
    test_set = TestSet(
        domain_id=domain_id,
        name=set_name,
        version=1,
        status="draft",
    )
    db.add(test_set)
    db.flush()

    for idx, q_data in enumerate(questions_data, start=1):
        skill_id = skill_map.get(q_data["skill"].lower(), default_skill_id)

        question = Question(
            domain_id=domain_id,
            skill_id=skill_id,
            pattern=q_data["pattern"],
            difficulty=q_data["difficulty"],
            question_text=q_data["text"],
            options=q_data["options"],
            correct_answer=q_data["correct"],
            explanation=q_data["explanation"],
            status="draft",
            reviewer_note="NEEDS HUMAN REVIEW",
        )
        db.add(question)
        db.flush()

        set_question = TestSetQuestion(
            test_set_id=test_set.id,
            question_id=question.id,
            position=idx,
        )
        db.add(set_question)

    db.commit()
    db.refresh(test_set)
    print(f"[+] Seeded {len(questions_data)} questions into TestSet '{set_name}' (ID: {test_set.id})")
    return test_set


def seed_all_test_sets(db: Session):
    print("Seeding OpportunityAI v2 Question Bank & Draft Test Sets...")

    seed_domain_test_set(
        db=db,
        domain_id=1,
        set_name="Java Developer Diagnostic Assessment (v1)",
        questions_data=JAVA_QUESTIONS,
    )
    seed_domain_test_set(
        db=db,
        domain_id=2,
        set_name="Python Developer Diagnostic Assessment (v1)",
        questions_data=PYTHON_QUESTIONS,
    )
    seed_domain_test_set(
        db=db,
        domain_id=3,
        set_name="Full Stack Web Developer Diagnostic Assessment (v1)",
        questions_data=FULLSTACK_QUESTIONS,
    )
    seed_domain_test_set(
        db=db,
        domain_id=4,
        set_name="Data Analyst Diagnostic Assessment (v1)",
        questions_data=DATA_ANALYST_QUESTIONS,
    )

    print("Seeding complete. 4 test sets created in draft status.")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        seed_all_test_sets(db)
    finally:
        db.close()
