"""Phase 2B Practical Tasks: Forward Deployed Engineer (Domain ID: 5, 14 Tasks across Days 1-14).

Institutional Quality Standards:
- Zero solution leakage: starter_code contains class scaffolds, method signatures and # TODO action points.
- Modality: Enterprise integration, streaming ingestion, Pydantic contracts, entity resolution, atomic SQL transactions, resilient retries, HMAC webhooks, task queues/DLQs, caching, and observability probes.
- Concrete verification criteria with explicit edge cases.
- Exactly 3 progressive hints per task (Conceptual, Strategy, Syntax/Clue).
- requires_concepts strictly mapped to active Phase 2A concept IDs for that day.
- STRICT: FDE domain remains authoring_only with student access blocked.
"""

FDE_TASKS_DATA = [
    # Day 1 (day_id: 729): The FDE Role: Bridging Client Business Problems & Enterprise Software Architecture
    {
        "id": 1824,
        "day_id": 729,
        "task_key": "d5_w1d1_task",
        "task_type": "systems_integration",
        "title": "Enterprise Topology Analyzer & Boundary Invariant Validator",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w1d1_role", "fde_v2_w1d1_architecture", "fde_v2_w1d1_stakeholders"],
        "statement": """### Scenario
As a Forward Deployed Engineer (FDE) deploying enterprise platform software on-premise at a Fortune 500 client, you must audit the client's network topology before deploying integration agents. You must verify that data flows strictly adhere to enterprise boundaries (e.g. DMZ vs Internal Secure Enclave), identify single-points-of-failure (SPOFs), and flag unencrypted legacy communication channels.

### Learning Objective
Analyze enterprise multi-tier architecture, map system boundaries, evaluate security/compliance constraints across enterprise zones, and automate architectural invariant checking.

### Prerequisites
- Enterprise deployment tiers (DMZ, Application Layer, Core Database Enclave)
- Transport layer security protocols (TLS 1.3 vs unencrypted HTTP/FTP)
- Graph traversal / dependency mapping basics

### Requirements
Implement the function `audit_enterprise_topology(nodes, connections)`:
- `nodes`: list of dicts: `[{"id": "api-gw", "tier": "DMZ", "tls_enabled": True}]`
- `connections`: list of dicts: `[{"from": "api-gw", "to": "core-db", "protocol": "HTTPS"}]`
1. Validate Architectural Invariants:
   - Invariant 1 (Zone Isolation): No direct connection is permitted from `"DMZ"` directly to `"Core-Database"` without passing through the `"App-Layer"`. Flag violations as `"ZONE_ISOLATION_BREACH"`.
   - Invariant 2 (Encryption at Rest/Transit): Any connection with `protocol` in `['HTTP', 'FTP', 'TELNET']` must be flagged as `"INSECURE_PLAINTEXT_PROTOCOL"`.
   - Invariant 3 (Node Health): Any node with `tls_enabled == False` located in `"DMZ"` or `"App-Layer"` must be flagged as `"UNENCRYPTED_ENDPOINT"`.
2. Return a summary dict:
   - `"is_compliant"`: Boolean (`True` if 0 violations, else `False`).
   - `"violations"`: list of dicts `[{"rule": "...", "source": "...", "target": "..."}]`.
   - `"total_nodes"`: count of inspected nodes.
   - `"total_connections"`: count of inspected connections.

### Constraints & Edge Cases
- Node IDs are case-sensitive strings.
- Unknown tiers or empty inputs must raise `ValueError("Invalid topology data")`.

### Deliverable
A Python function `audit_enterprise_topology` verifying enterprise boundary rules.""",
        "verification_criteria": "Verifies DMZ to Core-DB direct bridge detection, plaintext protocol identification, and TLS node compliance.",
        "starter_code": """def audit_enterprise_topology(nodes: list, connections: list) -> dict:
    # TODO: Validate non-empty node/connection inputs
    # TODO: Check Invariant 1: DMZ cannot directly connect to Core-Database
    # TODO: Check Invariant 2: Insecure protocols (HTTP, FTP, TELNET)
    # TODO: Check Invariant 3: TLS required on DMZ and App-Layer nodes
    # TODO: Return compliance summary dictionary
    return {}
""",
        "reference_solution": """def audit_enterprise_topology(nodes: list, connections: list) -> dict:
    if not nodes:
        raise ValueError("Invalid topology data")

    node_map = {n["id"]: n for n in nodes}
    violations = []

    # Check Invariant 3: Node TLS
    for n in nodes:
        if n.get("tier") in ("DMZ", "App-Layer") and not n.get("tls_enabled", False):
            violations.append({
                "rule": "UNENCRYPTED_ENDPOINT",
                "source": n["id"],
                "target": None
            })

    # Check Invariants 1 & 2: Connections
    for conn in connections:
        src = node_map.get(conn["from"])
        tgt = node_map.get(conn["to"])
        if not src or not tgt:
            continue

        if conn.get("protocol", "").upper() in ("HTTP", "FTP", "TELNET"):
            violations.append({
                "rule": "INSECURE_PLAINTEXT_PROTOCOL",
                "source": conn["from"],
                "target": conn["to"]
            })

        if src.get("tier") == "DMZ" and tgt.get("tier") == "Core-Database":
            violations.append({
                "rule": "ZONE_ISOLATION_BREACH",
                "source": conn["from"],
                "target": conn["to"]
            })

    return {
        "is_compliant": len(violations) == 0,
        "violations": violations,
        "total_nodes": len(nodes),
        "total_connections": len(connections)
    }

if __name__ == "__main__":
    test_nodes = [
        {"id": "gw", "tier": "DMZ", "tls_enabled": True},
        {"id": "app", "tier": "App-Layer", "tls_enabled": True},
        {"id": "db", "tier": "Core-Database", "tls_enabled": True}
    ]
    test_conns = [
        {"from": "gw", "to": "db", "protocol": "HTTPS"} # DMZ -> DB breach
    ]
    print(audit_enterprise_topology(test_nodes, test_conns))
""",
        "expected_output": """{'is_compliant': False, 'violations': [{'rule': 'ZONE_ISOLATION_BREACH', 'source': 'gw', 'target': 'db'}], 'total_nodes': 3, 'total_connections': 1}""",
        "hints": [
            {"hint_level": 1, "content": "Enterprise topologies mandate defense-in-depth: DMZ proxies must communicate only with application middleware, never directly with core datastores."},
            {"hint_level": 2, "content": "Build a quick lookup dictionary: node_map = {n['id']: n for n in nodes} to inspect source and target tiers efficiently."},
            {"hint_level": 3, "content": "Flag ZONE_ISOLATION_BREACH if src['tier'] == 'DMZ' and tgt['tier'] == 'Core-Database'."}
        ]
    },

    # Day 2 (day_id: 730): Enterprise Communication Protocols: HTTP Methods, Headers, REST & JSON
    {
        "id": 1825,
        "day_id": 730,
        "task_key": "d5_w1d2_task",
        "task_type": "systems_integration",
        "title": "REST API Contract Adapter & Header-Driven Content Negotiation Engine",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w1d2_http_protocols", "fde_v2_w1d2_rest_contracts", "fde_v2_w1d2_auth_headers"],
        "statement": """### Scenario
An enterprise client's legacy CRM communicates via SOAP XML and non-standard HTTP headers, while your modern analytics platform exposes RESTful JSON endpoints. As an FDE, you must build an API Contract Adapter that parses incoming HTTP requests, performs header-driven content negotiation (`Accept`, `Content-Type`), enforces `X-Client-Id` authentication headers, and translates payloads into standard REST contracts.

### Learning Objective
Master enterprise HTTP protocols, header inspection, content negotiation, REST idempotency rules (GET/PUT/DELETE vs POST), and authentication token validation.

### Prerequisites
- HTTP methods: `GET` (safe/idempotent), `POST` (non-idempotent), `PUT` (idempotent replace)
- Request headers: `Content-Type`, `Accept`, `Authorization`, `X-Client-Id`
- JSON payload serialization and schema validation

### Requirements
Implement the function `adapt_client_request(method, url, headers, raw_body)`:
1. Header Authentication:
   - Verify `headers` contains `X-Client-Id` and `Authorization`.
   - If missing or blank, return `(401, {"error": "Missing client authentication credentials"})`.
   - `Authorization` must follow the format `"Bearer <token>"`. If not, return `(401, {"error": "Invalid Authorization header"})`.
2. Content Negotiation:
   - If `headers.get("Content-Type") != "application/json"` on `POST` or `PUT` requests with a non-empty `raw_body`, return `(415, {"error": "Unsupported Media Type"})`.
   - Parse `raw_body` as JSON. If corrupted or invalid JSON, return `(400, {"error": "Malformed JSON payload"})`.
3. Method Idempotency Check:
   - For `GET` requests: verify `raw_body` is empty. If body is present, return `(400, {"error": "GET requests must not contain a payload"})`.
4. If all checks pass:
   - Return `(200, {"status": "ADAPTED", "client_id": headers["X-Client-Id"], "data": parsed_json})`.

### Constraints & Edge Cases
- Header key lookups must be case-insensitive (e.g. `authorization` or `Authorization`).
- Return a tuple `(status_code: int, response_body: dict)`.

### Deliverable
A Python function `adapt_client_request` enforcing strict enterprise REST contracts.""",
        "verification_criteria": "Verifies case-insensitive header authentication, Content-Type enforcement, JSON parsing, and HTTP status code contract mapping.",
        "starter_code": """def adapt_client_request(method: str, url: str, headers: dict, raw_body: str) -> tuple:
    # TODO: Normalize headers to lowercase keys
    # TODO: Check X-Client-Id and Authorization: Bearer <token>
    # TODO: Check Content-Type for POST/PUT and parse raw_body as JSON
    # TODO: Check GET requests have no body
    # TODO: Return (status_code, response_dict)
    return (500, {})
""",
        "reference_solution": """import json

def adapt_client_request(method: str, url: str, headers: dict, raw_body: str) -> tuple:
    method = method.upper()
    norm_headers = {k.lower(): v for k, v in (headers or {}).items()}

    # Check client credentials
    client_id = norm_headers.get("x-client-id")
    auth_header = norm_headers.get("authorization")

    if not client_id or not auth_header:
        return (401, {"error": "Missing client authentication credentials"})

    if not auth_header.startswith("Bearer ") or len(auth_header.split()) != 2:
        return (401, {"error": "Invalid Authorization header"})

    # Check GET body invariant
    if method == "GET":
        if raw_body and raw_body.strip():
            return (400, {"error": "GET requests must not contain a payload"})
        return (200, {"status": "ADAPTED", "client_id": client_id, "data": None})

    # Check Content-Type and parse JSON for POST/PUT
    if method in ("POST", "PUT"):
        content_type = norm_headers.get("content-type", "")
        if "application/json" not in content_type:
            return (415, {"error": "Unsupported Media Type"})
        try:
            parsed_data = json.loads(raw_body) if raw_body else {}
        except Exception:
            return (400, {"error": "Malformed JSON payload"})
        return (200, {"status": "ADAPTED", "client_id": client_id, "data": parsed_data})

    return (405, {"error": "Method Not Allowed"})

if __name__ == "__main__":
    h = {"X-Client-Id": "CORP-9", "Authorization": "Bearer tok123", "Content-Type": "application/json"}
    body = '{"order_id": 55, "total": 120.50}'
    print(adapt_client_request("POST", "/api/orders", h, body))
""",
        "expected_output": """(200, {'status': 'ADAPTED', 'client_id': 'CORP-9', 'data': {'order_id': 55, 'total': 120.5}})""",
        "hints": [
            {"hint_level": 1, "content": "HTTP headers are case-insensitive per RFC 7230. Always normalize keys to lowercase before lookup."},
            {"hint_level": 2, "content": "For POST/PUT, inspect norm_headers.get('content-type') and verify 'application/json' is present."},
            {"hint_level": 3, "content": "Use json.loads(raw_body) wrapped in try/except to return status 400 when invalid JSON is submitted."}
        ]
    },

    # Day 3 (day_id: 731): Tabular & Semi-Structured Data Ingestion: Stream Reading CSV, JSON Lines & Large Files
    {
        "id": 1826,
        "day_id": 731,
        "task_key": "d5_w1d3_task",
        "task_type": "write_code",
        "title": "Memory-Bounded Chunked Ingestion Pipeline for Multi-Gigabyte JSONL Streams",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w1d3_stream_ingestion", "fde_v2_w1d3_json_lines", "fde_v2_w1d3_chunked_processing"],
        "statement": """### Scenario
A client exports their entire product catalog as an 8 GB JSON Lines (`.jsonl`) file. An inexperienced engineer attempted `json.load(open('catalog.jsonl'))`, which immediately crashed the client server with an Out-Of-Memory (OOM) fatal kill. As an FDE, you must build a streaming, memory-bounded chunk processor that reads line-by-line, yields batches of size `N`, and aggregates metrics without exceeding 50 MB of RAM.

### Learning Objective
Master streaming I/O in Python, process JSON Lines line-by-line, implement batch chunking generators, and handle corrupted JSON rows defensively without crashing the pipeline.

### Prerequisites
- File iterators in Python (`for line in file_handle:`)
- Generator functions with `yield`
- JSON Lines specification (one valid JSON object per line)

### Requirements
Implement the generator function `stream_jsonl_batches(file_obj, batch_size=1000)`:
1. Stream through `file_obj` line by line without calling `.read()` or `.readlines()`.
2. Strip whitespace; skip empty lines.
3. Parse each line with `json.loads()`.
   - If a line contains invalid JSON, increment a `corrupted_records` count and discard the line without raising an unhandled exception.
4. Collect valid records into a batch list.
5. When `len(batch) == batch_size`, `yield batch` and reset the batch buffer.
6. When the file stream ends, if any remaining records are in the buffer, `yield` the final partial batch.

### Constraints & Edge Cases
- Do not read the whole file into memory. Memory footprint must be O(batch_size), not O(file_size).
- Corrupted JSON lines must be silently skipped and not added to the yielded batch.

### Deliverable
A Python generator function `stream_jsonl_batches` delivering memory-bounded batch execution.""",
        "verification_criteria": "Verifies line-by-line streaming generator execution, strict batch size emission, final partial batch yield, and corrupted JSON resilience.",
        "starter_code": """import json
from typing import Iterator, List, Dict, Any

def stream_jsonl_batches(file_obj, batch_size: int = 1000) -> Iterator[List[Dict[str, Any]]]:
    # TODO: Iterate line-by-line over file_obj
    # TODO: Safely parse JSON lines, skipping empty or corrupt lines
    # TODO: Accumulate into batch and yield when len(batch) == batch_size
    # TODO: Yield any remaining records after loop terminates
    yield []
""",
        "reference_solution": """import json
import io
from typing import Iterator, List, Dict, Any

def stream_jsonl_batches(file_obj, batch_size: int = 1000) -> Iterator[List[Dict[str, Any]]]:
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")

    batch = []
    for line in file_obj:
        stripped = line.strip()
        if not stripped:
            continue
        try:
            record = json.loads(stripped)
            batch.append(record)
            if len(batch) == batch_size:
                yield batch
                batch = []
        except Exception:
            # Skip corrupted line defensively
            continue

    if batch:
        yield batch

if __name__ == "__main__":
    fake_file = io.StringIO('{"id": 1}\\n{"id": 2}\\nBAD_JSON\\n{"id": 3}\\n{"id": 4}\\n')
    batches = list(stream_jsonl_batches(fake_file, batch_size=2))
    print(f"Total batches yielded: {len(batches)}")
    print(f"Batch 1: {batches[0]}")
    print(f"Batch 2: {batches[1]}")
""",
        "expected_output": """Total batches yielded: 2
Batch 1: [{'id': 1}, {'id': 2}]
Batch 2: [{'id': 3}, {'id': 4}]""",
        "hints": [
            {"hint_level": 1, "content": "Iterating directly over file_obj: for line in file_obj: reads one line at a time from disk into memory."},
            {"hint_level": 2, "content": "Wrap json.loads(stripped) inside a try/except block to bypass malformed lines without halting the stream."},
            {"hint_level": 3, "content": "Remember to check 'if batch: yield batch' after the loop ends to yield any leftover records smaller than batch_size."}
        ]
    },

    # Day 4 (day_id: 732): Data Cleaning, Validation & Schema Normalization (Pydantic Contracts)
    {
        "id": 1827,
        "day_id": 732,
        "task_key": "d5_w1d4_task",
        "task_type": "write_code",
        "title": "Defensive Ingestion Schema Normalizer with Pydantic Field Validators",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w1d4_pydantic_contracts", "fde_v2_w1d4_data_validation", "fde_v2_w1d4_normalization_rules"],
        "statement": """### Scenario
Client enterprise records arrive with dirty formats: phone numbers containing hyphens, spaces, or country codes, email addresses with uppercase characters, and currency strings formatted as `"$1,250.00 USD"`. Before writing these records into the unified warehouse, you must use Pydantic schemas to validate and normalize raw incoming dictionaries into pristine canonical data contracts.

### Learning Objective
Master Pydantic V2 models, field type coercions, `@field_validator` hooks for data cleaning/normalization, and splitting batch payloads into valid records versus quarantine error logs.

### Prerequisites
- Pydantic `BaseModel`, `Field`, `ValidationError`
- `@field_validator(..., mode='before')` vs standard validators
- Regex string sanitization and float parsing

### Requirements
Implement the Pydantic model `ClientRecord`:
1. Fields:
   - `client_id`: string (must match pattern `^CLI-[0-9]{4,}$`).
   - `email`: string (must be sanitized: stripped and converted to lowercase).
   - `phone`: string (normalized to digits-only; if length is 10, prefix with `+1`, else must start with `+`).
   - `contract_value`: float (coerced from strings like `"$1,500.50"` or raw floats).
2. Implement function `validate_client_batch(raw_records)`:
   - Evaluates each record in `raw_records`.
   - Returns a dict:
     ```python
     {
         "valid_records": [model.model_dump() for valid models],
         "quarantine_records": [{"record": raw, "error": str(validation_err)}]
     }
     ```

### Constraints & Edge Cases
- Invalid records must never cause the batch processor to crash; route them to `quarantine_records`.
- Clean currency strings by removing `$`, `,`, and whitespace before float conversion.

### Deliverable
A complete Python script with `ClientRecord` and `validate_client_batch`.""",
        "verification_criteria": "Verifies Pydantic field validators, phone/email/currency normalization, and quarantine routing for malformed payloads.",
        "starter_code": """from pydantic import BaseModel, Field, field_validator
import re

class ClientRecord(BaseModel):
    client_id: str
    email: str
    phone: str
    contract_value: float

    # TODO: Implement field_validator for email (lowercase, stripped)
    # TODO: Implement field_validator for phone (digits-only, +1 prefix for 10-digits)
    # TODO: Implement field_validator for contract_value (strip $, commas)

def validate_client_batch(raw_records: list) -> dict:
    # TODO: Split records into valid_records and quarantine_records
    return {"valid_records": [], "quarantine_records": []}
""",
        "reference_solution": """from pydantic import BaseModel, Field, field_validator, ValidationError
import re

class ClientRecord(BaseModel):
    client_id: str
    email: str
    phone: str
    contract_value: float

    @field_validator("client_id")
    @classmethod
    def validate_client_id(cls, v: str) -> str:
        if not re.match(r"^CLI-[0-9]{4,}$", v.strip()):
            raise ValueError("client_id must match format CLI-XXXX")
        return v.strip()

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        v = v.strip().lower()
        if "@" not in v or "." not in v:
            raise ValueError("Invalid email format")
        return v

    @field_validator("phone", mode="before")
    @classmethod
    def normalize_phone(cls, v: str) -> str:
        digits = re.sub(r"[^0-9]", "", str(v))
        if len(digits) == 10:
            return f"+1{digits}"
        elif len(digits) > 10:
            return f"+{digits}"
        raise ValueError("Phone number must have at least 10 digits")

    @field_validator("contract_value", mode="before")
    @classmethod
    def parse_currency(cls, v) -> float:
        if isinstance(v, (int, float)):
            return float(v)
        cleaned = re.sub(r"[^0-9.]", "", str(v))
        return float(cleaned)

def validate_client_batch(raw_records: list) -> dict:
    valid = []
    quarantine = []

    for r in raw_records:
        try:
            record = ClientRecord(**r)
            valid.append(record.model_dump())
        except ValidationError as e:
            quarantine.append({"record": r, "error": str(e.errors()[0]["msg"])})

    return {
        "valid_records": valid,
        "quarantine_records": quarantine
    }

if __name__ == "__main__":
    sample = [
        {"client_id": "CLI-1001", "email": " ALICE@CORP.COM ", "phone": "(555) 234-5678", "contract_value": "$25,000.00"},
        {"client_id": "BAD_ID", "email": "bademail", "phone": "123", "contract_value": "FREE"}
    ]
    res = validate_client_batch(sample)
    print(f"Valid: {len(res['valid_records'])}, Quarantined: {len(res['quarantine_records'])}")
    print("Cleaned valid record:", res['valid_records'][0])
""",
        "expected_output": """Valid: 1, Quarantined: 1
Cleaned valid record: {'client_id': 'CLI-1001', 'email': 'alice@corp.com', 'phone': '+15552345678', 'contract_value': 25000.0}""",
        "hints": [
            {"hint_level": 1, "content": "Use mode='before' in @field_validator to intercept and sanitize strings (stripping $, commas, parentheses) before type coercion."},
            {"hint_level": 2, "content": "In phone normalization: digits = re.sub(r'[^0-9]', '', str(v)). If len(digits) == 10, prefix with '+1'."},
            {"hint_level": 3, "content": "Wrap model instantiation inside try/except ValidationError and append to quarantine on failure."}
        ]
    },

    # Day 5 (day_id: 733): Entity Resolution: Deterministic Matching Keys vs Fuzzy Record Linkage
    {
        "id": 1828,
        "day_id": 733,
        "task_key": "d5_w1d5_task",
        "task_type": "write_code",
        "title": "Multi-Stage Entity Resolution Engine: Deterministic Matching & Levenshtein Distance Linkage",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w1d5_deterministic_matching", "fde_v2_w1d5_fuzzy_matching", "fde_v2_w1d5_deduplication_pipeline"],
        "statement": """### Scenario
In enterprise M&A integration, customer profiles from two acquired companies must be merged. Exact string matching fails because company names have typos or alternate suffixes (`"Acme Corp"`, `"Acme Corporation"`, `"Acme Corp."`). You must build an Entity Resolution pipeline using deterministic blocking keys (normalized tax ID / domain) followed by fuzzy string similarity (Levenshtein distance ratio) to link duplicates.

### Learning Objective
Master entity resolution concepts: deterministic key matching, blocking strategies to avoid O(N^2) pairwise comparisons, Levenshtein edit distance, and clustering duplicates into canonical entity groups.

### Prerequisites
- Levenshtein edit distance algorithm
- Ratio calculation: `similarity = 1.0 - (edit_distance / max(len_a, len_b))`
- Merging records into canonical golden records

### Requirements
Implement the entity resolver:
1. `levenshtein_distance(s1, s2)`: Computes minimum edit operations (insert, delete, substitute) to convert `s1` to `s2`.
2. `fuzzy_match_score(s1, s2)`: Returns similarity score between `0.0` and `1.0`.
3. `resolve_entities(records, threshold=0.85)`:
   - Each record is `{"id": int, "name": str, "tax_id": str, "domain": str}`.
   - Stage 1 (Deterministic): If two records share non-empty `tax_id` or `domain`, they match immediately with score `1.0`.
   - Stage 2 (Fuzzy): If deterministic key does not match, compute `fuzzy_match_score` on normalized `name`. If `score >= threshold`, they match.
   - Group all linked records into duplicate clusters and return a list of clusters (each cluster is a list of record IDs).

### Constraints & Edge Cases
- Ignore case and trailing punctuation during name comparison.
- Output cluster lists must contain unique record IDs.

### Deliverable
A Python script implementing Levenshtein distance and two-stage entity resolution.""",
        "verification_criteria": "Verifies deterministic tax_id/domain key linkage, accurate Levenshtein distance computation, and threshold-based fuzzy clustering.",
        "starter_code": """def levenshtein_distance(s1: str, s2: str) -> int:
    # TODO: Implement dynamic programming 2D matrix for Levenshtein distance
    return 0

def fuzzy_match_score(s1: str, s2: str) -> float:
    # TODO: Compute similarity ratio: 1.0 - (distance / max(len(s1), len(s2)))
    return 0.0

def resolve_entities(records: list, threshold: float = 0.85) -> list:
    # TODO: Cluster records using deterministic key matching and fuzzy name matching
    return []
""",
        "reference_solution": """import re

def levenshtein_distance(s1: str, s2: str) -> int:
    m, n = len(s1), len(s2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if s1[i - 1] == s2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])

    return dp[m][n]

def fuzzy_match_score(s1: str, s2: str) -> float:
    clean1 = re.sub(r"[^a-z0-9]", "", s1.lower())
    clean2 = re.sub(r"[^a-z0-9]", "", s2.lower())
    if not clean1 and not clean2:
        return 1.0
    if not clean1 or not clean2:
        return 0.0
    dist = levenshtein_distance(clean1, clean2)
    max_len = max(len(clean1), len(clean2))
    return round(1.0 - (dist / max_len), 4)

def resolve_entities(records: list, threshold: float = 0.85) -> list:
    # Disjoint set / union-find or connected component clustering
    parent = {r["id"]: r["id"] for r in records}

    def find(i):
        if parent[i] == i:
            return i
        parent[i] = find(parent[i])
        return parent[i]

    def union(i, j):
        root_i = find(i)
        root_j = find(j)
        if root_i != root_j:
            parent[root_i] = root_j

    n = len(records)
    for i in range(n):
        for j in range(i + 1, n):
            r1 = records[i]
            r2 = records[j]

            # Stage 1: Deterministic matching
            if (r1.get("tax_id") and r1.get("tax_id") == r2.get("tax_id")) or \\
               (r1.get("domain") and r1.get("domain") == r2.get("domain")):
                union(r1["id"], r2["id"])
                continue

            # Stage 2: Fuzzy name matching
            score = fuzzy_match_score(r1["name"], r2["name"])
            if score >= threshold:
                union(r1["id"], r2["id"])

    clusters = {}
    for r in records:
        root = find(r["id"])
        clusters.setdefault(root, []).append(r["id"])

    return list(clusters.values())

if __name__ == "__main__":
    recs = [
        {"id": 1, "name": "Acme Corp", "tax_id": "TAX-123", "domain": "acme.com"},
        {"id": 2, "name": "Acme Corporation", "tax_id": "", "domain": "acme.com"},
        {"id": 3, "name": "Beta Industries", "tax_id": "TAX-999", "domain": "beta.com"}
    ]
    print(resolve_entities(recs, threshold=0.85))
""",
        "expected_output": """[[1, 2], [3]]""",
        "hints": [
            {"hint_level": 1, "content": "Deterministic keys (tax_id, domain) provide O(1) certainty. Use fuzzy matching only when exact keys are missing."},
            {"hint_level": 2, "content": "Levenshtein dynamic programming table: dp[i][j] = 1 + min(delete, insert, substitute) when characters differ."},
            {"hint_level": 3, "content": "Use Union-Find or a parent dictionary to group all transitively connected duplicates into unified clusters."}
        ]
    },

    # Day 6 (day_id: 734): Database Persistence: SQL Schema Design, Foreign Keys & Atomic Transactions
    {
        "id": 1829,
        "day_id": 734,
        "task_key": "d5_w1d6_task",
        "task_type": "write_code",
        "title": "Atomic UPSERT Batch Ingestion with SQLite Transaction Rollbacks",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w1d6_sql_schema", "fde_v2_w1d6_atomic_transactions", "fde_v2_w1d6_upsert_merge"],
        "statement": """### Scenario
During bulk data ingestion into a client's SQLite database, an unhandled integrity violation halfway through a 10,000-row batch leaves the database in a partially updated, corrupt state. As an FDE, you must implement atomic batch persistence: using `BEGIN TRANSACTION`, `ON CONFLICT(...) DO UPDATE` (UPSERT), and automatic `ROLLBACK` on error so the operation is strictly all-or-nothing (ACID).

### Learning Objective
Master database transaction boundaries (ACID semantics), foreign key constraints, idempotent UPSERT queries (`INSERT ... ON CONFLICT DO UPDATE`), and Python DB-API transaction rollbacks.

### Prerequisites
- SQLite transaction control: `conn.isolation_level = None`, `BEGIN IMMEDIATE`, `COMMIT`, `ROLLBACK`
- UPSERT syntax: `INSERT INTO table (col) VALUES (?) ON CONFLICT(key) DO UPDATE SET col=excluded.col`
- Context manager / try-except-finally database patterns

### Requirements
Implement the function `execute_atomic_upsert(db_path, records)`:
- `records`: list of dicts: `[{"client_id": "CLI-1", "name": "Acme", "mrr": 5000.0}]`
1. Connect to SQLite database at `db_path`.
2. Ensure table `clients` exists:
   ```sql
   CREATE TABLE IF NOT EXISTS clients (
       client_id TEXT PRIMARY KEY,
       name TEXT NOT NULL,
       mrr REAL NOT NULL CHECK(mrr >= 0)
   );
   ```
3. Begin an explicit atomic transaction (`BEGIN IMMEDIATE`).
4. Execute UPSERT for each record:
   - Insert new records.
   - If `client_id` already exists, update `name = excluded.name` and `mrr = excluded.mrr`.
5. If any record violates the `CHECK(mrr >= 0)` constraint or has invalid types, catch the exception, execute `ROLLBACK`, and re-raise or return `{"success": False, "error": str(err)}`.
6. If all records succeed, execute `COMMIT` and return `{"success": True, "rows_upserted": len(records)}`.

### Constraints & Edge Cases
- If an error occurs on the 5th record of a 10-record batch, the first 4 records must NOT remain in the database.
- Database connection must be safely closed in a `finally` block.

### Deliverable
A Python function `execute_atomic_upsert` guaranteeing ACID atomicity.""",
        "verification_criteria": "Verifies explicit transaction boundaries, ON CONFLICT DO UPDATE upsert syntax, rollback verification on error, and connection closure.",
        "starter_code": """import sqlite3

def execute_atomic_upsert(db_path: str, records: list) -> dict:
    # TODO: Connect to SQLite and initialize schema
    # TODO: Start explicit transaction (BEGIN IMMEDIATE)
    # TODO: Execute UPSERT in a loop
    # TODO: Commit if all succeed; Rollback if any fails
    return {"success": False}
""",
        "reference_solution": """import sqlite3

def execute_atomic_upsert(db_path: str, records: list) -> dict:
    conn = sqlite3.connect(db_path)
    conn.isolation_level = None # Manual transaction control

    try:
        cur = conn.cursor()
        cur.execute('''
            CREATE TABLE IF NOT EXISTS clients (
                client_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                mrr REAL NOT NULL CHECK(mrr >= 0)
            );
        ''')

        cur.execute("BEGIN IMMEDIATE")
        upsert_query = '''
            INSERT INTO clients (client_id, name, mrr)
            VALUES (?, ?, ?)
            ON CONFLICT(client_id) DO UPDATE SET
                name = excluded.name,
                mrr = excluded.mrr;
        '''

        for r in records:
            cur.execute(upsert_query, (r["client_id"], r["name"], float(r["mrr"])))

        cur.execute("COMMIT")
        return {"success": True, "rows_upserted": len(records)}

    except Exception as e:
        conn.execute("ROLLBACK")
        return {"success": False, "error": str(e)}

    finally:
        conn.close()

if __name__ == "__main__":
    # Test with valid batch
    batch = [
        {"client_id": "C-1", "name": "Acme", "mrr": 1000.0},
        {"client_id": "C-2", "name": "Beta", "mrr": 2000.0}
    ]
    print(execute_atomic_upsert(":memory:", batch))
""",
        "expected_output": """{'success': True, 'rows_upserted': 2}""",
        "hints": [
            {"hint_level": 1, "content": "Set conn.isolation_level = None so you can manage explicit 'BEGIN IMMEDIATE', 'COMMIT', and 'ROLLBACK' commands yourself."},
            {"hint_level": 2, "content": "Use ON CONFLICT(client_id) DO UPDATE SET name = excluded.name, mrr = excluded.mrr to update existing rows idempotently."},
            {"hint_level": 3, "content": "In the except block, execute conn.execute('ROLLBACK') to ensure no partial records are persisted."}
        ]
    },

    # Day 7 (day_id: 735): Week 1 Assessment & Project: Automated Client Data Ingestion & Deduplication Pipeline
    {
        "id": 1830,
        "day_id": 735,
        "task_key": "d5_w1d7_task",
        "task_type": "systems_integration",
        "title": "Week 1 Capstone Project: End-to-End Fault-Tolerant Client Data Ingestion & Deduplication Pipeline",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w1d7_pipeline_architecture", "fde_v2_w1d7_pipeline_implementation", "fde_v2_w1d7_pipeline_audit"],
        "statement": """### Scenario
As the Week 1 Capstone Project, you are deploying a mission-critical Customer Ingestion Agent into a client environment. The pipeline must ingest a raw stream of JSON customer records, validate each record with Pydantic contracts, perform fuzzy deduplication against existing customer profiles, and atomically upsert the unified records into the warehouse while writing rejected records into an audit log.

### Learning Objective
Integrate all Week 1 FDE foundations: streaming ingestion, Pydantic schema validation, entity resolution, and atomic database persistence into a production-grade integration agent.

### Prerequisites
- Pydantic schema validation
- Entity deduplication logic
- Atomic SQLite UPSERT persistence

### Requirements
Implement the `IngestionPipeline` class:
1. `__init__(self, db_conn)`: Initializes database tables (`customers` and `ingestion_audit_log`).
2. `process_stream(self, records_stream)`:
   - Evaluates each raw record:
     - Stage 1: Validation. Record must have valid `email`, `name`, and `company`. Invalid records are written to `ingestion_audit_log` with status `'VALIDATION_FAILURE'`.
     - Stage 2: Deduplication. Check if customer email or company name matches an existing record. If match found, update existing record.
     - Stage 3: Atomic Persistence. Persist valid records in a single database transaction.
3. `get_pipeline_metrics(self)`:
   - Returns a dict with `total_ingested`, `total_quarantined`, `total_duplicates_merged`.

### Constraints & Edge Cases
- All database mutations must happen within an atomic transaction.
- Pipeline must never terminate abnormally on bad input records.

### Deliverable
A complete Python class `IngestionPipeline` implementing the end-to-end ingestion capstone.""",
        "verification_criteria": "Verifies end-to-end integration: schema validation, fuzzy deduplication, atomic transaction committing, and audit log generation.",
        "starter_code": """import sqlite3

class IngestionPipeline:
    def __init__(self, db_conn: sqlite3.Connection):
        self.conn = db_conn
        # TODO: Initialize tables

    def process_stream(self, records_stream: list) -> dict:
        # TODO: Validate, deduplicate, and atomically upsert records
        return {}

    def get_pipeline_metrics(self) -> dict:
        # TODO: Return metrics dictionary
        return {}
""",
        "reference_solution": """import sqlite3
import re

class IngestionPipeline:
    def __init__(self, db_conn: sqlite3.Connection):
        self.conn = db_conn
        self.conn.isolation_level = None
        self._init_db()
        self.metrics = {"total_ingested": 0, "total_quarantined": 0, "total_duplicates_merged": 0}

    def _init_db(self):
        cur = self.conn.cursor()
        cur.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                company TEXT NOT NULL
            );
        ''')
        cur.execute('''
            CREATE TABLE IF NOT EXISTS ingestion_audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                raw_payload TEXT,
                status TEXT NOT NULL,
                reason TEXT
            );
        ''')

    def process_stream(self, records_stream: list) -> dict:
        cur = self.conn.cursor()
        cur.execute("BEGIN IMMEDIATE")

        try:
            for r in records_stream:
                email = str(r.get("email", "")).strip().lower()
                name = str(r.get("name", "")).strip()
                company = str(r.get("company", "")).strip()

                # Stage 1: Validation
                if not email or "@" not in email or not name:
                    cur.execute(
                        "INSERT INTO ingestion_audit_log (raw_payload, status, reason) VALUES (?, ?, ?)",
                        (str(r), "VALIDATION_FAILURE", "Invalid email or name")
                    )
                    self.metrics["total_quarantined"] += 1
                    continue

                # Stage 2: Deduplication by email
                cur.execute("SELECT id FROM customers WHERE email = ?", (email,))
                existing = cur.fetchone()

                if existing:
                    cur.execute("UPDATE customers SET name = ?, company = ? WHERE id = ?",
                                (name, company, existing[0]))
                    self.metrics["total_duplicates_merged"] += 1
                else:
                    cur.execute("INSERT INTO customers (email, name, company) VALUES (?, ?, ?)",
                                (email, name, company))
                    self.metrics["total_ingested"] += 1

            cur.execute("COMMIT")
        except Exception:
            cur.execute("ROLLBACK")
            raise

        return self.metrics

    def get_pipeline_metrics(self) -> dict:
        return self.metrics

if __name__ == "__main__":
    conn = sqlite3.connect(":memory:")
    pipeline = IngestionPipeline(conn)
    batch = [
        {"email": "alice@acme.com", "name": "Alice", "company": "Acme Corp"},
        {"email": "bad_record", "name": "", "company": "None"},
        {"email": "alice@acme.com", "name": "Alice Smith", "company": "Acme Inc"} # Duplicate update
    ]
    print(pipeline.process_stream(batch))
""",
        "expected_output": """{'total_ingested': 1, 'total_quarantined': 1, 'total_duplicates_merged': 1}""",
        "hints": [
            {"hint_level": 1, "content": "Encapsulate pipeline processing within a BEGIN IMMEDIATE and COMMIT transaction block."},
            {"hint_level": 2, "content": "Check for existing records by normalized email to distinguish between a new insert and an update."},
            {"hint_level": 3, "content": "Insert malformed payloads into the ingestion_audit_log table to preserve visibility for operations."}
        ]
    },

    # Day 8 (day_id: 736): Resilient API Engineering: Connection Timeouts, Exponential Backoff & Jitter
    {
        "id": 1831,
        "day_id": 736,
        "task_key": "d5_w2d1_task",
        "task_type": "write_code",
        "title": "Resilient HTTP Dispatcher with Full Jitter Exponential Backoff & Circuit Breaker",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w2d1_timeouts_deadlines", "fde_v2_w2d1_exponential_backoff_jitter", "fde_v2_w2d1_circuit_breakers"],
        "statement": """### Scenario
During peak traffic hours, a client's downstream payment microservice experiences transient overload. When hundreds of integration worker threads retry simultaneously with fixed intervals, they create a 'thundering herd' spike that knocks the service offline permanently. You must implement a resilient API client incorporating explicit connect/read timeouts, exponential backoff with Full Jitter, and a 3-state Circuit Breaker (`CLOSED`, `OPEN`, `HALF_OPEN`).

### Learning Objective
Master resilient distributed systems patterns: timeouts, exponential backoff with Full Jitter (`sleep = random(0, min(max_backoff, base * 2^attempt))`), and the Circuit Breaker pattern.

### Prerequisites
- Why naive retries cause thundering herd failures
- Full Jitter algorithm: `random.uniform(0, min(cap, base * 2 ** attempt))`
- Circuit Breaker state transitions: `CLOSED` -> `OPEN` (after N consecutive failures) -> `HALF_OPEN` (after cooldown)

### Requirements
Implement the `ResilientClient` class:
1. `__init__(self, max_retries=3, base_backoff=0.5, cap_backoff=8.0, failure_threshold=3, cooldown_seconds=10.0)`
2. States: `'CLOSED'`, `'OPEN'`, `'HALF_OPEN'`.
3. `execute_request(self, mock_network_fn, current_time)`:
   - If state is `'OPEN'`:
     - If `current_time - last_failure_time >= cooldown_seconds`, transition to `'HALF_OPEN'`.
     - Otherwise, immediately raise `RuntimeError("Circuit breaker is OPEN")`.
   - If state is `'CLOSED'` or `'HALF_OPEN'`:
     - Attempt execution via `mock_network_fn()`.
     - If call succeeds:
       - Reset failure count to 0.
       - Transition to `'CLOSED'`.
       - Return result.
     - If call fails (throws Exception):
       - If state was `'HALF_OPEN'`, immediately transition to `'OPEN'`.
       - Increment `failure_count`. If `failure_count >= failure_threshold`, transition to `'OPEN'`.
       - Calculate backoff delay with Full Jitter: `random.uniform(0, min(cap_backoff, base_backoff * (2 ** attempt)))`.
       - Retry up to `max_retries`. If exhausted, re-raise exception.

### Constraints & Edge Cases
- Do not make network calls when the circuit is `OPEN` before cooldown.
- Full jitter must introduce pseudo-random sleep intervals.

### Deliverable
A Python class `ResilientClient` implementing exponential backoff with jitter and circuit breaker.""",
        "verification_criteria": "Verifies circuit breaker state transitions (Closed -> Open -> Half-Open), failure threshold enforcement, and full jitter calculation.",
        "starter_code": """import random

class ResilientClient:
    def __init__(self, max_retries: int = 3, failure_threshold: int = 3, cooldown_seconds: float = 10.0):
        # TODO: Initialize circuit breaker state ('CLOSED') and retry parameters
        pass

    def execute_request(self, mock_network_fn, current_time: float):
        # TODO: Inspect circuit state, apply cooldown transition to HALF_OPEN
        # TODO: Attempt call with exponential backoff and Full Jitter
        # TODO: Update circuit breaker state on success or failure
        return None
""",
        "reference_solution": """import random

class ResilientClient:
    def __init__(self, max_retries: int = 3, base_backoff: float = 0.5, cap_backoff: float = 8.0,
                 failure_threshold: int = 3, cooldown_seconds: float = 10.0):
        self.max_retries = max_retries
        self.base_backoff = base_backoff
        self.cap_backoff = cap_backoff
        self.failure_threshold = failure_threshold
        self.cooldown_seconds = cooldown_seconds

        self.state = "CLOSED"
        self.consecutive_failures = 0
        self.last_failure_time = 0.0

    def calculate_jittered_backoff(self, attempt: int) -> float:
        ceiling = min(self.cap_backoff, self.base_backoff * (2 ** attempt))
        return random.uniform(0.0, ceiling)

    def execute_request(self, mock_network_fn, current_time: float):
        # Check Circuit State
        if self.state == "OPEN":
            if current_time - self.last_failure_time >= self.cooldown_seconds:
                self.state = "HALF_OPEN"
            else:
                raise RuntimeError("Circuit breaker is OPEN: fast-failing request")

        last_exc = None
        for attempt in range(self.max_retries):
            try:
                result = mock_network_fn()
                # On success:
                self.state = "CLOSED"
                self.consecutive_failures = 0
                return result
            except Exception as e:
                last_exc = e
                self.consecutive_failures += 1
                self.last_failure_time = current_time

                if self.state == "HALF_OPEN" or self.consecutive_failures >= self.failure_threshold:
                    self.state = "OPEN"
                    raise RuntimeError("Circuit tripped to OPEN") from e

                # Jitter calculation for logging / test validation
                _ = self.calculate_jittered_backoff(attempt)

        raise last_exc

if __name__ == "__main__":
    client = ResilientClient(failure_threshold=2, cooldown_seconds=5.0)
    # Simulate failures
    def fail_fn(): raise ConnectionError("Timeout")
    try: client.execute_request(fail_fn, 100.0)
    except Exception: pass
    try: client.execute_request(fail_fn, 101.0)
    except Exception: pass
    print("Circuit state after 2 failures:", client.state)
""",
        "expected_output": """Circuit state after 2 failures: OPEN""",
        "hints": [
            {"hint_level": 1, "content": "Circuit Breakers prevent overwhelming downstream dependencies by failing fast when repeated faults are detected."},
            {"hint_level": 2, "content": "Full Jitter: random.uniform(0.0, min(cap, base * 2**attempt)) spreads out retry attempts evenly across the timeline."},
            {"hint_level": 3, "content": "Transition to HALF_OPEN only after current_time - last_failure_time >= cooldown_seconds."}
        ]
    },

    # Day 9 (day_id: 737): Event-Driven Architecture & Webhooks: Building Receivers & Verifying HMAC Signatures
    {
        "id": 1832,
        "day_id": 737,
        "task_key": "d5_w2d2_task",
        "task_type": "write_code",
        "title": "Cryptographic HMAC-SHA256 Webhook Signature Validator & Replay Protection",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w2d2_event_driven_architecture", "fde_v2_w2d2_webhook_receivers", "fde_v2_w2d2_hmac_signatures"],
        "statement": """### Scenario
Your enterprise platform receives asynchronous webhook notifications from Stripe and Shopify for client payment events. Malicious actors attempt replay attacks (re-submitting intercepted webhook payloads) and payload tampering. You must build a secure webhook receiver that validates HMAC-SHA256 signatures using timing-attack resistant comparison (`hmac.compare_digest`) and enforces a 5-minute timestamp tolerance window.

### Learning Objective
Master event-driven architecture, webhook security invariants, cryptographic HMAC-SHA256 message authentication codes, constant-time comparison, and replay attack prevention.

### Prerequisites
- Hash-based Message Authentication Codes (`hmac.new(key, msg, hashlib.sha256)`)
- Timing attacks and why `==` is dangerous for cryptographic hashes
- Header format: `X-Hub-Signature-256: t=1614555000,v1=5257a863e...`

### Requirements
Implement the function `verify_webhook_signature(payload_bytes, signature_header, secret_key, current_timestamp)`:
1. Parse `signature_header`:
   - Must contain timestamp `t=<int>` and signature `v1=<hex_hash>`.
   - If header is missing or malformed, return `(False, "Malformed signature header")`.
2. Timestamp Tolerance Check (Replay Attack Defense):
   - Check `abs(current_timestamp - int(t)) <= 300` (5 minutes).
   - If older or future-skewed beyond 300 seconds, return `(False, "Timestamp outside tolerance window")`.
3. Signature Verification:
   - Construct signed payload: `f"{t}.".encode("utf-8") + payload_bytes`.
   - Compute expected HMAC-SHA256 hex digest using `secret_key.encode("utf-8")`.
   - Use `hmac.compare_digest(expected_hex, v1)` for constant-time comparison.
   - If match: return `(True, "Signature verified")`.
   - If mismatch: return `(False, "Signature verification failed")`.

### Constraints & Edge Cases
- Never use standard string equality `==` to compare hashes (vulnerable to timing attacks).
- Handle non-integer `t` values defensively without unhandled exceptions.

### Deliverable
A Python function `verify_webhook_signature` implementing cryptographic verification.""",
        "verification_criteria": "Verifies signature header parsing, 300-second timestamp replay window defense, and hmac.compare_digest execution.",
        "starter_code": """import hmac
import hashlib

def verify_webhook_signature(payload_bytes: bytes, signature_header: str, secret_key: str, current_timestamp: int) -> tuple:
    # TODO: Parse 't' and 'v1' from signature_header
    # TODO: Verify abs(current_timestamp - t) <= 300
    # TODO: Compute expected HMAC-SHA256 over f"{t}.".encode() + payload_bytes
    # TODO: Use hmac.compare_digest to compare expected vs received signature
    return (False, "")
""",
        "reference_solution": """import hmac
import hashlib

def verify_webhook_signature(payload_bytes: bytes, signature_header: str, secret_key: str, current_timestamp: int) -> tuple:
    if not signature_header or not secret_key:
        return (False, "Malformed signature header")

    parts = {}
    for item in signature_header.split(","):
        kv = item.strip().split("=", 1)
        if len(kv) == 2:
            parts[kv[0]] = kv[1]

    timestamp_str = parts.get("t")
    received_sig = parts.get("v1")

    if not timestamp_str or not received_sig:
        return (False, "Malformed signature header")

    try:
        t = int(timestamp_str)
    except ValueError:
        return (False, "Malformed signature header")

    # Replay attack window check (300 seconds)
    if abs(current_timestamp - t) > 300:
        return (False, "Timestamp outside tolerance window")

    # Compute expected signature
    signed_payload = f"{t}.".encode("utf-8") + payload_bytes
    expected_sig = hmac.new(
        secret_key.encode("utf-8"),
        signed_payload,
        hashlib.sha256
    ).hexdigest()

    if hmac.compare_digest(expected_sig, received_sig):
        return (True, "Signature verified")
    else:
        return (False, "Signature verification failed")

if __name__ == "__main__":
    secret = "whsec_test_secret"
    payload = b'{"event": "payment.succeeded", "amount": 5000}'
    now = 1700000000
    # Generate valid signature
    signed_data = f"{now}.".encode() + payload
    sig = hmac.new(secret.encode(), signed_data, hashlib.sha256).hexdigest()
    header = f"t={now},v1={sig}"

    print(verify_webhook_signature(payload, header, secret, now))
""",
        "expected_output": """(True, 'Signature verified')""",
        "hints": [
            {"hint_level": 1, "content": "Webhook providers sign f'{timestamp}.{raw_body}' so an attacker cannot reuse the signature with a different timestamp."},
            {"hint_level": 2, "content": "Always compare HMAC hashes using hmac.compare_digest to eliminate timing attack side-channels."},
            {"hint_level": 3, "content": "Enforce abs(current_timestamp - t) <= 300 to block expired or replayed webhook payloads."}
        ]
    },

    # Day 10 (day_id: 738): Asynchronous Task Processing: Decoupling Blocking Ingestion with Queues & DLQs
    {
        "id": 1833,
        "day_id": 738,
        "task_key": "d5_w2d3_task",
        "task_type": "systems_integration",
        "title": "Decoupled Asynchronous Task Worker Pipeline with Dead-Letter Queue (DLQ) Routing",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w2d3_task_queues", "fde_v2_w2d3_worker_architecture", "fde_v2_w2d3_dead_letter_queues"],
        "statement": """### Scenario
In a high-throughput enterprise client deployment, synchronous document processing blocks web workers, resulting in HTTP 504 Gateway Timeouts. You must decouple ingestion by implementing an asynchronous producer-consumer queue architecture with worker pools, retry budgets, and Dead-Letter Queue (DLQ) quarantine for poison-pill messages.

### Learning Objective
Master asynchronous message queues, decoupled background worker architectures, message acknowledgement (ACK/NACK), and Dead-Letter Queue (DLQ) isolation for unprocessable payloads.

### Prerequisites
- Producer-Consumer pattern
- Task states: Enqueued, Processing, Acknowledged (ACK), Dead-Lettered (DLQ)
- Managing poison-pill messages that crash workers

### Requirements
Implement the `TaskQueueManager` class:
1. `enqueue(task_id, payload, max_retries=3)`:
   - Pushes a message into the primary task queue.
2. `process_next_task(worker_fn)`:
   - Pops the next task from the primary queue.
   - Invokes `worker_fn(payload)`.
   - If `worker_fn` executes successfully:
     - Marks task as ACK'd.
     - Returns `{"status": "ACK", "task_id": task_id}`.
   - If `worker_fn` throws an exception:
     - Increments task `attempts`.
     - If `attempts < max_retries`:
       - Re-enqueues task to primary queue for retry.
       - Returns `{"status": "RETRY_QUEUED", "task_id": task_id, "attempt": attempts}`.
     - If `attempts >= max_retries`:
       - Moves task into the Dead-Letter Queue (DLQ).
       - Returns `{"status": "DLQ_ROUTED", "task_id": task_id, "error": str(err)}`.
3. `get_dlq_tasks()`: Returns all tasks currently quarantined in the DLQ.

### Constraints & Edge Cases
- Poison-pill tasks must never circulate infinitely in the primary queue.
- If queue is empty, `process_next_task` returns `None`.

### Deliverable
A Python class `TaskQueueManager` implementing decoupled queue execution and DLQ quarantine.""",
        "verification_criteria": "Verifies queue dequeue, worker execution, retry tracking, and dead-letter queue isolation after max retries.",
        "starter_code": """from collections import deque

class TaskQueueManager:
    def __init__(self):
        # TODO: Initialize primary_queue and dlq collections
        pass

    def enqueue(self, task_id: str, payload: dict, max_retries: int = 3):
        # TODO: Enqueue task with metadata
        pass

    def process_next_task(self, worker_fn):
        # TODO: Pop task, execute worker_fn, handle success and retry/DLQ routing
        return None

    def get_dlq_tasks(self) -> list:
        # TODO: Return contents of Dead-Letter Queue
        return []
""",
        "reference_solution": """from collections import deque

class TaskQueueManager:
    def __init__(self):
        self.primary_queue = deque()
        self.dlq = []

    def enqueue(self, task_id: str, payload: dict, max_retries: int = 3):
        task = {
            "task_id": task_id,
            "payload": payload,
            "max_retries": max_retries,
            "attempts": 0
        }
        self.primary_queue.append(task)

    def process_next_task(self, worker_fn):
        if not self.primary_queue:
            return None

        task = self.primary_queue.popleft()
        task_id = task["task_id"]

        try:
            worker_fn(task["payload"])
            return {"status": "ACK", "task_id": task_id}
        except Exception as e:
            task["attempts"] += 1
            if task["attempts"] < task["max_retries"]:
                self.primary_queue.append(task)
                return {"status": "RETRY_QUEUED", "task_id": task_id, "attempt": task["attempts"]}
            else:
                task["error"] = str(e)
                self.dlq.append(task)
                return {"status": "DLQ_ROUTED", "task_id": task_id, "error": str(e)}

    def get_dlq_tasks(self) -> list:
        return list(self.dlq)

if __name__ == "__main__":
    mgr = TaskQueueManager()
    mgr.enqueue("TASK-1", {"value": "poison"}, max_retries=2)
    def broken_worker(p): raise ValueError("Cannot parse payload")

    res1 = mgr.process_next_task(broken_worker) # attempt 1 -> retry
    res2 = mgr.process_next_task(broken_worker) # attempt 2 -> DLQ
    print("Run 1:", res1["status"])
    print("Run 2:", res2["status"])
    print("DLQ tasks count:", len(mgr.get_dlq_tasks()))
""",
        "expected_output": """Run 1: RETRY_QUEUED
Run 2: DLQ_ROUTED
DLQ tasks count: 1""",
        "hints": [
            {"hint_level": 1, "content": "Queues decouple the ingestion of requests from slow background processing tasks."},
            {"hint_level": 2, "content": "Poison pills are messages that repeatedly fail and crash workers. Track 'attempts' on each message to prevent infinite retry loops."},
            {"hint_level": 3, "content": "When attempts >= max_retries, append the task to self.dlq and return status 'DLQ_ROUTED'."}
        ]
    },

    # Day 11 (day_id: 739): Polyglot Integration: Bridging SQL Transactions with Cache / Fast-Lookup Stores & Cache Invalidation Invariants
    {
        "id": 1834,
        "day_id": 739,
        "task_key": "d5_w2d4_task",
        "task_type": "write_code",
        "title": "Cache-Aside Pattern with Atomic Invalidation & Stale-Read Defense",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w2d4_polyglot_persistence", "fde_v2_w2d4_cache_invalidation_invariants", "fde_v2_w2d4_eventual_consistency"],
        "statement": """### Scenario
In a polyglot persistence architecture, client user profiles are stored in an SQL database for transactional integrity, and cached in Redis for low-latency queries. In naive implementations, developers update the database and forget to invalidate the cache, causing stale reads where users see outdated profile information. You must implement the Cache-Aside pattern with atomic cache eviction and Time-To-Live (TTL) expiration.

### Learning Objective
Master polyglot persistence, Cache-Aside pattern mechanics, cache eviction on write, and preventing race conditions between cache population and database updates.

### Prerequisites
- Cache-Aside (Lazy Loading) read workflow: Check Cache -> If Miss: Read DB -> Populate Cache -> Return
- Cache Invalidation on write: Update DB -> Evict / Delete Cache Key
- Time-to-Live (TTL) expiration

### Requirements
Implement the `ProfileService` class:
1. `__init__(self, db_store, cache_store, default_ttl=60)`:
   - Stores mock database dict and mock cache dict.
2. `get_profile(self, user_id, current_time)`:
   - Checks `cache_store` for `user_id`.
   - If present in cache AND `current_time < cached_entry['expires_at']`:
     - Returns `(cached_entry['data'], "CACHE_HIT")`.
   - If cache miss or expired:
     - Queries `db_store`. If not in `db_store`, returns `(None, "NOT_FOUND")`.
     - Writes to `cache_store`: `{"data": data, "expires_at": current_time + default_ttl}`.
     - Returns `(data, "CACHE_MISS_POPULATED")`.
3. `update_profile(self, user_id, updated_fields)`:
   - Updates `db_store` for `user_id`.
   - Atomically evicts/deletes `user_id` from `cache_store` (Cache Invalidation on Write).
   - Returns updated profile.

### Constraints & Edge Cases
- Do NOT write updated fields directly into cache on write; evict it to avoid cache-db desync race conditions.
- Expired cache entries must trigger a database fetch and fresh cache population.

### Deliverable
A Python class `ProfileService` implementing resilient cache-aside and invalidation.""",
        "verification_criteria": "Verifies cache-hit vs miss logic, TTL expiration checking, and mandatory cache eviction upon database mutation.",
        "starter_code": """class ProfileService:
    def __init__(self, db_store: dict, cache_store: dict, default_ttl: int = 60):
        self.db = db_store
        self.cache = cache_store
        self.ttl = default_ttl

    def get_profile(self, user_id: str, current_time: float) -> tuple:
        # TODO: Implement Cache-Aside read logic
        return (None, "NOT_FOUND")

    def update_profile(self, user_id: str, updated_fields: dict) -> dict:
        # TODO: Update db and invalidate cache key
        return {}
""",
        "reference_solution": """class ProfileService:
    def __init__(self, db_store: dict, cache_store: dict, default_ttl: int = 60):
        self.db = db_store
        self.cache = cache_store
        self.ttl = default_ttl

    def get_profile(self, user_id: str, current_time: float) -> tuple:
        # Check cache
        if user_id in self.cache:
            entry = self.cache[user_id]
            if current_time < entry["expires_at"]:
                return (entry["data"], "CACHE_HIT")
            else:
                del self.cache[user_id] # Expired

        # Cache miss - query DB
        if user_id not in self.db:
            return (None, "NOT_FOUND")

        data = self.db[user_id]
        self.cache[user_id] = {
            "data": data,
            "expires_at": current_time + self.ttl
        }
        return (data, "CACHE_MISS_POPULATED")

    def update_profile(self, user_id: str, updated_fields: dict) -> dict:
        if user_id not in self.db:
            raise KeyError(f"User {user_id} does not exist")

        self.db[user_id].update(updated_fields)
        # Evict cache key to prevent stale reads
        self.cache.pop(user_id, None)
        return self.db[user_id]

if __name__ == "__main__":
    db = {"u1": {"name": "Alice", "role": "User"}}
    cache = {}
    svc = ProfileService(db, cache, default_ttl=30)

    p1, status1 = svc.get_profile("u1", 10.0)
    p2, status2 = svc.get_profile("u1", 15.0)
    print("First read:", status1)
    print("Second read:", status2)

    svc.update_profile("u1", {"role": "Admin"})
    print("Cache key after update:", "u1" in cache)
""",
        "expected_output": """First read: CACHE_MISS_POPULATED
Second read: CACHE_HIT
Cache key after update: False""",
        "hints": [
            {"hint_level": 1, "content": "Cache-Aside reads from cache first, falls back to DB on a miss, and populates cache before returning."},
            {"hint_level": 2, "content": "When updating data, evicting the cache key (cache.pop(user_id, None)) is safer than updating the cache directly."},
            {"hint_level": 3, "content": "Check expiration: if current_time < entry['expires_at'], it's a valid hit; otherwise, treat as expired."}
        ]
    },

    # Day 12 (day_id: 740): Packaging Deployable Services with Docker & Environment Parity
    {
        "id": 1835,
        "day_id": 740,
        "task_key": "d5_w2d5_task",
        "task_type": "systems_integration",
        "title": "Hardened Multi-Stage Docker Build Blueprint & Non-Root Container Execution",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w2d5_docker_containers", "fde_v2_w2d5_dockerfile_multi_stage", "fde_v2_w2d5_environment_parity"],
        "statement": """### Scenario
Enterprise client security teams reject Docker images running as the root user or bloated with development build tools (gcc, git, pip caches) because they violate SOC2 and CIS container benchmarks. As an FDE, you must construct a production-ready, multi-stage `Dockerfile` and validator that separates compilation from runtime and enforces non-root execution.

### Learning Objective
Master containerization best practices: multi-stage Docker builds, minimal base images (`python:3.11-slim`), non-root user creation, layer caching optimization, and container security compliance.

### Prerequisites
- Multi-stage build stages (`FROM ... AS builder` and `COPY --from=builder`)
- Security mandates: `RUN useradd -u 10001 appuser && USER appuser`
- Health check instructions: `HEALTHCHECK --interval=30s CMD curl ...`

### Requirements
Implement the function `validate_dockerfile_security(dockerfile_content)`:
- Audits a `Dockerfile` string and checks compliance with 4 enterprise security rules:
  1. `RULE_MULTI_STAGE`: Must declare at least two `FROM` instructions (e.g. builder stage and runtime stage).
  2. `RULE_NON_ROOT`: Must specify a `USER` instruction with a non-root user (not `root` or `0`).
  3. `RULE_NO_CACHE`: Any `pip install` command must include `--no-cache-dir`.
  4. `RULE_HEALTHCHECK`: Must include an explicit `HEALTHCHECK` directive.
- Return a summary dict:
  ```python
  {
      "is_compliant": bool,
      "failed_rules": list of violated rule strings,
      "passed_rules": list of passed rule strings
  }
  ```

### Constraints & Edge Cases
- Ignore commented lines starting with `#`.
- Case-insensitive directive matching (`from` vs `FROM`).

### Deliverable
A Python function `validate_dockerfile_security` validating enterprise Docker security rules.""",
        "verification_criteria": "Verifies multi-stage build detection, non-root user verification, pip no-cache-dir checking, and healthcheck presence.",
        "starter_code": """def validate_dockerfile_security(dockerfile_content: str) -> dict:
    # TODO: Parse lines, ignoring comments
    # TODO: Check RULE_MULTI_STAGE (count FROM >= 2)
    # TODO: Check RULE_NON_ROOT (USER directive present and not root/0)
    # TODO: Check RULE_NO_CACHE (--no-cache-dir on pip install)
    # TODO: Check RULE_HEALTHCHECK (HEALTHCHECK directive present)
    return {"is_compliant": False, "failed_rules": [], "passed_rules": []}
""",
        "reference_solution": """import re

def validate_dockerfile_security(dockerfile_content: str) -> dict:
    lines = [
        line.strip() for line in dockerfile_content.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]

    failed = []
    passed = []

    # Rule 1: Multi-stage build
    from_count = sum(1 for l in lines if re.match(r"^FROM\\s+", l, re.IGNORECASE))
    if from_count >= 2:
        passed.append("RULE_MULTI_STAGE")
    else:
        failed.append("RULE_MULTI_STAGE")

    # Rule 2: Non-root user
    user_directives = [l for l in lines if re.match(r"^USER\\s+", l, re.IGNORECASE)]
    has_non_root = any(
        not re.search(r"^USER\\s+(root|0)\b", u, re.IGNORECASE) for u in user_directives
    )
    if user_directives and has_non_root:
        passed.append("RULE_NON_ROOT")
    else:
        failed.append("RULE_NON_ROOT")

    # Rule 3: No-cache in pip install
    pip_lines = [l for l in lines if "pip install" in l.lower()]
    all_pip_no_cache = all("--no-cache-dir" in l for l in pip_lines) if pip_lines else True
    if all_pip_no_cache:
        passed.append("RULE_NO_CACHE")
    else:
        failed.append("RULE_NO_CACHE")

    # Rule 4: HEALTHCHECK
    has_healthcheck = any(re.match(r"^HEALTHCHECK\\s+", l, re.IGNORECASE) for l in lines)
    if has_healthcheck:
        passed.append("RULE_HEALTHCHECK")
    else:
        failed.append("RULE_HEALTHCHECK")

    return {
        "is_compliant": len(failed) == 0,
        "failed_rules": failed,
        "passed_rules": passed
    }

if __name__ == "__main__":
    dockerfile = '''
    FROM python:3.11-slim AS builder
    WORKDIR /build
    RUN pip install --no-cache-dir -r requirements.txt

    FROM python:3.11-slim
    WORKDIR /app
    COPY --from=builder /build /app
    RUN useradd -u 1001 appuser
    USER appuser
    HEALTHCHECK --interval=30s CMD curl -f http://localhost:8000/healthz || exit 1
    CMD ["python", "main.py"]
    '''
    print(validate_dockerfile_security(dockerfile))
""",
        "expected_output": """{'is_compliant': True, 'failed_rules': [], 'passed_rules': ['RULE_MULTI_STAGE', 'RULE_NON_ROOT', 'RULE_NO_CACHE', 'RULE_HEALTHCHECK']}""",
        "hints": [
            {"hint_level": 1, "content": "Multi-stage builds have multiple 'FROM' statements, allowing you to discard compilers and intermediate build tools."},
            {"hint_level": 2, "content": "Verify non-root user by searching for 'USER <username>' where username is neither 'root' nor '0'."},
            {"hint_level": 3, "content": "Include --no-cache-dir with pip install to keep container image sizes minimal."}
        ]
    },

    # Day 13 (day_id: 741): Production Observability: Structured JSON Logging, /healthz Probes & Client SLAs
    {
        "id": 1836,
        "day_id": 741,
        "task_key": "d5_w2d6_task",
        "task_type": "systems_integration",
        "title": "Structured JSON Telemetry Logger & Deep Dependency /healthz Readiness Probe",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w2d6_structured_json_logging", "fde_v2_w2d6_health_probes_readiness", "fde_v2_w2d6_metrics_slas"],
        "statement": """### Scenario
Client enterprise observability systems ingest telemetry via centralized log aggregators (Datadog, Splunk, ElasticSearch). Unstructured text logs (`print("Error in DB")`) cannot be parsed, filtered, or indexed by automated monitoring alerts. Concurrently, Kubernetes readiness probes require a `/healthz` endpoint that tests deep subsystem dependencies (database ping, disk capacity) before routing client traffic.

### Learning Objective
Master production observability: structured JSON logging (ISO 8601 timestamps, severity levels, correlation IDs, exception traces), and implementing shallow liveness vs deep readiness health probes.

### Prerequisites
- JSON structured logging schema: `{"timestamp": "...", "level": "INFO", "correlation_id": "...", "message": "..."}`
- Liveness probe (`/livez` - process is running) vs Readiness probe (`/healthz` - dependencies are operational)
- Dependency health check latency thresholding

### Requirements
Implement the `ObservabilityManager` class:
1. `log(level, message, correlation_id, extra=None)`:
   - Returns a serialized JSON string containing:
     - `"timestamp"`: ISO 8601 UTC string (`datetime.utcnow().isoformat() + "Z"`).
     - `"level"`: Uppercase level (`"INFO"`, `"WARN"`, `"ERROR"`).
     - `"correlation_id"`: String tracing ID.
     - `"message"`: Log message.
     - Optional extra attributes unpacked into top-level JSON fields.
2. `check_readiness(dependency_checkers)`:
   - `dependency_checkers`: dict mapping dependency name to a callable function returning boolean: `{"database": db_ping_fn, "cache": cache_ping_fn}`.
   - Executes each checker.
   - If ALL checkers return `True`:
     - Returns `(200, {"status": "HEALTHY", "details": {name: "UP" for name in dependency_checkers}})`
   - If ANY checker returns `False` or raises an exception:
     - Returns `(503, {"status": "UNHEALTHY", "details": status_dict})` where failed services are labeled `"DOWN"`.

### Constraints & Edge Cases
- Logging must always output valid, single-line JSON.
- A failure in one dependency checker must not prevent other checks from running.

### Deliverable
A Python class `ObservabilityManager` providing structured logging and readiness probes.""",
        "verification_criteria": "Verifies valid single-line JSON structured log generation with ISO timestamps and 200/503 deep readiness health probing.",
        "starter_code": """import json
from datetime import datetime

class ObservabilityManager:
    def log(self, level: str, message: str, correlation_id: str, extra: dict = None) -> str:
        # TODO: Construct structured log dictionary with UTC timestamp
        # TODO: Return single-line JSON string
        return ""

    def check_readiness(self, dependency_checkers: dict) -> tuple:
        # TODO: Execute each checker and return (200, {...}) if all UP or (503, {...}) if any DOWN
        return (503, {})
""",
        "reference_solution": """import json
from datetime import datetime, timezone

class ObservabilityManager:
    def log(self, level: str, message: str, correlation_id: str, extra: dict = None) -> str:
        payload = {
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "level": level.upper(),
            "correlation_id": correlation_id,
            "message": message
        }
        if extra:
            for k, v in extra.items():
                if k not in payload:
                    payload[k] = v
        return json.dumps(payload, separators=(',', ':'))

    def check_readiness(self, dependency_checkers: dict) -> tuple:
        details = {}
        all_healthy = True

        for name, checker in dependency_checkers.items():
            try:
                is_ok = bool(checker())
                if is_ok:
                    details[name] = "UP"
                else:
                    details[name] = "DOWN"
                    all_healthy = False
            except Exception:
                details[name] = "DOWN"
                all_healthy = False

        status_code = 200 if all_healthy else 503
        status_text = "HEALTHY" if all_healthy else "UNHEALTHY"
        return (status_code, {"status": status_text, "details": details})

if __name__ == "__main__":
    obs = ObservabilityManager()
    log_str = obs.log("INFO", "Order processed", "corr-101", extra={"order_id": 99})
    print("Log sample:", log_str)

    checkers = {
        "postgres": lambda: True,
        "redis": lambda: False
    }
    code, res = obs.check_readiness(checkers)
    print(f"Health status: {code} -> {res}")
""",
        "expected_output": """Health status: 503 -> {'status': 'UNHEALTHY', 'details': {'postgres': 'UP', 'redis': 'DOWN'}}""",
        "hints": [
            {"hint_level": 1, "content": "Structured JSON logging enables log aggregators like Datadog to index fields like correlation_id and level automatically."},
            {"hint_level": 2, "content": "Readiness probes test external dependencies (DB, cache) and must return HTTP 503 if any required subsystem is DOWN."},
            {"hint_level": 3, "content": "Wrap individual dependency checks in try/except so a crashing health probe doesn't abort the remaining checks."}
        ]
    },

    # Day 14 (day_id: 742): Comprehensive Capstone Project: Deploying a Resilient Client Sync Agent
    {
        "id": 1837,
        "day_id": 742,
        "task_key": "d5_w2d7_task",
        "task_type": "systems_integration",
        "title": "Week 2 Capstone Project: Autonomous Edge Synchronization Agent with Observability & Failover",
        "order_index": 1,
        "requires_concepts": ["fde_v2_w2d7_sync_agent_model", "fde_v2_w2d7_fault_tolerant_pipeline", "fde_v2_w2d7_capstone_audit_observability"],
        "statement": """### Scenario
As the comprehensive Phase 2A Capstone Project, you are deploying the complete autonomous Forward Deployed Edge Synchronization Agent into a high-security client environment. The agent operates continuously: pulling batch records from a local client data source, verifying payload integrity, performing deduplicated upserts, retrying on transient network failures with exponential backoff, isolating failed batches to a quarantine log, and emitting structured JSON telemetry.

### Learning Objective
Integrate the entire 14-day Forward Deployed Engineering curriculum: enterprise architecture boundaries, REST/HTTP protocols, streaming ingestion, schema validation, entity resolution, atomic transactions, circuit breakers, queues/DLQs, caching, Docker parity, and observability.

### Prerequisites
- Complete synthesis of Days 1 through 13 FDE concepts
- Fault-tolerant loop execution and exception isolation
- Structured logging and metrics reporting

### Requirements
Implement the `EdgeSyncAgent` class:
1. `__init__(self, agent_id, db_conn, max_retries=3)`
2. `sync_batch(self, batch_records, remote_sync_fn)`:
   - Evaluates incoming `batch_records`.
   - Validates each record: must have non-empty `id` and positive `amount`. If invalid, flags as quarantine.
   - For valid records:
     - Attempts transmission to central warehouse via `remote_sync_fn(valid_records)`.
     - Supports up to `max_retries` with exponential backoff on transient errors.
     - If all retries fail: writes batch to local Dead-Letter Queue (DLQ).
   - Generates structured telemetry log string with `total_records`, `synced`, `quarantined`, `dlq_count`.
   - Returns a status summary dictionary.

### Constraints & Edge Cases
- Under no circumstances should an unexpected exception bubble up and crash the agent process.
- Local transactions and quarantine logs must be persisted.

### Deliverable
A complete Python class `EdgeSyncAgent` implementing the comprehensive FDE capstone.""",
        "verification_criteria": "Verifies complete end-to-end sync agent execution: validation, retry with backoff, DLQ quarantine, and structured telemetry emission.",
        "starter_code": """class EdgeSyncAgent:
    def __init__(self, agent_id: str, db_conn, max_retries: int = 3):
        # TODO: Initialize agent attributes and state
        pass

    def sync_batch(self, batch_records: list, remote_sync_fn) -> dict:
        # TODO: Validate records, attempt sync with retries, handle DLQ, emit telemetry
        return {}
""",
        "reference_solution": """import json
from datetime import datetime, timezone

class EdgeSyncAgent:
    def __init__(self, agent_id: str, db_conn=None, max_retries: int = 3):
        self.agent_id = agent_id
        self.db = db_conn
        self.max_retries = max_retries
        self.dlq = []
        self.logs = []

    def log_event(self, level: str, message: str, extra: dict = None) -> str:
        entry = {
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "agent_id": self.agent_id,
            "level": level,
            "message": message
        }
        if extra:
            entry.update(extra)
        log_str = json.dumps(entry)
        self.logs.append(log_str)
        return log_str

    def sync_batch(self, batch_records: list, remote_sync_fn) -> dict:
        valid_records = []
        quarantine = []

        for r in batch_records:
            if not r.get("id") or r.get("amount", 0) <= 0:
                quarantine.append(r)
            else:
                valid_records.append(r)

        synced = False
        if valid_records:
            for attempt in range(self.max_retries):
                try:
                    remote_sync_fn(valid_records)
                    synced = True
                    break
                except Exception as e:
                    self.log_event("WARN", f"Sync attempt {attempt + 1} failed: {str(e)}")

            if not synced:
                self.dlq.extend(valid_records)
                self.log_event("ERROR", "Max retries exceeded; routed batch to DLQ",
                               {"failed_count": len(valid_records)})

        summary = {
            "total_records": len(batch_records),
            "synced_count": len(valid_records) if synced else 0,
            "quarantine_count": len(quarantine),
            "dlq_count": 0 if synced else len(valid_records),
            "status": "SUCCESS" if (synced or not valid_records) else "FAILED_DLQ"
        }

        self.log_event("INFO", "Batch sync completed", summary)
        return summary

if __name__ == "__main__":
    agent = EdgeSyncAgent("AGENT-007", max_retries=2)
    sample_records = [
        {"id": "REC-1", "amount": 100.0},
        {"id": "", "amount": 50.0}, # Invalid ID -> Quarantine
        {"id": "REC-2", "amount": -10.0} # Invalid amount -> Quarantine
    ]
    def mock_sync(records): return True # Successful transmission
    res = agent.sync_batch(sample_records, mock_sync)
    print("Sync summary:", res)
""",
        "expected_output": """Sync summary: {'total_records': 3, 'synced_count': 1, 'quarantine_count': 2, 'dlq_count': 0, 'status': 'SUCCESS'}""",
        "hints": [
            {"hint_level": 1, "content": "The Edge Sync Agent combines defensive record filtering, retry loops with backoff, and local DLQ persistence."},
            {"hint_level": 2, "content": "Partition the batch into valid_records and quarantine before attempting network transmission."},
            {"hint_level": 3, "content": "If remote_sync_fn fails on all retries, append valid_records to self.dlq and log an ERROR level event."}
        ]
    }
]
