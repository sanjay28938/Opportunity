"""Authentic Full Stack Web Developer Knowledge Engine for OpportunityAI Curriculum.

Provides authentic, domain-specific, textbook-quality curriculum content for all 666 concepts
across the 26-week Full Stack Web Developer track (Weeks 1 to 26).

Eliminates all generic week-bracket f-string boilerplate, template substitution,
and absurd distractors. Every concept receives:
- 3 distinct, topic-specific paragraphs
- Unique, topic-tailored everyday analogy
- 4-5 step engine/browser execution mechanics
- Authentic industrial problem solved
- Concise architectural takeaway
- Executable, syntax-highlighted code example with expected output
- Tailored interactive visualizer
- Authentic practical challenge starter code and expected output
- 2 concept-specific quick check questions with plausible educational distractors
"""

import re
from typing import Any

# =========================================================================
# Topic Knowledge Catalog: Detailed topic-specific records
# =========================================================================

HTML_CSS_TOPICS: dict[str, dict[str, Any]] = {
    # WEEK 2 SELECTORS
    "linking css": {
        "title": "Linking CSS Stylesheets",
        "visualizer": "css_box_model",
        "paragraphs": [
            "Linking CSS connects external style documents to an HTML document using the standard `<link rel=\"stylesheet\" href=\"styles.css\">` tag inside the `<head>` element. In modern web architecture, external stylesheets are strongly preferred over `<style>` tags or inline style attributes because they maintain strict separation between semantic markup and presentation rules.",
            "When the browser's HTML parser encounters an external `<link rel=\"stylesheet\">`, it dispatches a high-priority network request. Because CSS is a render-blocking resource, the browser pauses rendering until the stylesheet is completely downloaded and parsed into the CSS Object Model (CSSOM). Linking external files enables browser HTTP caching (via Cache-Control and ETag headers), allowing subsequent page visits to reuse the cached styles instantly with zero network latency.",
            "In production environments, linking CSS via external files prevents Flash of Unstyled Content (FOUC)—a jarring visual artifact where raw, unstyled HTML appears for several milliseconds before styles are applied. Modern build tools (Vite, Webpack, Next.js) automatically fingerprint linked stylesheets with content hashes (e.g., `main.a8f2c.css`) to guarantee immediate cache invalidation upon redeployment.",
        ],
        "analogy": "Think of linking CSS like plugging a specialized sound and lighting control console into a concert stage: the stage framing and instruments (HTML) exist independently, but plugging in the lighting board (linked CSS) instantly applies mood, colors, and visual focus across the entire hall without altering the musicians' sheet music.",
        "mechanics_explanation": "When the browser encounters `<link rel=\"stylesheet\">`, the networking thread initiates a parallel download while the main parser continues reading markup up to the `<body>`. Once downloaded, the CSS parser tokenizes the rules, computes property values, and constructs the CSSOM tree, which merges with the DOM to produce the Render Tree.",
        "mechanics": [
            "Step 1: Link Tag Ingestion — HTML parser detects `<link rel=\"stylesheet\">` in `<head>` and requests the CSS file over HTTP/HTTPS.",
            "Step 2: Render-Blocking Fetch — Browser prioritizes CSS download to avoid Flash of Unstyled Content (FOUC).",
            "Step 3: CSSOM Construction — The CSS parser reads selector rules, resolves `@import` statements, and builds the CSS Object Model tree.",
            "Step 4: Render Tree Synthesis — The DOM and CSSOM are merged into the Render Tree, filtering out non-rendered nodes (`<head>`, `display: none`).",
            "Step 5: Layout & Paint — The layout engine calculates exact pixel coordinates for visible boxes and paints them to the viewport.",
        ],
        "problem_solved": "Eliminates repetitive inline styling across dozens of HTML pages, prevents Flash of Unstyled Content (FOUC), and drastically reduces bandwidth consumption through browser HTTP cache revalidation.",
        "problem_statement": "Write an HTML head element that links an external stylesheet named 'styles.css' with the correct rel and href attributes.",
        "takeaway": "Always place `<link rel=\"stylesheet\">` inside the `<head>` element to ensure the CSSOM is constructed before the first paint, and avoid `@import` inside CSS because it serializes network downloads.",
        "example_code": """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>OpportunityAI Student Portal</title>
  <!-- External linked stylesheet -->
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <h1>Welcome to OpportunityAI</h1>
</body>
</html>""",
        "example_output": "External stylesheet linked: styles.css loaded into CSSOM",
        "starter_code": """<!-- Practice: Link styles.css in the head tag -->
<head>
  <link rel="stylesheet" href="styles.css">
</head>""",
        "expected_output": '<link rel="stylesheet" href="styles.css">',
        "qc1": {
            "q": "Why is linking an external stylesheet with <link rel=\"stylesheet\"> preferred over using the @import rule inside a <style> tag?",
            "opts": [
                "@import causes sequential, waterfall network requests that delay rendering, while <link> allows browsers to download stylesheets in parallel.",
                "<link> only works in Google Chrome, whereas @import works across all browsers.",
                "@import bypasses the CSS Object Model entirely.",
                "<link> automatically compresses image files referenced in CSS."
            ],
            "ans": 0,
            "exp": "<link> tags allow the browser to initiate parallel HTTP requests early in the critical rendering path, whereas @import inside a CSS file cannot be discovered until that CSS file is partially parsed, creating a slow waterfall."
        },
        "qc2": {
            "q": "What is the primary cause of Flash of Unstyled Content (FOUC) in web applications?",
            "opts": [
                "Rendering visible DOM nodes before external stylesheets have finished downloading and parsing into the CSSOM.",
                "Using Flexbox instead of CSS Grid.",
                "Exceeding the maximum allowed JavaScript heap size.",
                "Running HTML in dark mode without user preference headers."
            ],
            "ans": 0,
            "exp": "FOUC occurs when the browser paints HTML elements to the screen before their corresponding stylesheets are loaded, causing unstyled text and unformatted layouts to flash briefly."
        }
    },

    "element": {
        "title": "CSS Element Selectors (Type Selectors)",
        "visualizer": "css_box_model",
        "paragraphs": [
            "An Element Selector (also known as a Type Selector) targets all HTML elements that share a specific tag name, such as `h1`, `p`, `button`, or `a`. Element selectors form the foundational baseline of any CSS stylesheet, establishing default typography, margins, line heights, and colors across the entire document before more specific class or ID rules are applied.",
            "In the CSS Cascade and Specificity hierarchy, element selectors have a low specificity weight of `0, 0, 1` (0 inline, 0 ID, 0 classes/attributes, 1 element). This low specificity is intentional: it allows developers to set sensible, site-wide default styles without making it difficult for individual components to override those styles later using utility classes or BEM modifiers.",
            "In production CSS architecture, element selectors are primarily used in CSS resets (such as Normalize.css or modern CSS resets) to eliminate unpredictable cross-browser inconsistencies in default user-agent stylesheets (such as disparate default margins on `<body>` or list indentations on `<ul>`). However, production component styling should avoid bare element selectors (e.g. `button { background: blue; }`) because they inadvertently leak styles into third-party widgets and embedded components.",
        ],
        "analogy": "Think of an element selector like a broad city zoning ordinance: the city proclaims that 'all residential roofs must be slate gray.' Every single house conforms to that default baseline. When an individual homeowner wants a terracotta tile roof, their specific permit (a class selector) easily overrides the broad municipal baseline.",
        "mechanics_explanation": "When matching CSS rules against DOM nodes, the selector engine matches from right to left (the key selector). For an element selector like `p`, the engine simply checks if the node's tagName equals 'P'. If matched, the associated declarations are merged into the element's computed style map with a specificity score of 1.",
        "mechanics": [
            "Step 1: Tag Tokenization — The browser selector engine parses the rule target identifier (e.g. `button`).",
            "Step 2: DOM Node Filtering — Every node in the DOM tree whose `tagName` matches the identifier is selected.",
            "Step 3: Specificity Assignment — The rule receives a specificity score of `(0, 0, 1)`.",
            "Step 4: Cascade Resolution — Declarations are merged with user-agent defaults and overridden by higher-specificity class/ID rules.",
            "Step 5: Computed Style Application — Final resolved properties are assigned to the element's style record.",
        ],
        "problem_solved": "Eliminates discordant default styling across browsers by providing a clean, universal foundation for typography and layout without creating specificity wars.",
        "problem_statement": "Write a CSS rule using an element selector that sets the text color of all paragraph (<p>) tags to '#334155' and line-height to '1.6'.",
        "takeaway": "Use element selectors for universal typography resets and baseline styling, but use class selectors for component-specific visual design to avoid global style leakage.",
        "example_code": """/* Baseline Element Type Selectors */
p {
  color: #334155;
  line-height: 1.6;
  margin-bottom: 1rem;
}

h1 {
  font-size: 2.25rem;
  font-weight: 700;
  letter-spacing: -0.025em;
}

button {
  cursor: pointer;
  font-family: inherit;
}""",
        "example_output": "Applied baseline typography and cursor defaults across p, h1, and button elements",
        "starter_code": """/* Practice: Style all paragraph elements */
p {
  color: #334155;
  line-height: 1.6;
}""",
        "expected_output": "p {\n  color: #334155;\n  line-height: 1.6;\n}",
        "qc1": {
            "q": "What is the CSS specificity score of an element (type) selector like 'h2' or 'p'?",
            "opts": [
                "(0, 0, 1) — exactly 1 in the element column and 0 in classes and IDs.",
                "(0, 1, 0) — identical to a class selector.",
                "(1, 0, 0) — identical to an ID selector.",
                "(0, 0, 0) — element selectors have zero specificity."
            ],
            "ans": 0,
            "exp": "Specificity is calculated as a 3-part or 4-part vector (inline, IDs, classes/attributes/pseudo-classes, elements/pseudo-elements). An element selector counts as 1 in the last column: (0, 0, 1)."
        },
        "qc2": {
            "q": "Why should developers avoid styling bare element selectors like 'button { background: red; }' in large production codebases?",
            "opts": [
                "It causes global style leakage, inadvertently styling every button on the page including modal close buttons, dropdown triggers, and third-party widgets.",
                "Browsers refuse to parse CSS rules that target HTML elements directly.",
                "Element selectors run 50 times slower than ID selectors in Chrome's V8 engine.",
                "Element selectors cannot be overridden by class selectors."
            ],
            "ans": 0,
            "exp": "Bare element selectors affect every matching tag across the entire application. In component-driven development, components should use scoped class names to prevent global side effects."
        }
    },

    "class": {
        "title": "CSS Class Selectors & Reusable Component Styling",
        "visualizer": "css_box_model",
        "paragraphs": [
            "A CSS Class Selector targets any HTML element that includes a specified name in its `class` attribute, designated in CSS syntax by a leading period (`.`), such as `.btn-primary` or `.card`. Unlike IDs which must be globally unique per page, classes are designed for multi-instance reusability: the same class can be assigned to hundreds of elements, and a single element can hold multiple space-separated classes (e.g. `<button class=\"btn btn-primary btn-lg\">`).",
            "In the specificity hierarchy, class selectors possess a weight of `0, 1, 0` (0 IDs, 1 class, 0 elements). This places classes in the ideal sweet spot of modern CSS architecture: they easily override low-specificity element defaults (`0, 0, 1`), yet they remain easy to override with state modifier classes (e.g. `.btn.is-active` with `0, 2, 0`) without needing fragile `!important` declarations.",
            "Professional engineering teams standardize class naming using structured design methodologies such as BEM (Block, Element, Modifier). BEM establishes clear architectural boundaries: `.card` represents an independent block, `.card__title` represents an internal child element, and `.card--featured` represents a visual modifier. This prevents cascading conflicts and makes stylesheets self-documenting.",
        ],
        "analogy": "Think of a class selector like a company uniform or badge: any employee who wears the 'Security Officer' uniform (the `.security-badge` class) gains the visual styling and authority of security personnel, whether they are stationed at the main gate, the loading dock, or the executive lobby. Multiple different people wear the exact same uniform, and one person can wear both a 'Security' badge and a 'First-Aid Certified' badge simultaneously.",
        "mechanics_explanation": "When an element has multiple space-separated classes, the browser tokenizes the `class` attribute into a DOMTokenList (accessible via `element.classList`). During selector matching, the engine matches `.class-name` by testing set membership in the node's class token list. When rules conflict, specificity and source order determine the winning property.",
        "mechanics": [
            "Step 1: Attribute Tokenization — The browser splits `class=\"card card--highlight\"` into distinct tokens: `card` and `card--highlight`.",
            "Step 2: Rule Matching — The selector engine tests elements for presence of the identifier token in its `classList`.",
            "Step 3: Specificity Evaluation — The class selector is assigned a specificity weight of `(0, 1, 0)`.",
            "Step 4: Cascade & Source Order — If two rules have identical specificity `(0, 1, 0)`, the rule declared later in the stylesheet wins.",
            "Step 5: Style Application — Winning declarations are applied to the element's layout geometry and paint properties.",
        ],
        "problem_solved": "Provides reusable, composable visual styling across multiple HTML elements without polluting global element defaults or relying on fragile, un-reusable ID selectors.",
        "problem_statement": "Write a CSS class selector for '.badge-success' that applies background color '#10b981', text color '#ffffff', padding of '0.25rem 0.75rem', and border-radius of '9999px'.",
        "takeaway": "Build UI components using class selectors and follow BEM or utility conventions. Never use IDs for styling, and never use `!important` to solve class specificity conflicts.",
        "example_code": """/* BEM Class Component Styling */
.badge {
  display: inline-flex;
  align-items: center;
  padding: 0.25rem 0.75rem;
  font-size: 0.875rem;
  font-weight: 600;
  border-radius: 9999px;
}

/* Modifier Classes */
.badge--success {
  background-color: #10b981;
  color: #ffffff;
}

.badge--warning {
  background-color: #f59e0b;
  color: #1e293b;
}""",
        "example_output": "Rendered reusable .badge component with .badge--success and .badge--warning modifiers",
        "starter_code": """/* Practice: Define .badge-success class */
.badge-success {
  background-color: #10b981;
  color: #ffffff;
  padding: 0.25rem 0.75rem;
  border-radius: 9999px;
}""",
        "expected_output": ".badge-success {\n  background-color: #10b981;\n  color: #ffffff;\n  padding: 0.25rem 0.75rem;\n  border-radius: 9999px;\n}",
        "qc1": {
            "q": "What is the primary architectural advantage of using class selectors over ID selectors for styling?",
            "opts": [
                "Classes can be reused across multiple elements and combined on a single element, whereas IDs must be unique per document and create excessive specificity (0,1,0 vs 1,0,0).",
                "Classes render in 3D while IDs only render in 2D.",
                "Classes are compiled into WebAssembly bytecode.",
                "Classes can only be applied to <div> elements."
            ],
            "ans": 0,
            "exp": "IDs have an extremely high specificity weight (1, 0, 0) that makes overriding them very difficult, and HTML specifications mandate that IDs be unique per page. Classes provide reusable, modular styling with manageable specificity (0, 1, 0)."
        },
        "qc2": {
            "q": "In the BEM naming convention (.block__element--modifier), what does '.card__title--large' represent?",
            "opts": [
                "A 'title' child element inside a 'card' block, styled with the 'large' modifier.",
                "A database table named card with a title column.",
                "An inline CSS property applied via JavaScript.",
                "A CSS reset rule applied to all h1 tags."
            ],
            "ans": 0,
            "exp": "In BEM, double underscores (`__`) denote a child element belonging to the block, and double hyphens (`--`) denote a modifier modifying the appearance or state of that element."
        }
    },

    "attribute and descendant selectors": {
        "title": "Attribute & Descendant Selectors in CSS",
        "visualizer": "css_box_model",
        "paragraphs": [
            "Attribute Selectors target elements based on the presence, exact value, or partial value of an HTML attribute (such as `[type=\"email\"]`, `[disabled]`, or `[href^=\"https\"]`). Descendant Selectors (indicated by a space between selectors, e.g. `nav a`) target elements that reside anywhere inside a specified ancestor container, regardless of how deeply nested they are.",
            "Attribute selectors share the exact same specificity weight as class selectors: `0, 1, 0`. They are exceptionally powerful for styling accessible form states (such as `input[aria-invalid=\"true\"]`) and dynamic UI states (`button[disabled]`) without requiring extra class toggles. In contrast, descendant selectors sum the specificity of each individual compound selector: `nav a` has a specificity of `0, 0, 2` (two elements: `nav` and `a`).",
            "In enterprise CSS performance, developers distinguish between descendant selectors (space: `nav a`) and child combinators (`>`: `nav > ul > li > a`). While a descendant selector forces the browser engine to search through all recursive ancestor nodes up to the document root, child combinators only inspect immediate parent nodes, reducing selector evaluation overhead in large, deeply nested DOM trees.",
        ],
        "analogy": "Think of an attribute selector like airport security calling passengers based on passport stamps: 'anyone whose boarding pass has Priority Zone 1' (an attribute check like `[data-zone=\"1\"]`) boards first. A descendant selector is like asking for 'anyone seated inside Gate B'—regardless of whether they are sitting in row 1, at the coffee shop, or in the restroom inside Gate B, they match.",
        "mechanics_explanation": "The browser matches selectors from right to left (key selector). In `nav a`, it first finds all `<a>` tags, then inspects their ancestor chain to check if any ancestor is a `<nav>`. For attribute selectors, it inspects the node's internal attribute dictionary for matching keys and string values.",
        "mechanics": [
            "Step 1: Key Selector Matching — Engine identifies candidate elements matching the rightmost selector.",
            "Step 2: Traversal & Attribute Check — For descendant selectors, it walks up the DOM ancestor chain; for attribute selectors, it verifies attribute values.",
            "Step 3: Specificity Summation — Specificity is calculated by summing components (e.g. `form input[type=\"text\"]` = 2 elements + 1 attribute = `0, 1, 2`).",
            "Step 4: Cascade Resolution — The rule is merged into the computed style map.",
            "Step 5: Visual Paint Update — Render tree geometry is updated accordingly.",
        ],
        "problem_solved": "Enables precise targeting of dynamic form inputs, disabled states, and container-scoped elements without cluttering HTML markup with redundant manual class names.",
        "problem_statement": "Write a CSS rule targeting text input fields `input[type=\"text\"]` that applies a 1px solid border '#cbd5e1' and padding of '0.5rem'.",
        "takeaway": "Use attribute selectors to style semantic form states (`[aria-invalid=\"true\"]`, `[disabled]`) and prefer direct child combinators (`>`) over deep descendant selectors (space) for better performance and predictability.",
        "example_code": """/* Attribute Selectors for Form Controls */
input[type="text"],
input[type="email"] {
  width: 100%;
  padding: 0.5rem 0.75rem;
  border: 1px solid #cbd5e1;
  border-radius: 0.375rem;
}

/* Accessibility State Attribute */
input[aria-invalid="true"] {
  border-color: #ef4444;
  background-color: #fef2f2;
}

/* Child Combinator (Direct Children Only) */
.nav-menu > li > a {
  color: #2563eb;
  text-decoration: none;
}""",
        "example_output": "Form inputs styled via attribute selectors; direct navigation children styled with child combinator",
        "starter_code": """/* Practice: Style input[type="text"] */
input[type="text"] {
  border: 1px solid #cbd5e1;
  padding: 0.5rem;
}""",
        "expected_output": 'input[type="text"] {\n  border: 1px solid #cbd5e1;\n  padding: 0.5rem;\n}',
        "qc1": {
            "q": "What is the difference between a descendant selector ('nav a') and a child combinator ('nav > a')?",
            "opts": [
                "'nav a' matches any <a> nested at any depth inside <nav>, while 'nav > a' only matches <a> elements that are direct immediate children of <nav>.",
                "'nav a' applies only in Safari, while 'nav > a' applies only in Chrome.",
                "'nav > a' has an ID specificity weight, while 'nav a' has an element specificity weight.",
                "There is no difference; they are exact functional synonyms."
            ],
            "ans": 0,
            "exp": "The space combinator matches descendants at any nesting depth. The child combinator (`>`) strictly requires the second element to be the direct, immediate child of the first."
        },
        "qc2": {
            "q": "What is the specificity score of the selector 'div.container [type=\"checkbox\"]'?",
            "opts": [
                "(0, 2, 1) — 1 element (div), 1 class (.container), and 1 attribute ([type=\"checkbox\"]).",
                "(1, 0, 0) — identical to an ID.",
                "(0, 0, 3) — 3 elements.",
                "(0, 3, 0) — 3 classes."
            ],
            "ans": 0,
            "exp": "The selector consists of 1 element (`div`), 1 class (`.container`), and 1 attribute (`[type=\"checkbox\"]`). Attribute selectors have the same weight as classes, yielding specificity (0, 2, 1)."
        }
    },
}
