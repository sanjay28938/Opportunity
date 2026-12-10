"""Phase 2B Practical Tasks: Python Developer (Domain ID: 2, 17 Tasks across Days 1-14).

Institutional Quality Standards:
- Zero solution leakage: starter_code contains scaffolds, boilerplate and # TODO points.
- Modality: Programming, debugging, and execution tracing.
- Concrete verification criteria with explicit edge cases.
- Exactly 3 progressive hints per task (Conceptual, Strategy, Syntax/Clue).
- requires_concepts strictly mapped to active Phase 2A concept IDs for that day.
"""

PYTHON_TASKS_DATA = [
    # Day 1 (day_id: 1): Setup, Runtime & Memory Allocation
    {
        "id": 1,
        "day_id": 1,
        "task_key": "py_w1d1_task_predict_output",
        "task_type": "predict_output",
        "title": "Predict Output: CPython Stack Frames & Object Identity",
        "order_index": 1,
        "requires_concepts": ["py_w1d1_setup_runtime", "py_w1d1_variables_memory"],
        "statement": """### Scenario
You are onboarding as a Python backend engineer. During a code review, an engineer questions whether small integers and interned strings reuse heap memory addresses or create duplicate allocations in CPython.

### Learning Objective
Analyze how the CPython virtual machine handles object allocation, small integer caching (-5 to 256), and identity comparison (`is`) versus equality comparison (`==`).

### Prerequisites
- Python virtual machine memory architecture
- Reference counting and heap object headers (`PyObject`)
- Identity (`is`) vs value equality (`==`)

### Requirements
Analyze the provided Python snippet. Without running the code in an external interpreter, determine the exact console output printed by the script line by line.

```python
a = 256
b = 256
c = 257
d = 257

print(f"a == b: {a == b}")
print(f"a is b: {a is b}")
print(f"c == d: {c == d}")
print(f"c is d: {c is d}")

list_one = [1, 2]
list_two = [1, 2]
print(f"lists equal: {list_one == list_two}")
print(f"lists identical: {list_one is list_two}")
```

### Constraints & Edge Cases
- CPython pre-allocates an array of integer objects for integers between -5 and 256.
- Mutable containers (lists) are always allocated separate heap memory blocks even if their contents match.

### Deliverable
Enter the exact text printed to stdout.""",
        "verification_criteria": "Verifies precise understanding of CPython small integer caching and list memory allocation semantics.",
        "starter_code": """# Type the exact predicted output lines below:
# Hint: Six boolean output lines in format:
# a == b: True
""",
        "reference_solution": """a == b: True
a is b: True
c == d: True
c is d: False
lists equal: True
lists identical: False""",
        "expected_output": """a == b: True
a is b: True
c == d: True
c is d: False
lists equal: True
lists identical: False""",
        "hints": [
            {"hint_level": 1, "content": "Recall that '==' checks value equality while 'is' checks whether both variables point to the exact same memory address (id)."},
            {"hint_level": 2, "content": "CPython caches small integers in the range [-5, 256] globally at startup. Integers outside this range allocated in separate statements get distinct heap addresses."},
            {"hint_level": 3, "content": "256 is within the small integer cache (so a is b is True). 257 is outside (so c is d is False). Lists always create new heap objects (so list_one is list_two is False)."}
        ]
    },
    {
        "id": 2,
        "day_id": 1,
        "task_key": "py_w1d1_task_input_casting",
        "task_type": "write_code",
        "title": "Defensive Sensor Telemetry Normalizer & Type Casting",
        "order_index": 2,
        "requires_concepts": ["py_w1d1_variables_memory", "py_w1d1_input_type_casting"],
        "statement": """### Scenario
An IoT gateway transmits temperature and humidity readings as raw string tokens over a serial bus. Corrupted readings, trailing whitespace, and floating-point strings must be safely sanitized and converted into typed floating-point values for database ingestion.

### Learning Objective
Apply defensive type casting, string stripping, and validation to normalize incoming sensor payload data into structured metrics.

### Prerequisites
- String sanitization with `.strip()`
- Explicit type casting (`float()`, `int()`)
- Basic conditional validation

### Requirements
Implement the function `normalize_sensor_reading(raw_temp_str, raw_humidity_str, sensor_id_str)`:
1. Strip leading and trailing whitespace from all inputs.
2. Convert `sensor_id_str` to an uppercase string prefixed with `SENSOR-`.
3. Cast `raw_temp_str` and `raw_humidity_str` to floats rounded to 2 decimal places.
4. Calculate `heat_index_proxy = round(temp + (0.05 * humidity), 2)`.
5. Return a formatted dictionary with keys: `sensor_id`, `temperature_c`, `humidity_pct`, and `heat_index`.
6. Print a summary line: `Normalized [SENSOR_ID]: Temp=XX.XX C, Humidity=YY.YY%, Index=ZZ.ZZ`.

### Input Data
- `raw_temp_str = "  24.856  "`
- `raw_humidity_str = " 65.2  "`
- `sensor_id_str = "  node_a42 "`

### Constraints
- Do not import external packages; use Python standard library.
- Values must be properly rounded to 2 decimal places.""",
        "verification_criteria": "Verifies string sanitization, float casting, rounding, and output format.",
        "starter_code": """def normalize_sensor_reading(raw_temp_str: str, raw_humidity_str: str, sensor_id_str: str) -> dict:
    # TODO: Step 1 - Strip whitespace and format sensor_id (e.g. SENSOR-NODE_A42)
    
    # TODO: Step 2 - Parse and cast raw_temp_str and raw_humidity_str to float, rounded to 2 places
    
    # TODO: Step 3 - Compute heat_index_proxy = round(temp + (0.05 * humidity), 2)
    
    # TODO: Step 4 - Print summary line and return dictionary
    pass

# Test execution with sample payload
if __name__ == "__main__":
    result = normalize_sensor_reading("  24.856  ", " 65.2  ", "  node_a42 ")
""",
        "reference_solution": """def normalize_sensor_reading(raw_temp_str: str, raw_humidity_str: str, sensor_id_str: str) -> dict:
    sensor_id = f"SENSOR-{sensor_id_str.strip().upper()}"
    temp = round(float(raw_temp_str.strip()), 2)
    humidity = round(float(raw_humidity_str.strip()), 2)
    heat_index = round(temp + (0.05 * humidity), 2)
    
    print(f"Normalized [{sensor_id}]: Temp={temp:.2f} C, Humidity={humidity:.2f}%, Index={heat_index:.2f}")
    
    return {
        "sensor_id": sensor_id,
        "temperature_c": temp,
        "humidity_pct": humidity,
        "heat_index": heat_index
    }

if __name__ == "__main__":
    result = normalize_sensor_reading("  24.856  ", " 65.2  ", "  node_a42 ")
""",
        "expected_output": """Normalized [SENSOR-NODE_A42]: Temp=24.86 C, Humidity=65.20%, Index=28.12""",
        "hints": [
            {"hint_level": 1, "content": "Use `.strip()` to clean whitespace and `.upper()` to normalize strings."},
            {"hint_level": 2, "content": "Use `float()` to convert the sanitized strings into numeric values before applying the `round()` function."},
            {"hint_level": 3, "content": "Format with `f\"{val:.2f}\"` to ensure trailing zeros are retained in stdout formatting."}
        ]
    },
    # Day 2 (day_id: 2): Arithmetic Precedence, String Slicing & While Loops
    {
        "id": 3,
        "day_id": 2,
        "task_key": "py_w1d2_task_debug_precedence",
        "task_type": "debug",
        "title": "Debug: Financial Interest Compounder & Slicing Off-by-One",
        "order_index": 1,
        "requires_concepts": ["py_w1d2_arithmetic_precedence", "py_w1d2_string_slicing"],
        "statement": """### Scenario
A billing microservice calculates compound interest and account code verification digits. Due to operator precedence confusion and string slicing bounds errors, the calculation produces incorrect interest sums and clips account prefixes.

### Learning Objective
Diagnose and repair operator precedence bugs, integer vs true division discrepancies, and string slicing index boundaries.

### Buggy Code
```python
def calculate_account_audit(raw_account_code, principal, rate, years):
    # BUG 1: Slicing extracts wrong prefix (needs first 4 alphanumeric characters)
    account_prefix = raw_account_code[1:4]
    
    # BUG 2: Precedence error in compound interest: principal * (1 + rate / 100) ** years
    # Currently written as principal * 1 + rate / 100 ** years
    final_amount = principal * 1 + rate / 100 ** years
    
    return account_prefix, round(final_amount, 2)
```

### Requirements
Fix the implementation so that:
1. `account_prefix` extracts the first 4 characters of `raw_account_code` (index 0 through 3).
2. The interest formula correctly implements $A = P \times (1 + \frac{r}{100})^t$.
3. When called with `raw_account_code="ACCT-9842"`, `principal=1000`, `rate=5.0`, `years=3`:
   It prints `Account ACCT: Final Balance = $1157.63`.""",
        "verification_criteria": "Verifies correct slice bounds [0:4] and proper parentheses in arithmetic expressions.",
        "starter_code": """def calculate_account_audit(raw_account_code: str, principal: float, rate: float, years: int):
    # TODO: Fix the slice bounds to get the first 4 characters (index 0 to 4 exclusive)
    account_prefix = raw_account_code[1:4]
    
    # TODO: Fix operator precedence so 1 + (rate / 100) is evaluated before exponentiation
    final_amount = principal * 1 + rate / 100 ** years
    
    formatted_balance = f"{final_amount:.2f}"
    print(f"Account {account_prefix}: Final Balance = ${formatted_balance}")
    return account_prefix, round(final_amount, 2)

if __name__ == "__main__":
    calculate_account_audit("ACCT-9842", 1000, 5.0, 3)
""",
        "reference_solution": """def calculate_account_audit(raw_account_code: str, principal: float, rate: float, years: int):
    account_prefix = raw_account_code[0:4]
    final_amount = principal * ((1 + rate / 100) ** years)
    
    formatted_balance = f"{final_amount:.2f}"
    print(f"Account {account_prefix}: Final Balance = ${formatted_balance}")
    return account_prefix, round(final_amount, 2)

if __name__ == "__main__":
    calculate_account_audit("ACCT-9842", 1000, 5.0, 3)
""",
        "expected_output": """Account ACCT: Final Balance = $1157.63""",
        "hints": [
            {"hint_level": 1, "content": "Python slicing is zero-indexed and exclusive of the end index: [start:stop]."},
            {"hint_level": 2, "content": "Exponentiation '**' has higher precedence than multiplication and addition. Use parentheses to group (1 + rate / 100)."},
            {"hint_level": 3, "content": "Use `raw_account_code[0:4]` and `principal * ((1 + rate / 100) ** years)`."}
        ]
    },
    {
        "id": 4,
        "day_id": 2,
        "task_key": "py_w1d2_task_fstring_invoice",
        "task_type": "write_code",
        "title": "Inventory Order Accumulator with Sentinel While Loop",
        "order_index": 2,
        "requires_concepts": ["py_w1d2_string_slicing", "py_v2_w1d2_while_loops"],
        "statement": """### Scenario
Build an order line processor that parses order tokens from an incoming stream until a sentinel termination token (`END`) is encountered.

### Learning Objective
Implement a while loop with a sentinel termination condition, accumulating running totals and formatting line items into an invoice.

### Requirements
Implement `process_order_stream(stream_tokens)`:
1. Initialize `total_amount = 0.0` and `item_count = 0`.
2. Iterate through `stream_tokens` using a while loop.
3. Stop processing when token equals `"END"`.
4. Each valid token has the format `ITEM_CODE:QTY:UNIT_PRICE` (e.g. `SKU101:3:12.50`).
5. Extract `item_code` (first 6 chars), `qty` (int), and `price` (float).
6. Accumulate `line_total = qty * price` into `total_amount` and increment `item_count`.
7. Print each line: `Item {item_code}: {qty} x ${price:.2f} = ${line_total:.2f}`.
8. At the end, print: `Total Orders: {item_count} | Grand Total: ${total_amount:.2f}`.

### Input Data
`tokens = ["SKU101:3:12.50", "SKU204:1:45.00", "SKU309:2:8.25", "END", "SKU999:1:100.00"]`""",
        "verification_criteria": "Verifies while loop termination on sentinel token, string splitting/slicing, and correct accumulator math.",
        "starter_code": """def process_order_stream(stream_tokens: list[str]):
    total_amount = 0.0
    item_count = 0
    idx = 0
    
    # TODO: Implement while loop that continues while idx < len(stream_tokens)
    # TODO: Check for sentinel token "END" and break early
    # TODO: Split token by ':', cast qty to int and price to float
    # TODO: Print individual item line and accumulate totals
    
    # TODO: Print final summary line:
    # "Total Orders: {item_count} | Grand Total: ${total_amount:.2f}"
    pass

if __name__ == "__main__":
    tokens = ["SKU101:3:12.50", "SKU204:1:45.00", "SKU309:2:8.25", "END", "SKU999:1:100.00"]
    process_order_stream(tokens)
""",
        "reference_solution": """def process_order_stream(stream_tokens: list[str]):
    total_amount = 0.0
    item_count = 0
    idx = 0
    
    while idx < len(stream_tokens):
        token = stream_tokens[idx]
        if token == "END":
            break
        
        parts = token.split(":")
        item_code = parts[0][:6]
        qty = int(parts[1])
        price = float(parts[2])
        line_total = qty * price
        
        total_amount += line_total
        item_count += 1
        print(f"Item {item_code}: {qty} x ${price:.2f} = ${line_total:.2f}")
        idx += 1
        
    print(f"Total Orders: {item_count} | Grand Total: ${total_amount:.2f}")

if __name__ == "__main__":
    tokens = ["SKU101:3:12.50", "SKU204:1:45.00", "SKU309:2:8.25", "END", "SKU999:1:100.00"]
    process_order_stream(tokens)
""",
        "expected_output": """Item SKU101: 3 x $12.50 = $37.50
Item SKU204: 1 x $45.00 = $45.00
Item SKU309: 2 x $8.25 = $16.50
Total Orders: 3 | Grand Total: $99.00""",
        "hints": [
            {"hint_level": 1, "content": "Use a while loop with an index counter, and break immediately if token == 'END'."},
            {"hint_level": 2, "content": "Use `parts = token.split(':')` to extract the code, quantity, and price."},
            {"hint_level": 3, "content": "Make sure to increment `idx += 1` in each iteration to avoid an infinite loop."}
        ]
    },
    # Day 3 (day_id: 3): Functions, Scopes & Conditional Control Flow
    {
        "id": 5,
        "day_id": 3,
        "task_key": "py_w1d3_task_debug_falsy",
        "task_type": "write_code",
        "title": "Tiered Taxation Engine with LEGB Scope & Keyword Arguments",
        "order_index": 1,
        "requires_concepts": ["py_w1d3_conditionals_flow", "py_w1d3_functions_def", "py_v2_w1d3_scope_params"],
        "statement": """### Scenario
A payroll engine computes federal, state, and standard deduction tax brackets for employees across different tax filing statuses.

### Learning Objective
Design modular Python functions utilizing default parameter values, keyword-only arguments, conditional branching, and LEGB scope isolation.

### Requirements
Implement `calculate_net_salary(gross_salary, state_rate=0.045, *, standard_deduction=12000.0, is_veteran=False)`:
1. If `gross_salary <= standard_deduction`, taxable income is `0.0`.
2. Otherwise, `taxable_income = gross_salary - standard_deduction`.
3. Compute Federal Tax on `taxable_income`:
   - 10% on amount up to $40,000.
   - 20% on any amount above $40,000.
4. Compute State Tax: `taxable_income * state_rate`.
5. If `is_veteran` is True, apply a $500 flat credit reducing total tax (total tax cannot go below 0).
6. Compute `net_salary = gross_salary - total_tax`.
7. Print: `Gross: ${gross:.2f} | Total Tax: ${tax:.2f} | Net: ${net:.2f}`.
8. Return `round(net_salary, 2)`.

### Test Inputs
- `calculate_net_salary(65000.0, state_rate=0.05, standard_deduction=12000.0, is_veteran=True)`""",
        "verification_criteria": "Verifies keyword-only argument enforcement (*), bracketed conditionals, and numerical accuracy.",
        "starter_code": """def calculate_net_salary(gross_salary: float, state_rate: float = 0.045, *, standard_deduction: float = 12000.0, is_veteran: bool = False) -> float:
    # TODO: Step 1 - Calculate taxable income after standard deduction
    
    # TODO: Step 2 - Calculate bracketed federal tax (10% up to 40k, 20% on excess)
    
    # TODO: Step 3 - Calculate state tax and apply veteran tax credit if applicable
    
    # TODO: Step 4 - Compute net salary, print formatted summary, and return rounded net
    pass

if __name__ == "__main__":
    calculate_net_salary(65000.0, state_rate=0.05, standard_deduction=12000.0, is_veteran=True)
""",
        "reference_solution": """def calculate_net_salary(gross_salary: float, state_rate: float = 0.045, *, standard_deduction: float = 12000.0, is_veteran: bool = False) -> float:
    taxable_income = max(0.0, gross_salary - standard_deduction)
    
    if taxable_income <= 40000.0:
        fed_tax = taxable_income * 0.10
    else:
        fed_tax = (40000.0 * 0.10) + ((taxable_income - 40000.0) * 0.20)
        
    state_tax = taxable_income * state_rate
    total_tax = fed_tax + state_tax
    
    if is_veteran:
        total_tax = max(0.0, total_tax - 500.0)
        
    net_salary = gross_salary - total_tax
    print(f"Gross: ${gross_salary:.2f} | Total Tax: ${total_tax:.2f} | Net: ${net_salary:.2f}")
    return round(net_salary, 2)

if __name__ == "__main__":
    calculate_net_salary(65000.0, state_rate=0.05, standard_deduction=12000.0, is_veteran=True)
""",
        "expected_output": """Gross: $65000.00 | Total Tax: $8750.00 | Net: $56250.00""",
        "hints": [
            {"hint_level": 1, "content": "Taxable income is `gross_salary - standard_deduction`. If negative, it is $0.0."},
            {"hint_level": 2, "content": "For taxable income of 53,000: first 40k is taxed at 10% (4,000), and remaining 13,000 at 20% (2,600). Federal tax = 6,600."},
            {"hint_level": 3, "content": "State tax = 53,000 * 0.05 = 2,650. Total tax before credit = 9,250. Veteran credit reduces it by 500 to 8,750."}
        ]
    },
    # Day 4 (day_id: 4): Sequence Data Structures: Lists, Tuples & Memory Mutation
    {
        "id": 6,
        "day_id": 4,
        "task_key": "py_w1d4_task_multiplication_table",
        "task_type": "write_code",
        "title": "In-Place List Mutation vs Immutable Tuple Partitioning",
        "order_index": 1,
        "requires_concepts": ["py_v2_w1d4_lists", "py_v2_w1d4_tuples", "py_v2_w1d4_memory_mutation"],
        "statement": """### Scenario
A scoring pipeline processes batches of student competition attempts. You must separate high-scoring records from regular scores while demonstrating in-place list sorting without corrupting original tuple reference entries.

### Learning Objective
Master the operational differences between mutable lists (`.append()`, `.sort(key=...)`) and immutable tuples, ensuring reference integrity.

### Requirements
Implement `partition_and_rank_scores(record_tuples)`:
1. Each tuple in `record_tuples` is `(student_name, score, submission_id)`.
2. Filter records into two lists:
   - `honors_list`: scores >= 85
   - `standard_list`: scores < 85
3. Sort `honors_list` in-place descending by score; if scores are equal, sort alphabetically by name ascending.
4. Verify that elements inside `honors_list` remain intact tuples.
5. Print the ranked honors list in format: `Rank {idx}: {name} - {score} pts (ID: {sub_id})`.
6. Return `(tuple(honors_list), tuple(standard_list))`.

### Sample Input
```python
records = [
    ("Alice", 92, "SUB101"),
    ("Bob", 78, "SUB102"),
    ("Charlie", 92, "SUB103"),
    ("Diana", 85, "SUB104"),
    ("Evan", 64, "SUB105")
]
```""",
        "verification_criteria": "Verifies in-place sort with compound lambda key, partitioning logic, and immutable tuple return types.",
        "starter_code": """def partition_and_rank_scores(record_tuples: list[tuple[str, int, str]]):
    honors_list = []
    standard_list = []
    
    # TODO: Partition record_tuples into honors (score >= 85) and standard
    
    # TODO: Sort honors_list in-place: descending by score, ascending by name
    # Hint: use key=lambda x: (-x[1], x[0])
    
    # TODO: Print ranked honors output lines
    
    # TODO: Return tuple containing (tuple(honors_list), tuple(standard_list))
    pass

if __name__ == "__main__":
    records = [
        ("Alice", 92, "SUB101"),
        ("Bob", 78, "SUB102"),
        ("Charlie", 92, "SUB103"),
        ("Diana", 85, "SUB104"),
        ("Evan", 64, "SUB105")
    ]
    partition_and_rank_scores(records)
""",
        "reference_solution": """def partition_and_rank_scores(record_tuples: list[tuple[str, int, str]]):
    honors_list = []
    standard_list = []
    
    for r in record_tuples:
        if r[1] >= 85:
            honors_list.append(r)
        else:
            standard_list.append(r)
            
    honors_list.sort(key=lambda item: (-item[1], item[0]))
    
    for rank, (name, score, sub_id) in enumerate(honors_list, start=1):
        print(f"Rank {rank}: {name} - {score} pts (ID: {sub_id})")
        
    return tuple(honors_list), tuple(standard_list)

if __name__ == "__main__":
    records = [
        ("Alice", 92, "SUB101"),
        ("Bob", 78, "SUB102"),
        ("Charlie", 92, "SUB103"),
        ("Diana", 85, "SUB104"),
        ("Evan", 64, "SUB105")
    ]
    partition_and_rank_scores(records)
""",
        "expected_output": """Rank 1: Alice - 92 pts (ID: SUB101)
Rank 2: Charlie - 92 pts (ID: SUB103)
Rank 3: Diana - 85 pts (ID: SUB104)""",
        "hints": [
            {"hint_level": 1, "content": "Iterate over `record_tuples` and compare `item[1] >= 85`."},
            {"hint_level": 2, "content": "To sort descending on score and ascending on name, use `key=lambda x: (-x[1], x[0])`."},
            {"hint_level": 3, "content": "Use `enumerate(honors_list, start=1)` to format the rank number in stdout."}
        ]
    },
    # Day 5 (day_id: 5): Hash-Based Collections: Dictionaries & Sets
    {
        "id": 7,
        "day_id": 5,
        "task_key": "py_w1d5_task_write_function",
        "task_type": "write_code",
        "title": "High-Throughput Web Log IP Aggregator with Dictionaries & Sets",
        "order_index": 1,
        "requires_concepts": ["py_v2_w1d5_dicts", "py_v2_w1d5_sets", "py_v2_w1d5_hash_table_mechanics"],
        "statement": """### Scenario
You are developing a web security telemetry filter that audits HTTP access logs to detect potential brute-force attempts and identify unique subnets.

### Learning Objective
Utilize dictionary hash tables for $O(1)$ key lookups and set operations for mathematical uniqueness and intersection.

### Requirements
Implement `analyze_access_logs(log_entries, suspicious_ips)`:
1. `log_entries` is a list of strings in format: `"TIMESTAMP IP_ADDRESS HTTP_STATUS"`.
2. Extract the IP address and HTTP status code from each entry.
3. Build `ip_request_counts`: dictionary mapping `ip_address -> total_requests`.
4. Build `failed_auth_ips`: a set containing all IP addresses that triggered HTTP status `"401"` or `"403"`.
5. Identify `flagged_ips`: the set intersection between `failed_auth_ips` and `suspicious_ips`.
6. Print:
   - `Total Unique IPs: {count}`
   - `Flagged Threat IPs: {sorted_list}`
   - `Top Requestor: {ip} ({count} requests)` (resolve ties by lower IP address string).
7. Return `(ip_request_counts, flagged_ips)`.

### Test Input
```python
logs = [
    "10:00 192.168.1.10 200",
    "10:01 10.0.0.5 401",
    "10:02 192.168.1.10 200",
    "10:03 172.16.0.4 403",
    "10:04 10.0.0.5 401",
    "10:05 192.168.1.10 404"
]
threat_feed = {"10.0.0.5", "10.0.0.99", "172.16.0.4"}
```""",
        "verification_criteria": "Verifies dictionary frequency aggregation, set intersection (&), and tie-breaking top-requestor calculation.",
        "starter_code": """def analyze_access_logs(log_entries: list[str], suspicious_ips: set[str]):
    ip_request_counts = {}
    failed_auth_ips = set()
    
    # TODO: Parse each log entry, count requests per IP, and record failed auths (401, 403)
    
    # TODO: Compute flagged_ips as set intersection with suspicious_ips
    
    # TODO: Find top requestor breaking ties alphabetically
    
    # TODO: Print required 3 summary lines and return (ip_request_counts, flagged_ips)
    pass

if __name__ == "__main__":
    logs = [
        "10:00 192.168.1.10 200",
        "10:01 10.0.0.5 401",
        "10:02 192.168.1.10 200",
        "10:03 172.16.0.4 403",
        "10:04 10.0.0.5 401",
        "10:05 192.168.1.10 404"
    ]
    threat_feed = {"10.0.0.5", "10.0.0.99", "172.16.0.4"}
    analyze_access_logs(logs, threat_feed)
""",
        "reference_solution": """def analyze_access_logs(log_entries: list[str], suspicious_ips: set[str]):
    ip_request_counts = {}
    failed_auth_ips = set()
    
    for entry in log_entries:
        parts = entry.split()
        if len(parts) >= 3:
            ip = parts[1]
            status = parts[2]
            ip_request_counts[ip] = ip_request_counts.get(ip, 0) + 1
            if status in ("401", "403"):
                failed_auth_ips.add(ip)
                
    flagged_ips = failed_auth_ips & suspicious_ips
    
    top_ip = sorted(ip_request_counts.keys(), key=lambda k: (-ip_request_counts[k], k))[0]
    top_count = ip_request_counts[top_ip]
    
    print(f"Total Unique IPs: {len(ip_request_counts)}")
    print(f"Flagged Threat IPs: {sorted(list(flagged_ips))}")
    print(f"Top Requestor: {top_ip} ({top_count} requests)")
    
    return ip_request_counts, flagged_ips

if __name__ == "__main__":
    logs = [
        "10:00 192.168.1.10 200",
        "10:01 10.0.0.5 401",
        "10:02 192.168.1.10 200",
        "10:03 172.16.0.4 403",
        "10:04 10.0.0.5 401",
        "10:05 192.168.1.10 404"
    ]
    threat_feed = {"10.0.0.5", "10.0.0.99", "172.16.0.4"}
    analyze_access_logs(logs, threat_feed)
""",
        "expected_output": """Total Unique IPs: 3
Flagged Threat IPs: ['10.0.0.5', '172.16.0.4']
Top Requestor: 192.168.1.10 (3 requests)""",
        "hints": [
            {"hint_level": 1, "content": "Use `entry.split()` to access timestamp, IP, and status code by index."},
            {"hint_level": 2, "content": "Use `ip_request_counts[ip] = ip_request_counts.get(ip, 0) + 1` for dictionary counting."},
            {"hint_level": 3, "content": "Set intersection operator `&` directly computes elements present in both sets: `failed_auth_ips & suspicious_ips`."}
        ]
    },
    # Day 6 (day_id: 6): Comprehensions, Generators & Advanced Iteration
    {
        "id": 8,
        "day_id": 6,
        "task_key": "py_w1d6_task_mini_project",
        "task_type": "write_code",
        "title": "Pipeline Transformations with Comprehensions & Generators",
        "order_index": 1,
        "requires_concepts": ["py_v2_w1d6_comprehensions", "py_v2_w1d6_generators", "py_v2_w1d6_itertools"],
        "statement": """### Scenario
A data pipeline extracts product transactions from a financial stream. High memory consumption can crash the node. You need to implement memory-efficient generator streaming combined with dictionary comprehensions for product revenue mapping.

### Learning Objective
Apply list and dictionary comprehensions with conditional filtering, and construct generator expressions for lazy evaluation.

### Requirements
Implement `transform_transaction_stream(raw_transactions, min_margin=0.15)`:
1. `raw_transactions` contains tuples: `(txn_id, sku, units_sold, unit_price, unit_cost)`.
2. Construct a generator `valid_transactions_gen(txns)` that yields transactions where profit margin `(unit_price - unit_cost) / unit_price >= min_margin`.
3. Using a dictionary comprehension over the generator, construct `sku_revenue_map`:
   - Mapping each unique `sku` to its total revenue `sum(units * price)`.
4. Using a list comprehension, extract all `txn_id`s that yielded more than $50.00 total revenue, sorted ascending.
5. Print:
   - `Aggregated SKUs: {count}`
   - `High Value Transactions: {txn_list}`
   - `Revenue SKU-A: ${sku_a_revenue:.2f}` (assume SKU-A is present).
6. Return `(sku_revenue_map, high_value_txns)`.

### Test Input
```python
txns = [
    ("T1", "SKU-A", 10, 15.0, 10.0),   # margin: 33.3%, rev: 150
    ("T2", "SKU-B", 5, 20.0, 18.0),    # margin: 10% (skipped < 15%)
    ("T3", "SKU-A", 4, 15.0, 9.0),     # margin: 40%, rev: 60
    ("T4", "SKU-C", 2, 10.0, 8.0),     # margin: 20%, rev: 20 (rev <= 50)
    ("T5", "SKU-C", 8, 12.0, 9.0)      # margin: 25%, rev: 96
]
```""",
        "verification_criteria": "Verifies generator yield logic, dictionary comprehension aggregation, and list comprehension filtering.",
        "starter_code": """def transform_transaction_stream(raw_transactions: list[tuple], min_margin: float = 0.15):
    # TODO: Create a generator expression or generator function yielding txns with margin >= min_margin
    
    # TODO: Accumulate revenue by SKU using dictionary comprehension / grouping
    
    # TODO: Build list of high-value txn_ids (where units * price > 50.0) sorted ascending
    
    # TODO: Print required summary lines and return results
    pass

if __name__ == "__main__":
    txns = [
        ("T1", "SKU-A", 10, 15.0, 10.0),
        ("T2", "SKU-B", 5, 20.0, 18.0),
        ("T3", "SKU-A", 4, 15.0, 9.0),
        ("T4", "SKU-C", 2, 10.0, 8.0),
        ("T5", "SKU-C", 8, 12.0, 9.0)
    ]
    transform_transaction_stream(txns)
""",
        "reference_solution": """def transform_transaction_stream(raw_transactions: list[tuple], min_margin: float = 0.15):
    def valid_gen():
        for t in raw_transactions:
            margin = (t[3] - t[4]) / t[3]
            if margin >= min_margin:
                yield t
                
    valid_txns = list(valid_gen())
    
    sku_set = {t[1] for t in valid_txns}
    sku_revenue_map = {
        sku: sum(t[2] * t[3] for t in valid_txns if t[1] == sku)
        for sku in sorted(sku_set)
    }
    
    high_value_txns = sorted([t[0] for t in valid_txns if (t[2] * t[3]) > 50.0])
    
    print(f"Aggregated SKUs: {len(sku_revenue_map)}")
    print(f"High Value Transactions: {high_value_txns}")
    print(f"Revenue SKU-A: ${sku_revenue_map.get('SKU-A', 0.0):.2f}")
    
    return sku_revenue_map, high_value_txns

if __name__ == "__main__":
    txns = [
        ("T1", "SKU-A", 10, 15.0, 10.0),
        ("T2", "SKU-B", 5, 20.0, 18.0),
        ("T3", "SKU-A", 4, 15.0, 9.0),
        ("T4", "SKU-C", 2, 10.0, 8.0),
        ("T5", "SKU-C", 8, 12.0, 9.0)
    ]
    transform_transaction_stream(txns)
""",
        "expected_output": """Aggregated SKUs: 2
High Value Transactions: ['T1', 'T3', 'T5']
Revenue SKU-A: $210.00""",
        "hints": [
            {"hint_level": 1, "content": "Margin is calculated as `(unit_price - unit_cost) / unit_price`."},
            {"hint_level": 2, "content": "Filter out SKU-B because its margin is (20-18)/20 = 10%, which is less than 15%."},
            {"hint_level": 3, "content": "SKU-A revenue is (10*15) + (4*15) = 150 + 60 = 210.00."}
        ]
    },
    # Day 7 (day_id: 7): Week 1 Capstone: Student Gradebook Analytics CLI
    {
        "id": 9,
        "day_id": 7,
        "task_key": "py_w1d7_task_capstone_recap",
        "task_type": "write_code",
        "title": "Week 1 Project: Student Academic Gradebook Analytics CLI",
        "order_index": 1,
        "requires_concepts": ["py_v2_w1d7_project_architecture", "py_v2_w1d7_gradebook_implementation", "py_v2_w1d7_defense_review"],
        "statement": """### Scenario
You are building the core analytical engine for a university academic dashboard. The engine computes weighted GPAs, identifies Dean's List qualifiers, and prints a formatted terminal report.

### Learning Objective
Integrate functions, dictionaries, tuples, loops, string formatting, and error handling into a coherent CLI application.

### Requirements
Implement `generate_gradebook_report(student_roster)`:
1. `student_roster` is a dictionary: `student_name -> list of (course_code, credits, letter_grade)`.
2. Grade points conversion: `A=4.0`, `B=3.0`, `C=2.0`, `D=1.0`, `F=0.0`.
3. Compute each student's weighted GPA: `sum(credits * points) / sum(credits)`. Round to 2 decimal places.
4. Dean's List qualification criteria: `GPA >= 3.50` and no course grade below `C`.
5. Format student report:
   ```
   === STUDENT ACADEMIC REPORT ===
   [NAME]: GPA=X.XX | Status=[DEAN'S LIST | REGULAR]
   ...
   ===============================
   Class Average GPA: Y.YY
   Dean's List Honorees: Z
   ```
6. Return a summary dict with `honorees_count` and `class_avg_gpa`.

### Test Input
```python
roster = {
    "Marcus Vance": [("CS101", 4, "A"), ("MATH201", 3, "B"), ("ENG105", 3, "A")],
    "Elena Rostova": [("CS101", 4, "B"), ("MATH201", 3, "C"), ("PHYS100", 4, "B")],
    "Chloe Bennett": [("CS101", 4, "A"), ("MATH201", 3, "A"), ("HIST110", 3, "A")]
}
```""",
        "verification_criteria": "Verifies weighted GPA calculation, Dean's List conditional logic, and report formatting.",
        "starter_code": """def generate_gradebook_report(student_roster: dict):
    GRADE_POINTS = {"A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "F": 0.0}
    
    # TODO: Iterate through roster, compute weighted GPA for each student
    # TODO: Check Dean's list criteria (GPA >= 3.5 and no grade below C)
    # TODO: Print formatted terminal report
    # TODO: Return {"honorees_count": count, "class_avg_gpa": avg_gpa}
    pass

if __name__ == "__main__":
    roster = {
        "Marcus Vance": [("CS101", 4, "A"), ("MATH201", 3, "B"), ("ENG105", 3, "A")],
        "Elena Rostova": [("CS101", 4, "B"), ("MATH201", 3, "C"), ("PHYS100", 4, "B")],
        "Chloe Bennett": [("CS101", 4, "A"), ("MATH201", 3, "A"), ("HIST110", 3, "A")]
    }
    generate_gradebook_report(roster)
""",
        "reference_solution": """def generate_gradebook_report(student_roster: dict):
    GRADE_POINTS = {"A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "F": 0.0}
    
    print("=== STUDENT ACADEMIC REPORT ===")
    total_gpa_sum = 0.0
    deans_list_honorees = 0
    
    for name, courses in student_roster.items():
        total_pts = sum(credits * GRADE_POINTS[grade] for _, credits, grade in courses)
        total_credits = sum(credits for _, credits, _ in courses)
        gpa = round(total_pts / total_credits, 2)
        total_gpa_sum += gpa
        
        has_low_grade = any(GRADE_POINTS[grade] < 2.0 for _, _, grade in courses)
        is_deans_list = (gpa >= 3.50) and not has_low_grade
        if is_deans_list:
            deans_list_honorees += 1
            status = "DEAN'S LIST"
        else:
            status = "REGULAR"
            
        print(f"{name}: GPA={gpa:.2f} | Status={status}")
        
    class_avg = round(total_gpa_sum / len(student_roster), 2)
    print("===============================")
    print(f"Class Average GPA: {class_avg:.2f}")
    print(f"Dean's List Honorees: {deans_list_honorees}")
    
    return {"honorees_count": deans_list_honorees, "class_avg_gpa": class_avg}

if __name__ == "__main__":
    roster = {
        "Marcus Vance": [("CS101", 4, "A"), ("MATH201", 3, "B"), ("ENG105", 3, "A")],
        "Elena Rostova": [("CS101", 4, "B"), ("MATH201", 3, "C"), ("PHYS100", 4, "B")],
        "Chloe Bennett": [("CS101", 4, "A"), ("MATH201", 3, "A"), ("HIST110", 3, "A")]
    }
    generate_gradebook_report(roster)
""",
        "expected_output": """=== STUDENT ACADEMIC REPORT ===
Marcus Vance: GPA=3.70 | Status=DEAN'S LIST
Elena Rostova: GPA=2.73 | Status=REGULAR
Chloe Bennett: GPA=4.00 | Status=DEAN'S LIST
===============================
Class Average GPA: 3.48
Dean's List Honorees: 2""",
        "hints": [
            {"hint_level": 1, "content": "Weighted GPA = sum of (credits * points) divided by sum of credits."},
            {"hint_level": 2, "content": "Marcus: (4*4 + 3*3 + 3*4) / 10 = (16 + 9 + 12)/10 = 37/10 = 3.70. Chloe: 4.00. Both qualify for Dean's list."},
            {"hint_level": 3, "content": "Class average is (3.70 + 2.73 + 4.00) / 3 = 10.43 / 3 = 3.4766... which rounds to 3.48."}
        ]
    },
    # Day 8 (day_id: 8): Robust Programming: Exceptions & Defensive Design (2 tasks)
    {
        "id": 10,
        "day_id": 8,
        "task_key": "py_w2d1_task_char_frequency",
        "task_type": "write_code",
        "title": "Banking Transaction Validator with Custom Exception Hierarchies",
        "order_index": 1,
        "requires_concepts": ["py_v2_w2d1_exceptions", "py_v2_w2d1_custom_exceptions", "py_v2_w2d1_defensive_design"],
        "statement": """### Scenario
Design a defensive payment validation gateway that processes customer withdrawal requests, enforcing business invariant checks and raising domain-specific exceptions.

### Learning Objective
Construct custom Python exception classes inheriting from `Exception`, implement defensive pre-condition validation, and catch specific error classes cleanly.

### Requirements
1. Define custom exceptions:
   - `BankingError(Exception)`: Base error class.
   - `InsufficientFundsError(BankingError)`: Raised when withdrawal exceeds balance.
   - `InvalidAmountError(BankingError)`: Raised when amount <= 0 or non-numeric.
2. Implement `process_withdrawal(account_id, current_balance, withdrawal_amount)`:
   - If `withdrawal_amount <= 0`, raise `InvalidAmountError("Withdrawal amount must be positive")`.
   - If `withdrawal_amount > current_balance`, raise `InsufficientFundsError(f"Requested ${withdrawal_amount:.2f} exceeds balance ${current_balance:.2f}")`.
   - Otherwise, `new_balance = current_balance - withdrawal_amount`.
   - Print: `[SUCCESS] Account {account_id}: Withdrew ${withdrawal_amount:.2f}, New Balance = ${new_balance:.2f}`.
   - Return `new_balance`.
3. Wrap multiple test cases in a loop with `try...except BankingError as e` to catch and report errors gracefully:
   - Print `[ERROR] {e.__class__.__name__}: {e}`.

### Test Cases
- `("ACC-1", 500.0, 150.0)` -> Success
- `("ACC-2", 200.0, 350.0)` -> InsufficientFundsError
- `("ACC-3", 100.0, -25.0)` -> InvalidAmountError""",
        "verification_criteria": "Verifies custom exception class inheritance, proper error raising, and try-except handling.",
        "starter_code": """# TODO: Define BankingError, InsufficientFundsError, and InvalidAmountError

def process_withdrawal(account_id: str, current_balance: float, withdrawal_amount: float) -> float:
    # TODO: Validate withdrawal_amount and current_balance
    pass

def run_transaction_batch(batch: list[tuple]):
    for acc_id, balance, amount in batch:
        # TODO: Call process_withdrawal inside a try-except block catching BankingError
        pass

if __name__ == "__main__":
    test_batch = [
        ("ACC-1", 500.0, 150.0),
        ("ACC-2", 200.0, 350.0),
        ("ACC-3", 100.0, -25.0),
    ]
    run_transaction_batch(test_batch)
""",
        "reference_solution": """class BankingError(Exception):
    pass

class InsufficientFundsError(BankingError):
    pass

class InvalidAmountError(BankingError):
    pass

def process_withdrawal(account_id: str, current_balance: float, withdrawal_amount: float) -> float:
    if withdrawal_amount <= 0:
        raise InvalidAmountError("Withdrawal amount must be positive")
    if withdrawal_amount > current_balance:
        raise InsufficientFundsError(f"Requested ${withdrawal_amount:.2f} exceeds balance ${current_balance:.2f}")
        
    new_balance = current_balance - withdrawal_amount
    print(f"[SUCCESS] Account {account_id}: Withdrew ${withdrawal_amount:.2f}, New Balance = ${new_balance:.2f}")
    return new_balance

def run_transaction_batch(batch: list[tuple]):
    for acc_id, balance, amount in batch:
        try:
            process_withdrawal(acc_id, balance, amount)
        except BankingError as e:
            print(f"[ERROR] {e.__class__.__name__}: {e}")

if __name__ == "__main__":
    test_batch = [
        ("ACC-1", 500.0, 150.0),
        ("ACC-2", 200.0, 350.0),
        ("ACC-3", 100.0, -25.0),
    ]
    run_transaction_batch(test_batch)
""",
        "expected_output": """[SUCCESS] Account ACC-1: Withdrew $150.00, New Balance = $350.00
[ERROR] InsufficientFundsError: Requested $350.00 exceeds balance $200.00
[ERROR] InvalidAmountError: Withdrawal amount must be positive""",
        "hints": [
            {"hint_level": 1, "content": "Inherit `InsufficientFundsError` and `InvalidAmountError` from `BankingError`."},
            {"hint_level": 2, "content": "Use `raise InvalidAmountError(...)` before performing balance arithmetic."},
            {"hint_level": 3, "content": "Catch `BankingError as e` in the caller loop and print `f\"[ERROR] {e.__class__.__name__}: {e}\"`."}
        ]
    },
    {
        "id": 11,
        "day_id": 8,
        "task_key": "py_w2d1_task_safe_config_lookup",
        "task_type": "debug",
        "title": "Debug: Nested Configuration Parser with Defensive Fallbacks",
        "order_index": 2,
        "requires_concepts": ["py_v2_w2d1_exceptions", "py_v2_w2d1_defensive_design"],
        "statement": """### Scenario
A production microservice crashes when parsing server configuration dictionaries that contain missing nested keys or mismatched port types.

### Learning Objective
Apply defensive lookup patterns with `KeyError` / `ValueError` trapping and graceful fallback defaults.

### Buggy Code
```python
def parse_server_endpoint(config_dict):
    # BUG: Direct key accesses throw KeyError when keys are missing or malformed
    host = config_dict['network']['host']
    port = int(config_dict['network']['port'])
    timeout = float(config_dict['timeouts']['read'])
    
    return f"{host}:{port} (timeout={timeout}s)"
```

### Requirements
Fix `parse_server_endpoint(config_dict)` using defensive exception handling:
1. Default fallbacks:
   - `host`: `"localhost"`
   - `port`: `8080` (must be an integer between 1 and 65535; if invalid or missing, fallback to 8080)
   - `timeout`: `5.0` (must be a positive float; fallback to 5.0)
2. Handle cases where `'network'` or `'timeouts'` dictionary keys are completely missing or `None`.
3. Print: `Server Target: {host}:{port} [Timeout: {timeout:.1f}s]`.

### Test Input
```python
configs = [
    {"network": {"host": "api.production.internal", "port": "443"}, "timeouts": {"read": "2.5"}},
    {"network": {"host": "db.internal", "port": "invalid_port"}},
    {}
]
```""",
        "verification_criteria": "Verifies safe dictionary extraction, type conversion error trapping, and fallback preservation.",
        "starter_code": """def parse_server_endpoint(config_dict: dict) -> str:
    # TODO: Defensively extract host with fallback "localhost"
    # TODO: Defensively extract port, cast to int, validate 1..65535, with fallback 8080
    # TODO: Defensively extract timeout, cast to float, with fallback 5.0
    # TODO: Print and return formatted string
    pass

if __name__ == "__main__":
    configs = [
        {"network": {"host": "api.production.internal", "port": "443"}, "timeouts": {"read": "2.5"}},
        {"network": {"host": "db.internal", "port": "invalid_port"}},
        {}
    ]
    for cfg in configs:
        parse_server_endpoint(cfg)
""",
        "reference_solution": """def parse_server_endpoint(config_dict: dict) -> str:
    network = config_dict.get("network") or {}
    timeouts = config_dict.get("timeouts") or {}
    
    host = network.get("host") or "localhost"
    
    try:
        raw_port = int(network.get("port", 8080))
        port = raw_port if 1 <= raw_port <= 65535 else 8080
    except (ValueError, TypeError):
        port = 8080
        
    try:
        raw_timeout = float(timeouts.get("read", 5.0))
        timeout = raw_timeout if raw_timeout > 0 else 5.0
    except (ValueError, TypeError):
        timeout = 5.0
        
    output = f"Server Target: {host}:{port} [Timeout: {timeout:.1f}s]"
    print(output)
    return output

if __name__ == "__main__":
    configs = [
        {"network": {"host": "api.production.internal", "port": "443"}, "timeouts": {"read": "2.5"}},
        {"network": {"host": "db.internal", "port": "invalid_port"}},
        {}
    ]
    for cfg in configs:
        parse_server_endpoint(cfg)
""",
        "expected_output": """Server Target: api.production.internal:443 [Timeout: 2.5s]
Server Target: db.internal:8080 [Timeout: 5.0s]
Server Target: localhost:8080 [Timeout: 5.0s]""",
        "hints": [
            {"hint_level": 1, "content": "Use `config_dict.get('network') or {}` to protect against missing keys or None values."},
            {"hint_level": 2, "content": "Wrap `int(...)` and `float(...)` in a `try...except (ValueError, TypeError)` block to supply defaults."},
            {"hint_level": 3, "content": "Validate port range `1 <= raw_port <= 65535` and format timeout with `:.1f`."}
        ]
    },
    # Day 9 (day_id: 9): File I/O, Context Managers & JSON/CSV Serialization
    {
        "id": 12,
        "day_id": 9,
        "task_key": "py_w2d2_task_common_skills",
        "task_type": "write_code",
        "title": "Atomic File Logging & JSON/CSV Serialization with Context Managers",
        "order_index": 1,
        "requires_concepts": ["py_v2_w2d2_file_streams", "py_v2_w2d2_context_managers_with", "py_v2_w2d2_json_csv_serialization"],
        "statement": """### Scenario
An audit service receives telemetry payloads that must be serialized into both formatted CSV summaries and structured JSON records using atomic file stream context managers (`with`).

### Learning Objective
Utilize Python's `json` and `csv` modules with context managers (`with open(...)`) ensuring deterministic file closure and UTF-8 encoding.

### Requirements
Implement `serialize_telemetry(events_data, json_filepath, csv_filepath)`:
1. `events_data` is a list of dicts: `[{"event_id": str, "timestamp": str, "severity": str, "code": int}]`.
2. Write all records to `json_filepath` as formatted JSON with `indent=2`.
3. Write all records to `csv_filepath` with column headers: `event_id,timestamp,severity,code`.
4. Read back both files to verify persistence and compute:
   - Total events written
   - Count of `"CRITICAL"` severity events
5. Print:
   - `[JSON] Persisted {count} records to {json_filename}`
   - `[CSV] Persisted {count} records to {csv_filename}`
   - `Audit Summary: {crit_count} Critical Alert(s)`
6. Clean up temporary files after verification.

### Test Payload
```python
events = [
    {"event_id": "EVT-101", "timestamp": "2026-11-21T10:00:00Z", "severity": "INFO", "code": 200},
    {"event_id": "EVT-102", "timestamp": "2026-11-21T10:05:00Z", "severity": "CRITICAL", "code": 503},
    {"event_id": "EVT-103", "timestamp": "2026-11-21T10:10:00Z", "severity": "WARNING", "code": 429}
]
```""",
        "verification_criteria": "Verifies context manager usage, json.dump, csv.DictWriter, and verification reads.",
        "starter_code": """import json
import csv
import os

def serialize_telemetry(events_data: list[dict], json_filepath: str, csv_filepath: str):
    # TODO: Write events_data to json_filepath using `with open(..., 'w', encoding='utf-8')`
    
    # TODO: Write events_data to csv_filepath using csv.DictWriter
    
    # TODO: Read back files, calculate critical alerts count, print required summary lines
    pass

if __name__ == "__main__":
    events = [
        {"event_id": "EVT-101", "timestamp": "2026-11-21T10:00:00Z", "severity": "INFO", "code": 200},
        {"event_id": "EVT-102", "timestamp": "2026-11-21T10:05:00Z", "severity": "CRITICAL", "code": 503},
        {"event_id": "EVT-103", "timestamp": "2026-11-21T10:10:00Z", "severity": "WARNING", "code": 429}
    ]
    serialize_telemetry(events, "test_events.json", "test_events.csv")
    for f in ("test_events.json", "test_events.csv"):
        if os.path.exists(f): os.remove(f)
""",
        "reference_solution": """import json
import csv
import os

def serialize_telemetry(events_data: list[dict], json_filepath: str, csv_filepath: str):
    with open(json_filepath, "w", encoding="utf-8") as jf:
        json.dump(events_data, jf, indent=2)
        
    with open(csv_filepath, "w", newline="", encoding="utf-8") as cf:
        fieldnames = ["event_id", "timestamp", "severity", "code"]
        writer = csv.DictWriter(cf, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(events_data)
        
    # Verification read
    with open(json_filepath, "r", encoding="utf-8") as jf:
        loaded_json = json.load(jf)
        
    crit_count = sum(1 for e in loaded_json if e.get("severity") == "CRITICAL")
    
    print(f"[JSON] Persisted {len(loaded_json)} records to {os.path.basename(json_filepath)}")
    print(f"[CSV] Persisted {len(events_data)} records to {os.path.basename(csv_filepath)}")
    print(f"Audit Summary: {crit_count} Critical Alert(s)")

if __name__ == "__main__":
    events = [
        {"event_id": "EVT-101", "timestamp": "2026-11-21T10:00:00Z", "severity": "INFO", "code": 200},
        {"event_id": "EVT-102", "timestamp": "2026-11-21T10:05:00Z", "severity": "CRITICAL", "code": 503},
        {"event_id": "EVT-103", "timestamp": "2026-11-21T10:10:00Z", "severity": "WARNING", "code": 429}
    ]
    serialize_telemetry(events, "test_events.json", "test_events.csv")
    for f in ("test_events.json", "test_events.csv"):
        if os.path.exists(f): os.remove(f)
""",
        "expected_output": """[JSON] Persisted 3 records to test_events.json
[CSV] Persisted 3 records to test_events.csv
Audit Summary: 1 Critical Alert(s)""",
        "hints": [
            {"hint_level": 1, "content": "Always open files with `encoding='utf-8'` and `newline=''` for CSV writes."},
            {"hint_level": 2, "content": "Use `csv.DictWriter(f, fieldnames=...)` with `.writeheader()` and `.writerows(events_data)`."},
            {"hint_level": 3, "content": "Use `os.path.basename()` to output only the filename in print messages."}
        ]
    },
    # Day 10 (day_id: 10): Modular Architecture: Modules, Packages & Virtual Envs
    {
        "id": 13,
        "day_id": 10,
        "task_key": "py_w2d3_task_partition_scores",
        "task_type": "write_code",
        "title": "Modular Package Architecture & Explicit Namespace Exports",
        "order_index": 1,
        "requires_concepts": ["py_v2_w2d3_modules_import_system", "py_v2_w2d3_packages_init_py", "py_v2_w2d3_virtual_environments_pip"],
        "statement": """### Scenario
You are refactoring a monolithic analytics script into a modular Python package. You must simulate how `__init__.py` controls public exports via `__all__`, preventing internal helper functions from leaking into package namespace.

### Learning Objective
Master Python's import system, relative package imports, and public namespace encapsulation using `__all__`.

### Requirements
Simulate a modular package structure in Python:
1. Define a namespace dictionary or simulation simulating module `analytics_pkg`:
   - `_internal_format_raw(val)`: Private helper (not in `__all__`).
   - `calculate_moving_average(series, window=3)`: Public function (in `__all__`).
   - `calculate_volatility(series)`: Public function (in `__all__`).
2. Implement `calculate_moving_average(series, window=3)`:
   - For a list of numbers, return the list of simple moving averages for each slice of length `window` rounded to 2 decimal places.
3. Implement `calculate_volatility(series)`:
   - Return standard deviation proxy: `round(max(series) - min(series), 2)`.
4. Define `__all__ = ["calculate_moving_average", "calculate_volatility"]`.
5. Verify namespace encapsulation:
   - If an unauthorized import of `_internal_format_raw` is attempted via `__all__`, verify it is excluded.
6. Print:
   - `Package Exports: {__all__}`
   - `Moving Averages (w=3): {ma_result}`
   - `Volatility: {volatility}`

### Test Input
`data = [10.0, 12.0, 14.0, 16.0, 18.0, 20.0]`""",
        "verification_criteria": "Verifies moving average math, volatility spread, and __all__ package export list.",
        "starter_code": """# TODO: Define __all__ with public function names

def _internal_format_raw(val: float) -> str:
    return f"RAW:{val}"

def calculate_moving_average(series: list[float], window: int = 3) -> list[float]:
    # TODO: Calculate moving average for each valid window
    pass

def calculate_volatility(series: list[float]) -> float:
    # TODO: Calculate spread = max(series) - min(series) rounded to 2 places
    pass

if __name__ == "__main__":
    data = [10.0, 12.0, 14.0, 16.0, 18.0, 20.0]
    # TODO: Print package exports, moving averages, and volatility
""",
        "reference_solution": """__all__ = ["calculate_moving_average", "calculate_volatility"]

def _internal_format_raw(val: float) -> str:
    return f"RAW:{val}"

def calculate_moving_average(series: list[float], window: int = 3) -> list[float]:
    averages = []
    for i in range(len(series) - window + 1):
        window_slice = series[i : i + window]
        avg = round(sum(window_slice) / window, 2)
        averages.append(avg)
    return averages

def calculate_volatility(series: list[float]) -> float:
    if not series:
        return 0.0
    return round(max(series) - min(series), 2)

if __name__ == "__main__":
    data = [10.0, 12.0, 14.0, 16.0, 18.0, 20.0]
    ma = calculate_moving_average(data, 3)
    vol = calculate_volatility(data)
    print(f"Package Exports: {__all__}")
    print(f"Moving Averages (w=3): {ma}")
    print(f"Volatility: {vol}")
""",
        "expected_output": """Package Exports: ['calculate_moving_average', 'calculate_volatility']
Moving Averages (w=3): [12.0, 14.0, 16.0, 18.0]
Volatility: 10.0""",
        "hints": [
            {"hint_level": 1, "content": "`__all__` is a list of strings specifying public symbols exported during `from pkg import *`."},
            {"hint_level": 2, "content": "For moving averages with window 3, iterate `range(len(series) - window + 1)`."},
            {"hint_level": 3, "content": "First window [10, 12, 14] average is 12.0. Volatility is 20.0 - 10.0 = 10.0."}
        ]
    },
    # Day 11 (day_id: 11): Object-Oriented Python I: Classes, Instances & Methods
    {
        "id": 14,
        "day_id": 11,
        "task_key": "py_w2d4_task_flexible_math_sum",
        "task_type": "write_code",
        "title": "Warehouse Inventory Management with Classes & Properties",
        "order_index": 1,
        "requires_concepts": ["py_v2_w2d4_classes_instances", "py_v2_w2d4_init_self_mechanics", "py_v2_w2d4_instance_class_static_methods"],
        "statement": """### Scenario
An e-commerce distribution center manages inventory levels across multiple fulfillment centers. You must construct a domain model using Python OOP classes with encapsulated state and property decorators.

### Learning Objective
Design clean Python classes with `__init__`, instance methods, `@property` getters/setters with validation, and `@classmethod` factory constructors.

### Requirements
1. Implement `InventoryItem`:
   - Attributes: `sku: str`, `name: str`, `_price: float`, `quantity: int`.
   - `@property price`: returns `_price`.
   - `@price.setter`: raises `ValueError("Price must be non-negative")` if value < 0.
   - Instance method `restock(amount: int)`: increases quantity (amount must be > 0).
   - Instance method `fulfill(amount: int) -> bool`: if quantity >= amount, decrements quantity and returns True; otherwise returns False.
   - Instance method `total_value() -> float`: returns `round(self.price * self.quantity, 2)`.
   - `@classmethod from_csv_line(cls, csv_line: str)`: parses `"SKU,Name,Price,Qty"` and returns instance.
2. Instantiate `item = InventoryItem.from_csv_line("SKU-990,Ergonomic Chair,149.99,20")`.
3. Fulfill 5 units, restock 10 units.
4. Print:
   - `Item: {item.name} ({item.sku})`
   - `Stock Level: {item.quantity} units | Unit Price: ${item.price:.2f}`
   - `Total Inventory Value: ${item.total_value():.2f}`""",
        "verification_criteria": "Verifies OOP class creation, @property validation, @classmethod parsing, and method mutation.",
        "starter_code": """class InventoryItem:
    def __init__(self, sku: str, name: str, price: float, quantity: int):
        # TODO: Initialize attributes, using property setter for price
        pass

    # TODO: Implement price getter and setter with non-negative validation

    # TODO: Implement restock, fulfill, and total_value methods

    # TODO: Implement from_csv_line classmethod

if __name__ == "__main__":
    item = InventoryItem.from_csv_line("SKU-990,Ergonomic Chair,149.99,20")
    item.fulfill(5)
    item.restock(10)
    # TODO: Print required 3 summary lines
""",
        "reference_solution": """class InventoryItem:
    def __init__(self, sku: str, name: str, price: float, quantity: int):
        self.sku = sku
        self.name = name
        self.price = price
        self.quantity = quantity
        
    @property
    def price(self) -> float:
        return self._price
        
    @price.setter
    def price(self, val: float):
        if val < 0:
            raise ValueError("Price must be non-negative")
        self._price = float(val)
        
    def restock(self, amount: int):
        if amount > 0:
            self.quantity += amount
            
    def fulfill(self, amount: int) -> bool:
        if amount > 0 and self.quantity >= amount:
            self.quantity -= amount
            return True
        return False
        
    def total_value(self) -> float:
        return round(self.price * self.quantity, 2)
        
    @classmethod
    def from_csv_line(cls, csv_line: str):
        parts = csv_line.strip().split(",")
        return cls(parts[0], parts[1], float(parts[2]), int(parts[3]))

if __name__ == "__main__":
    item = InventoryItem.from_csv_line("SKU-990,Ergonomic Chair,149.99,20")
    item.fulfill(5)
    item.restock(10)
    print(f"Item: {item.name} ({item.sku})")
    print(f"Stock Level: {item.quantity} units | Unit Price: ${item.price:.2f}")
    print(f"Total Inventory Value: ${item.total_value():.2f}")
""",
        "expected_output": """Item: Ergonomic Chair (SKU-990)
Stock Level: 25 units | Unit Price: $149.99
Total Inventory Value: $3749.75""",
        "hints": [
            {"hint_level": 1, "content": "Use `self._price` inside the `@property` getter and setter to avoid infinite recursion."},
            {"hint_level": 2, "content": "Initial quantity is 20. Fulfilling 5 leaves 15. Restocking 10 brings quantity to 25."},
            {"hint_level": 3, "content": "Total value = 25 * 149.99 = 3749.75."}
        ]
    },
    # Day 12 (day_id: 12): Object-Oriented Python II: Encapsulation, Composition & Dunder Methods
    {
        "id": 15,
        "day_id": 12,
        "task_key": "py_w2d5_task_student_ranker",
        "task_type": "write_code",
        "title": "Immutable Currency Value Object with Dunder Protocols",
        "order_index": 1,
        "requires_concepts": ["py_v2_w2d5_encapsulation_properties", "py_v2_w2d5_composition_vs_inheritance", "py_v2_w2d5_dunder_protocols"],
        "statement": """### Scenario
In high-frequency ledger processing, mixing currency values with raw floats leads to precision loss and currency mismatch bugs. You will construct an immutable `Money` value object implementing Python's dunder protocols.

### Learning Objective
Implement Python's data model protocols using special methods: `__repr__`, `__eq__`, `__add__`, `__sub__`, and `__hash__`.

### Requirements
1. Implement class `Money`:
   - Attributes: `amount: float`, `currency: str = "USD"`.
   - Store amount normalized as rounded to 2 decimal places.
   - `__repr__(self)`: returns `f"Money({self.amount:.2f}, '{self.currency}')"`.
   - `__str__(self)`: returns `f"${self.amount:.2f} {self.currency}"`.
   - `__eq__(self, other)`: returns True if both amount and currency match.
   - `__add__(self, other)`: adds amounts if currencies match; otherwise raises `ValueError("Cannot add different currencies")`.
   - `__sub__(self, other)`: subtracts amounts if currencies match; otherwise raises `ValueError`.
   - `__hash__(self)`: allows `Money` instances to be used as dictionary keys or in sets.
2. Demonstrate behavior:
   - `m1 = Money(150.50)`
   - `m2 = Money(49.50)`
   - `m3 = m1 + m2`
   - Store `m3` in a set with another `Money(200.00, "USD")` to demonstrate hash deduplication.
3. Print:
   - `m1 + m2 = {m3}`
   - `Equality Check: {m3 == Money(200.00)}`
   - `Set Deduplication: {len(money_set)} unique entry`""",
        "verification_criteria": "Verifies __repr__, __eq__, __add__, __hash__, and currency mismatch guard.",
        "starter_code": """class Money:
    # TODO: Implement __init__, __repr__, __str__, __eq__, __add__, __sub__, and __hash__
    pass

if __name__ == "__main__":
    m1 = Money(150.50)
    m2 = Money(49.50)
    # TODO: Perform addition and set deduplication
""",
        "reference_solution": """class Money:
    def __init__(self, amount: float, currency: str = "USD"):
        self.amount = round(float(amount), 2)
        self.currency = currency.upper()
        
    def __repr__(self) -> str:
        return f"Money({self.amount:.2f}, '{self.currency}')"
        
    def __str__(self) -> str:
        return f"${self.amount:.2f} {self.currency}"
        
    def __eq__(self, other) -> bool:
        if not isinstance(other, Money):
            return False
        return self.amount == other.amount and self.currency == other.currency
        
    def __add__(self, other):
        if not isinstance(other, Money) or self.currency != other.currency:
            raise ValueError("Cannot add different currencies")
        return Money(self.amount + other.amount, self.currency)
        
    def __sub__(self, other):
        if not isinstance(other, Money) or self.currency != other.currency:
            raise ValueError("Cannot subtract different currencies")
        return Money(self.amount - other.amount, self.currency)
        
    def __hash__(self) -> int:
        return hash((self.amount, self.currency))

if __name__ == "__main__":
    m1 = Money(150.50)
    m2 = Money(49.50)
    m3 = m1 + m2
    money_set = {m3, Money(200.00, "USD")}
    print(f"m1 + m2 = {m3}")
    print(f"Equality Check: {m3 == Money(200.00)}")
    print(f"Set Deduplication: {len(money_set)} unique entry")
""",
        "expected_output": """m1 + m2 = $200.00 USD
Equality Check: True
Set Deduplication: 1 unique entry""",
        "hints": [
            {"hint_level": 1, "content": "Implement `__add__` to return a new `Money` instance rather than modifying self in place."},
            {"hint_level": 2, "content": "For `__hash__`, return `hash((self.amount, self.currency))` so instances can be stored in sets."},
            {"hint_level": 3, "content": "In `__eq__`, check `isinstance(other, Money)` first to prevent AttributeError."}
        ]
    },
    # Day 13 (day_id: 13): Consuming Web APIs & HTTP Requests
    {
        "id": 16,
        "day_id": 13,
        "task_key": "py_w2d6_task_gradebook_cli",
        "task_type": "write_code",
        "title": "Resilient HTTP API Client with Retry Backoff & Timeout Guards",
        "order_index": 1,
        "requires_concepts": ["py_v2_w2d6_http_requests", "py_v2_w2d6_rest_json", "py_v2_w2d6_api_resilience"],
        "statement": """### Scenario
You are writing a microservice client that queries an upstream REST API. Network latency spikes and transient HTTP 503 errors occur frequently. You need to implement an API caller that checks response status codes, handles timeouts, and implements exponential backoff.

### Learning Objective
Design a robust REST API consumption workflow with HTTP status code validation, JSON payload decoding, and retry logic.

### Requirements
Implement `query_upstream_with_retry(mock_endpoint_callable, max_retries=3)`:
1. `mock_endpoint_callable(attempt)` simulates an HTTP request returning a dict: `{"status_code": int, "data": dict | None, "error": str | None}`.
2. In each attempt:
   - If `status_code == 200`: Success! Print `[200 OK] Received payload: {data}` and return `data`.
   - If `status_code in (500, 502, 503, 504)`: Transient server error. Print `[Attempt {attempt}] HTTP {status_code} - Backing off...`.
   - If `status_code == 404`: Client error. Print `[404 Not Found] Aborting immediate retry.` and return None.
3. If all `max_retries` fail, print `[FAIL] Max retries exhausted.` and return None.
4. Execute with a mock callable that fails with 503 on attempts 1 and 2, and succeeds with 200 on attempt 3.

### Test Simulation
```python
attempt_counter = [0]
def mock_flaky_api(attempt):
    if attempt < 3:
        return {"status_code": 503, "data": None, "error": "Service Unavailable"}
    return {"status_code": 200, "data": {"user_id": 42, "role": "admin"}, "error": None}
```""",
        "verification_criteria": "Verifies HTTP status dispatching, transient retry loops, and fail-safe return values.",
        "starter_code": """def query_upstream_with_retry(mock_api_func, max_retries: int = 3):
    # TODO: Loop through attempts 1 to max_retries
    # TODO: Handle 200 (return data), 5xx (retry), and 4xx (abort)
    # TODO: Handle max retries exhaustion
    pass

if __name__ == "__main__":
    def mock_flaky_api(attempt):
        if attempt < 3:
            return {"status_code": 503, "data": None, "error": "Service Unavailable"}
        return {"status_code": 200, "data": {"user_id": 42, "role": "admin"}, "error": None}
        
    query_upstream_with_retry(mock_flaky_api, max_retries=3)
""",
        "reference_solution": """def query_upstream_with_retry(mock_api_func, max_retries: int = 3):
    for attempt in range(1, max_retries + 1):
        res = mock_api_func(attempt)
        status = res.get("status_code", 500)
        
        if status == 200:
            print(f"[200 OK] Received payload: {res.get('data')}")
            return res.get("data")
        elif 500 <= status < 600:
            print(f"[Attempt {attempt}] HTTP {status} - Backing off...")
        elif 400 <= status < 500:
            print(f"[{status} Not Found] Aborting immediate retry.")
            return None
            
    print("[FAIL] Max retries exhausted.")
    return None

if __name__ == "__main__":
    def mock_flaky_api(attempt):
        if attempt < 3:
            return {"status_code": 503, "data": None, "error": "Service Unavailable"}
        return {"status_code": 200, "data": {"user_id": 42, "role": "admin"}, "error": None}
        
    query_upstream_with_retry(mock_flaky_api, max_retries=3)
""",
        "expected_output": """[Attempt 1] HTTP 503 - Backing off...
[Attempt 2] HTTP 503 - Backing off...
[200 OK] Received payload: {'user_id': 42, 'role': 'admin'}""",
        "hints": [
            {"hint_level": 1, "content": "Iterate with `for attempt in range(1, max_retries + 1)`."},
            {"hint_level": 2, "content": "Differentiate between client errors (4xx: do not retry) and server errors (5xx: transient retry)."},
            {"hint_level": 3, "content": "On attempt 3, the mock returns status 200, so print the success message and return the data dict."}
        ]
    },
    # Day 14 (day_id: 14): Comprehensive Capstone: Personal Finance & Analytics CLI
    {
        "id": 17,
        "day_id": 14,
        "task_key": "py_w2d7_task_week2_synthesis",
        "task_type": "write_code",
        "title": "Comprehensive Capstone: Personal Finance Analytics CLI Engine",
        "order_index": 1,
        "requires_concepts": ["py_v2_w2d7_finance_model", "py_v2_w2d7_cli_engine", "py_v2_w2d7_capstone_report"],
        "statement": """### Scenario
You are delivering the Week 2 Capstone project for OpportunityAI: an end-to-end Personal Finance and Budget Analytics Engine that parses raw financial transactions, validates budgets, categorizes expenditures, and outputs executive financial health metrics.

### Learning Objective
Synthesize all 14 days of Python engineering: classes, OOP encapsulation, dictionaries, list comprehensions, exception validation, and formatted report output.

### Requirements
Implement `PersonalFinanceEngine`:
1. Class `Transaction`:
   - Attributes: `txn_id: str`, `category: str`, `amount: float`, `is_income: bool`.
2. Class `PersonalFinanceEngine`:
   - Attributes: `monthly_budget: float`.
   - Method `add_transaction(txn: Transaction)`: validates `txn.amount > 0` (raises `ValueError` otherwise).
   - Method `get_category_breakdown() -> dict[str, float]`: returns total expense by category (excluding income), rounded to 2 decimal places.
   - Method `compute_net_savings() -> float`: `total_income - total_expense`.
   - Method `generate_financial_health_report() -> dict`:
     - Computes `savings_rate = (net_savings / total_income) * 100` if total_income > 0 else 0.0.
     - Budget variance: `monthly_budget - total_expense`.
     - Prints formatted terminal report:
       ```
       === PERSONAL FINANCE EXECUTIVE AUDIT ===
       Monthly Budget: ${budget:.2f}
       Total Inflow (Income): ${income:.2f}
       Total Outflow (Expenses): ${expense:.2f}
       Net Savings: ${savings:.2f} (Savings Rate: {rate:.1f}%)
       Budget Status: [UNDER BUDGET | BUDGET EXCEEDED] (Variance: ${variance:.2f})
       Top Expense Category: {top_cat} (${top_amount:.2f})
       ========================================
       ```
     - Returns summary dictionary.

### Test Dataset
- Monthly Budget: $3,000.00
- Transactions:
  - `("TX1", "Salary", 4500.00, True)`
  - `("TX2", "Rent", 1400.00, False)`
  - `("TX3", "Groceries", 450.00, False)`
  - `("TX4", "Utilities", 180.00, False)`
  - `("TX5", "Entertainment", 220.00, False)`""",
        "verification_criteria": "Verifies end-to-end OOP integration, financial calculation accuracy, budget variance, and report formatting.",
        "starter_code": """class Transaction:
    def __init__(self, txn_id: str, category: str, amount: float, is_income: bool):
        self.txn_id = txn_id
        self.category = category
        self.amount = float(amount)
        self.is_income = is_income

class PersonalFinanceEngine:
    def __init__(self, monthly_budget: float):
        self.monthly_budget = float(monthly_budget)
        self.transactions: list[Transaction] = []

    def add_transaction(self, txn: Transaction):
        # TODO: Validate txn.amount > 0 and append to transactions
        pass

    def generate_financial_health_report(self) -> dict:
        # TODO: Compute total income, total expense, net savings, budget variance
        # TODO: Find top expense category
        # TODO: Print executive report and return summary dict
        pass

if __name__ == "__main__":
    engine = PersonalFinanceEngine(monthly_budget=3000.00)
    txns = [
        Transaction("TX1", "Salary", 4500.00, True),
        Transaction("TX2", "Rent", 1400.00, False),
        Transaction("TX3", "Groceries", 450.00, False),
        Transaction("TX4", "Utilities", 180.00, False),
        Transaction("TX5", "Entertainment", 220.00, False),
    ]
    for t in txns:
        engine.add_transaction(t)
    engine.generate_financial_health_report()
""",
        "reference_solution": """class Transaction:
    def __init__(self, txn_id: str, category: str, amount: float, is_income: bool):
        self.txn_id = txn_id
        self.category = category
        self.amount = float(amount)
        self.is_income = is_income

class PersonalFinanceEngine:
    def __init__(self, monthly_budget: float):
        self.monthly_budget = float(monthly_budget)
        self.transactions: list[Transaction] = []

    def add_transaction(self, txn: Transaction):
        if txn.amount <= 0:
            raise ValueError("Amount must be positive")
        self.transactions.append(txn)

    def generate_financial_health_report(self) -> dict:
        total_income = sum(t.amount for t in self.transactions if t.is_income)
        expenses = [t for t in self.transactions if not t.is_income]
        total_expense = sum(t.amount for t in expenses)
        net_savings = total_income - total_expense
        
        savings_rate = (net_savings / total_income * 100) if total_income > 0 else 0.0
        variance = self.monthly_budget - total_expense
        budget_status = "UNDER BUDGET" if variance >= 0 else "BUDGET EXCEEDED"
        
        cat_map = {}
        for t in expenses:
            cat_map[t.category] = cat_map.get(t.category, 0.0) + t.amount
            
        top_cat = sorted(cat_map.keys(), key=lambda c: (-cat_map[c], c))[0]
        top_amount = cat_map[top_cat]
        
        print("=== PERSONAL FINANCE EXECUTIVE AUDIT ===")
        print(f"Monthly Budget: ${self.monthly_budget:.2f}")
        print(f"Total Inflow (Income): ${total_income:.2f}")
        print(f"Total Outflow (Expenses): ${total_expense:.2f}")
        print(f"Net Savings: ${net_savings:.2f} (Savings Rate: {savings_rate:.1f}%)")
        print(f"Budget Status: {budget_status} (Variance: ${variance:.2f})")
        print(f"Top Expense Category: {top_cat} (${top_amount:.2f})")
        print("========================================")
        
        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "net_savings": net_savings,
            "savings_rate": round(savings_rate, 1),
            "variance": variance,
            "top_category": top_cat
        }

if __name__ == "__main__":
    engine = PersonalFinanceEngine(monthly_budget=3000.00)
    txns = [
        Transaction("TX1", "Salary", 4500.00, True),
        Transaction("TX2", "Rent", 1400.00, False),
        Transaction("TX3", "Groceries", 450.00, False),
        Transaction("TX4", "Utilities", 180.00, False),
        Transaction("TX5", "Entertainment", 220.00, False),
    ]
    for t in txns:
        engine.add_transaction(t)
    engine.generate_financial_health_report()
""",
        "expected_output": """=== PERSONAL FINANCE EXECUTIVE AUDIT ===
Monthly Budget: $3000.00
Total Inflow (Income): $4500.00
Total Outflow (Expenses): $2250.00
Net Savings: $2250.00 (Savings Rate: 50.0%)
Budget Status: UNDER BUDGET (Variance: $750.00)
Top Expense Category: Rent ($1400.00)
=======================================""",
        "hints": [
            {"hint_level": 1, "content": "Income is filtered with `t.is_income`, expenses with `not t.is_income`."},
            {"hint_level": 2, "content": "Total expenses = 1400 + 450 + 180 + 220 = 2250.00. Net savings = 4500 - 2250 = 2250.00."},
            {"hint_level": 3, "content": "Variance is `budget - expenses` = 3000 - 2250 = 750.00 (UNDER BUDGET). Top expense is Rent at $1400.00."}
        ]
    }
]
