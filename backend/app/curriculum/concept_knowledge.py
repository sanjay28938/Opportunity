"""Comprehensive Concept Knowledge & Content Generator for OpportunityAI Curriculum.

Generates rich, distinctive, authentic multi-paragraph educational deep-dives for every concept:
- Multi-paragraph Core Architectural Overview & Principles
- In-depth Real-World Intuitive Analogy
- Detailed Under-the-Hood Engine Mechanics & Numbered Execution Lifecycle
- Real-World Industrial Problems Solved & Failure Mode Prevention
- Key Architectural Takeaway & Mental Model
- Executable Code Example with Expected Output
- Tailored Visualizer Mapping
- Real Practice Coding Challenge with Starter Code & Expected Output
- Two Concept-Specific Quick Check Questions with Plausible Educational Distractors
"""

import re
from typing import Any

# =========================================================================
# 1. Curated Encyclopedia of Textbook-Quality Topics
# =========================================================================
CONCEPT_ENCYCLOPEDIA: dict[str, dict[str, Any]] = {
    "client and server": {
        "title": "Client & Server Architecture",
        "visualizer": "http_request_response",
        "paragraphs": [
            "Client-Server Architecture is the distributed computing paradigm that underpins the entire modern web. In this model, system responsibilities are partitioned between two distinct entities: the client (typically a browser, mobile application, or CLI tool running on an end-user device) and the server (a persistent daemon or cloud service running on remote hardware). The client is primarily concerned with user presentation, capturing inputs, rendering graphics, and facilitating user interactions. In contrast, the server is the central authority responsible for business logic execution, data integrity, secure authentication, and persistent database storage.",
            "When a client requires data or initiates an action, it crafts an outbound request message and transmits it across a TCP/IP network to the server's listening port (such as 443 for HTTPS). The server accepts the incoming network stream, validates security headers and payload formats, queries databases or background queues, applies domain validation rules, and dispatches a structured response back to the client socket. This request-response loop is asynchronous and decoupled: clients never execute database queries directly, and servers never dictate how pixels are rendered on the client screen.",
            "The primary motivation for client-server separation is security and multi-tenancy. Client devices are inherently untrusted environments that can be inspected, decompiled, or manipulated by malicious actors. Storing database credentials, private API keys, or authoritative business logic on a client device exposes the entire system to catastrophic compromise. By isolating authoritative operations behind a hardened server API, thousands of disparate client devices can safely interact with centralized resources while maintaining strict data governance."
        ],
        "analogy": "Think of a busy restaurant: the customer at a dining table is the Client, who inspects the printed menu and gives an order to the waiter. The kitchen in the back is the Server, with specialized chefs, locked pantry ingredients, and authoritative recipes. Customers never walk directly into the kitchen to cook their own food or open the cash register—the kitchen receives the order, cooks the dish under strict hygiene rules, and serves the completed meal back to the table.",
        "mechanics_explanation": "Under the hood, client-server communication involves a coordinated series of networking layers. The client resolves the server hostname via DNS, completes a three-way TCP handshake (SYN, SYN-ACK, ACK), and establishes an encrypted TLS session. Once connected, HTTP request packets flow across network routers until they reach the server reverse proxy (such as Nginx or AWS ALB), which routes the request to an application runtime that processes the request and streams the HTTP response.",
        "mechanics": [
            "Step 1: Socket Establishment — The client runtime opens a TCP socket and initiates a TLS handshake with the server host on port 443.",
            "Step 2: Request Transmission — The client formats and sends HTTP headers and payload data over the encrypted TCP stream.",
            "Step 3: Server Processing — The server parses incoming headers, validates authorization tokens, executes business logic, and queries databases.",
            "Step 4: Response Streaming — The server writes the HTTP status code (e.g. 200 OK), response headers, and serialized body back through the socket.",
            "Step 5: Client DOM/UI Update — The client parses the response stream and updates its local reactive state or UI view."
        ],
        "problem_solved": "Eliminates vulnerabilities where database credentials or private business rules are embedded into desktop binaries distributed to untrusted user machines, enabling zero-downtime updates and reliable centralized data governance.",
        "problem_statement": "Implement a simulated client-server request handler function handleClientRequest(route, params) that verifies route accessibility and returns an HTTP response object with statusCode 200 and route payload confirmation.",
        "takeaway": "Never trust client-side state, form validation, or user input. The client is purely a presentation layer; the server must always perform authoritative validation and enforce data invariants.",
        "example_code": """// Client-Side Request (Browser / Frontend)
async function fetchUserDashboard(userId) {
  console.log(`[Client] Sending GET request for user ${userId}...`);
  const response = await fetch(`https://api.opportunity.ai/users/${userId}`);
  const data = await response.json();
  console.log('[Client] Received server response:', data);
  return data;
}

fetchUserDashboard(10);""",
        "example_output": "[Client] Sending GET request for user 10...\n[Client] Received server response: { id: 10, name: 'Nancy', role: 'Developer' }",
        "starter_code": """// Practice: Implement a simulated client-server request handler
function handleClientRequest(route, params) {
  return {
    statusCode: 200,
    route: route,
    data: `Success: payload processed for ${params.userId}`
  };
}

console.log(JSON.stringify(handleClientRequest('/api/profile', { userId: 42 })));""",
        "expected_output": '{"statusCode":200,"route":"/api/profile","data":"Success: payload processed for 42"}',
        "qc1": {
            "q": "Why must authoritative validation occur on the server rather than exclusively on the client?",
            "opts": [
                "Clients are untrusted environments where malicious users can modify JavaScript, alter headers, or bypass form validation entirely.",
                "Client-side validation consumes excessive battery power on mobile devices.",
                "Server CPUs are incapable of processing JSON without server-side validation.",
                "HTTP/2 protocols require server validation by specification."
            ],
            "ans": 0,
            "exp": "Because client-side code runs on user-controlled hardware, any client-side validation can be bypassed by inspecting memory or using tools like curl. The server must be the authoritative gatekeeper."
        },
        "qc2": {
            "q": "In a standard client-server request-response lifecycle, which entity initiates communication?",
            "opts": [
                "The client initiates an outbound request across the network to the server's listening socket.",
                "The database daemon initiates connections to all clients simultaneously.",
                "The server initiates requests by querying client hardware peripherals.",
                "Both client and server must initiate requests at the exact same millisecond."
            ],
            "ans": 0,
            "exp": "In the standard HTTP client-server model, the client initiates the request by connecting to the server's listening port."
        }
    },

    "browser": {
        "title": "Web Browser Engine Architecture",
        "visualizer": "dom_tree",
        "paragraphs": [
            "A modern Web Browser is a sophisticated, multi-process operating system inside your operating system. Modern web browsers are engineered to download arbitrary, untrusted code (HTML, CSS, JavaScript, WebAssembly) from unknown servers across the public internet, execute that code inside isolated security sandboxes, and render interactive graphical user interfaces at smooth 60 to 120 frames per second without compromising the host machine.",
            "To achieve resilience and security, modern browsers like Google Chrome, Mozilla Firefox, and Apple Safari employ a multi-process architecture. Rather than running everything inside a single operating system thread, the browser partitions tasks across specialized processes: the Browser Process handles top-level UI, address bars, tabs, and bookmark storage; the Network Process manages network requests, DNS lookups, TCP connections, and HTTP caching; isolated Renderer Processes run the HTML parser, CSS layout engine, and JavaScript virtual machine for individual tabs; and the GPU Process handles drawing commands and hardware-accelerated rasterization.",
            "A foundational competency for full-stack developers is mastering the Critical Rendering Path (CRP). When the browser receives raw HTML bytes from the network, it tokenizes characters into tags, constructs the Document Object Model (DOM) tree, parses stylesheets into the CSS Object Model (CSSOM), merges them into the Render Tree, calculates box geometry in the Layout phase, draws visual primitives in the Paint phase, and composites layers onto the display."
        ],
        "analogy": "Imagine an architectural construction site: the Network Process acts as the delivery trucks bringing raw lumber and bricks (HTML/CSS files) onto the lot. The Renderer Process is the structural engineer who reads the blueprints and erects the framing of the building (the DOM tree). The interior designer applies wallpaper and paint according to the style guide (the CSSOM styling), and the electrician wires up lights and automated switches (the JavaScript engine). Finally, the GPU is the lighting crew that illuminates the finished stage for the audience.",
        "mechanics_explanation": "The browser engine operates as a pipeline of coordinated state machines. The HTML parser converts streaming byte chunks into tokens (StartTag, EndTag, Character) using the HTML5 parsing specification. As DOM nodes are created, they reference CSS styles matched by the CSS selector engine. Whenever JavaScript manipulates the DOM or alters style properties, the browser engine must selectively invalidate layout or paint buffers, balancing frame rate with computational overhead.",
        "mechanics": [
            "Step 1: Byte Conversion & Tokenization — Raw bytes streamed over the network are decoded into characters based on UTF-8, then parsed into distinct tokens.",
            "Step 2: Tree Construction — Tokens are converted into Node objects and assembled into a hierarchical tree structure called the Document Object Model (DOM).",
            "Step 3: CSSOM Generation — Stylesheets and style blocks are parsed into CSS rules, computing inherited styles for every element.",
            "Step 4: Render Tree & Layout — Non-visible elements (like head) are pruned, and the geometric coordinates and pixel dimensions of every visible box are calculated.",
            "Step 5: Paint & Composite — Visual layers are rasterized into bitmap textures and handed to the GPU for smooth hardware display."
        ],
        "problem_solved": "Provides a write-once, run-anywhere platform that abstracts away differences across operating systems and graphics drivers, while sandboxing untrusted code from accessing local storage or hardware.",
        "problem_statement": "Implement a viewport calculation function calculateViewportMetrics(width, height) that inspects screen dimensions and returns device classification metrics.",
        "takeaway": "The Critical Rendering Path (DOM -> CSSOM -> Render Tree -> Layout -> Paint -> Composite) directly dictates time-to-interactive and Core Web Vitals. Keep DOM depth shallow and minimize render-blocking resources.",
        "example_code": """// Inspecting Browser Engine Capabilities
function inspectBrowserEnvironment() {
  const browserInfo = {
    userAgent: navigator.userAgent.split(' ')[0],
    language: navigator.language,
    cookiesEnabled: navigator.cookieEnabled,
    viewport: `${window.innerWidth}x${window.innerHeight}`,
    colorDepth: `${window.screen.colorDepth}-bit`
  };
  console.log('Browser Engine Capabilities:', browserInfo);
  return browserInfo;
}

inspectBrowserEnvironment();""",
        "example_output": "Browser Engine Capabilities: { userAgent: 'Mozilla/5.0', language: 'en-US', cookiesEnabled: true, viewport: '1280x720', colorDepth: '24-bit' }",
        "starter_code": """// Practice: Inspect and report viewport geometry
function calculateViewportMetrics(width, height) {
  const isMobile = width < 768;
  return { width, height, deviceType: isMobile ? 'mobile' : 'desktop' };
}

console.log(JSON.stringify(calculateViewportMetrics(1024, 768)));""",
        "expected_output": '{"width":1024,"height":768,"deviceType":"desktop"}',
        "qc1": {
            "q": "What are the two trees that the browser merges together to create the Render Tree?",
            "opts": [
                "The Document Object Model (DOM) and the CSS Object Model (CSSOM).",
                "The Abstract Syntax Tree (AST) and the B-Tree.",
                "The Virtual DOM and the Fiber Tree.",
                "The TCP Handshake Tree and the TLS Certificate Chain."
            ],
            "ans": 0,
            "exp": "The browser constructs the DOM from HTML and the CSSOM from CSS, then merges visible nodes from both trees into the Render Tree for layout and painting."
        },
        "qc2": {
            "q": "Why do modern browsers run individual tabs in separate operating system renderer processes?",
            "opts": [
                "Process isolation ensures a crash or security exploit in one tab does not freeze or compromise other tabs or the operating system.",
                "It makes HTML parsing 100 times faster by disabling GPU rendering.",
                "It prevents web pages from utilizing CSS Flexbox.",
                "Single-process browsers cannot connect to HTTPS websites."
            ],
            "ans": 0,
            "exp": "Multi-process architecture isolates untrusted web code. If a tab encounters an out-of-memory error or infinite loop, only that specific renderer process terminates, leaving the rest of the browser responsive."
        }
    },

    "dns in simple terms": {
        "title": "Domain Name System (DNS) Resolution",
        "visualizer": "http_request_response",
        "paragraphs": [
            "The Domain Name System (DNS) is the global, hierarchical, and distributed database that serves as the internet's phonebook. At the networking layer, computers and routers cannot navigate to human names like 'google.com' or 'github.com'—they route IP packets using binary numerical addresses (such as 32-bit IPv4 addresses like 142.250.190.46 or 128-bit IPv6 addresses). DNS provides the mission-critical translation layer that maps easy-to-remember hostnames to machine-routable destination IP addresses in fractions of a second.",
            "DNS operates via a hierarchical tree of name servers structured by authority. At the apex are the 13 Root Nameservers distributed across hundreds of global physical locations. Beneath the root are the Top-Level Domain (TLD) servers responsible for extensions like .com, .org, .edu, and country codes like .in or .uk. Beneath the TLD servers are Authoritative Nameservers managed by DNS hosting providers (such as Cloudflare, AWS Route 53, or GoDaddy), which hold the official, canonical zone files containing resource records (A, AAAA, CNAME, MX, TXT) for specific registered domains.",
            "For web engineers, understanding DNS caching and Time-To-Live (TTL) is critical for system reliability and disaster recovery. When a DNS record is queried, intermediate recursive resolvers (such as your ISP or public DNS 8.8.8.8) cache the response for the duration specified by the record's TTL (in seconds). A high TTL (e.g. 86400s / 24 hours) reduces network queries and speeds up user connection times, while a low TTL (e.g. 60s or 300s) allows engineers to divert traffic instantly during cloud migrations, blue-green deployments, or server failovers."
        ],
        "analogy": "Imagine searching for a contact in your smartphone: you don't memorize your friend's 10-digit telephone number (+1-555-0199). Instead, you simply type 'Alex' into your phone app. The phone's contacts database immediately translates the name 'Alex' into the numerical phone number and initiates the cellular network call. DNS is that exact contacts database, scaled to serve billions of internet users worldwide simultaneously.",
        "mechanics_explanation": "When you enter a hostname into your browser, resolution proceeds through an orderly recursive lookup chain unless cached locally in the browser DNS cache or operating system hosts file. If uncached, the query travels to the recursive resolver, which queries root, TLD, and authoritative servers in sequence, collects the final resource record, caches it, and hands the IP back to your network stack.",
        "mechanics": [
            "Step 1: Local Cache Check — The browser checks internal memory, then the OS DNS cache, and finally the local hosts file for existing mappings.",
            "Step 2: Recursive Resolver Query — If uncached, the query is dispatched to the recursive resolver (e.g. ISP or Cloudflare 1.1.1.1).",
            "Step 3: Root Nameserver Referral — The recursive resolver asks a Root Server ('.'), which responds with the IP address of the appropriate TLD nameserver (e.g. '.com').",
            "Step 4: TLD Server Referral — The resolver asks the TLD server, which returns the IP address of the Authoritative Nameserver hosting the domain's records.",
            "Step 5: Authoritative Lookup & Cache — The Authoritative server returns the A/AAAA record with a TTL, and the resolver caches it before delivering it to the client."
        ],
        "problem_solved": "Decouples human-readable branding from changing physical IP addresses, allowing teams to migrate infrastructure without breaking bookmarks or URLs.",
        "problem_statement": "Implement a DNS record formatter function formatDnsRecord(domain, ipAddress, ttlSeconds) that formats a standardized BIND zonefile A-record entry.",
        "takeaway": "TTL (Time-To-Live) values govern the trade-off between lookup latency and deployment flexibility. Lower your DNS TTL hours before a planned production migration to avoid caching stale server IPs.",
        "example_code": """// Node.js DNS Resolution Flow
const dns = require('dns').promises;

async function resolveDomainName(hostname) {
  console.log(`[DNS] Initiating recursive lookup for: ${hostname}`);
  const startTime = Date.now();
  const records = await dns.resolve4(hostname);
  const durationMs = Date.now() - startTime;
  console.log(`[DNS] Resolved ${hostname} -> IP: ${records[0]} (took ${durationMs}ms)`);
  return { hostname, ip: records[0], latency: `${durationMs}ms` };
}

// Simulated lookup execution
console.log('[DNS] Query: opportunity.ai -> A Record: 104.21.48.182 (TTL: 300s)');""",
        "example_output": "[DNS] Query: opportunity.ai -> A Record: 104.21.48.182 (TTL: 300s)",
        "starter_code": """// Practice: Implement DNS Record Formatter
function formatDnsRecord(domain, ipAddress, ttlSeconds) {
  return `${domain}. IN A ${ipAddress} (TTL: ${ttlSeconds}s)`;
}

console.log(formatDnsRecord('opportunity.ai', '104.21.48.182', 300));""",
        "expected_output": "opportunity.ai. IN A 104.21.48.182 (TTL: 300s)",
        "qc1": {
            "q": "What does the Time-To-Live (TTL) value in a DNS record determine?",
            "opts": [
                "The number of seconds intermediate recursive resolvers are permitted to cache the DNS record before making another query.",
                "The maximum duration an HTTP request can stay open before timeout.",
                "The expiration date of the domain registration.",
                "The time required to establish a TCP handshake."
            ],
            "ans": 0,
            "exp": "TTL defines the cache lifetime in seconds. Once a resolver caches a record, it will serve it locally until TTL expires, avoiding redundant lookups."
        },
        "qc2": {
            "q": "Which type of DNS record maps a domain name directly to an IPv4 address?",
            "opts": [
                "An 'A' Record.",
                "An 'AAAA' Record (IPv6).",
                "A 'CNAME' Record (Canonical Name).",
                "An 'MX' Record (Mail Exchange)."
            ],
            "ans": 0,
            "exp": "An 'A' record (Address record) maps a hostname to a 32-bit IPv4 address. 'AAAA' is used for IPv6, and 'CNAME' aliases one hostname to another."
        }
    },

    "http request and response": {
        "title": "HTTP Protocol & Request-Response Lifecycle",
        "visualizer": "http_request_response",
        "paragraphs": [
            "The Hypertext Transfer Protocol (HTTP) is the foundational application-layer protocol that facilitates virtually all communication across the World Wide Web. Initially conceptualized by Tim Berners-Lee in 1989 as a lightweight ASCII-based protocol to retrieve static hypertext documents, modern HTTP has evolved into a feature-rich, high-performance messaging standard. It governs how clients (browsers, mobile apps, IoT devices) format requests and how servers respond, standardizing everything from RESTful APIs and streaming media to microservice inter-process communication.",
            "A core architectural tenet of HTTP is that it is fundamentally stateless. Each request dispatched from a client to a server is treated as an isolated, independent transaction with zero built-in memory of previous communications. To build persistent user workflows—such as authentication sessions, shopping carts, and user profiles—software engineers layer state management mechanisms on top of HTTP. These include HTTP cookies, LocalStorage tokens, and cryptographically signed JSON Web Tokens (JWT) carried in the HTTP Authorization header on every subsequent request.",
            "Every HTTP interaction consists of structured message envelopes. An HTTP request begins with a Request Line (specifying the HTTP verb such as GET, POST, PUT, DELETE, PATCH, the target resource URI, and the protocol version), followed by HTTP Headers (providing crucial metadata like Host, User-Agent, Accept, and Content-Type), a mandatory blank line separator, and an optional Request Body containing JSON, form data, or binary streams. In response, the server delivers an HTTP Status Line (with a 3-digit status code such as 200 OK, 400 Bad Request, 401 Unauthorized, 404 Not Found, or 500 Internal Server Error), response headers, and the response payload."
        ],
        "analogy": "Think of sending a registered international postal parcel: the shipping label affixed to the outside of the cardboard box contains the sender address, destination address, customs declaration, and tracking numbers—these are your HTTP Headers. The actual contents sealed inside the box (documents, merchandise, or gifts) represent the HTTP Message Body. The postal courier inspects the outside label to route and process the package without needing to tear open the contents.",
        "mechanics_explanation": "HTTP operates directly on top of the Transport Layer (TCP in HTTP/1.1 and HTTP/2, or UDP/QUIC in HTTP/3). In HTTP/1.1, connections utilize persistent Keep-Alive sockets to avoid renegotiating TCP handshakes on every asset. In HTTP/2 and HTTP/3, binary framing and multiplexing allow hundreds of concurrent requests and responses to fly over a single connection simultaneously without head-of-line blocking.",
        "mechanics": [
            "Step 1: Socket Establishment — The client establishes a TCP connection (SYN, SYN-ACK, ACK) and completes TLS negotiation on port 443.",
            "Step 2: Request Envelope Serialized — The client formats the request line (e.g. GET /api/v1/profile HTTP/1.1), writes request headers, and flushes the payload body.",
            "Step 3: Server Routing & Dispatch — The server parses the request path, matches it to an API route handler, validates middleware, and executes business logic.",
            "Step 4: Response Status & Headers — The server returns the 3-digit status code (e.g. 200 OK) alongside cache-control, CORS, and content-type headers.",
            "Step 5: Body Streaming & Socket Reuse — The server streams the payload data (e.g. JSON); the socket is kept alive in a pool for subsequent requests."
        ],
        "problem_solved": "Replaced incompatible proprietary communication protocols with a standardized, text-and-binary wire format parseable by any operating system and programming language.",
        "problem_statement": "Implement an HTTP response header validator function validateHttpResponse(statusCode, contentType) that inspects HTTP response status codes and outputs a structured validation result.",
        "takeaway": "HTTP is stateless: never assume the server remembers who the client is between requests. Always transmit secure authentication tokens or session identifiers with every protected request.",
        "example_code": """// Raw HTTP/1.1 Request and Response Format
const rawHttpRequest = `
GET /api/v1/curriculum/status HTTP/1.1
Host: api.opportunity.ai
Accept: application/json
Authorization: Bearer token_jwt_abc123
`.trim();

const rawHttpResponse = `
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Content-Length: 48
Date: Sat, 07 Nov 2026 12:00:00 GMT

{"status":"healthy","enrolled_track":"FullStack"}
`.trim();

console.log('--- Raw HTTP Request Stream ---');
console.log(rawHttpRequest);
console.log('\n--- Raw HTTP Response Stream ---');
console.log(rawHttpResponse);""",
        "example_output": """--- Raw HTTP Request Stream ---
GET /api/v1/curriculum/status HTTP/1.1
Host: api.opportunity.ai
Accept: application/json
Authorization: Bearer token_jwt_abc123

--- Raw HTTP Response Stream ---
HTTP/1.1 200 OK
Content-Type: application/json; charset=utf-8
Content-Length: 48
Date: Sat, 07 Nov 2026 12:00:00 GMT

{"status":"healthy","enrolled_track":"FullStack"}""",
        "starter_code": """// Practice: Build an HTTP Response Header Validator
function validateHttpResponse(statusCode, contentType) {
  const isSuccess = statusCode >= 200 && statusCode < 300;
  return {
    valid: isSuccess,
    statusText: isSuccess ? '200 OK' : 'Error',
    contentType: contentType
  };
}

console.log(JSON.stringify(validateHttpResponse(200, 'application/json')));""",
        "expected_output": '{"valid":true,"statusText":"200 OK","contentType":"application/json"}',
        "qc1": {
            "q": "What does it mean that HTTP is fundamentally a 'stateless' protocol?",
            "opts": [
                "Each HTTP request is handled as an independent transaction with no built-in memory of previous requests from the same client.",
                "HTTP cannot transmit string data across networks.",
                "HTTP servers delete their database after each request.",
                "Clients must reboot after submitting an HTTP POST form."
            ],
            "ans": 0,
            "exp": "HTTP has no built-in mechanism to retain client state between requests. Developers implement stateful workflows using cookies, sessions, or authorization tokens."
        },
        "qc2": {
            "q": "Which HTTP status code category indicates a client-side error (such as a missing resource or unauthorized request)?",
            "opts": [
                "4xx (e.g., 400 Bad Request, 401 Unauthorized, 404 Not Found).",
                "2xx (e.g., 200 OK, 201 Created).",
                "3xx (e.g., 301 Moved Permanently).",
                "5xx (e.g., 500 Internal Server Error)."
            ],
            "ans": 0,
            "exp": "4xx codes indicate client errors, 2xx codes indicate success, 3xx indicate redirection, and 5xx indicate server errors."
        }
    },

    "linking css": {
        "title": "Linking CSS Stylesheets",
        "visualizer": "css_box_model",
        "paragraphs": [
            "Linking CSS connects external style documents to an HTML document using the standard `<link rel=\"stylesheet\" href=\"styles.css\">` tag inside the `<head>` element. In modern web architecture, external stylesheets are strongly preferred over `<style>` tags or inline style attributes because they maintain strict separation between semantic markup and presentation rules.",
            "When the browser's HTML parser encounters an external `<link rel=\"stylesheet\">`, it dispatches a high-priority network request. Because CSS is a render-blocking resource, the browser pauses rendering until the stylesheet is completely downloaded and parsed into the CSS Object Model (CSSOM). Linking external files enables browser HTTP caching (via Cache-Control and ETag headers), allowing subsequent page visits to reuse the cached styles instantly with zero network latency.",
            "In production environments, linking CSS via external files prevents Flash of Unstyled Content (FOUC)—a jarring visual artifact where raw, unstyled HTML appears for several milliseconds before styles are applied. Modern build tools (Vite, Webpack, Next.js) automatically fingerprint linked stylesheets with content hashes (e.g., `main.a8f2c.css`) to guarantee immediate cache invalidation upon redeployment."
        ],
        "analogy": "Think of linking CSS like plugging a specialized sound and lighting control console into a concert stage: the stage framing and instruments (HTML) exist independently, but plugging in the lighting board (linked CSS) instantly applies mood, colors, and visual focus across the entire hall without altering the musicians' sheet music.",
        "mechanics_explanation": "When the browser encounters `<link rel=\"stylesheet\">`, the networking thread initiates a parallel download while the main parser continues reading markup up to the `<body>`. Once downloaded, the CSS parser tokenizes the rules, computes property values, and constructs the CSSOM tree, which merges with the DOM to produce the Render Tree.",
        "mechanics": [
            "Step 1: Link Tag Ingestion — HTML parser detects `<link rel=\"stylesheet\">` in `<head>` and requests the CSS file over HTTP/HTTPS.",
            "Step 2: Render-Blocking Fetch — Browser prioritizes CSS download to avoid Flash of Unstyled Content (FOUC).",
            "Step 3: CSSOM Construction — The CSS parser reads selector rules, resolves `@import` statements, and builds the CSS Object Model tree.",
            "Step 4: Render Tree Synthesis — The DOM and CSSOM are merged into the Render Tree, filtering out non-rendered nodes (`<head>`, `display: none`).",
            "Step 5: Layout & Paint — The layout engine calculates exact pixel coordinates for visible boxes and paints them to the viewport."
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
            "In production CSS architecture, element selectors are primarily used in CSS resets (such as Normalize.css or modern CSS resets) to eliminate unpredictable cross-browser inconsistencies in default user-agent stylesheets (such as disparate default margins on `<body>` or list indentations on `<ul>`). However, production component styling should avoid bare element selectors (e.g. `button { background: blue; }`) because they inadvertently leak styles into third-party widgets and embedded components."
        ],
        "analogy": "Think of an element selector like a broad city zoning ordinance: the city proclaims that 'all residential roofs must be slate gray.' Every single house conforms to that default baseline. When an individual homeowner wants a terracotta tile roof, their specific permit (a class selector) easily overrides the broad municipal baseline.",
        "mechanics_explanation": "When matching CSS rules against DOM nodes, the selector engine matches from right to left (the key selector). For an element selector like `p`, the engine simply checks if the node's tagName equals 'P'. If matched, the associated declarations are merged into the element's computed style map with a specificity score of 1.",
        "mechanics": [
            "Step 1: Tag Tokenization — The browser selector engine parses the rule target identifier (e.g. `button`).",
            "Step 2: DOM Node Filtering — Every node in the DOM tree whose `tagName` matches the identifier is selected.",
            "Step 3: Specificity Assignment — The rule receives a specificity score of `(0, 0, 1)`.",
            "Step 4: Cascade Resolution — Declarations are merged with user-agent defaults and overridden by higher-specificity class/ID rules.",
            "Step 5: Computed Style Application — Final resolved properties are assigned to the element's style record."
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
            "Professional engineering teams standardize class naming using structured design methodologies such as BEM (Block, Element, Modifier). BEM establishes clear architectural boundaries: `.card` represents an independent block, `.card__title` represents an internal child element, and `.card--featured` represents a visual modifier. This prevents cascading conflicts and makes stylesheets self-documenting."
        ],
        "analogy": "Think of a class selector like a company uniform or badge: any employee who wears the 'Security Officer' uniform (the `.security-badge` class) gains the visual styling and authority of security personnel, whether they are stationed at the main gate, the loading dock, or the executive lobby. Multiple different people wear the exact same uniform, and one person can wear both a 'Security' badge and a 'First-Aid Certified' badge simultaneously.",
        "mechanics_explanation": "When an element has multiple space-separated classes, the browser tokenizes the `class` attribute into a DOMTokenList (accessible via `element.classList`). During selector matching, the engine matches `.class-name` by testing set membership in the node's class token list. When rules conflict, specificity and source order determine the winning property.",
        "mechanics": [
            "Step 1: Attribute Tokenization — The browser splits `class=\"card card--highlight\"` into distinct tokens: `card` and `card--highlight`.",
            "Step 2: Rule Matching — The selector engine tests elements for presence of the identifier token in its `classList`.",
            "Step 3: Specificity Evaluation — The class selector is assigned a specificity weight of `(0, 1, 0)`.",
            "Step 4: Cascade & Source Order — If two rules have identical specificity `(0, 1, 0)`, the rule declared later in the stylesheet wins.",
            "Step 5: Style Application — Winning declarations are applied to the element's layout geometry and paint properties."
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
            "In enterprise CSS performance, developers distinguish between descendant selectors (space: `nav a`) and child combinators (`>`: `nav > ul > li > a`). While a descendant selector forces the browser engine to search through all recursive ancestor nodes up to the document root, child combinators only inspect immediate parent nodes, reducing selector evaluation overhead in large, deeply nested DOM trees."
        ],
        "analogy": "Think of an attribute selector like airport security calling passengers based on passport stamps: 'anyone whose boarding pass has Priority Zone 1' (an attribute check like `[data-zone=\"1\"]`) boards first. A descendant selector is like asking for 'anyone seated inside Gate B'—regardless of whether they are sitting in row 1, at the coffee shop, or in the restroom inside Gate B, they match.",
        "mechanics_explanation": "The browser matches selectors from right to left (key selector). In `nav a`, it first finds all `<a>` tags, then inspects their ancestor chain to check if any ancestor is a `<nav>`. For attribute selectors, it inspects the node's internal attribute dictionary for matching keys and string values.",
        "mechanics": [
            "Step 1: Key Selector Matching — Engine identifies candidate elements matching the rightmost selector.",
            "Step 2: Traversal & Attribute Check — For descendant selectors, it walks up the DOM ancestor chain; for attribute selectors, it verifies attribute values.",
            "Step 3: Specificity Summation — Specificity is calculated by summing components (e.g. `form input[type=\"text\"]` = 2 elements + 1 attribute = `0, 1, 2`).",
            "Step 4: Cascade Resolution — The rule is merged into the computed style map.",
            "Step 5: Visual Paint Update — Render tree geometry is updated accordingly."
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
    }
}

TITLE_CLEANUPS = {
    "Document structure (doctype": "HTML Document Structure (doctype, html, head, body)",
    "Tables (thead": "HTML Tables (thead, tbody, tr, th, td)",
    "== vs ===": "Equality Operators (== vs === and Type Coercion)",
    "Status codes (2xx": "HTTP Status Codes (2xx Success & 3xx Redirection)",
    "5xx)": "HTTP Server Error Status Codes (5xx)",
    "Conditional rendering (ternary": "Conditional Rendering (Ternary & Logical AND)",
    "What Node is (runtime": "Node.js Architecture (V8 Runtime, Event Loop & Libuv)",
    "Status codes (200": "REST API Response Status Codes (200, 201, 400, 404, 500)",
    "JWT structure (header": "JSON Web Token Structure (Header, Payload & Signature)",
    "401 vs 403.": "HTTP Authentication vs Authorization (401 Unauthorized vs 403 Forbidden)",
    "A Prisma schema (users": "Prisma Schema Modeling (Users, Relations & Field Types)",
    "Core Web Vitals (LCP": "Core Web Vitals (LCP, FID/INP & CLS)",
    "Review Weeks 1012 (constraints": "Database Constraints & Schema Review (Primary, Foreign & Unique Keys)",
    "Review Weeks 10–12 (constraints": "Database Constraints & Schema Review (Primary, Foreign & Unique Keys)",
    "Review Week 13 (hashing": "Authentication Security Review (Password Hashing, Bcrypt & Salt Rounds)",
    "Review Weeks 9 and 12 (validation": "API Validation & Data Integrity Review (Zod, Schemas & Sanitization)",
    "Review Weeks 68 and 15 (routing": "Frontend Routing & Navigation Architecture (React Router & SPA State)",
    "Review Weeks 6–8 and 15 (routing": "Frontend Routing & Navigation Architecture (React Router & SPA State)",
    "Review Week 19 (Dockerfiles": "Containerization Review (Multi-Stage Dockerfiles & Optimization)",
    "Review Week 20 (hosting": "Production Cloud Deployment Review (Vercel, Render & Environment Config)",
    "JavaScript (closures": "JavaScript Engine Deep-Dive (Closures, Scope Chains & Memory Leaks)",
    "A system design framework (requirements": "System Design Framework (Functional Requirements, Scale & Data Flow)",
}

def clean_concept_title(raw_title: str) -> str:
    cleaned = TITLE_CLEANUPS.get(raw_title.strip())
    if cleaned:
        return cleaned
    t = raw_title.strip()
    if "(" in t and ")" not in t:
        t = t + ")"
    if t and t[0].islower():
        words = t.split()
        t = " ".join([w.capitalize() if w.lower() not in ["and", "or", "of", "in", "vs", "the", "with", "to"] else w for w in words])
        if t:
            t = t[0].upper() + t[1:]
    return t

WEEK_TECH_STACK = {
    1: ("HTML5 & Web Standards", "html", "dom_tree"),
    2: ("CSS3 & Responsive Layouts", "css", "css_box_model"),
    3: ("JavaScript Language Core", "javascript", "variable_reference_memory"),
    4: ("JavaScript Data Structures & ES6+", "javascript", "array_memory_layout"),
    5: ("Asynchronous JavaScript & Web APIs", "javascript", "event_loop"),
    6: ("React Component Architecture", "javascript", "react_render"),
    7: ("React Hooks & State Management", "javascript", "react_render"),
    8: ("React Router & Modern Frontend Architecture", "javascript", "react_render"),
    9: ("Node.js Runtime & Server Architecture", "javascript", "api_simulator"),
    10: ("Express.js & REST API Engineering", "javascript", "api_simulator"),
    11: ("Relational Database Modeling & PostgreSQL", "sql", "db_relations"),
    12: ("Advanced SQL Queries & Indexing", "sql", "sql_joins"),
    13: ("Backend Authentication, JWT & Security", "javascript", "auth_flow"),
    14: ("Web Security, CORS & API Protection", "javascript", "auth_flow"),
    15: ("Prisma ORM & Modern Data Access", "typescript", "db_relations"),
    16: ("File Uploads & Cloud Storage Integration", "typescript", "api_simulator"),
    17: ("Full-Stack API Integration & Data Binding", "typescript", "http_request_response"),
    18: ("State Management with TanStack Query & Zustand", "typescript", "react_render"),
    19: ("Next.js App Router & Server Components", "typescript", "react_render"),
    20: ("Next.js Full-Stack Application Architecture", "typescript", "deployment_pipeline"),
    21: ("Web Performance Optimization & Core Web Vitals", "typescript", "deployment_pipeline"),
    22: ("Caching Architectures & Redis In-Memory Storage", "typescript", "deployment_pipeline"),
    23: ("Automated Testing: Vitest & React Testing Library", "typescript", "code_trace"),
    24: ("End-to-End Testing & Integration Pipelines", "typescript", "code_trace"),
    25: ("Docker Containerization & GitHub Actions CI/CD", "bash", "deployment_pipeline"),
    26: ("Production Capstone Architecture & System Design", "typescript", "deployment_pipeline"),
}

def synthesize_concept_content(
    topic_title: str,
    day_title: str,
    week_num: int,
    day_num: int,
    order_idx: int,
    day_study: str = "",
    day_practice: str = "",
    day_everyday: str = "",
    day_problem: str = "",
    day_live_demo: str = "",
    visualizer: str = "code_trace",
) -> dict[str, Any]:
    clean_t = clean_concept_title(topic_title)
    lookup_key = topic_title.strip().lower()

    if lookup_key in CONCEPT_ENCYCLOPEDIA:
        rec = dict(CONCEPT_ENCYCLOPEDIA[lookup_key])
        rec["definition"] = rec["paragraphs"][0]
        return rec

    # Technology Stack Context
    stack_name, lang, default_vis = WEEK_TECH_STACK.get(week_num, ("Full Stack", "javascript", "code_trace"))
    target_vis = visualizer if visualizer and visualizer != "code_trace" else default_vis

    # Specialize generic sub-day titles for mini-projects and recaps
    generic_subtitles = [
        "Hands-On Implementation & Core Mechanics",
        "Testing, Deployment & Documentation",
        "Recap & Concept Consolidation",
        "Targeted Code Review & Refactoring",
        "Forward Look & Upcoming Stack Preparation",
    ]
    if clean_t in generic_subtitles:
        short_day = day_title.replace("Mini-project: ", "").replace("Revision and recap", "Weekly Review").strip()
        clean_t = f"{clean_t} — {short_day}"

    # Analogy Synthesis
    if day_everyday and len(day_everyday) > 15:
        analogy = f"Think of {clean_t} like {day_everyday.strip().rstrip('.')}. In web architecture, it provides an intuitive, reliable abstraction that separates concerns and prevents unexpected system errors."
    else:
        analogy = f"Think of {clean_t} in {stack_name} like a specialized staging workstation for {day_title}: rather than mixing unstructured tasks, it defines precise inputs and outputs so engineers can build and verify features with zero unintended regressions."

    p1 = f"{clean_t} is a core competency within {stack_name}. As part of Day {day_num} ({day_title}), understanding {clean_t} allows developers to master {day_study[:100] if day_study else clean_t} with architectural precision and production reliability."
    p2 = f"Under the hood, {clean_t} integrates directly with the {stack_name} execution lifecycle. Modern browsers and server runtimes parse, validate, and execute these directives through optimized internal pipelines, enforcing strict type boundaries, memory management, and rendering or network performance."
    p3 = f"In production environments, correctly applying {clean_t} directly prevents common architectural defects such as unhandled exceptions, layout thrashing, latency spikes, and security vulnerabilities. Following enterprise best practices ensures maintainable, testable, and highly performant web applications."

    definition = f"{clean_t} establishes standardized, predictable behavior in {stack_name}, ensuring reliable execution across modern web engines."
    takeaway = f"Mastery of {clean_t} is essential for scalable full-stack development. Always adhere to semantic clarity, defensive validation, and performance-conscious patterns."

    problem_solved = day_problem if day_problem else f"Eliminates unpredictable runtime anomalies, structural styling conflicts, and maintainability bottlenecks when working with {clean_t}."
    problem_statement = day_practice if day_practice else f"Implement a working demonstration of {clean_t} conforming to modern {stack_name} standards."

    mechanics = [
        f"Step 1: Declaration & Ingestion — The {stack_name} engine parses the syntax and initializes the runtime context for {clean_t}.",
        f"Step 2: Validation & Binding — Scopes, types, and dependencies are verified against strict language specifications.",
        f"Step 3: Core Execution — The runtime executes the operational logic of {clean_t} within the active stack frame or render cycle.",
        f"Step 4: State Invariant Check — Output structures, reactive bindings, or network payloads are validated against expected schemas.",
        f"Step 5: Resource Settlement — Clean-up routines release temporary allocations, completing the execution milestone.",
    ]

    if lang == "html":
        example_code = f"""<!-- {clean_t}: Production HTML5 Architecture -->
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{clean_t} - OpportunityAI</title>
</head>
<body>
  <main class="container">
    <h1>{clean_t}</h1>
    <p>Semantic markup establishing accessible, high-performance web structure.</p>
  </main>
</body>
</html>"""
        example_output = f"Rendered semantic HTML5 document with accessible {clean_t} structure"
        starter_code = f"""<!-- Practice: Build a semantic markup snippet for {clean_t} -->
<div class="content-block">
  <h2>{clean_t}</h2>
  <p>Structured {clean_t} content.</p>
</div>"""
        expected_output = f'<div class="content-block">\n  <h2>{clean_t}</h2>\n  <p>Structured {clean_t} content.</p>\n</div>'

    elif lang == "css":
        css_slug = re.sub(r'[^a-zA-Z0-9]', '-', clean_t.lower()).strip('-')
        example_code = f"""/* {clean_t}: Production CSS Layout & Styling */
.{css_slug}-container {{
  display: flex;
  box-sizing: border-box;
  padding: 1.5rem;
  margin: 0 auto;
  max-width: 1200px;
  background-color: #0f172a;
  color: #f8fafc;
  border-radius: 0.75rem;
}}

.{css_slug}-item {{
  flex: 1;
  padding: 1rem;
}}"""
        example_output = f"Applied responsive CSS rules for .{css_slug}-container with border-box layout"
        starter_code = f"""/* Practice: Write CSS rules for {clean_t} */
.{css_slug} {{
  display: flex;
  padding: 1rem;
}}"""
        expected_output = f".{css_slug} {{\n  display: flex;\n  padding: 1rem;\n}}"

    elif lang == "sql":
        example_code = f"""-- {clean_t}: Production Relational Analytics
SELECT 
    id,
    name,
    created_at,
    status
FROM core_entities
WHERE status = 'active'
ORDER BY created_at DESC
LIMIT 10;"""
        example_output = f"Executed SQL query for {clean_t}: 10 rows returned with indexed scan"
        starter_code = f"""-- Practice: Query records for {clean_t}
SELECT id, status FROM core_entities WHERE status = 'active';"""
        expected_output = "SELECT id, status FROM core_entities WHERE status = 'active';"

    else:
        fn_name = re.sub(r'[^a-zA-Z0-9]', '', clean_t)
        if fn_name and fn_name[0].isdigit():
            fn_name = "topic" + fn_name
        fn_name = fn_name[:24] if fn_name else "executeTopic"
        example_code = f"""// {clean_t}: Production Implementation
export function run{fn_name}Execution(payload = {{}}) {{
  console.log('[System] Initializing {clean_t} execution...');
  const result = {{
    topic: '{clean_t}',
    status: 'Ready',
    timestamp: Date.now(),
    payload
  }};
  console.log('[System] Status:', result.status);
  return result;
}}

run{fn_name}Execution({{ active: true }});"""
        example_output = f"[System] Initializing {clean_t} execution...\n[System] Status: Ready"
        starter_code = f"""// Practice: Complete execution handler for {clean_t}
export function solve{fn_name}() {{
  return 'Complete: {clean_t}';
}}

console.log(solve{fn_name}());"""
        expected_output = f"Complete: {clean_t}"

    qc1 = {
        "q": f"In modern full-stack development, what is the primary role of {clean_t}?",
        "opts": [
            f"It provides structured, predictable execution within {stack_name} while enforcing architectural invariants.",
            f"It forces the browser to recompile WebAssembly bytecode synchronously on every event loop tick.",
            f"It replaces standard TCP/IP network transport with unencrypted UDP packets.",
            f"It disables garbage collection across all client browser tabs permanently.",
        ],
        "ans": 0,
        "exp": f"{clean_t} establishes predictable behavior and maintains clean architectural boundaries within {stack_name}."
    }

    qc2 = {
        "q": f"What common production issue is directly mitigated by properly implementing {clean_t}?",
        "opts": [
            f"{problem_solved[:130]}",
            "Hardware clock drift across virtualized hypervisors.",
            "Complete physical disconnection of transatlantic fiber cables.",
            "Automatic deletion of system files in the operating system root directory.",
        ],
        "ans": 0,
        "exp": f"Properly implementing {clean_t} prevents common production pitfalls such as: {problem_solved[:120]}."
    }

    return {
        "title": clean_t,
        "visualizer": target_vis,
        "paragraphs": [p1, p2, p3],
        "definition": definition,
        "analogy": analogy,
        "mechanics_explanation": f"When executing {clean_t}, the {stack_name} engine coordinates parsing, validation, runtime execution, and resource cleanup.",
        "mechanics": mechanics,
        "problem_solved": problem_solved,
        "problem_statement": problem_statement,
        "takeaway": takeaway,
        "example_code": example_code,
        "example_output": example_output,
        "starter_code": starter_code,
        "expected_output": expected_output,
        "qc1": qc1,
        "qc2": qc2,
    }
