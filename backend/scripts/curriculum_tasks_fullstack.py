"""Phase 2B Practical Tasks: Full Stack Web Developer (Domain ID: 3, 14 Tasks across Days 1-14).

Institutional Quality Standards:
- Zero solution leakage: starter_code contains scaffolds, boilerplate and // TODO action points.
- Modality: Full stack JavaScript, DOM, CSS geometry, Async/Await, SQL, Backend routing, and CORS/Security.
- Concrete verification criteria with explicit edge cases.
- Exactly 3 progressive hints per task (Conceptual, Strategy, Syntax/Clue).
- requires_concepts strictly mapped to active Phase 2A concept IDs for that day.
"""

FULLSTACK_TASKS_DATA = [
    # Day 1 (day_id: 183): How the Web Works: DNS, HTTP Protocols & HTML5 Semantics
    {
        "id": 186,
        "day_id": 183,
        "task_key": "task_w1d1",
        "task_type": "write_code",
        "title": "Semantic HTML5 Accessible Document Architecture & HTTP Metadata Generator",
        "order_index": 1,
        "requires_concepts": ["d3_w1d1_c1", "d3_w1d1_c2", "d3_w1d1_c3", "d3_w1d1_c4"],
        "statement": """### Scenario
You are building the core template generator for a high-traffic media publishing platform. To maximize accessibility (a11y) for screen readers and achieve top SEO rankings, raw HTML strings must adhere strictly to HTML5 landmark elements (`<header>`, `<nav>`, `<main>`, `<article>`, `<aside>`, `<footer>`), specify proper viewport and character encoding meta tags, and include valid ARIA attributes.

### Learning Objective
Understand HTTP protocol headers, DOM parsing and critical rendering path, semantic HTML5 document structure, and accessibility standards (WCAG / ARIA).

### Prerequisites
- HTTP request/response headers (Content-Type, Viewport)
- Semantic HTML landmarks vs generic `<div>` soup
- Accessible forms and images (`alt` attributes, `aria-label`)

### Requirements
Implement the function `generateSemanticArticleHTML(articleData)` in JavaScript:
- `articleData` is an object:
  ```javascript
  {
    title: "Understanding Microservices",
    author: "Jane Doe",
    readingTimeMinutes: 5,
    content: "Microservices break monoliths into autonomous services...",
    relatedLinks: [{ text: "API Gateways", url: "/gateways" }]
  }
  ```
- Generate and return a clean semantic HTML string containing:
  - `<article role="article">` as the root element.
  - `<header>` with an `<h1>` containing the title, and a `<p class="byline">` with author and reading time (`By Jane Doe • 5 min read`).
  - `<main>` with `<p>` containing the content.
  - `<aside aria-label="Related content">` containing a `<nav>` with `<ul>` of `<li><a href="...">...</a></li>` for related links.
  - `<footer>` with `<small>&copy; 2026 TechPress</small>`.

### Constraints & Edge Cases
- All HTML tags must be properly nested and closed.
- Special characters in title and content must not break markup structure.
- Do not use generic non-semantic `<div>` tags where landmark tags are required.

### Deliverable
A complete JavaScript function `generateSemanticArticleHTML` returning the formatted HTML string.""",
        "verification_criteria": "Verifies correct HTML5 semantic elements (article, header, main, aside, footer), ARIA attributes, and dynamic content interpolation.",
        "starter_code": """function generateSemanticArticleHTML(articleData) {
    // TODO: Extract title, author, readingTimeMinutes, content, relatedLinks
    // TODO: Construct semantic HTML markup using <article>, <header>, <main>, <aside>, <footer>
    // TODO: Return formatted HTML string
    return "";
}

// Verification runner
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { generateSemanticArticleHTML };
}
""",
        "reference_solution": """function generateSemanticArticleHTML(articleData) {
    const { title, author, readingTimeMinutes, content, relatedLinks = [] } = articleData;
    const linksHTML = relatedLinks
        .map(link => `<li><a href="${link.url}">${link.text}</a></li>`)
        .join("");

    return `<article role="article">
  <header>
    <h1>${title}</h1>
    <p class="byline">By ${author} &bull; ${readingTimeMinutes} min read</p>
  </header>
  <main>
    <p>${content}</p>
  </main>
  <aside aria-label="Related content">
    <nav>
      <ul>${linksHTML}</ul>
    </nav>
  </aside>
  <footer>
    <small>&copy; 2026 TechPress</small>
  </footer>
</article>`;
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { generateSemanticArticleHTML };
}
""",
        "expected_output": """<article role="article">
  <header>
    <h1>Understanding Microservices</h1>
    <p class="byline">By Jane Doe &bull; 5 min read</p>
  </header>
  <main>
    <p>Microservices break monoliths into autonomous services...</p>
  </main>
  <aside aria-label="Related content">
    <nav>
      <ul><li><a href="/gateways">API Gateways</a></li></ul>
    </nav>
  </aside>
  <footer>
    <small>&copy; 2026 TechPress</small>
  </footer>
</article>""",
        "hints": [
            {"hint_level": 1, "content": "Semantic HTML replaces generic <div> elements with meaningful tags like <article>, <header>, <main>, and <aside>."},
            {"hint_level": 2, "content": "Use template literals (`...`) to interpolate articleData properties into the HTML structure cleanly."},
            {"hint_level": 3, "content": "Format the related links array using .map(link => `<li>...</li>`).join('') inside the <aside><nav><ul>."}
        ]
    },

    # Day 2 (day_id: 184): Modern CSS Layouts I: Box Model, Specificity & The Cascade
    {
        "id": 187,
        "day_id": 184,
        "task_key": "task_w1d2",
        "task_type": "predict_output",
        "title": "CSS Box Model Geometry & Specificity Calculator Trace",
        "order_index": 1,
        "requires_concepts": ["d3_w1d2_c1", "d3_w1d2_c2", "d3_w1d2_c3", "d3_w1d2_c4"],
        "statement": """### Scenario
During a frontend performance audit, elements are rendering with unexpected dimensions and colors due to misunderstanding of `box-sizing: content-box` vs `border-box` and CSS specificity resolution order `(inline, ID, class/pseudo-class/attribute, element/pseudo-element)`.

### Learning Objective
Calculate exact rendered box model dimensions (content + padding + border + margin) across `content-box` and `border-box` paradigms, and compute precise CSS specificity scores.

### Prerequisites
- CSS Box Model calculations: `content-box` vs `border-box`
- CSS Specificity hierarchy: `(a, b, c, d)` tuple calculations
- The cascade, source order, and inheritance rules

### Requirements
Analyze the provided CSS declarations and markup. Determine:
1. The total rendered width (in px) occupied on screen by `#box1` (`content-box`).
2. The total rendered width (in px) occupied on screen by `#box2` (`border-box`).
3. The computed background color of `<button id="submit-btn" class="btn primary">Click</button>`.

```css
/* Box 1 */
#box1 {
    box-sizing: content-box;
    width: 200px;
    padding: 20px;
    border: 5px solid black;
    margin: 15px;
}

/* Box 2 */
#box2 {
    box-sizing: border-box;
    width: 200px;
    padding: 20px;
    border: 5px solid black;
    margin: 15px;
}

/* Specificity Test */
button { background-color: grey; }                     /* (0, 0, 0, 1) */
.btn.primary { background-color: blue; }               /* (0, 0, 2, 0) */
#submit-btn { background-color: green; }               /* (0, 1, 0, 0) */
html body .btn#submit-btn { background-color: red; }   /* (0, 1, 1, 2) */
```

### Constraints & Edge Cases
- Total rendered visual width = `width + padding_left + padding_right + border_left + border_right` for `content-box`.
- For `border-box`, `width` includes content + padding + border.
- The highest specificity tuple `(ID, CLASS, ELEMENT)` wins.

### Deliverable
Enter the three predicted values in exact format:
```
box1_width: <width_in_px>
box2_width: <width_in_px>
button_bg: <color>
```""",
        "verification_criteria": "Verifies precise box-model dimension calculation across content-box vs border-box and cascade specificity evaluation.",
        "starter_code": """# Type your predicted output lines below:
# box1_width: <number>px
# box2_width: <number>px
# button_bg: <color>
""",
        "reference_solution": """box1_width: 250px
box2_width: 200px
button_bg: red""",
        "expected_output": """box1_width: 250px
box2_width: 200px
button_bg: red""",
        "hints": [
            {"hint_level": 1, "content": "For content-box: total visible width = width (200) + padding left/right (40) + border left/right (10)."},
            {"hint_level": 2, "content": "For border-box: padding and borders are absorbed inside the 200px declared width."},
            {"hint_level": 3, "content": "Calculate specificity: '#submit-btn' is (0, 1, 0, 0). 'html body .btn#submit-btn' has 1 ID, 1 class, 2 elements = (0, 1, 1, 2), which is higher!"}
        ]
    },

    # Day 3 (day_id: 185): Modern CSS Layouts II: Flexbox & 2D CSS Grid Responsive Systems
    {
        "id": 188,
        "day_id": 185,
        "task_key": "task_w1d3",
        "task_type": "write_code",
        "title": "Responsive Product Dashboard Layout: 2D CSS Grid & Flexbox Header",
        "order_index": 1,
        "requires_concepts": ["d3_w1d3_c1", "d3_w1d3_c2", "d3_w1d3_c3", "d3_w1d3_c4"],
        "statement": """### Scenario
You are building the CSS stylesheet for an administrative analytics dashboard. The layout consists of an app header with flexible space-between items, and a responsive product card grid that automatically wraps cards with `minmax(280px, 1fr)` without requiring brittle JavaScript resize listeners.

### Learning Objective
Master 1D Flexbox alignment (`justify-content: space-between`, `align-items: center`) and 2D CSS Grid responsive systems (`grid-template-columns: repeat(auto-fit, minmax(280px, 1fr))`, `gap`), combined with responsive media queries.

### Prerequisites
- Flexbox main-axis vs cross-axis alignment
- CSS Grid track sizing and `repeat(auto-fit, minmax(...))`
- Mobile-first responsive breakpoint design

### Requirements
Write a CSS ruleset containing:
1. `.app-header`:
   - Display: flex;
   - Main axis alignment: space-between (`justify-content: space-between`);
   - Cross axis alignment: center (`align-items: center`);
   - Padding: `16px 24px`.
2. `.dashboard-grid`:
   - Display: grid;
   - Column layout: responsive multi-column using `repeat(auto-fit, minmax(280px, 1fr))`;
   - Grid gap: `20px`;
   - Padding: `24px`.
3. `@media (max-width: 600px)` media query:
   - For `.app-header`: change `flex-direction` to `column` and set `gap: 12px`.

### Constraints & Edge Cases
- Do not use hardcoded pixel widths for grid columns; must use `repeat(auto-fit, minmax(280px, 1fr))`.
- Valid CSS syntax with semicolon termination on all properties.

### Deliverable
A complete CSS stylesheet containing the requested responsive layout rules.""",
        "verification_criteria": "Verifies correct Flexbox header alignment, responsive CSS Grid auto-fit minmax configuration, and mobile media query rules.",
        "starter_code": """/* TODO: Implement .app-header with flexbox space-between and center alignment */
.app-header {

}

/* TODO: Implement .dashboard-grid with CSS Grid auto-fit and minmax(280px, 1fr) */
.dashboard-grid {

}

/* TODO: Implement mobile media query for max-width: 600px */
@media (max-width: 600px) {

}
""",
        "reference_solution": """.app-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 20px;
  padding: 24px;
}

@media (max-width: 600px) {
  .app-header {
    flex-direction: column;
    gap: 12px;
  }
}
""",
        "expected_output": """.app-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 20px;
  padding: 24px;
}

@media (max-width: 600px) {
  .app-header {
    flex-direction: column;
    gap: 12px;
  }
}""",
        "hints": [
            {"hint_level": 1, "content": "Flexbox is ideal for 1-dimensional layouts (navbars, headers), while Grid handles 2-dimensional rows and columns."},
            {"hint_level": 2, "content": "The auto-fit with minmax pattern: grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); adapts cards automatically to screen width."},
            {"hint_level": 3, "content": "In the @media (max-width: 600px) block, set flex-direction: column; on .app-header."}
        ]
    },

    # Day 4 (day_id: 186): JavaScript Foundations: Variables, Types, Functions & Scope
    {
        "id": 189,
        "day_id": 186,
        "task_key": "task_w1d4",
        "task_type": "write_code",
        "title": "State Encapsulation via JavaScript Closures & Private Rate Limiter",
        "order_index": 1,
        "requires_concepts": ["fs_v2_w1d4_js_engine", "fs_v2_w1d4_types_coercion", "fs_v2_w1d4_functions_scope"],
        "statement": """### Scenario
In a client-side frontend application, user interactions (such as checkout button clicks) must be rate-limited to prevent double-submissions. Global variables pollute the window namespace and can be tampered with by external scripts. You must implement a factory function that encapsulates private state using JavaScript closures.

### Learning Objective
Understand JavaScript lexical scope, lexical environment closures, difference between primitive values and reference types, and using closure variables for data hiding.

### Prerequisites
- `let` / `const` block scope vs `var` function scope
- Lexical scoping and closure mechanics
- Factory functions returning object interfaces

### Requirements
Implement the function `createRateLimiter(maxCalls, timeWindowMs)`:
- Returns an object with two methods:
  1. `attempt(timestamp)`:
     - Cleans up recorded call timestamps older than `(timestamp - timeWindowMs)`.
     - If the number of calls within the window is strictly less than `maxCalls`:
       - Records `timestamp` in private internal storage.
       - Returns `true` (call permitted).
     - Otherwise, returns `false` (call rejected).
  2. `getCallCount()`: Returns the number of currently active calls in the window.
- Internal call timestamps array must NOT be exposed as an object property.

### Constraints & Edge Cases
- Do not expose the internal array on the returned object.
- If multiple calls arrive at the exact same timestamp, each counts as a distinct call.

### Deliverable
A JavaScript function `createRateLimiter` utilizing closures for state encapsulation.""",
        "verification_criteria": "Verifies state encapsulation via closure without leaking internal variables to the returned object, and accurate rolling window rate limiting.",
        "starter_code": """function createRateLimiter(maxCalls, timeWindowMs) {
    // TODO: Maintain private array of timestamps within closure scope
    // TODO: Return object with attempt(timestamp) and getCallCount()
    return {
        attempt: function(timestamp) { return false; },
        getCallCount: function() { return 0; }
    };
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { createRateLimiter };
}
""",
        "reference_solution": """function createRateLimiter(maxCalls, timeWindowMs) {
    const callTimestamps = [];

    function prune(now) {
        while (callTimestamps.length > 0 && callTimestamps[0] <= now - timeWindowMs) {
            callTimestamps.shift();
        }
    }

    return {
        attempt(timestamp = Date.now()) {
            prune(timestamp);
            if (callTimestamps.length < maxCalls) {
                callTimestamps.push(timestamp);
                return true;
            }
            return false;
        },
        getCallCount() {
            return callTimestamps.length;
        }
    };
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { createRateLimiter };
}
""",
        "expected_output": """// Example test:
const limiter = createRateLimiter(2, 1000);
limiter.attempt(100); // true
limiter.attempt(200); // true
limiter.attempt(300); // false (limit 2 reached)
limiter.attempt(1200); // true (timestamp 100 expired)""",
        "hints": [
            {"hint_level": 1, "content": "Variables defined with const/let inside createRateLimiter remain alive in memory for functions declared within that scope."},
            {"hint_level": 2, "content": "Before checking call count, filter out or shift any timestamp that is <= (timestamp - timeWindowMs)."},
            {"hint_level": 3, "content": "Only push the timestamp if callTimestamps.length < maxCalls. Then return true, else return false."}
        ]
    },

    # Day 5 (day_id: 187): The Document Object Model (DOM): Selecting & Manipulating Elements
    {
        "id": 190,
        "day_id": 187,
        "task_key": "task_w1d5",
        "task_type": "write_code",
        "title": "Dynamic DOM Task List Renderer & XSS Defensive Sanitization",
        "order_index": 1,
        "requires_concepts": ["fs_v2_w1d5_dom_tree", "fs_v2_w1d5_element_selection", "fs_v2_w1d5_dynamic_dom_mutation"],
        "statement": """### Scenario
In a collaborative project management web app, users can create task items with arbitrary descriptions. A rookie developer inserted raw user strings using `innerHTML`, allowing malicious users to execute Stored Cross-Site Scripting (XSS) attacks. You must implement a safe DOM task list renderer using safe element creation and text nodes.

### Learning Objective
Master the DOM tree, programmatic element creation (`document.createElement`), safe text content setting (`textContent`), attribute manipulation (`setAttribute`, `dataset`), and DOM subtree mounting.

### Prerequisites
- Querying DOM nodes: `document.getElementById`, `querySelector`
- Creating elements: `createElement`, `appendChild`
- Preventing XSS by avoiding `element.innerHTML = userInput`

### Requirements
Implement `renderTaskList(containerElement, tasks)`:
- `tasks` is an array of objects: `[{ id: 1, title: "<script>alert(1)</script>", completed: false }]`.
- For each task in `tasks`:
  1. Create an `<li>` element.
  2. Set attribute `data-task-id` to the task's `id`.
  3. Create a `<span class="task-title">` and assign `title` using `.textContent` (NOT `innerHTML`).
  4. Create a `<button class="btn-toggle">` with text `"Complete"` (or `"Reopen"` if `completed` is true).
  5. If `task.completed` is true, add CSS class `"completed"` to the `<li>`.
  6. Append span and button to the `<li>`, and append the `<li>` to `containerElement`.
- Before appending new tasks, clear previous children of `containerElement` safely.

### Constraints & Edge Cases
- Never use `.innerHTML` with untrusted task title strings.
- Ensure `containerElement` is cleared before re-rendering.

### Deliverable
A JavaScript function `renderTaskList` implementing secure DOM tree construction.""",
        "verification_criteria": "Verifies safe DOM element creation, proper use of textContent against XSS, data-attribute assignment, and class toggling.",
        "starter_code": """function renderTaskList(containerElement, tasks) {
    // TODO: Clear existing container children safely
    // TODO: Iterate over tasks and create <li> with data-task-id
    // TODO: Create span with .textContent = task.title
    // TODO: Create toggle button with text "Complete" / "Reopen"
    // TODO: Append to containerElement
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { renderTaskList };
}
""",
        "reference_solution": """function renderTaskList(containerElement, tasks) {
    if (!containerElement) return;
    containerElement.replaceChildren(); // Safely clears existing children

    tasks.forEach(task => {
        const li = document.createElement("li");
        li.dataset.taskId = String(task.id);
        if (task.completed) {
            li.classList.add("completed");
        }

        const span = document.createElement("span");
        span.className = "task-title";
        span.textContent = task.title;

        const button = document.createElement("button");
        button.className = "btn-toggle";
        button.textContent = task.completed ? "Reopen" : "Complete";

        li.appendChild(span);
        li.appendChild(button);
        containerElement.appendChild(li);
    });
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { renderTaskList };
}
""",
        "expected_output": """// DOM Structure produced:
// <ul id="task-list">
//   <li data-task-id="1" class="completed">
//     <span class="task-title">&lt;script&gt;alert(1)&lt;/script&gt;</span>
//     <button class="btn-toggle">Reopen</button>
//   </li>
// </ul>""",
        "hints": [
            {"hint_level": 1, "content": "Assigning to textContent automatically escapes HTML characters, preventing malicious scripts from executing."},
            {"hint_level": 2, "content": "Use element.dataset.taskId = task.id to set HTML5 data-task-id attributes cleanly."},
            {"hint_level": 3, "content": "containerElement.replaceChildren() removes all previous child nodes cleanly without memory leaks."}
        ]
    },

    # Day 6 (day_id: 188): DOM Events, Event Listeners & Client-Side Form Validation
    {
        "id": 191,
        "day_id": 188,
        "task_key": "task_w1d6",
        "task_type": "write_code",
        "title": "High-Performance Event Delegation & Defensive Form Validator",
        "order_index": 1,
        "requires_concepts": ["fs_v2_w1d6_event_delegation", "fs_v2_w1d6_event_loop_bubbling", "fs_v2_w1d6_form_validation"],
        "statement": """### Scenario
Attaching individual click event listeners to 1,000 dynamic list items consumes significant memory and degrades mobile rendering performance. Concurrently, user registration forms must validate email format and password strength on the client before firing network requests, preventing invalid submissions with `e.preventDefault()`.

### Learning Objective
Master DOM event propagation (capturing, target, bubbling), high-performance event delegation with `e.target.closest()`, and client-side form validation invariants.

### Prerequisites
- Event bubbling phase and delegation to common parent containers
- `event.preventDefault()` and `event.stopPropagation()`
- Regex validation for email strings and string length requirements

### Requirements
Implement two utilities:
1. `setupEventDelegation(listContainer, onDeleteCallback)`:
   - Attach a single `'click'` event listener to `listContainer`.
   - When a click occurs, check if the clicked target is a button with class `.btn-delete` using `e.target.closest('.btn-delete')`.
   - If found, retrieve `data-id` from the button or its parent `li`, and invoke `onDeleteCallback(id)`.
2. `validateRegistrationForm(formData)`:
   - Validates `formData = { email, password, confirmPassword }`:
   - Returns `{ isValid: boolean, errors: string[] }`:
     - Email must match standard pattern (`/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/`). If not, add error `"Invalid email address"`.
     - Password must be at least 8 characters. If not, add `"Password must be at least 8 characters"`.
     - `confirmPassword` must match `password`. If not, add `"Passwords do not match"`.
     - `isValid` is true if and only if `errors.length === 0`.

### Constraints & Edge Cases
- Event delegation must handle clicks on child elements within the button (e.g. SVG icons inside button).
- Passwords must be trimmed before length check.

### Deliverable
A JavaScript module containing `setupEventDelegation` and `validateRegistrationForm`.""",
        "verification_criteria": "Verifies event delegation on parent container without per-item listeners and complete multi-field form validation.",
        "starter_code": """function setupEventDelegation(listContainer, onDeleteCallback) {
    // TODO: Attach single click listener to listContainer
    // TODO: Detect clicks on .btn-delete using e.target.closest
    // TODO: Extract id and call onDeleteCallback(id)
}

function validateRegistrationForm(formData) {
    // TODO: Validate email, password length (>=8), and password confirmation
    // TODO: Return { isValid: boolean, errors: string[] }
    return { isValid: false, errors: [] };
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { setupEventDelegation, validateRegistrationForm };
}
""",
        "reference_solution": """function setupEventDelegation(listContainer, onDeleteCallback) {
    if (!listContainer) return;
    listContainer.addEventListener("click", (e) => {
        const deleteBtn = e.target.closest(".btn-delete");
        if (deleteBtn && listContainer.contains(deleteBtn)) {
            const taskId = deleteBtn.dataset.id || deleteBtn.closest("[data-id]")?.dataset.id;
            if (taskId && typeof onDeleteCallback === "function") {
                onDeleteCallback(taskId);
            }
        }
    });
}

function validateRegistrationForm(formData) {
    const errors = [];
    const emailRegex = /^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/;

    if (!formData.email || !emailRegex.test(formData.email)) {
        errors.push("Invalid email address");
    }

    if (!formData.password || formData.password.trim().length < 8) {
        errors.push("Password must be at least 8 characters");
    }

    if (formData.password !== formData.confirmPassword) {
        errors.push("Passwords do not match");
    }

    return {
        isValid: errors.length === 0,
        errors
    };
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { setupEventDelegation, validateRegistrationForm };
}
""",
        "expected_output": """// validateRegistrationForm test:
// Input: { email: "alice@test.com", password: "short", confirmPassword: "short" }
// Result: { isValid: false, errors: ["Password must be at least 8 characters"] }""",
        "hints": [
            {"hint_level": 1, "content": "Event bubbling allows events triggered on child elements to bubble up to ancestral elements."},
            {"hint_level": 2, "content": "e.target.closest('.btn-delete') traverses upwards from the clicked element to find the matching button."},
            {"hint_level": 3, "content": "Remember to check whether errors.length === 0 to determine boolean isValid."}
        ]
    },

    # Day 7 (day_id: 189): Week 1 Assessment & Project: Interactive Dynamic Single-Page App
    {
        "id": 192,
        "day_id": 189,
        "task_key": "task_w1d7",
        "task_type": "mini_build",
        "title": "Week 1 Capstone Project: Vanilla JS Reactive State Store & Single-Page App",
        "order_index": 1,
        "requires_concepts": ["fs_v2_w1d7_spa_state", "fs_v2_w1d7_component_rendering", "fs_v2_w1d7_project_audit"],
        "statement": """### Scenario
Modern web frameworks (React, Vue) rely on centralized state stores and predictable state mutations. As the Week 1 capstone project, you will build an interactive Single-Page Application (SPA) state management library and cart checkout component using pure Vanilla JavaScript, complete with reactive subscriptions and pure action reducers.

### Learning Objective
Integrate HTML5 semantics, DOM manipulation, event delegation, closures, and state immutability into an interactive single-page application model.

### Prerequisites
- Publish-Subscribe pattern / subscriber callbacks
- Immutable state updates (`{ ...state, items: [...] }`)
- Dynamic DOM re-rendering

### Requirements
Implement the `Store` class:
1. `constructor(initialState)`:
   - Stores `state` privately.
   - Maintains a set/array of `listeners`.
2. `getState()`: Returns an immutable shallow copy of current state.
3. `subscribe(listener)`:
   - Registers a callback function `listener(state)`.
   - Returns an unsubscribe function: `() => void`.
4. `dispatch(action)`:
   - `action` is `{ type: string, payload: any }`.
   - Handled actions:
     - `"ADD_ITEM"`: Adds `action.payload` to `state.cart` array.
     - `"REMOVE_ITEM"`: Removes item by `id` from `state.cart`.
     - `"CLEAR_CART"`: Resets `state.cart` to `[]`.
   - After updating state immutably, invokes all registered listeners with the new state.

### Constraints & Edge Cases
- Do not mutate state in place; always produce a new state object.
- Unsubscribing a listener must prevent future notifications.

### Deliverable
A complete JavaScript `Store` class with immutable action dispatch and listener subscriptions.""",
        "verification_criteria": "Verifies predictable action dispatching, immutable state transitions, subscriber notification, and clean listener unsubscription.",
        "starter_code": """class Store {
    constructor(initialState = { cart: [] }) {
        // TODO: Initialize private state and subscriber listeners list
    }

    getState() {
        // TODO: Return current state snapshot
        return null;
    }

    subscribe(listener) {
        // TODO: Register listener and return unsubscribe function
        return () => {};
    }

    dispatch(action) {
        // TODO: Handle ADD_ITEM, REMOVE_ITEM, CLEAR_CART immutably
        // TODO: Notify all registered listeners
    }
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { Store };
}
""",
        "reference_solution": """class Store {
    constructor(initialState = { cart: [] }) {
        this._state = Object.freeze({ ...initialState, cart: [...(initialState.cart || [])] });
        this._listeners = new Set();
    }

    getState() {
        return this._state;
    }

    subscribe(listener) {
        this._listeners.add(listener);
        return () => {
            this._listeners.delete(listener);
        };
    }

    dispatch(action) {
        let newCart = [...this._state.cart];

        switch (action.type) {
            case "ADD_ITEM":
                newCart.push(action.payload);
                break;
            case "REMOVE_ITEM":
                newCart = newCart.filter(item => item.id !== action.payload.id);
                break;
            case "CLEAR_CART":
                newCart = [];
                break;
            default:
                return;
        }

        this._state = Object.freeze({ ...this._state, cart: newCart });
        this._listeners.forEach(listener => listener(this._state));
    }
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { Store };
}
""",
        "expected_output": """// Example execution trace:
// const store = new Store({ cart: [] });
// const unsub = store.subscribe(s => console.log("Items:", s.cart.length));
// store.dispatch({ type: "ADD_ITEM", payload: { id: 1, name: "Book" } }); // logs Items: 1
// store.dispatch({ type: "REMOVE_ITEM", payload: { id: 1 } }); // logs Items: 0""",
        "hints": [
            {"hint_level": 1, "content": "Store state in a private property and ensure getState() does not allow direct outside mutation."},
            {"hint_level": 2, "content": "Use new Set() for _listeners to allow fast insertion and deletion during subscribe/unsubscribe."},
            {"hint_level": 3, "content": "In dispatch(), compute the newCart array using array spreading or .filter(), then notify each listener in _listeners."}
        ]
    },

    # Day 8 (day_id: 190): Asynchronous JavaScript: Event Loop, Promises & async/await
    {
        "id": 193,
        "day_id": 190,
        "task_key": "task_w2d1",
        "task_type": "predict_output",
        "title": "JavaScript Event Loop Execution Order: Call Stack, Microtasks & Macrotasks",
        "order_index": 1,
        "requires_concepts": ["fs_v2_w2d1_event_loop_microtasks", "fs_v2_w2d1_promises_states", "fs_v2_w2d1_async_await_flow"],
        "statement": """### Scenario
In a real-time messaging web app, order of execution between synchronous code, DOM render frames, Promise `.then()` microtasks, and `setTimeout()` macrotasks can create subtle race conditions and flickering UI states. You must trace the exact execution output of the JavaScript V8 event loop.

### Learning Objective
Analyze how the JavaScript runtime processes synchronous execution, the Call Stack, the Microtask Queue (`Promise.resolve()`, `queueMicrotask`), and the Macrotask Queue (`setTimeout`).

### Prerequisites
- Single-threaded synchronous execution
- Microtasks execute immediately after the current call stack clears, before any pending macrotask
- `async` / `await` syntax desugaring into Promise microtasks

### Requirements
Analyze the provided JavaScript code without running it in a console. Determine the exact console output printed by the script line by line.

```javascript
console.log("1: Synchronous Start");

setTimeout(() => {
    console.log("2: Macrotask setTimeout");
}, 0);

Promise.resolve().then(() => {
    console.log("3: Microtask Promise 1");
}).then(() => {
    console.log("4: Microtask Promise 2");
});

async function asyncJob() {
    console.log("5: Async Function Start");
    await null;
    console.log("6: Async Function Post-Await");
}

asyncJob();

console.log("7: Synchronous End");
```

### Constraints & Edge Cases
- All microtasks queued during the turn must be completely drained before the next macrotask runs.
- `await null` pauses execution and schedules the remainder of the async function as a microtask.

### Deliverable
Enter the seven predicted output lines in exact chronological order.""",
        "verification_criteria": "Verifies exact understanding of JavaScript event loop execution priority: call stack -> microtask queue -> macrotask queue.",
        "starter_code": """# TODO: Type predicted console output lines below in exact order:
# 1: ...
""",
        "reference_solution": """1: Synchronous Start
5: Async Function Start
7: Synchronous End
3: Microtask Promise 1
6: Async Function Post-Await
4: Microtask Promise 2
2: Macrotask setTimeout""",
        "expected_output": """1: Synchronous Start
5: Async Function Start
7: Synchronous End
3: Microtask Promise 1
6: Async Function Post-Await
4: Microtask Promise 2
2: Macrotask setTimeout""",
        "hints": [
            {"hint_level": 1, "content": "Synchronous code executes first on the call stack: log 1, then asyncJob starts synchronously up to the await keyword (log 5), then log 7."},
            {"hint_level": 2, "content": "Once the call stack is empty, microtasks execute in FIFO order: Promise 1 (log 3) and asyncJob post-await (log 6), followed by chained Promise 2 (log 4)."},
            {"hint_level": 3, "content": "Only after the microtask queue is completely drained does the event loop pick the next macrotask: setTimeout (log 2)."}
        ]
    },

    # Day 9 (day_id: 191): Consuming APIs: fetch(), REST Principles, JSON & HTTP Headers
    {
        "id": 194,
        "day_id": 191,
        "task_key": "task_w2d2",
        "task_type": "write_code",
        "title": "Resilient HTTP Client: fetch() Error Handling & Exponential Retries",
        "order_index": 1,
        "requires_concepts": ["fs_v2_w2d2_fetch_api", "fs_v2_w2d2_rest_json_parsing", "fs_v2_w2d2_api_error_handling"],
        "statement": """### Scenario
In a modern web app, naive `fetch()` usage fails silently because `fetch()` does NOT reject on HTTP 4xx or 5xx server responses—it only rejects on network disconnection or DNS failure. You must build a robust API fetching utility that inspects `response.ok`, parses structured JSON error bodies, and supports configurable retries on transient 5xx server errors.

### Learning Objective
Master the browser `fetch()` API, HTTP status codes (2xx, 4xx, 5xx), parsing JSON response bodies, and defensive retry logic.

### Prerequisites
- `fetch()` response properties: `res.ok`, `res.status`, `res.json()`
- Handling non-2xx status codes
- Asynchronous retry loops with `async`/`await`

### Requirements
Implement `resilientFetch(url, options = {}, maxRetries = 2)`:
1. Performs `fetch(url, options)`.
2. If `res.ok` is true:
   - Returns parsed JSON: `await res.json()`.
3. If `res.status >= 500` and attempts remain (`attempts < maxRetries`):
   - Retries the fetch request.
4. If `res.status` is 4xx or retries are exhausted on 5xx:
   - Tries to parse the error JSON (`await res.json()`).
   - Throws a descriptive `Error` containing `res.status` and the error message from the response.

### Constraints & Edge Cases
- Do not assume `fetch()` throws on HTTP 404 or 500. You must check `res.ok`.
- If response body cannot be parsed as JSON, fall back to `res.statusText`.

### Deliverable
A JavaScript async function `resilientFetch` implementing resilient HTTP client logic.""",
        "verification_criteria": "Verifies response.ok verification, JSON error extraction on non-200 responses, and transient 5xx retry handling.",
        "starter_code": """async function resilientFetch(url, options = {}, maxRetries = 2) {
    // TODO: Loop up to maxRetries + 1 attempts
    // TODO: Inspect res.ok; if true, return res.json()
    // TODO: If res.status >= 500, retry if attempts remain
    // TODO: Otherwise throw Error with status and details
    return null;
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { resilientFetch };
}
""",
        "reference_solution": """async function resilientFetch(url, options = {}, maxRetries = 2) {
    let lastError;

    for (let attempt = 0; attempt <= maxRetries; attempt++) {
        try {
            const res = await fetch(url, options);

            if (res.ok) {
                return await res.json();
            }

            if (res.status >= 500 && attempt < maxRetries) {
                continue; // Retry transient server error
            }

            let errorData;
            try {
                errorData = await res.json();
            } catch {
                errorData = { message: res.statusText };
            }

            throw new Error(`HTTP ${res.status}: ${errorData.message || res.statusText}`);
        } catch (err) {
            lastError = err;
            if (attempt === maxRetries || err.message.startsWith("HTTP 4")) {
                throw err;
            }
        }
    }

    throw lastError;
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { resilientFetch };
}
""",
        "expected_output": """// Example test:
// resilientFetch("https://api.example.com/data")
// Resolves: { success: true, items: [...] }
// On 404: Rejects Error("HTTP 404: Not Found")""",
        "hints": [
            {"hint_level": 1, "content": "Remember that window.fetch resolves successfully on HTTP 404 and 500. You must inspect res.ok to detect failures."},
            {"hint_level": 2, "content": "Check if res.status >= 500 to decide whether a retry is warranted. 4xx errors (client faults) should never be retried."},
            {"hint_level": 3, "content": "Extract the error payload with await res.json() inside a try/catch in case the server returned plain HTML error pages."}
        ]
    },

    # Day 10 (day_id: 192): Backend Fundamentals: Introduction to Backend APIs & Routing
    {
        "id": 195,
        "day_id": 192,
        "task_key": "task_w2d3",
        "task_type": "write_code",
        "title": "Express-Style HTTP Request Router & Middleware Pipeline Engine",
        "order_index": 1,
        "requires_concepts": ["fs_v2_w2d3_backend_architecture", "fs_v2_w2d3_api_routing_middleware", "fs_v2_w2d3_request_response_lifecycle"],
        "statement": """### Scenario
At the core of Node.js web frameworks like Express or Koa is the middleware onion/pipeline architecture. Incoming HTTP requests pass sequentially through an array of middleware functions (for logging, authentication, validation) before hitting the route controller. You will implement a lightweight, composable HTTP Router and Middleware Pipeline engine.

### Learning Objective
Understand backend server architecture, route matching by HTTP method and URL path, the middleware chaining pattern with `next()`, and the request-response lifecycle.

### Prerequisites
- HTTP methods (`GET`, `POST`, `PUT`, `DELETE`)
- Middleware functions accepting `(req, res, next)`
- Sequential asynchronous callback chaining

### Requirements
Implement the `Router` class:
1. `use(middlewareFn)`: Registers a global middleware function `(req, res, next)`.
2. `get(path, handlerFn)` and `post(path, handlerFn)`: Registers route handlers.
3. `handle(req, res)`:
   - Matches incoming `req.method` and `req.path`.
   - Executes all registered global middlewares in order via `next()`.
   - Once all middlewares complete, executes the matched route handler.
   - If no route matches, sets `res.statusCode = 404` and `res.body = "Not Found"`.
4. Middleware can abort the pipeline by sending a response without calling `next()`.

### Constraints & Edge Cases
- Ensure exact match on `method` (case-insensitive) and `path`.
- If a middleware does not call `next()`, the pipeline must halt immediately.

### Deliverable
A JavaScript class `Router` implementing middleware pipeline execution.""",
        "verification_criteria": "Verifies correct sequential middleware chain execution via next(), route matching by method/path, and 404 handling.",
        "starter_code": """class Router {
    constructor() {
        // TODO: Maintain middlewares list and routes map/list
    }

    use(middleware) {
        // TODO: Add middleware function
    }

    get(path, handler) {
        // TODO: Register GET route
    }

    post(path, handler) {
        // TODO: Register POST route
    }

    handle(req, res) {
        // TODO: Sequentially execute middlewares via next(), then matched route handler
    }
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { Router };
}
""",
        "reference_solution": """class Router {
    constructor() {
        this.middlewares = [];
        this.routes = [];
    }

    use(middleware) {
        this.middlewares.push(middleware);
    }

    get(path, handler) {
        this.routes.push({ method: "GET", path, handler });
    }

    post(path, handler) {
        this.routes.push({ method: "POST", path, handler });
    }

    handle(req, res) {
        const method = req.method.toUpperCase();
        const route = this.routes.find(r => r.method === method && r.path === req.path);

        const pipeline = [...this.middlewares];
        if (route) {
            pipeline.push((q, s) => route.handler(q, s));
        } else {
            pipeline.push((q, s) => {
                s.statusCode = 404;
                s.body = "Not Found";
            });
        }

        let idx = 0;
        function next() {
            if (idx < pipeline.length) {
                const current = pipeline[idx++];
                current(req, res, next);
            }
        }

        next();
    }
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { Router };
}
""",
        "expected_output": """// Pipeline execution test:
// router.use((req, res, next) => { req.user = "Alice"; next(); });
// router.get("/profile", (req, res) => { res.body = "Hello " + req.user; });
// Output res.body: 'Hello Alice'
        """,
        "hints": [
            {"hint_level": 1, "content": "Middleware functions take (req, res, next) and call next() to pass execution to the next handler."},
            {"hint_level": 2, "content": "Combine the middlewares array and the matched route handler into a single execution queue."},
            {"hint_level": 3, "content": "Use a closure index counter: let idx = 0; function next() { ... pipeline[idx++](req, res, next); }."}
        ]
    },

    # Day 11 (day_id: 193): Relational Database Essentials: SQL Queries (SELECT, INSERT, UPDATE, DELETE, JOIN)
    {
        "id": 196,
        "day_id": 193,
        "task_key": "task_w2d4",
        "task_type": "sql_query",
        "title": "Multi-Table E-Commerce Customer Lifetime Value & Order SQL Report",
        "order_index": 1,
        "requires_concepts": ["fs_v2_w2d4_sql_crud", "fs_v2_w2d4_relational_schema", "fs_v2_w2d4_table_joins"],
        "statement": """### Scenario
The business operations team requires an executive report summarizing customer lifetime purchasing activity. You must write an ANSI SQL query joining the `customers` and `orders` tables that calculates total completed spend per customer, excludes cancelled orders, and sorts customers by total spend descending.

### Learning Objective
Master relational database queries, table joins (`LEFT JOIN`), aggregate functions (`COUNT`, `SUM`, `COALESCE`), `GROUP BY`, and `HAVING` filters.

### Schema
```sql
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    status VARCHAR(20) NOT NULL, -- 'completed', 'pending', 'cancelled'
    total_amount NUMERIC(10, 2) NOT NULL,
    created_at TIMESTAMP
);
```

### Requirements
Write a single SQL `SELECT` statement that returns:
1. `customer_id`: `customers.id`.
2. `customer_name`: `customers.name`.
3. `order_count`: Count of completed orders for this customer (0 if no completed orders).
4. `total_spent`: Sum of `total_amount` for completed orders (0.00 if none).
- Filter condition: Include only orders where `status = 'completed'` (or customers with zero orders via appropriate join semantics).
- Order results by `total_spent` DESC, then `customer_name` ASC.

### Constraints & Edge Cases
- Customers with no orders must still appear in the report with `order_count = 0` and `total_spent = 0.00`.
- Use `COALESCE(SUM(...), 0.00)` to ensure NULL is never returned.

### Deliverable
A single standard ANSI SQL query fulfilling all requirements.""",
        "verification_criteria": "Verifies correct LEFT JOIN usage, filtering completed orders without eliminating zero-order customers, COALESCE handling, and ordering.",
        "starter_code": """-- Write your SQL query below:
SELECT
    -- TODO: Select customer id, name, order count, and coalesce sum of total_amount
FROM customers c
-- TODO: Join orders table appropriately
-- TODO: Filter and Group By
-- TODO: Order By total_spent DESC, customer_name ASC
;
""",
        "reference_solution": """SELECT
    c.id AS customer_id,
    c.name AS customer_name,
    COUNT(o.id) AS order_count,
    COALESCE(SUM(o.total_amount), 0.00) AS total_spent
FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id AND o.status = 'completed'
GROUP BY c.id, c.name
ORDER BY total_spent DESC, customer_name ASC;
""",
        "expected_output": """customer_id | customer_name | order_count | total_spent
1           | Alice Smith   | 3           | 450.00
2           | Bob Jones     | 1           | 120.50
3           | Carol White   | 0           | 0.00""",
        "hints": [
            {"hint_level": 1, "content": "To include customers who have zero completed orders, use a LEFT JOIN instead of an INNER JOIN."},
            {"hint_level": 2, "content": "Place the 'o.status = completed' filter inside the ON clause of the LEFT JOIN, NOT in the WHERE clause!"},
            {"hint_level": 3, "content": "Use COALESCE(SUM(o.total_amount), 0.00) to replace NULL with 0.00 for customers without completed orders."}
        ]
    },

    # Day 12 (day_id: 194): Backend Database Integration: Connecting API Routes to a SQL Database
    {
        "id": 197,
        "day_id": 194,
        "task_key": "task_w2d5",
        "task_type": "write_code",
        "title": "SQL Injection Prevention & Parameterized Database Repository Engine",
        "order_index": 1,
        "requires_concepts": ["fs_v2_w2d5_db_drivers", "fs_v2_w2d5_parameterized_queries", "fs_v2_w2d5_connection_pooling"],
        "statement": """### Scenario
A security audit uncovered severe SQL Injection vulnerabilities where user-supplied search strings were concatenated directly into SQL queries (`"SELECT * FROM users WHERE email = '" + input + "'"`). An attacker entered `' OR '1'='1` and dumped the entire user credentials database. You must build a secure database repository utilizing parameterized prepared queries and connection pool release semantics.

### Learning Objective
Understand how SQL injection occurs, why parameterization prevents malicious SQL payload execution at the database protocol level, and manage database connection life cycles.

### Prerequisites
- Parameterized queries (`?` or `$1` placeholders)
- The database connection pool abstraction (`pool.query(sql, params)`)
- Escaping vs prepared statement AST compilation

### Requirements
Implement the `UserRepository` class:
1. `constructor(dbPool)`: Stores connection pool.
2. `async findByEmail(email)`:
   - Executes parameterized query: `SELECT id, name, email, role FROM users WHERE email = $1`.
   - Passes `[email]` as parameters.
   - Returns the user object, or `null` if not found.
3. `async updateRole(userId, newRole)`:
   - Validates `newRole` is one of `['ADMIN', 'MEMBER', 'VIEWER']`.
   - Executes parameterized query: `UPDATE users SET role = $1 WHERE id = $2 RETURNING id, role`.
   - Passes `[newRole, userId]` as parameters.
   - Returns updated record.

### Constraints & Edge Cases
- Never use string interpolation or template literals to concatenate `email`, `userId`, or `newRole` into SQL strings.
- Throw `IllegalArgumentException` / `Error("Invalid role")` if an unauthorized role is supplied.

### Deliverable
A JavaScript class `UserRepository` demonstrating parameterized query protection.""",
        "verification_criteria": "Verifies 100% parameterized SQL query execution with no string interpolation and role validation.",
        "starter_code": """class UserRepository {
    constructor(dbPool) {
        this.dbPool = dbPool;
    }

    async findByEmail(email) {
        // TODO: Execute parameterized query using $1 placeholder
        return null;
    }

    async updateRole(userId, newRole) {
        // TODO: Validate role and execute parameterized update using $1, $2
        return null;
    }
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { UserRepository };
}
""",
        "reference_solution": """class UserRepository {
    constructor(dbPool) {
        this.dbPool = dbPool;
    }

    async findByEmail(email) {
        const queryText = "SELECT id, name, email, role FROM users WHERE email = $1";
        const result = await this.dbPool.query(queryText, [email]);
        return result.rows.length > 0 ? result.rows[0] : null;
    }

    async updateRole(userId, newRole) {
        const allowedRoles = ["ADMIN", "MEMBER", "VIEWER"];
        if (!allowedRoles.includes(newRole)) {
            throw new Error(`Invalid role: ${newRole}`);
        }

        const queryText = "UPDATE users SET role = $1 WHERE id = $2 RETURNING id, role";
        const result = await this.dbPool.query(queryText, [newRole, userId]);
        return result.rows.length > 0 ? result.rows[0] : null;
    }
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { UserRepository };
}
""",
        "expected_output": """// UserRepository test with mock pool:
// findByEmail("admin@site.com") -> returns { id: 1, email: "admin@site.com", role: "ADMIN" }
// SQL injection attempt "admin@site.com' OR 1=1--" treated literally as email string""",
        "hints": [
            {"hint_level": 1, "content": "Parameterized queries separate the SQL syntax from user data. The database compiles the statement before inserting parameters."},
            {"hint_level": 2, "content": "Pass parameters as an array: dbPool.query(sql, [param1, param2]). Never write `${param}` in the SQL string."},
            {"hint_level": 3, "content": "Check allowedRoles.includes(newRole) before firing the query to enforce domain invariants."}
        ]
    },

    # Day 13 (day_id: 195): Full-Stack Integration: Connecting Frontend fetch() to Backend DB API + CORS
    {
        "id": 198,
        "day_id": 195,
        "task_key": "task_w2d6",
        "task_type": "systems_integration",
        "title": "Cross-Origin Resource Sharing (CORS) Preflight & Bearer JWT Middleware",
        "order_index": 1,
        "requires_concepts": ["fs_v2_w2d6_cors_preflight", "fs_v2_w2d6_fullstack_data_flow", "fs_v2_w2d6_jwt_auth_headers"],
        "statement": """### Scenario
In a decoupled web architecture, the React frontend is hosted on `https://app.client.com` while the Express backend API runs on `https://api.service.com`. Browsers block cross-origin AJAX requests unless the server responds to `OPTIONS` preflight checks with correct CORS headers. Furthermore, protected routes must extract and validate `Authorization: Bearer <token>` headers.

### Learning Objective
Understand the Same-Origin Policy (SOP), HTTP CORS headers (`Access-Control-Allow-Origin`, `Methods`, `Headers`), browser `OPTIONS` preflight requests, and Bearer token parsing.

### Prerequisites
- CORS preflight handshake mechanics (`OPTIONS` method)
- Standard CORS response headers
- Bearer token header format (`Authorization: Bearer <jwt>`)

### Requirements
Implement `corsAndAuthMiddleware(allowedOrigins, secretKey)`:
- Returns a middleware function `(req, res, next)`:
  1. CORS handling:
     - If `req.headers.origin` is in `allowedOrigins`:
       - Set `res.setHeader('Access-Control-Allow-Origin', req.headers.origin)`.
       - Set `res.setHeader('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')`.
       - Set `res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization')`.
     - If `req.method === 'OPTIONS'`:
       - Send `res.statusCode = 204` and terminate (do not call `next()`).
  2. Bearer Authentication (for non-OPTIONS requests to `/api/protected/*`):
     - Check `req.headers.authorization`.
     - If missing or does not start with `"Bearer "`, return `401 Unauthorized` (`res.statusCode = 401; res.body = "Unauthorized"`).
     - Otherwise, attach `req.authToken = header.split(" ")[1]` and call `next()`.
  3. For public routes, call `next()`.

### Constraints & Edge Cases
- Do not use wildcard `*` for Access-Control-Allow-Origin when supporting credentials.
- Handle malformed or missing Authorization headers safely without throwing uncaught exceptions.

### Deliverable
A JavaScript middleware generator function `corsAndAuthMiddleware`.""",
        "verification_criteria": "Verifies CORS header generation, preflight OPTIONS 204 short-circuiting, and robust Bearer token extraction on protected endpoints.",
        "starter_code": """function corsAndAuthMiddleware(allowedOrigins, secretKey) {
    return function(req, res, next) {
        // TODO: Handle CORS headers if req.headers.origin is in allowedOrigins
        // TODO: If OPTIONS request, respond 204 and stop
        // TODO: If path starts with /api/protected, validate Authorization Bearer header
        // TODO: Call next() if valid
    };
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { corsAndAuthMiddleware };
}
""",
        "reference_solution": """function corsAndAuthMiddleware(allowedOrigins, secretKey) {
    return function(req, res, next) {
        const origin = req.headers && req.headers.origin;

        if (origin && allowedOrigins.includes(origin)) {
            res.setHeader("Access-Control-Allow-Origin", origin);
            res.setHeader("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS");
            res.setHeader("Access-Control-Allow-Headers", "Content-Type, Authorization");
        }

        if (req.method === "OPTIONS") {
            res.statusCode = 204;
            res.body = "";
            return;
        }

        if (req.path && req.path.startsWith("/api/protected")) {
            const authHeader = req.headers && req.headers.authorization;
            if (!authHeader || !authHeader.startsWith("Bearer ")) {
                res.statusCode = 401;
                res.body = JSON.stringify({ error: "Unauthorized" });
                return;
            }
            req.authToken = authHeader.substring(7);
        }

        next();
    };
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { corsAndAuthMiddleware };
}
""",
        "expected_output": """// Preflight OPTIONS test:
// Request: OPTIONS /api/protected/data, Origin: https://app.client.com
// Response: statusCode 204, Access-Control-Allow-Origin: https://app.client.com""",
        "hints": [
            {"hint_level": 1, "content": "When browsers send complex requests (custom headers like Authorization), they first send an OPTIONS preflight request."},
            {"hint_level": 2, "content": "Preflight OPTIONS requests should return status 204 (No Content) with the appropriate Access-Control-Allow-* headers."},
            {"hint_level": 3, "content": "For Bearer auth, verify authHeader.startsWith('Bearer ') and extract the token with authHeader.substring(7)."}
        ]
    },

    # Day 14 (day_id: 196): Week 2 Assessment & Project: End-to-End Full-Stack CRUD Application
    {
        "id": 199,
        "day_id": 196,
        "task_key": "task_w2d7",
        "task_type": "full_stack_build",
        "title": "Week 2 Capstone Project: End-to-End Full-Stack Product Inventory CRUD API",
        "order_index": 1,
        "requires_concepts": ["fs_v2_w2d7_crud_fullstack_model", "fs_v2_w2d7_api_integration", "fs_v2_w2d7_capstone_deployment"],
        "statement": """### Scenario
As the Week 2 Capstone Project, you will build an end-to-end full-stack Product Inventory service. The system implements complete CRUD REST endpoints (`GET /products`, `GET /products/:id`, `POST /products`, `DELETE /products/:id`), enforces payload validation, interacts with a mock relational database repository with parameterized queries, and handles error states with proper HTTP status codes.

### Learning Objective
Synthesize all Phase 2A full-stack concepts: REST principles, async/await, database repository patterns, status codes, input sanitization, and structured API responses.

### Prerequisites
- RESTful HTTP verbs: GET (read), POST (create), DELETE (remove)
- HTTP status codes: 200 OK, 201 Created, 400 Bad Request, 404 Not Found
- Relational query abstraction

### Requirements
Implement the `ProductController` class:
1. `constructor(productRepository)`: Receives repository dependency.
2. Route handlers:
   - `async getAll(req, res)`:
     - Fetches all products from repository.
     - Responds with `status 200` and JSON `products` array.
   - `async getById(req, res)`:
     - Extracts `id` from `req.params.id`.
     - Fetches product. If not found, responds with `status 404` and `{ error: "Product not found" }`.
     - Otherwise, responds `status 200` and product object.
   - `async create(req, res)`:
     - Validates `req.body`: `name` must be non-empty string, `price` must be a positive number.
     - If invalid, responds `status 400` and `{ error: "Validation failed" }`.
     - Otherwise, inserts product via repository and responds `status 201` with created product.
   - `async remove(req, res)`:
     - Deletes product by `id`. If product did not exist, responds `404`.
     - If deleted, responds `status 200` and `{ message: "Product deleted" }`.

### Constraints & Edge Cases
- All negative prices or missing names must be caught in `create`.
- Return proper HTTP status codes (200, 201, 400, 404).

### Deliverable
A complete JavaScript class `ProductController` implementing full-stack CRUD routes.""",
        "verification_criteria": "Verifies complete CRUD operations, input validation with 400 response, 404 handling on missing resources, and 201 on creation.",
        "starter_code": """class ProductController {
    constructor(productRepository) {
        this.repo = productRepository;
    }

    async getAll(req, res) {
        // TODO: Return all products with 200
    }

    async getById(req, res) {
        // TODO: Return product with 200 or 404 if not found
    }

    async create(req, res) {
        // TODO: Validate name and positive price; return 400 on error, 201 on success
    }

    async remove(req, res) {
        // TODO: Delete product; return 200 on success, 404 if not found
    }
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { ProductController };
}
""",
        "reference_solution": """class ProductController {
    constructor(productRepository) {
        this.repo = productRepository;
    }

    async getAll(req, res) {
        const products = await this.repo.findAll();
        res.statusCode = 200;
        res.body = JSON.stringify(products);
    }

    async getById(req, res) {
        const id = parseInt(req.params.id, 10);
        const product = await this.repo.findById(id);
        if (!product) {
            res.statusCode = 404;
            res.body = JSON.stringify({ error: "Product not found" });
            return;
        }
        res.statusCode = 200;
        res.body = JSON.stringify(product);
    }

    async create(req, res) {
        const { name, price } = req.body || {};
        if (!name || typeof name !== "string" || name.trim() === "" || typeof price !== "number" || price <= 0) {
            res.statusCode = 400;
            res.body = JSON.stringify({ error: "Validation failed" });
            return;
        }

        const newProduct = await this.repo.create({ name: name.trim(), price });
        res.statusCode = 201;
        res.body = JSON.stringify(newProduct);
    }

    async remove(req, res) {
        const id = parseInt(req.params.id, 10);
        const deleted = await this.repo.delete(id);
        if (!deleted) {
            res.statusCode = 404;
            res.body = JSON.stringify({ error: "Product not found" });
            return;
        }
        res.statusCode = 200;
        res.body = JSON.stringify({ message: "Product deleted" });
    }
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = { ProductController };
}
""",
        "expected_output": """// ProductController integration trace:
// POST /products { name: "Widget", price: 19.99 } -> 201 Created
// GET /products/1 -> 200 OK
// GET /products/999 -> 404 Not Found""",
        "hints": [
            {"hint_level": 1, "content": "REST convention: return 201 for resource creation, 200 for successful retrieval/deletion, 400 for validation errors, and 404 for missing items."},
            {"hint_level": 2, "content": "Validate both name (truthy string) and price (number > 0) before invoking the repository create method."},
            {"hint_level": 3, "content": "Parse the route parameter id as an integer: parseInt(req.params.id, 10)."}
        ]
    }
]
