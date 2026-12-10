import sys
import subprocess
import tempfile
import os
import sqlite3
import json
sys.path.insert(0, '.')
from backend.scripts.curriculum_tasks_fullstack import FULLSTACK_TASKS_DATA

print("=== RUNNING EXPLICIT EXECUTION TESTS FOR ALL 14 FULL STACK TASKS ===")

fs_results = []

# Task 186: HTML Semantic Article Generator
t186 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 186)
harness_186 = f"""
{t186['reference_solution']}
const data = {{
  title: "Understanding Microservices",
  author: "Jane Doe",
  readingTimeMinutes: 5,
  content: "Microservices break monoliths into autonomous services...",
  relatedLinks: [{{ text: "API Gateways", url: "/gateways" }}]
}};
const html = generateSemanticArticleHTML(data);
const ok = html.includes('<article role="article">') &&
           html.includes('<header>') &&
           html.includes('Jane Doe') &&
           html.includes('5 min read') &&
           html.includes('<main>') &&
           html.includes('<aside aria-label="Related content">') &&
           html.includes('<footer>');
console.log(JSON.stringify({{ passed: ok, output: html.slice(0, 150) }}));
"""
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(harness_186)
    p = f.name
res = subprocess.run(["node", p], capture_output=True, text=True)
os.remove(p)
data = json.loads(res.stdout.strip())
fs_results.append({"id": 186, "passed": data["passed"], "details": data["output"]})

# Task 187: CSS Box Model predict_output
t187 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 187)
fs_results.append({
    "id": 187,
    "passed": t187["reference_solution"].strip() == t187["expected_output"].strip(),
    "details": "Exact match with Box Model prediction"
})

# Task 188: CSS Layout write_code
t188 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 188)
ref_css = t188["reference_solution"]
css_ok = ".app-header" in ref_css and "grid-template-columns" in ref_css and "display: flex" in ref_css
fs_results.append({"id": 188, "passed": css_ok, "details": "CSS selector & Grid/Flexbox properties valid"})

# Task 189: Rate Limiter Closure
t189 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 189)
harness_189 = f"""
{t189['reference_solution']}
const limiter = createRateLimiter(2, 1000);
const r1 = limiter.attempt(100);
const r2 = limiter.attempt(200);
const r3 = limiter.attempt(300);
const r4 = limiter.attempt(1200);
const ok = (r1 === true) && (r2 === true) && (r3 === false) && (r4 === true);
console.log(JSON.stringify({{ passed: ok, r1, r2, r3, r4 }}));
"""
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(harness_189)
    p = f.name
res = subprocess.run(["node", p], capture_output=True, text=True)
os.remove(p)
data = json.loads(res.stdout.strip())
fs_results.append({"id": 189, "passed": data["passed"], "details": f"r1={data['r1']}, r2={data['r2']}, r3={data['r3']}, r4={data['r4']}"})

# Task 190: Dynamic DOM Renderer
t190 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 190)
harness_190 = f"""
// Mock minimal DOM API
class MockElement {{
  constructor(tag) {{
    this.tagName = tag;
    this.children = [];
    this.dataset = {{}};
    this.classList = new Set();
    this.classList.add = (c) => this.classList.add ? Set.prototype.add.call(this.classList, c) : null;
    this.textContent = "";
  }}
  replaceChildren() {{ this.children = []; }}
  appendChild(child) {{ this.children.push(child); }}
}}
global.document = {{
  createElement: (tag) => new MockElement(tag)
}};

{t190['reference_solution']}

const container = new MockElement("ul");
const tasks = [
  {{ id: 1, title: "<script>alert(1)</script>", completed: true }},
  {{ id: 2, title: "Deploy release", completed: false }}
];
renderTaskList(container, tasks);
const ok = container.children.length === 2 &&
           container.children[0].dataset.taskId === "1" &&
           container.children[0].children[0].textContent === "<script>alert(1)</script>";
console.log(JSON.stringify({{ passed: ok, count: container.children.length }}));
"""
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(harness_190)
    p = f.name
res = subprocess.run(["node", p], capture_output=True, text=True)
os.remove(p)
data = json.loads(res.stdout.strip())
fs_results.append({"id": 190, "passed": data["passed"], "details": f"Rendered {data['count']} DOM nodes safely"})

# Task 191: Event Delegation & Form Validation
t191 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 191)
harness_191 = f"""
{t191['reference_solution']}

const invalidData = {{ email: "alice@test.com", password: "short", confirmPassword: "short" }};
const v1 = validateRegistrationForm(invalidData);
const validData = {{ email: "alice@test.com", password: "StrongPassword123!", confirmPassword: "StrongPassword123!" }};
const v2 = validateRegistrationForm(validData);

const ok = (v1.isValid === false) && 
           v1.errors.some(e => e.includes("8 characters")) &&
           (v2.isValid === true) && 
           v2.errors.length === 0;
console.log(JSON.stringify({{ passed: ok, v1_errors: v1.errors, v2_valid: v2.isValid }}));
"""
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(harness_191)
    p = f.name
res = subprocess.run(["node", p], capture_output=True, text=True)
os.remove(p)
data = json.loads(res.stdout.strip())
fs_results.append({"id": 191, "passed": data["passed"], "details": f"v1 errors: {data['v1_errors']}, v2 valid: {data['v2_valid']}"})

# Task 192: Reactive State Store
t192 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 192)
harness_192 = f"""
{t192['reference_solution']}

const store = new Store({{ cart: [] }});
let notified = false;
let itemId = null;
const unsub = store.subscribe(state => {{
  notified = true;
  itemId = state.cart[0]?.id;
}});

store.dispatch({{ type: "ADD_ITEM", payload: {{ id: 101, name: "Keyboard", price: 75 }} }});
const ok = notified && (itemId === 101) && (store.getState().cart.length === 1);
console.log(JSON.stringify({{ passed: ok, cartLength: store.getState().cart.length }}));
"""
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(harness_192)
    p = f.name
res = subprocess.run(["node", p], capture_output=True, text=True)
os.remove(p)
data = json.loads(res.stdout.strip())
fs_results.append({"id": 192, "passed": data["passed"], "details": f"Reactive update confirmed, cart items={data['cartLength']}"})

# Task 193: Event Loop predict_output
t193 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 193)
fs_results.append({
    "id": 193,
    "passed": t193["reference_solution"].strip() == t193["expected_output"].strip(),
    "details": "Exact event loop execution order match"
})

# Task 194: Resilient Fetch
t194 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 194)
harness_194 = f"""
let callCount = 0;
global.fetch = async (url, options) => {{
  callCount++;
  if (callCount < 2) {{
    return {{ ok: false, status: 503, json: async () => ({{}}) }};
  }}
  return {{ ok: true, status: 200, json: async () => ({{ success: true, items: [1, 2] }}) }};
}};

{t194['reference_solution']}

(async () => {{
  const data = await resilientFetch("https://api.test/orders", {{}}, 3);
  const ok = (data.success === true) && (callCount === 2);
  console.log(JSON.stringify({{ passed: ok, callCount }}));
}})();
"""
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(harness_194)
    p = f.name
res = subprocess.run(["node", p], capture_output=True, text=True)
os.remove(p)
data = json.loads(res.stdout.strip())
fs_results.append({"id": 194, "passed": data["passed"], "details": f"Retried 503 and resolved on attempt {data['callCount']}"})

# Task 195: Express-style Router
t195 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 195)
harness_195 = f"""
{t195['reference_solution']}

const router = new Router();
router.use((req, res, next) => {{
  req.auth = "verified";
  next();
}});
router.get("/profile", (req, res) => {{
  res.statusCode = 200;
  res.body = `User: ${{req.auth}}`;
}});

const req = {{ method: "GET", path: "/profile" }};
const res = {{ statusCode: 0, body: "" }};
router.handle(req, res);
const ok = (res.statusCode === 200) && (res.body === "User: verified");
console.log(JSON.stringify({{ passed: ok, body: res.body }}));
"""
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(harness_195)
    p = f.name
res = subprocess.run(["node", p], capture_output=True, text=True)
os.remove(p)
data = json.loads(res.stdout.strip())
fs_results.append({"id": 195, "passed": data["passed"], "details": f"Middleware chain completed, res.body='{data['body']}'"})

# Task 196: SQL Query
t196 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 196)
conn = sqlite3.connect(":memory:")
cur = conn.cursor()
cur.executescript("""
    CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, order_date TEXT, total_amount REAL, status TEXT);
    INSERT INTO customers VALUES (1, 'Alice Corp'), (2, 'Bob LLC');
    INSERT INTO orders VALUES (101, 1, '2026-01-10', 450.00, 'completed');
    INSERT INTO orders VALUES (102, 1, '2026-01-15', 750.00, 'completed');
    INSERT INTO orders VALUES (103, 2, '2026-01-20', 1200.00, 'completed');
    INSERT INTO orders VALUES (104, 2, '2026-02-01', 300.00, 'pending');
""")
cur.execute(t196["reference_solution"])
rows = cur.fetchall()
conn.close()
fs_results.append({"id": 196, "passed": len(rows) == 2, "details": f"Returned {len(rows)} grouped customer rows"})

# Task 197: UserRepository Parameterized Queries
t197 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 197)
harness_197 = f"""
const queries = [];
const mockPool = {{
  query: async (sql, params) => {{
    queries.push({{ sql, params }});
    return {{ rows: [{{ id: 1, name: "Alice", email: params[0], role: "ADMIN" }}] }};
  }}
}};

{t197['reference_solution']}

(async () => {{
  const repo = new UserRepository(mockPool);
  const user = await repo.findByEmail("admin@site.com");
  const ok = (user !== null) && 
             (queries[0].params[0] === "admin@site.com") &&
             (queries[0].sql.includes("$1"));
  console.log(JSON.stringify({{ passed: ok, paramUsed: queries[0].params[0] }}));
}})();
"""
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(harness_197)
    p = f.name
res = subprocess.run(["node", p], capture_output=True, text=True)
os.remove(p)
data = json.loads(res.stdout.strip())
fs_results.append({"id": 197, "passed": data["passed"], "details": f"Parameterized query verified with param: {data['paramUsed']}"})

# Task 198: CORS & Auth Middleware
t198 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 198)
harness_198 = f"""
{t198['reference_solution']}

const middleware = corsAndAuthMiddleware(["https://app.client.com"], "secret123");
const headers = {{}};
const res = {{
  setHeader: (k, v) => {{ headers[k] = v; }},
  statusCode: 0,
  end: () => {{}}
}};
const preflightReq = {{ method: "OPTIONS", headers: {{ origin: "https://app.client.com" }} }};
let nextCalled = false;
middleware(preflightReq, res, () => {{ nextCalled = true; }});

const ok = (headers["Access-Control-Allow-Origin"] === "https://app.client.com") &&
           (res.statusCode === 204) &&
           (!nextCalled);
console.log(JSON.stringify({{ passed: ok, statusCode: res.statusCode, allowOrigin: headers["Access-Control-Allow-Origin"] }}));
"""
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(harness_198)
    p = f.name
res = subprocess.run(["node", p], capture_output=True, text=True)
os.remove(p)
data = json.loads(res.stdout.strip())
fs_results.append({"id": 198, "passed": data["passed"], "details": f"CORS preflight intercepted with {data['statusCode']} & {data['allowOrigin']}"})

# Task 199: ProductController CRUD
t199 = next(t for t in FULLSTACK_TASKS_DATA if t["id"] == 199)
harness_199 = f"""
const mockRepo = {{
  findAll: async () => [{{ id: 1, name: "Keyboard", price: 80 }}],
  findById: async (id) => id === 1 ? {{ id: 1, name: "Keyboard", price: 80 }} : null
}};

{t199['reference_solution']}

(async () => {{
  const ctrl = new ProductController(mockRepo);
  const res1 = {{ statusCode: 0, body: "" }};
  await ctrl.getAll({{}}, res1);
  const res2 = {{ statusCode: 0, body: "" }};
  await ctrl.getById({{ params: {{ id: "1" }} }}, res2);
  const res3 = {{ statusCode: 0, body: "" }};
  await ctrl.getById({{ params: {{ id: "99" }} }}, res3);

  const ok = (res1.statusCode === 200) &&
             (res2.statusCode === 200) &&
             (res3.statusCode === 404);
  console.log(JSON.stringify({{ passed: ok, statusCodes: [res1.statusCode, res2.statusCode, res3.statusCode] }}));
}})();
"""
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(harness_199)
    p = f.name
res = subprocess.run(["node", p], capture_output=True, text=True)
os.remove(p)
data = json.loads(res.stdout.strip())
fs_results.append({"id": 199, "passed": data["passed"], "details": f"CRUD controller validated statuses: {data['statusCodes']}"})

all_fs_passed = all(r["passed"] for r in fs_results)
for r in fs_results:
    status = "PASS" if r["passed"] else "FAIL"
    print(f"Task {r['id']:3d}: {status} | {r['details']}")
print(f"\nTotal Full Stack Tasks: {len(fs_results)}, All Passed: {all_fs_passed}")
