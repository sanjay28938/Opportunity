"""Phase 2B Practical Tasks: Java Developer (Domain ID: 1, 14 Tasks across Days 1-14).

Target Runtime: Java 17+ LTS / Java 21 LTS.
Institutional Quality Standards:
- Zero solution leakage: starter_code contains class scaffolds, signatures and // TODO action points.
- Modality: Enterprise Java programming, modern switch expressions, OOP, and collections.
- Concrete verification criteria with explicit edge cases.
- Exactly 3 progressive hints per task (Conceptual, Strategy, Syntax/Clue).
- requires_concepts strictly mapped to active Phase 2A concept IDs for that day.
"""

JAVA_TASKS_DATA = [
    # Day 1 (day_id: 547): Java Ecosystem: JDK, JRE, JVM, Bytecode & First Program
    {
        "id": 550,
        "day_id": 547,
        "task_key": "d1_w1d1_task",
        "task_type": "write_code",
        "title": "JVM Architecture & System Environment Diagnostic Tool",
        "order_index": 1,
        "requires_concepts": ["d1_w1d1_c1", "d1_w1d1_c2", "d1_w1d1_c3"],
        "statement": """### Scenario
You are onboarding as a backend Java engineer at a distributed SaaS enterprise. Before microservices can safely bootstrap in containerized production environments, an initial diagnostic probe must inspect the Java Virtual Machine runtime parameters, verify that the environment meets Java 17+ specifications, and output normalized environment metadata.

### Learning Objective
Master the Java Virtual Machine (JVM) runtime model, understand how `javac` bytecode executes across platforms, extract execution telemetry via `System.getProperty()` and `Runtime.getRuntime()`, and format standardized environment diagnostic reports.

### Prerequisites
- JDK vs JRE vs JVM structural roles
- Standard anatomy of `public static void main(String[] args)`
- Retrieving system properties using `System.getProperty(key)`

### Requirements
Implement the `SystemDiagnostic` class with the following methods:
1. `public static String formatReport(String javaVersion, int cores, String osName)`: Returns a 3-line diagnostic string:
   - Line 1: `JAVA_VERSION=<javaVersion>`
   - Line 2: `AVAILABLE_CORES=<cores>`
   - Line 3: `OS_NAME=<osName>`
2. `public static String generateReport()`: Retrieves dynamic runtime properties via standard Java APIs and delegates to `formatReport`:
   - `System.getProperty("java.version")`
   - `Runtime.getRuntime().availableProcessors()`
   - `System.getProperty("os.name")`
3. In the `main` method, print the formatted baseline container specification `formatReport("17.0.0", 4, "Linux")` to standard output to ensure deterministic verification across heterogeneous evaluation platforms.

### Constraints & Edge Cases
- Do not hardcode values in `generateReport()`; extract them dynamically via standard APIs.
- System property keys to use: `"java.version"` and `"os.name"`.
- Ensure exact key formatting: uppercase keys followed by `=` with no extraneous whitespace around `=`.

### Deliverable
A complete Java class `SystemDiagnostic` that compiles under Java 17+ and prints the diagnostic report.""",
        "verification_criteria": "Verifies structured key-value diagnostic report formatting and baseline environment output ('17.0.0', 4 cores, 'Linux') alongside dynamic JVM property extraction methods.",
        "starter_code": """public class SystemDiagnostic {
    public static String formatReport(String javaVersion, int cores, String osName) {
        // TODO: Return 3-line formatted report string
        return null;
    }

    public static String generateReport() {
        // TODO: Extract java.version using System.getProperty
        // TODO: Extract available processors using Runtime.getRuntime().availableProcessors()
        // TODO: Extract os.name using System.getProperty
        // TODO: Delegate to formatReport
        return null;
    }

    public static void main(String[] args) {
        // TODO: Print formatReport("17.0.0", 4, "Linux") to stdout
    }
}
""",
        "reference_solution": """public class SystemDiagnostic {
    public static String formatReport(String javaVersion, int cores, String osName) {
        return "JAVA_VERSION=" + javaVersion + "\\n" +
               "AVAILABLE_CORES=" + cores + "\\n" +
               "OS_NAME=" + osName;
    }

    public static String generateReport() {
        return formatReport(
            System.getProperty("java.version"),
            Runtime.getRuntime().availableProcessors(),
            System.getProperty("os.name")
        );
    }

    public static void main(String[] args) {
        System.out.println(formatReport("17.0.0", 4, "Linux"));
    }
}
""",
        "expected_output": """JAVA_VERSION=17.0.0
AVAILABLE_CORES=4
OS_NAME=Linux""",
        "hints": [
            {"hint_level": 1, "content": "The JVM exposes platform information through the System class properties and the singleton Runtime object."},
            {"hint_level": 2, "content": "Use System.getProperty(\"java.version\") for runtime version and Runtime.getRuntime().availableProcessors() for CPU core capacity."},
            {"hint_level": 3, "content": "Concatenate the 3 lines with '\\n'. In main, invoke System.out.println(formatReport(\"17.0.0\", 4, \"Linux\"));."}
        ]
    },

    # Day 2 (day_id: 548): Data Types, Memory Layout (Stack vs Heap) & Operators
    {
        "id": 551,
        "day_id": 548,
        "task_key": "d1_w1d2_task",
        "task_type": "write_code",
        "title": "Primitive Telemetry Bitmasking & Floating-Point Epsilon Comparator",
        "order_index": 1,
        "requires_concepts": ["d1_w1d2_c1", "d1_w1d2_c2", "d1_w1d2_c3"],
        "statement": """### Scenario
In a real-time trading engine, price comparisons cannot rely on naive floating-point equality (`==`) due to IEEE 754 precision limits. Concurrently, network packet status flags are packed into a single 8-bit primitive (`byte`) to optimize memory footprint on the execution thread stack.

### Learning Objective
Understand Java primitive memory sizes, stack-allocated primitives versus heap objects, two's complement integer storage, bitwise operators, and safe epsilon comparisons for `double` values.

### Prerequisites
- Java primitive data types (byte: 8-bit signed, int: 32-bit signed, double: 64-bit IEEE 754)
- Bitwise operators: AND (`&`), OR (`|`), shift (`<<`, `>>`)
- Floating-point rounding error mitigation using `Math.abs(a - b) < EPSILON`

### Requirements
Implement the `TelemetryUtils` class:
1. `public static boolean isFlagActive(byte statusByte, int bitPosition)`:
   - Returns `true` if the bit at index `bitPosition` (0-indexed from least significant bit, range 0..7) is 1, else `false`.
2. `public static boolean comparePrices(double priceA, double priceB, double epsilon)`:
   - Returns `true` if the absolute difference between `priceA` and `priceB` is strictly less than `epsilon`.
3. In `main`, test:
   - `statusByte = 0b00100100` (value 36), check bit 2 (should be true) and bit 3 (should be false).
   - `comparePrices(0.1 + 0.2, 0.3, 1e-9)` (should be true).

### Constraints & Edge Cases
- `bitPosition` must be between 0 and 7 inclusive.
- `epsilon` must be positive.
- Do not use `BigDecimal` for this exercise; demonstrate primitive operator proficiency.

### Deliverable
A complete Java class `TelemetryUtils` demonstrating bitmask extraction and epsilon comparison.""",
        "verification_criteria": "Verifies correct bitwise masking for byte flag inspection and robust floating-point epsilon comparison without precision flaws.",
        "starter_code": """public class TelemetryUtils {
    public static boolean isFlagActive(byte statusByte, int bitPosition) {
        // TODO: Use bitwise AND with a shift mask (1 << bitPosition) to test the bit
        return false;
    }

    public static boolean comparePrices(double priceA, double priceB, double epsilon) {
        // TODO: Return true if Math.abs(priceA - priceB) is strictly less than epsilon
        return false;
    }

    public static void main(String[] args) {
        // TODO: Execute test assertions and print results
    }
}
""",
        "reference_solution": """public class TelemetryUtils {
    public static boolean isFlagActive(byte statusByte, int bitPosition) {
        int mask = 1 << bitPosition;
        return (statusByte & mask) != 0;
    }

    public static boolean comparePrices(double priceA, double priceB, double epsilon) {
        return Math.abs(priceA - priceB) < epsilon;
    }

    public static void main(String[] args) {
        byte status = 36; // 00100100
        System.out.println("Bit 2 active: " + isFlagActive(status, 2));
        System.out.println("Bit 3 active: " + isFlagActive(status, 3));
        boolean priceMatch = comparePrices(0.1 + 0.2, 0.3, 1e-9);
        System.out.println("Price match: " + priceMatch);
    }
}
""",
        "expected_output": """Bit 2 active: true
Bit 3 active: false
Price match: true""",
        "hints": [
            {"hint_level": 1, "content": "To inspect a bit at index N, create a mask with 1 shifted left by N positions (1 << N)."},
            {"hint_level": 2, "content": "Bitwise AND: (statusByte & mask) will equal 0 if the bit is clear, and non-zero if the bit is set."},
            {"hint_level": 3, "content": "For float comparison, compute Math.abs(priceA - priceB) and check whether it is strictly less than epsilon."}
        ]
    },

    # Day 3 (day_id: 549): Control Flow: Branching, Modern Switch Expressions & Iteration Loops
    {
        "id": 552,
        "day_id": 549,
        "task_key": "d1_w1d3_task",
        "task_type": "write_code",
        "title": "Modern Java 17+ Switch Expression Order Dispatcher & Fee Calculator",
        "order_index": 1,
        "requires_concepts": ["d1_w1d3_c1", "d1_w1d3_c2", "d1_w1d3_c3"],
        "statement": """### Scenario
An e-commerce order routing service processes transactions across different shipping tiers (`STANDARD`, `EXPRESS`, `PRIORITY`, `OVERNIGHT`). Legacy code uses error-prone fall-through `switch` statements with break keywords. You must refactor the fee calculation into a modern Java 17+ `switch` expression with arrow syntax and exhaustiveness handling.

### Learning Objective
Master modern Java switch expressions (Java 14+ / Java 17+ LTS), utilizing arrow syntax (`->`), avoiding fall-through bugs, using the `yield` keyword in multi-line blocks, and handling branch expressions cleanly.

### Prerequisites
- Modern switch expressions vs legacy switch statements
- Arrow syntax (`->`) and eliminating mandatory `break` statements
- The `yield` keyword for returning values from block cases

### Requirements
Implement the `OrderRouter` class:
1. Define an `enum ShippingTier { STANDARD, EXPRESS, PRIORITY, OVERNIGHT }`.
2. Implement `public static double calculateShippingFee(ShippingTier tier, double packageWeightKg)`:
   - Use a modern Java switch expression:
     - `STANDARD` -> Base fee: $5.00 + ($1.50 per kg over 2.0 kg).
     - `EXPRESS` -> Base fee: $12.00 + ($2.50 per kg over 1.0 kg).
     - `PRIORITY` -> Base fee: $25.00 flat rate.
     - `OVERNIGHT` -> Must execute a multi-line case using `yield`:
       - If `packageWeightKg > 10.0`, total fee is $50.00 + ($5.00 per kg over 10.0 kg).
       - Else, total fee is $50.00 flat rate.
3. In `main`, calculate and print fees for:
   - `STANDARD` package weighing 4.0 kg.
   - `OVERNIGHT` package weighing 12.0 kg.

### Constraints & Edge Cases
- Weight under threshold must not result in a discount (e.g. `Math.max(0, packageWeightKg - threshold)`).
- Must use Java 17+ modern switch expression syntax (`return switch (tier) { ... };`).

### Deliverable
A complete Java class `OrderRouter` demonstrating modern switch expression and `yield` usage.""",
        "verification_criteria": "Verifies idiomatic modern switch expression usage, arrow case labels, yield in block cases, and accurate weight-adjusted fee computations.",
        "starter_code": """public class OrderRouter {
    public enum ShippingTier {
        STANDARD, EXPRESS, PRIORITY, OVERNIGHT
    }

    public static double calculateShippingFee(ShippingTier tier, double packageWeightKg) {
        // TODO: Return result of modern switch expression with arrow syntax (->)
        // TODO: Use yield for the multi-line OVERNIGHT block
        return 0.0;
    }

    public static void main(String[] args) {
        // TODO: Print calculated fees for STANDARD 4.0kg and OVERNIGHT 12.0kg
    }
}
""",
        "reference_solution": """public class OrderRouter {
    public enum ShippingTier {
        STANDARD, EXPRESS, PRIORITY, OVERNIGHT
    }

    public static double calculateShippingFee(ShippingTier tier, double packageWeightKg) {
        return switch (tier) {
            case STANDARD -> 5.00 + Math.max(0.0, packageWeightKg - 2.0) * 1.50;
            case EXPRESS -> 12.00 + Math.max(0.0, packageWeightKg - 1.0) * 2.50;
            case PRIORITY -> 25.00;
            case OVERNIGHT -> {
                double excess = Math.max(0.0, packageWeightKg - 10.0);
                double total = 50.00 + (excess * 5.00);
                yield total;
            }
        };
    }

    public static void main(String[] args) {
        double standardFee = calculateShippingFee(ShippingTier.STANDARD, 4.0);
        double overnightFee = calculateShippingFee(ShippingTier.OVERNIGHT, 12.0);
        System.out.printf("STANDARD fee: $%.2f%n", standardFee);
        System.out.printf("OVERNIGHT fee: $%.2f%n", overnightFee);
    }
}
""",
        "expected_output": """STANDARD fee: $8.00
OVERNIGHT fee: $60.00""",
        "hints": [
            {"hint_level": 1, "content": "Modern switch expressions return a value directly and do not require break statements."},
            {"hint_level": 2, "content": "For single-line cases use 'case STANDARD -> expression;'. For multi-line cases, use braces '{ ... yield result; }'."},
            {"hint_level": 3, "content": "Use Math.max(0.0, packageWeightKg - threshold) to prevent negative surcharges on light parcels."}
        ]
    },

    # Day 4 (day_id: 550): Strings, String Constant Pool, Immutability & StringBuilder
    {
        "id": 553,
        "day_id": 550,
        "task_key": "d1_w1d4_task",
        "task_type": "write_code",
        "title": "High-Throughput Audit Log Formatter & String Constant Pool Inspector",
        "order_index": 1,
        "requires_concepts": ["d1_w1d4_c1", "d1_w1d4_c2", "d1_w1d4_c3"],
        "statement": """### Scenario
In a security auditing framework, thousands of compliance events are received every second. Naive string concatenation with `+` in loops degrades throughput by generating millions of ephemeral heap objects and thrashing the Garbage Collector. You must implement a high-performance formatter using `StringBuilder` and verify String Constant Pool interning behavior.

### Learning Objective
Understand String immutability, the role of the String Constant Pool, garbage collection implications of string concatenation in loops, and optimal `StringBuilder` pre-allocation.

### Prerequisites
- String literal pool interning vs `new String()` heap allocations
- String identity (`==`) vs value equality (`equals()`)
- `StringBuilder` buffer sizing and `.append()` mechanics

### Requirements
Implement the `AuditLogFormatter` class:
1. `public static String formatAuditRecords(String[] userIds, String action, int initialCapacity)`:
   - Use `StringBuilder` pre-sized to `initialCapacity`.
   - Format records as: `[AUDIT] user=<userId> | action=<action>\\n` for each user.
   - Return the concatenated string.
2. `public static boolean testStringPoolInterning(String literal, String dynamicallyBuilt)`:
   - Compare `literal == dynamicallyBuilt` (should be `false` before interning).
   - Intern the dynamically built string using `.intern()`.
   - Return `literal == dynamicallyBuilt.intern()` (should be `true`).
3. In `main`, format audit records for users `["USR_101", "USR_102"]` with action `"LOGIN"`, and verify that interning `"SUCCESS"` matches the literal.

### Constraints & Edge Cases
- Do not use string concatenation (`+`) inside any loop.
- Pre-size the `StringBuilder` to avoid internal array resizing.

### Deliverable
A complete Java class `AuditLogFormatter` with optimal string concatenation and pool verification.""",
        "verification_criteria": "Verifies StringBuilder usage without loop concatenation, proper pre-capacity sizing, and correct demonstration of String.intern().",
        "starter_code": """public class AuditLogFormatter {
    public static String formatAuditRecords(String[] userIds, String action, int initialCapacity) {
        // TODO: Initialize StringBuilder with initialCapacity
        // TODO: Iterate over userIds and append formatted log lines
        // TODO: Return the built string
        return null;
    }

    public static boolean testStringPoolInterning(String literal, String dynamicallyBuilt) {
        // TODO: Verify that literal == dynamicallyBuilt.intern() evaluates to true
        return false;
    }

    public static void main(String[] args) {
        // TODO: Run formatter and pool test
    }
}
""",
        "reference_solution": """public class AuditLogFormatter {
    public static String formatAuditRecords(String[] userIds, String action, int initialCapacity) {
        StringBuilder sb = new StringBuilder(initialCapacity);
        for (String userId : userIds) {
            sb.append("[AUDIT] user=").append(userId)
              .append(" | action=").append(action)
              .append("\\n");
        }
        return sb.toString();
    }

    public static boolean testStringPoolInterning(String literal, String dynamicallyBuilt) {
        return literal == dynamicallyBuilt.intern();
    }

    public static void main(String[] args) {
        String[] users = {"USR_101", "USR_102"};
        String logs = formatAuditRecords(users, "LOGIN", 256);
        System.out.print(logs);

        String dynamic = new StringBuilder("SUC").append("CESS").toString();
        System.out.println("Pool intern match: " + testStringPoolInterning("SUCCESS", dynamic));
    }
}
""",
        "expected_output": """[AUDIT] user=USR_101 | action=LOGIN
[AUDIT] user=USR_102 | action=LOGIN
Pool intern match: true""",
        "hints": [
            {"hint_level": 1, "content": "String immutability means every '+' inside a loop allocates a new String and copies previous characters."},
            {"hint_level": 2, "content": "StringBuilder with pre-allocated capacity modifies its internal char/byte buffer in place with amortized O(1) appends."},
            {"hint_level": 3, "content": "String.intern() retrieves the canonical reference from the JVM String Constant Pool. Thus 'literal == dynamic.intern()' evaluates to true."}
        ]
    },

    # Day 5 (day_id: 551): Array Fundamentals: 1D & 2D Contiguous Memory Allocation
    {
        "id": 554,
        "day_id": 551,
        "task_key": "d1_w1d5_task",
        "task_type": "write_code",
        "title": "Warehouse 2D Grid Memory Flattening & High-Speed Array Copy",
        "order_index": 1,
        "requires_concepts": ["d1_w1d5_c1", "d1_w1d5_c2", "d1_w1d5_c3"],
        "statement": """### Scenario
An automated fulfillment center organizes package storage shelves as a 2D matrix (aisles x slots). To serialize the grid state for an ultra-fast Redis cache write, the 2D matrix must be flattened into a contiguous 1D array using low-level JVM memory block copy (`System.arraycopy`) rather than manual nested iteration.

### Learning Objective
Understand Java array memory layout (arrays of references for 2D matrices vs contiguous 1D arrays), array bounds checking, and high-performance native memory copying using `System.arraycopy()`.

### Prerequisites
- 1D vs 2D arrays in Java (ragged array pointers on heap)
- `System.arraycopy(src, srcPos, dest, destPos, length)` native method parameters
- Calculating 1D flattened offsets: `index = row * cols + col`

### Requirements
Implement the `WarehouseGrid` class:
1. `public static int[] flattenGrid(int[][] grid)`:
   - Given a rectangular 2D array `grid` with `R` rows and `C` columns:
   - Allocate a 1D array `dest` of length `R * C`.
   - Use `System.arraycopy` in a single loop over rows to copy each row into `dest`.
   - Return `dest`.
2. `public static int findTotalStock(int[] flattened)`:
   - Calculate and return the sum of all elements in the flattened array.
3. In `main`:
   - Initialize a 2x3 grid: `{{10, 20, 30}, {40, 50, 60}}`.
   - Flatten it and print the elements using `Arrays.toString()`.
   - Print total stock.

### Constraints & Edge Cases
- If `grid` is empty or null, return an empty array `new int[0]`.
- Must use `System.arraycopy()` to transfer row chunks into the destination array.

### Deliverable
A complete Java class `WarehouseGrid` performing matrix flattening and stock summation.""",
        "verification_criteria": "Verifies correct 2D to 1D transformation using native System.arraycopy for each row chunk without manual element-by-element loops.",
        "starter_code": """import java.util.Arrays;

public class WarehouseGrid {
    public static int[] flattenGrid(int[][] grid) {
        // TODO: Handle null or 0-length grid edge cases
        // TODO: Allocate 1D array of size rows * cols
        // TODO: Loop over rows and copy each row using System.arraycopy
        return null;
    }

    public static int findTotalStock(int[] flattened) {
        // TODO: Sum all elements in flattened array
        return 0;
    }

    public static void main(String[] args) {
        // TODO: Test with {{10, 20, 30}, {40, 50, 60}}
    }
}
""",
        "reference_solution": """import java.util.Arrays;

public class WarehouseGrid {
    public static int[] flattenGrid(int[][] grid) {
        if (grid == null || grid.length == 0 || grid[0].length == 0) {
            return new int[0];
        }
        int rows = grid.length;
        int cols = grid[0].length;
        int[] result = new int[rows * cols];
        for (int r = 0; r < rows; r++) {
            System.arraycopy(grid[r], 0, result, r * cols, cols);
        }
        return result;
    }

    public static int findTotalStock(int[] flattened) {
        int sum = 0;
        for (int val : flattened) {
            sum += val;
        }
        return sum;
    }

    public static void main(String[] args) {
        int[][] grid = {
            {10, 20, 30},
            {40, 50, 60}
        };
        int[] flat = flattenGrid(grid);
        System.out.println("Flattened: " + Arrays.toString(flat));
        System.out.println("Total stock: " + findTotalStock(flat));
    }
}
""",
        "expected_output": """Flattened: [10, 20, 30, 40, 50, 60]
Total stock: 210""",
        "hints": [
            {"hint_level": 1, "content": "Java 2D arrays are arrays of array references. Each row is an independent contiguous memory block."},
            {"hint_level": 2, "content": "System.arraycopy(src, srcPos, dest, destPos, length) performs a C-level memory copy which is significantly faster than nested loops."},
            {"hint_level": 3, "content": "The destination position for row 'r' in the flattened array is 'r * cols'."}
        ]
    },

    # Day 6 (day_id: 552): Java Collections Framework I: ArrayList vs Arrays & Iterators
    {
        "id": 555,
        "day_id": 552,
        "task_key": "d1_w1d6_task",
        "task_type": "write_code",
        "title": "Defensive Financial Transaction Collector & Safe Iterator Filter",
        "order_index": 1,
        "requires_concepts": ["java_v2_w1d6_arraylist", "java_v2_w1d6_generics", "java_v2_w1d6_iterators"],
        "statement": """### Scenario
A payments ingestion pipeline processes incoming transaction amounts stored in an `ArrayList<Double>`. During risk scrubbing, fraudulent or zero-dollar test transactions must be purged. Modifying an `ArrayList` directly inside an enhanced for-loop throws `ConcurrentModificationException`. You must use a safe `Iterator` to filter records and return an unmodifiable defensive snapshot.

### Learning Objective
Understand `ArrayList` dynamic resizing mechanics, generic type parameters, fast-fail `ConcurrentModificationException`, safe element removal using `Iterator.remove()`, and returning defensive unmodifiable views.

### Prerequisites
- `ArrayList<E>` internal dynamic array capacity growth
- `Iterator<E>` interface methods (`hasNext()`, `next()`, `remove()`)
- `Collections.unmodifiableList()` defensive API exposure

### Requirements
Implement the `TransactionScrubber` class:
1. `public static List<Double> purgeInvalidTransactions(List<Double> transactions, double minThreshold)`:
   - Make a copy of `transactions` into a new `ArrayList<Double>` so the input list is not modified.
   - Use an `Iterator<Double>` to iterate through the list.
   - Remove any transaction where `amount <= minThreshold`.
   - Return the filtered list wrapped in `Collections.unmodifiableList()`.
2. In `main`:
   - Create a list with values: `[150.0, 0.0, 42.50, -10.0, 500.0]`.
   - Filter with `minThreshold = 0.0` (removes 0.0 and -10.0).
   - Print remaining transaction count and elements.

### Constraints & Edge Cases
- Do not use `transactions.remove()` inside a standard `for (Double d : transactions)` loop.
- The returned list must be unmodifiable.

### Deliverable
A complete Java class `TransactionScrubber` demonstrating safe iterator removal and defensive list wrapping.""",
        "verification_criteria": "Verifies safe element removal via Iterator without ConcurrentModificationException and defensive unmodifiable list return.",
        "starter_code": """import java.util.ArrayList;
import java.util.Collections;
import java.util.Iterator;
import java.util.List;

public class TransactionScrubber {
    public static List<Double> purgeInvalidTransactions(List<Double> transactions, double minThreshold) {
        // TODO: Create a new ArrayList copy of input
        // TODO: Obtain an Iterator<Double>
        // TODO: Remove elements with amount <= minThreshold using iterator.remove()
        // TODO: Return Collections.unmodifiableList()
        return null;
    }

    public static void main(String[] args) {
        // TODO: Test with [150.0, 0.0, 42.50, -10.0, 500.0] and minThreshold 0.0
    }
}
""",
        "reference_solution": """import java.util.ArrayList;
import java.util.Collections;
import java.util.Iterator;
import java.util.List;

public class TransactionScrubber {
    public static List<Double> purgeInvalidTransactions(List<Double> transactions, double minThreshold) {
        if (transactions == null) {
            return Collections.emptyList();
        }
        List<Double> clean = new ArrayList<>(transactions);
        Iterator<Double> it = clean.iterator();
        while (it.hasNext()) {
            Double amount = it.next();
            if (amount <= minThreshold) {
                it.remove();
            }
        }
        return Collections.unmodifiableList(clean);
    }

    public static void main(String[] args) {
        List<Double> raw = List.of(150.0, 0.0, 42.50, -10.0, 500.0);
        List<Double> valid = purgeInvalidTransactions(raw, 0.0);
        System.out.println("Valid count: " + valid.size());
        System.out.println("Transactions: " + valid);
    }
}
""",
        "expected_output": """Valid count: 3
Transactions: [150.0, 42.5, 500.0]""",
        "hints": [
            {"hint_level": 1, "content": "Removing items from a list while iterating via enhanced for-each modifies modCount and throws ConcurrentModificationException."},
            {"hint_level": 2, "content": "Calling it.remove() on an explicit Iterator safely removes the last element returned by it.next() and synchronizes internal cursor state."},
            {"hint_level": 3, "content": "Wrap the returned ArrayList with Collections.unmodifiableList(clean) to enforce defensive API boundaries."}
        ]
    },

    # Day 7 (day_id: 553): Week 1 Assessment & Project: CLI Transaction Ledger
    {
        "id": 556,
        "day_id": 553,
        "task_key": "d1_w1d7_task",
        "task_type": "mini_build",
        "title": "Week 1 Capstone Project: Enterprise CLI Transaction Ledger & Audit Engine",
        "order_index": 1,
        "requires_concepts": ["java_v2_w1d7_ledger_model", "java_v2_w1d7_ledger_engine", "java_v2_w1d7_cli_audit"],
        "statement": """### Scenario
As the Week 1 capstone project, you are tasked with building the core processing engine for a Command-Line Financial Ledger. The engine tracks double-entry bookkeeping credits and debits, enforces strict balance invariants, maintains a chronological audit trail, and generates formatted financial summaries.

### Learning Objective
Synthesize Week 1 concepts: Java primitive precision, modern control flow, StringBuilder performance, array/ArrayList collections, and CLI reporting into an enterprise ledger application.

### Prerequisites
- Double-entry balance calculation
- Formatted string outputs with `String.format()`
- `ArrayList` state management

### Requirements
Implement the `TransactionLedger` class:
1. Inner class `Transaction`:
   - Fields: `String id`, `String type` (`"CREDIT"` or `"DEBIT"`), `double amount`.
2. Core ledger methods:
   - `public void recordTransaction(String id, String type, double amount)`:
     - Validates that `amount > 0`.
     - Validates that `type` is either `"CREDIT"` or `"DEBIT"`.
     - For `"DEBIT"`, if `amount > currentBalance`, throw an `IllegalStateException("Insufficient balance")`.
     - Updates `currentBalance` (Credit increases balance; Debit decreases balance).
     - Records transaction into internal history.
   - `public double getCurrentBalance()`: Returns the current running balance.
   - `public String generateSummary()`: Returns a multi-line formatted audit report:
     ```
     --- LEDGER SUMMARY ---
     Total Transactions: <count>
     Current Balance: $<balance formatted to 2 decimal places>
     ----------------------
     ```
3. In `main`:
   - Initialize ledger.
   - Record Credit `"TXN-01"`, 1000.00.
   - Record Debit `"TXN-02"`, 250.50.
   - Print the summary.

### Constraints & Edge Cases
- All amounts must be formatted to 2 decimal places (`%.2f`).
- If an invalid type or negative amount is supplied, throw `IllegalArgumentException`.

### Deliverable
A complete, self-contained Java class `TransactionLedger` implementing the financial ledger.""",
        "verification_criteria": "Verifies correct transaction recording, debit overdraft prevention, running balance calculations, and formatted audit reporting.",
        "starter_code": """import java.util.ArrayList;
import java.util.List;

public class TransactionLedger {
    public static class Transaction {
        private final String id;
        private final String type;
        private final double amount;

        public Transaction(String id, String type, double amount) {
            this.id = id;
            this.type = type;
            this.amount = amount;
        }

        public String getId() { return id; }
        public String getType() { return type; }
        public double getAmount() { return amount; }
    }

    private double balance = 0.0;
    private final List<Transaction> history = new ArrayList<>();

    public void recordTransaction(String id, String type, double amount) {
        // TODO: Validate amount > 0 and type is CREDIT or DEBIT
        // TODO: If DEBIT and amount > balance, throw IllegalStateException
        // TODO: Update balance and add to history
    }

    public double getCurrentBalance() {
        return balance;
    }

    public String generateSummary() {
        // TODO: Generate and return formatted ledger summary string
        return null;
    }

    public static void main(String[] args) {
        // TODO: Test ledger with TXN-01 CREDIT 1000.00 and TXN-02 DEBIT 250.50
    }
}
""",
        "reference_solution": """import java.util.ArrayList;
import java.util.List;

public class TransactionLedger {
    public static class Transaction {
        private final String id;
        private final String type;
        private final double amount;

        public Transaction(String id, String type, double amount) {
            this.id = id;
            this.type = type;
            this.amount = amount;
        }

        public String getId() { return id; }
        public String getType() { return type; }
        public double getAmount() { return amount; }
    }

    private double balance = 0.0;
    private final List<Transaction> history = new ArrayList<>();

    public void recordTransaction(String id, String type, double amount) {
        if (amount <= 0) {
            throw new IllegalArgumentException("Amount must be positive");
        }
        if (!type.equals("CREDIT") && !type.equals("DEBIT")) {
            throw new IllegalArgumentException("Invalid transaction type: " + type);
        }
        if (type.equals("DEBIT") && amount > balance) {
            throw new IllegalStateException("Insufficient balance");
        }

        if (type.equals("CREDIT")) {
            balance += amount;
        } else {
            balance -= amount;
        }
        history.add(new Transaction(id, type, amount));
    }

    public double getCurrentBalance() {
        return balance;
    }

    public String generateSummary() {
        return String.format("--- LEDGER SUMMARY ---\\nTotal Transactions: %d\\nCurrent Balance: $%.2f\\n----------------------",
                history.size(), balance);
    }

    public static void main(String[] args) {
        TransactionLedger ledger = new TransactionLedger();
        ledger.recordTransaction("TXN-01", "CREDIT", 1000.00);
        ledger.recordTransaction("TXN-02", "DEBIT", 250.50);
        System.out.println(ledger.generateSummary());
    }
}
""",
        "expected_output": """--- LEDGER SUMMARY ---
Total Transactions: 2
Current Balance: $749.50
----------------------""",
        "hints": [
            {"hint_level": 1, "content": "Validate parameters first before mutating balance or history."},
            {"hint_level": 2, "content": "For DEBIT, verify amount <= balance before subtracting to prevent overdrafts."},
            {"hint_level": 3, "content": "Use String.format() with '%d' for count and '%.2f' for currency formatting."}
        ]
    },

    # Day 8 (day_id: 554): OOP Foundations: Classes, Objects, Fields, Constructors & this
    {
        "id": 557,
        "day_id": 554,
        "task_key": "d1_w2d1_task",
        "task_type": "write_code",
        "title": "Encapsulated BankAccount Domain Entity & Constructor Chaining",
        "order_index": 1,
        "requires_concepts": ["java_v2_w2d1_classes_objects", "java_v2_w2d1_constructors_this", "java_v2_w2d1_heap_references"],
        "statement": """### Scenario
In a core banking platform, customer accounts must strictly maintain data integrity. Uncontrolled direct access to fields creates race conditions and unauthorized balance manipulation. You are tasked with modeling a robust `BankAccount` entity with constructor chaining, explicit field encapsulation, and identity vs heap reference checks.

### Learning Objective
Master Java Object-Oriented Programming foundations: class definitions, heap object instantiation, constructor overloading via `this(...)`, private fields, accessor methods, and reference equality.

### Prerequisites
- Class fields vs local stack variables
- Constructor chaining using `this(...)` as the first statement
- Public getters and business mutation methods

### Requirements
Implement the `BankAccount` class:
1. Private fields: `accountNumber` (String), `accountHolder` (String), `balance` (double).
2. Constructors:
   - Primary: `public BankAccount(String accountNumber, String accountHolder, double initialBalance)`:
     - Validates `accountNumber` and `accountHolder` are not null/blank.
     - Validates `initialBalance >= 0.0`.
   - Overloaded: `public BankAccount(String accountNumber, String accountHolder)`:
     - Chains to the primary constructor with `initialBalance = 0.0` using `this(...)`.
3. Methods:
   - `deposit(double amount)`: Adds to balance if `amount > 0`.
   - `withdraw(double amount)`: Subtracts from balance if `amount > 0` and `amount <= balance`; returns `boolean` indicating success.
   - Getters for all fields.
4. In `main`:
   - Create account `"ACC-101"` for `"Alice"` with $500.00.
   - Deposit $200.00, withdraw $100.00.
   - Print final account balance.

### Constraints & Edge Cases
- Constructor chaining must be the very first statement in the overloaded constructor.
- Balance must never become negative.

### Deliverable
A complete Java class `BankAccount` demonstrating encapsulation and constructor chaining.""",
        "verification_criteria": "Verifies proper encapsulation, constructor chaining via this(...), boundary validations, and accurate deposit/withdraw operations.",
        "starter_code": """public class BankAccount {
    private final String accountNumber;
    private final String accountHolder;
    private double balance;

    public BankAccount(String accountNumber, String accountHolder, double initialBalance) {
        // TODO: Validate inputs and initialize fields
    }

    public BankAccount(String accountNumber, String accountHolder) {
        // TODO: Chain to primary constructor with initialBalance = 0.0 using this(...)
    }

    public void deposit(double amount) {
        // TODO: Validate positive amount and increase balance
    }

    public boolean withdraw(double amount) {
        // TODO: Validate positive amount <= balance, decrease balance, return true if successful
        return false;
    }

    public double getBalance() { return balance; }
    public String getAccountNumber() { return accountNumber; }
    public String getAccountHolder() { return accountHolder; }

    public static void main(String[] args) {
        // TODO: Instantiate and test BankAccount operations
    }
}
""",
        "reference_solution": """public class BankAccount {
    private final String accountNumber;
    private final String accountHolder;
    private double balance;

    public BankAccount(String accountNumber, String accountHolder, double initialBalance) {
        if (accountNumber == null || accountNumber.isBlank()) {
            throw new IllegalArgumentException("Account number cannot be empty");
        }
        if (accountHolder == null || accountHolder.isBlank()) {
            throw new IllegalArgumentException("Account holder cannot be empty");
        }
        if (initialBalance < 0) {
            throw new IllegalArgumentException("Initial balance cannot be negative");
        }
        this.accountNumber = accountNumber;
        this.accountHolder = accountHolder;
        this.balance = initialBalance;
    }

    public BankAccount(String accountNumber, String accountHolder) {
        this(accountNumber, accountHolder, 0.0);
    }

    public void deposit(double amount) {
        if (amount <= 0) {
            throw new IllegalArgumentException("Deposit amount must be positive");
        }
        this.balance += amount;
    }

    public boolean withdraw(double amount) {
        if (amount > 0 && amount <= this.balance) {
            this.balance -= amount;
            return true;
        }
        return false;
    }

    public double getBalance() { return balance; }
    public String getAccountNumber() { return accountNumber; }
    public String getAccountHolder() { return accountHolder; }

    public static void main(String[] args) {
        BankAccount acc = new BankAccount("ACC-101", "Alice", 500.00);
        acc.deposit(200.00);
        acc.withdraw(100.00);
        System.out.printf("Account %s (%s) Balance: $%.2f%n",
                acc.getAccountNumber(), acc.getAccountHolder(), acc.getBalance());
    }
}
""",
        "expected_output": """Account ACC-101 (Alice) Balance: $600.00""",
        "hints": [
            {"hint_level": 1, "content": "Constructor chaining allows one constructor to call another in the same class using this(arg1, arg2)."},
            {"hint_level": 2, "content": "The this(...) call must be the very first statement inside the constructor body."},
            {"hint_level": 3, "content": "Make fields private to protect against unauthorized direct mutation from outside the class."}
        ]
    },

    # Day 9 (day_id: 555): OOP Encapsulation, Access Modifiers & Java Packages
    {
        "id": 558,
        "day_id": 555,
        "task_key": "d1_w2d2_task",
        "task_type": "write_code",
        "title": "Defensive Copying & Encapsulated Immutable UserProfile Entity",
        "order_index": 1,
        "requires_concepts": ["java_v2_w2d2_access_modifiers", "java_v2_w2d2_getters_setters", "java_v2_w2d2_package_namespaces"],
        "statement": """### Scenario
In a secure authentication system, an unauthorized caller can compromise user profile state if a class returns direct references to internal mutable objects (like `java.util.Date` or `java.util.List`). You must implement an immutable `UserProfile` record utilizing defensive copying in both the constructor and the accessor methods.

### Learning Objective
Master encapsulation, access modifier scoping (`private`, package-private, `protected`, `public`), and defensive copying techniques to prevent reference leak vulnerabilities.

### Prerequisites
- Access modifiers and packaging boundaries
- Reference aliasing vulnerabilities
- Creating new container/date instances during input and retrieval

### Requirements
Implement the `UserProfile` class:
1. Private final fields:
   - `String username`
   - `List<String> roles`
2. Constructor `public UserProfile(String username, List<String> roles)`:
   - Defensively copies the incoming `roles` list into an internal `new ArrayList<>()`.
3. Methods:
   - `public String getUsername()`: Returns username.
   - `public List<String> getRoles()`: Returns a defensive copy (`new ArrayList<>(this.roles)`) or `Collections.unmodifiableList()`.
   - `public boolean hasRole(String role)`: Returns true if user has the role.
4. In `main`:
   - Create an external `roles` list with `["ADMIN", "EDITOR"]`.
   - Instantiate `UserProfile`.
   - Modify the external `roles` list by adding `"SUPERUSER"`.
   - Demonstrate that the `UserProfile` internal state remains uncompromised (does NOT have `"SUPERUSER"`).

### Constraints & Edge Cases
- If incoming `roles` is null, initialize with an empty list.
- Mutating the list returned by `getRoles()` must not alter the internal object state.

### Deliverable
A complete Java class `UserProfile` demonstrating reference shielding and defensive copying.""",
        "verification_criteria": "Verifies defensive copying on construction and access, ensuring caller mutations to external collections do not affect internal state.",
        "starter_code": """import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class UserProfile {
    private final String username;
    private final List<String> roles;

    public UserProfile(String username, List<String> roles) {
        // TODO: Defensively copy incoming roles to prevent reference leaking
        this.username = username;
        this.roles = null;
    }

    public String getUsername() { return username; }

    public List<String> getRoles() {
        // TODO: Return an unmodifiable or defensive copy of roles
        return null;
    }

    public boolean hasRole(String role) {
        // TODO: Check if role is present
        return false;
    }

    public static void main(String[] args) {
        // TODO: Verify that mutating external list does not alter UserProfile
    }
}
""",
        "reference_solution": """import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class UserProfile {
    private final String username;
    private final List<String> roles;

    public UserProfile(String username, List<String> roles) {
        this.username = username != null ? username : "";
        this.roles = roles != null ? new ArrayList<>(roles) : new ArrayList<>();
    }

    public String getUsername() {
        return username;
    }

    public List<String> getRoles() {
        return Collections.unmodifiableList(roles);
    }

    public boolean hasRole(String role) {
        return roles.contains(role);
    }

    public static void main(String[] args) {
        List<String> callerRoles = new ArrayList<>();
        callerRoles.add("ADMIN");
        callerRoles.add("EDITOR");

        UserProfile profile = new UserProfile("jdoe", callerRoles);
        callerRoles.add("SUPERUSER"); // External mutation attempt

        System.out.println("Profile has ADMIN: " + profile.hasRole("ADMIN"));
        System.out.println("Profile has SUPERUSER: " + profile.hasRole("SUPERUSER"));
        System.out.println("Role count: " + profile.getRoles().size());
    }
}
""",
        "expected_output": """Profile has ADMIN: true
Profile has SUPERUSER: false
Role count: 2""",
        "hints": [
            {"hint_level": 1, "content": "When a class stores a reference to a mutable object passed into its constructor, external code can modify internal state."},
            {"hint_level": 2, "content": "Defensive copy in constructor: this.roles = new ArrayList<>(roles); creates an independent copy on the heap."},
            {"hint_level": 3, "content": "Defensive access in getter: return Collections.unmodifiableList(this.roles); prevents callers from modifying the list."}
        ]
    },

    # Day 10 (day_id: 556): OOP Inheritance (extends, super) & Method Overriding
    {
        "id": 559,
        "day_id": 556,
        "task_key": "d1_w2d3_task",
        "task_type": "write_code",
        "title": "Hierarchical Payroll Model & Polymorphic Method Overriding",
        "order_index": 1,
        "requires_concepts": ["java_v2_w2d3_extends_super", "java_v2_w2d3_override_annotation", "java_v2_w2d3_polymorphic_dispatch"],
        "statement": """### Scenario
An enterprise Human Resources payroll system processes diverse worker categories. Full-time salaried employees receive a fixed base monthly salary, while commissioned sales representatives receive a base salary plus a commission percentage on gross sales. You must implement a polymorphic class hierarchy utilizing `extends`, `super`, and the `@Override` annotation.

### Learning Objective
Master class inheritance in Java (`extends`), invoking parent constructors and methods via `super`, enforcing method overriding contracts with `@Override`, and dynamic method dispatch.

### Prerequisites
- Inheritance hierarchies and `is-a` relationships
- Invoking superclass constructors with `super(...)`
- Runtime polymorphism and dynamic dispatch

### Requirements
Implement the payroll hierarchy:
1. Base class `Employee`:
   - Fields: `String id`, `String name`, `double baseSalary`.
   - Constructor: initializes all three fields.
   - Method: `public double calculateMonthlyPay()` -> returns `baseSalary`.
2. Subclass `CommissionEmployee extends Employee`:
   - Additional fields: `double grossSales`, `double commissionRate` (e.g. 0.05 for 5%).
   - Constructor: passes `id`, `name`, `baseSalary` to `super(...)`, initializes sales and rate.
   - Method `@Override public double calculateMonthlyPay()`: returns `baseSalary + (grossSales * commissionRate)`.
3. In `main`:
   - Create an array of `Employee` containing:
     - Standard salaried employee: `"EMP-01"`, `"Bob"`, $5000.00.
     - Commission employee: `"EMP-02"`, `"Carol"`, $3000.00 base, $40,000.00 sales, 0.10 commission rate.
   - Iterate through the array polymorphically and print each employee's total pay.

### Constraints & Edge Cases
- Subclass constructor must invoke `super(...)` on the first line.
- Use `@Override` annotation on overridden methods.

### Deliverable
A complete Java program with `Employee` and `CommissionEmployee` demonstrating polymorphic dispatch.""",
        "verification_criteria": "Verifies inheritance with super() constructor invocation, @Override method overriding, and dynamic polymorphic dispatch over array.",
        "starter_code": """public class Employee {
    protected final String id;
    protected final String name;
    protected final double baseSalary;

    public Employee(String id, String name, double baseSalary) {
        this.id = id;
        this.name = name;
        this.baseSalary = baseSalary;
    }

    public double calculateMonthlyPay() {
        return baseSalary;
    }

    public String getName() { return name; }
}

class CommissionEmployee extends Employee {
    private final double grossSales;
    private final double commissionRate;

    // TODO: Implement constructor calling super(...)
    // TODO: Override calculateMonthlyPay() with @Override annotation
}
""",
        "reference_solution": """public class Employee {
    protected final String id;
    protected final String name;
    protected final double baseSalary;

    public Employee(String id, String name, double baseSalary) {
        this.id = id;
        this.name = name;
        this.baseSalary = baseSalary;
    }

    public double calculateMonthlyPay() {
        return baseSalary;
    }

    public String getName() { return name; }

    public static void main(String[] args) {
        Employee[] staff = {
            new Employee("EMP-01", "Bob", 5000.00),
            new CommissionEmployee("EMP-02", "Carol", 3000.00, 40000.00, 0.10)
        };

        for (Employee emp : staff) {
            System.out.printf("%s Monthly Pay: $%.2f%n", emp.getName(), emp.calculateMonthlyPay());
        }
    }
}

class CommissionEmployee extends Employee {
    private final double grossSales;
    private final double commissionRate;

    public CommissionEmployee(String id, String name, double baseSalary, double grossSales, double commissionRate) {
        super(id, name, baseSalary);
        this.grossSales = grossSales;
        this.commissionRate = commissionRate;
    }

    @Override
    public double calculateMonthlyPay() {
        return super.calculateMonthlyPay() + (grossSales * commissionRate);
    }
}
""",
        "expected_output": """Bob Monthly Pay: $5000.00
Carol Monthly Pay: $7000.00""",
        "hints": [
            {"hint_level": 1, "content": "A subclass inherits non-private fields and methods from its superclass via the 'extends' keyword."},
            {"hint_level": 2, "content": "The subclass constructor must call super(id, name, baseSalary) as its first statement."},
            {"hint_level": 3, "content": "In calculateMonthlyPay(), compute super.calculateMonthlyPay() + (grossSales * commissionRate)."}
        ]
    },

    # Day 11 (day_id: 557): Polymorphism, Abstraction & Interfaces (implements)
    {
        "id": 560,
        "day_id": 557,
        "task_key": "d1_w2d4_task",
        "task_type": "write_code",
        "title": "Pluggable Payment Gateway Abstraction & Interface Contract",
        "order_index": 1,
        "requires_concepts": ["java_v2_w2d4_abstract_classes", "java_v2_w2d4_interfaces_contracts", "java_v2_w2d4_multiple_interfaces"],
        "statement": """### Scenario
A multi-tenant checkout system must support arbitrary third-party payment providers (Stripe, PayPal, Crypto Gateway) without coupling order processing logic to vendor-specific SDK implementations. You are tasked with designing a decoupled payment processing abstraction using Java interfaces and contract enforcement.

### Learning Objective
Design clean software contracts with Java interfaces, implement interface methods with `implements`, write against abstractions rather than concrete implementations, and leverage polymorphism.

### Prerequisites
- Interface syntax and method signatures
- Interface implementation via `implements`
- Polymorphic assignment (`PaymentProcessor processor = new StripeProcessor()`)

### Requirements
Implement the payment abstraction:
1. Define interface `PaymentProcessor`:
   - `boolean processPayment(double amount)`: Processes payment.
   - `String getGatewayName()`: Returns the name of the gateway.
2. Implement `StripeProcessor implements PaymentProcessor`:
   - Deducts a 2.9% + $0.30 processing fee internally.
   - Returns `true` if `amount >= 1.00`.
   - `getGatewayName()` returns `"Stripe"`.
3. Implement `PayPalProcessor implements PaymentProcessor`:
   - Deducts a 3.5% fee internally.
   - Returns `true` if `amount >= 0.50`.
   - `getGatewayName()` returns `"PayPal"`.
4. In `main`:
   - Create a method `public static void executeCheckout(PaymentProcessor processor, double amount)` that prints:
     `[<GatewayName>] Processing $<amount>: SUCCESS` (or `FAILED`).
   - Test `executeCheckout` with both `StripeProcessor` and `PayPalProcessor` for an order of $100.00.

### Constraints & Edge Cases
- The checkout method must accept the interface `PaymentProcessor`, never the concrete class.
- Interface methods are implicitly `public` and `abstract`.

### Deliverable
A complete Java program demonstrating interface abstraction and pluggable processors.""",
        "verification_criteria": "Verifies interface definition, multiple concrete implementations, and loose coupling via polymorphic executeCheckout method.",
        "starter_code": """interface PaymentProcessor {
    // TODO: Define processPayment(double amount) and getGatewayName()
}

class StripeProcessor implements PaymentProcessor {
    // TODO: Implement PaymentProcessor methods for Stripe
}

class PayPalProcessor implements PaymentProcessor {
    // TODO: Implement PaymentProcessor methods for PayPal
}

public class CheckoutService {
    public static void executeCheckout(PaymentProcessor processor, double amount) {
        // TODO: Execute payment polymorphically and print result
    }

    public static void main(String[] args) {
        // TODO: Test checkout with Stripe and PayPal for $100.00
    }
}
""",
        "reference_solution": """interface PaymentProcessor {
    boolean processPayment(double amount);
    String getGatewayName();
}

class StripeProcessor implements PaymentProcessor {
    @Override
    public boolean processPayment(double amount) {
        return amount >= 1.00;
    }

    @Override
    public String getGatewayName() {
        return "Stripe";
    }
}

class PayPalProcessor implements PaymentProcessor {
    @Override
    public boolean processPayment(double amount) {
        return amount >= 0.50;
    }

    @Override
    public String getGatewayName() {
        return "PayPal";
    }
}

public class CheckoutService {
    public static void executeCheckout(PaymentProcessor processor, double amount) {
        boolean success = processor.processPayment(amount);
        String status = success ? "SUCCESS" : "FAILED";
        System.out.printf("[%s] Processing $%.2f: %s%n", processor.getGatewayName(), amount, status);
    }

    public static void main(String[] args) {
        PaymentProcessor stripe = new StripeProcessor();
        PaymentProcessor paypal = new PayPalProcessor();

        executeCheckout(stripe, 100.00);
        executeCheckout(paypal, 100.00);
    }
}
""",
        "expected_output": """[Stripe] Processing $100.00: SUCCESS
[PayPal] Processing $100.00: SUCCESS""",
        "hints": [
            {"hint_level": 1, "content": "Interfaces declare contracts that concrete classes fulfill via the 'implements' keyword."},
            {"hint_level": 2, "content": "Coding to an interface means methods take the interface type as a parameter rather than the implementing class."},
            {"hint_level": 3, "content": "Implement both processPayment and getGatewayName in each class with @Override."}
        ]
    },

    # Day 12 (day_id: 558): Java Collections Framework II: HashMap & HashSet
    {
        "id": 561,
        "day_id": 558,
        "task_key": "d1_w2d5_task",
        "task_type": "write_code",
        "title": "High-Frequency Order Deduplicator & Hash Invariant Contracts",
        "order_index": 1,
        "requires_concepts": ["java_v2_w2d5_hashmap_internals", "java_v2_w2d5_hashcode_equals", "java_v2_w2d5_hashset_dedup"],
        "statement": """### Scenario
In a distributed trade ingestion pipeline, duplicate order payloads arrive due to network retries. To eliminate duplicates in constant time O(1), orders must be tracked in a `HashSet`. If a class does not strictly uphold the `equals` and `hashCode` contract, duplicate keys will produce hash collisions and fail to deduplicate, causing double-execution of trades.

### Learning Objective
Master `HashMap` and `HashSet` internal bucket hashing mechanics, understand bucket collision chaining, and implement the formal Java contract between `equals()` and `hashCode()`.

### Prerequisites
- If `a.equals(b)` is true, `a.hashCode() == b.hashCode()` must be true.
- `HashSet` utilizes an internal `HashMap` where elements are keys.
- Using `Objects.hash()` and `Objects.equals()`.

### Requirements
Implement the `TradeOrder` class:
1. Fields: `String orderId`, `String symbol`, `int quantity`.
2. Implement constructor initializing all 3 fields.
3. Correctly implement `@Override public boolean equals(Object o)`:
   - Check reference identity (`this == o`).
   - Check null and class type (`o == null || getClass() != o.getClass()`).
   - Compare all three fields.
4. Correctly implement `@Override public int hashCode()`:
   - Use `java.util.Objects.hash(orderId, symbol, quantity)`.
5. In `main`:
   - Create three orders:
     - `order1`: `"ORD-1"`, `"AAPL"`, 100.
     - `order2`: `"ORD-1"`, `"AAPL"`, 100 (duplicate values, distinct heap object).
     - `order3`: `"ORD-2"`, `"GOOGL"`, 50.
   - Add all 3 to a `HashSet<TradeOrder>`.
   - Print the `HashSet` size (must be 2, demonstrating successful deduplication).

### Constraints & Edge Cases
- Overriding `equals` without `hashCode` violates the Java Collections contract.
- Must handle null comparisons safely.

### Deliverable
A complete Java class `TradeOrder` demonstrating correct equals and hashCode implementation with HashSet deduplication.""",
        "verification_criteria": "Verifies correct equals/hashCode contract implementation enabling proper HashSet deduplication of distinct heap instances.",
        "starter_code": """import java.util.HashSet;
import java.util.Objects;
import java.util.Set;

public class TradeOrder {
    private final String orderId;
    private final String symbol;
    private final int quantity;

    public TradeOrder(String orderId, String symbol, int quantity) {
        this.orderId = orderId;
        this.symbol = symbol;
        this.quantity = quantity;
    }

    // TODO: Implement equals(Object o) fulfilling the contract
    // TODO: Implement hashCode() consistent with equals

    public static void main(String[] args) {
        // TODO: Test HashSet deduplication with identical and distinct orders
    }
}
""",
        "reference_solution": """import java.util.HashSet;
import java.util.Objects;
import java.util.Set;

public class TradeOrder {
    private final String orderId;
    private final String symbol;
    private final int quantity;

    public TradeOrder(String orderId, String symbol, int quantity) {
        this.orderId = orderId;
        this.symbol = symbol;
        this.quantity = quantity;
    }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        TradeOrder that = (TradeOrder) o;
        return quantity == that.quantity &&
               Objects.equals(orderId, that.orderId) &&
               Objects.equals(symbol, that.symbol);
    }

    @Override
    public int hashCode() {
        return Objects.hash(orderId, symbol, quantity);
    }

    public static void main(String[] args) {
        Set<TradeOrder> orderSet = new HashSet<>();
        TradeOrder o1 = new TradeOrder("ORD-1", "AAPL", 100);
        TradeOrder o2 = new TradeOrder("ORD-1", "AAPL", 100);
        TradeOrder o3 = new TradeOrder("ORD-2", "GOOGL", 50);

        orderSet.add(o1);
        orderSet.add(o2);
        orderSet.add(o3);

        System.out.println("Distinct order count: " + orderSet.size());
    }
}
""",
        "expected_output": """Distinct order count: 2""",
        "hints": [
            {"hint_level": 1, "content": "HashSet uses hashCode() to determine bucket location, and equals() to confirm identity within that bucket."},
            {"hint_level": 2, "content": "If you override equals(), you MUST override hashCode(), otherwise two equal objects will land in different buckets and not deduplicate."},
            {"hint_level": 3, "content": "Use java.util.Objects.hash(orderId, symbol, quantity) for a clean, collision-resistant hash code computation."}
        ]
    },

    # Day 13 (day_id: 559): Robust Systems: Exception Handling (try, catch, finally, Custom Exceptions)
    {
        "id": 562,
        "day_id": 559,
        "task_key": "d1_w2d6_task",
        "task_type": "write_code",
        "title": "Resilient Payment Exception Hierarchy & Guaranteed Resource Cleanup",
        "order_index": 1,
        "requires_concepts": ["java_v2_w2d6_checked_unchecked", "java_v2_w2d6_try_catch_finally", "java_v2_w2d6_custom_exceptions"],
        "statement": """### Scenario
In an enterprise payment clearinghouse, processing failures must distinguish between recoverable business conditions (such as insufficient funds, modeled as a checked exception) and unrecoverable programmatic faults (such as malformed account tokens, modeled as an unchecked exception). Furthermore, database transaction locks must be guaranteed released in a `finally` block even when exceptions occur.

### Learning Objective
Understand Java exception architecture: `Throwable`, checked exceptions (`Exception`) vs unchecked runtime exceptions (`RuntimeException`), writing custom exception hierarchies, and guaranteed cleanup with `try-catch-finally`.

### Prerequisites
- Checked vs unchecked exception compiler rules
- Defining custom exceptions with error messages and status codes
- Execution semantics of `finally` blocks

### Requirements
Implement the exception architecture:
1. Custom checked exception: `class InsufficientFundsException extends Exception`
   - Constructor accepting `(String message, double deficit)`.
   - Getter `getDeficit()`.
2. Custom unchecked exception: `class InvalidAccountException extends RuntimeException`
   - Constructor accepting `(String message)`.
3. In `PaymentService`:
   - `public static void executeTransfer(String account, double balance, double amount) throws InsufficientFundsException`:
     - If `account == null || account.isBlank()`, throw `new InvalidAccountException("Invalid account format")`.
     - If `amount > balance`, throw `new InsufficientFundsException("Insufficient balance", amount - balance)`.
     - Print: `"Transfer executed successfully: $" + amount`.
4. In `main`:
   - Simulate a transfer attempt with `account = "ACC-99"`, `balance = 50.0`, `amount = 120.0`.
   - Catch `InsufficientFundsException`, print: `"[RECOVERABLE] Deficit: $" + e.getDeficit()`.
   - Include a `finally` block printing: `"[CLEANUP] Lock released."`.

### Constraints & Edge Cases
- The `finally` block must execute regardless of whether an exception was thrown or caught.
- Method signature must declare `throws InsufficientFundsException`.

### Deliverable
A complete Java program demonstrating custom checked/unchecked exceptions and guaranteed cleanup.""",
        "verification_criteria": "Verifies custom checked/unchecked exception hierarchy, correct method throws declarations, and guaranteed execution of the finally block.",
        "starter_code": """class InsufficientFundsException extends Exception {
    // TODO: Implement custom checked exception with deficit field
}

class InvalidAccountException extends RuntimeException {
    // TODO: Implement custom unchecked exception
}

public class PaymentService {
    public static void executeTransfer(String account, double balance, double amount) throws InsufficientFundsException {
        // TODO: Validate account and balance invariants, throw appropriate exceptions
    }

    public static void main(String[] args) {
        // TODO: Call executeTransfer within try-catch-finally block
    }
}
""",
        "reference_solution": """class InsufficientFundsException extends Exception {
    private final double deficit;

    public InsufficientFundsException(String message, double deficit) {
        super(message);
        this.deficit = deficit;
    }

    public double getDeficit() {
        return deficit;
    }
}

class InvalidAccountException extends RuntimeException {
    public InvalidAccountException(String message) {
        super(message);
    }
}

public class PaymentService {
    public static void executeTransfer(String account, double balance, double amount) throws InsufficientFundsException {
        if (account == null || account.isBlank()) {
            throw new InvalidAccountException("Invalid account format");
        }
        if (amount > balance) {
            throw new InsufficientFundsException("Insufficient balance", amount - balance);
        }
        System.out.printf("Transfer executed successfully: $%.2f%n", amount);
    }

    public static void main(String[] args) {
        try {
            executeTransfer("ACC-99", 50.00, 120.00);
        } catch (InsufficientFundsException e) {
            System.out.printf("[RECOVERABLE] Deficit: $%.2f%n", e.getDeficit());
        } finally {
            System.out.println("[CLEANUP] Lock released.");
        }
    }
}
""",
        "expected_output": """[RECOVERABLE] Deficit: $70.00
[CLEANUP] Lock released.""",
        "hints": [
            {"hint_level": 1, "content": "Checked exceptions extend Exception and must either be caught or declared in the method signature with 'throws'."},
            {"hint_level": 2, "content": "Unchecked exceptions extend RuntimeException and do not require explicit compiler declarations."},
            {"hint_level": 3, "content": "The finally block always runs whether an exception was thrown, caught, or uncaught, ensuring critical resource release."}
        ]
    },

    # Day 14 (day_id: 560): Week 2 Assessment & Project: OOP Banking & Payment Processing System
    {
        "id": 563,
        "day_id": 560,
        "task_key": "d1_w2d7_task",
        "task_type": "mini_build",
        "title": "Week 2 Capstone Project: Enterprise Polymorphic Banking Core Engine",
        "order_index": 1,
        "requires_concepts": ["java_v2_w2d7_bank_domain_models", "java_v2_w2d7_polymorphic_accounts", "java_v2_w2d7_capstone_payment_engine"],
        "statement": """### Scenario
As the Week 2 Capstone Project, you will design the core transaction processor for a multi-tier banking platform. The platform supports standard checking accounts (no overdraft allowance) and premium corporate accounts (with credit overdraft facilities). You must implement an extensible polymorphic architecture that executes transfers between accounts, enforces domain invariants, and maintains an immutable transaction audit log.

### Learning Objective
Integrate all Phase 2A Java foundational concepts: OOP abstraction, encapsulation, inheritance, polymorphism, custom exception handling, and collection management into an enterprise banking subsystem.

### Prerequisites
- Abstract classes and method overriding
- Interface polymorphism
- Exception handling and transactional consistency

### Requirements
Implement the banking subsystem:
1. Abstract base class `Account`:
   - Fields: `protected String id`, `protected double balance`.
   - Method: `public abstract boolean withdraw(double amount)`.
   - Method: `public void deposit(double amount)`: increases balance if `amount > 0`.
   - Getters for `id` and `balance`.
2. Concrete subclass `CheckingAccount extends Account`:
   - `withdraw(amount)`: succeeds if `balance >= amount`, deducting from balance; otherwise returns `false`.
3. Concrete subclass `PremiumAccount extends Account`:
   - Field: `double overdraftLimit`.
   - `withdraw(amount)`: succeeds if `(balance + overdraftLimit) >= amount`, deducting from balance; otherwise returns `false`.
4. Engine class `BankEngine`:
   - `public static boolean transfer(Account source, Account destination, double amount)`:
     - Validates `amount > 0`.
     - Attempts withdrawal from `source`.
     - If withdrawal succeeds, deposits into `destination` and returns `true`.
     - If withdrawal fails, returns `false`.
5. In `main`:
   - Create `CheckingAccount` `"CHK-1"` with $100.00.
   - Create `PremiumAccount` `"PREM-2"` with $50.00 and $200.00 overdraft limit.
   - Execute transfer: $150.00 from `PREM-2` to `CHK-1` (succeeds via overdraft).
   - Print final balances of both accounts.

### Constraints & Edge Cases
- Balances must be formatted to 2 decimal places.
- A failed transfer must not deposit any money into the destination.

### Deliverable
A complete Java program implementing `Account`, `CheckingAccount`, `PremiumAccount`, and `BankEngine`.""",
        "verification_criteria": "Verifies complete polymorphic account hierarchy, overdraft limit handling in PremiumAccount, and atomic transfer execution.",
        "starter_code": """abstract class Account {
    protected final String id;
    protected double balance;

    public Account(String id, double balance) {
        this.id = id;
        this.balance = balance;
    }

    public abstract boolean withdraw(double amount);
    public void deposit(double amount) {
        if (amount > 0) this.balance += amount;
    }
    public double getBalance() { return balance; }
    public String getId() { return id; }
}

class CheckingAccount extends Account {
    public CheckingAccount(String id, double balance) {
        super(id, balance);
    }

    // TODO: Implement withdraw without overdraft
    @Override
    public boolean withdraw(double amount) {
        return false;
    }
}

class PremiumAccount extends Account {
    private final double overdraftLimit;

    public PremiumAccount(String id, double balance, double overdraftLimit) {
        super(id, balance);
        this.overdraftLimit = overdraftLimit;
    }

    // TODO: Implement withdraw allowing (balance + overdraftLimit) >= amount
    @Override
    public boolean withdraw(double amount) {
        return false;
    }
}

public class BankEngine {
    public static boolean transfer(Account source, Account destination, double amount) {
        // TODO: Withdraw from source; if success, deposit into destination and return true
        return false;
    }

    public static void main(String[] args) {
        // TODO: Test transfer of $150.00 from PREM-2 to CHK-1
    }
}
""",
        "reference_solution": """abstract class Account {
    protected final String id;
    protected double balance;

    public Account(String id, double balance) {
        this.id = id;
        this.balance = balance;
    }

    public abstract boolean withdraw(double amount);

    public void deposit(double amount) {
        if (amount > 0) {
            this.balance += amount;
        }
    }

    public double getBalance() { return balance; }
    public String getId() { return id; }
}

class CheckingAccount extends Account {
    public CheckingAccount(String id, double balance) {
        super(id, balance);
    }

    @Override
    public boolean withdraw(double amount) {
        if (amount > 0 && balance >= amount) {
            balance -= amount;
            return true;
        }
        return false;
    }
}

class PremiumAccount extends Account {
    private final double overdraftLimit;

    public PremiumAccount(String id, double balance, double overdraftLimit) {
        super(id, balance);
        this.overdraftLimit = overdraftLimit;
    }

    @Override
    public boolean withdraw(double amount) {
        if (amount > 0 && (balance + overdraftLimit) >= amount) {
            balance -= amount;
            return true;
        }
        return false;
    }
}

public class BankEngine {
    public static boolean transfer(Account source, Account destination, double amount) {
        if (amount <= 0 || source == null || destination == null) {
            return false;
        }
        if (source.withdraw(amount)) {
            destination.deposit(amount);
            return true;
        }
        return false;
    }

    public static void main(String[] args) {
        Account chk = new CheckingAccount("CHK-1", 100.00);
        Account prem = new PremiumAccount("PREM-2", 50.00, 200.00);

        boolean transferred = transfer(prem, chk, 150.00);
        System.out.println("Transfer success: " + transferred);
        System.out.printf("CHK-1 Balance: $%.2f%n", chk.getBalance());
        System.out.printf("PREM-2 Balance: $%.2f%n", prem.getBalance());
    }
}
""",
        "expected_output": """Transfer success: true
CHK-1 Balance: $250.00
PREM-2 Balance: $-100.00""",
        "hints": [
            {"hint_level": 1, "content": "Polymorphism allows transfer() to work on any Account subtype without caring whether it is Checking or Premium."},
            {"hint_level": 2, "content": "PremiumAccount overdraft check: check if (balance + overdraftLimit) >= amount."},
            {"hint_level": 3, "content": "Atomic transfer: only deposit into the destination if source.withdraw(amount) returns true."}
        ]
    }
]
