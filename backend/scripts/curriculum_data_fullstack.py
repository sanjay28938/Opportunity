"""Phase 2A Curriculum Definitions for Domain 3: Full Stack Web Developer (14 Days).
Preserves Days 1-3 concept IDs and introduces authored Days 4-14 concepts (fs_v2_...).
"""
true = True
false = False
null = None


FULLSTACK_DAYS_DATA = [
  {
    "id": 183,
    "week_id": 27,
    "day_number": 1,
    "title": "How the Web Works: DNS, HTTP Protocols & HTML5 Semantics",
    "goal": "Master client-server architecture, browser networking (DNS resolution, TCP/TLS handshakes, HTTP request-response cycle), and semantic HTML5 document structures.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Open browser Developer Tools Network tab",
      "Understand client-server message passing"
    ],
    "recap_questions": [
      {
        "question": "What is the purpose of DNS in web browsing?",
        "answer": "To translate human-friendly domain names (e.g. opportunity.ai) into machine-routable IP addresses."
      },
      {
        "question": "Why are semantic HTML5 tags preferred over generic <div> tags?",
        "answer": "Semantic tags convey structural meaning to search engines, screen readers, and browser accessibility trees."
      }
    ],
    "concepts": [
      {
        "id": "d3_w1d1_c1",
        "title": "Client & Server Architecture",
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
              "Client-Server Architecture partitions computing responsibilities between clients (browsers, mobile apps) that present UI, and servers that execute business logic and manage persistent databases.",
              "Clients communicate with servers over TCP/IP networks via stateless HTTP requests."
            ],
            "analogy": "A client is like a dining customer ordering food from a menu; the server is the kitchen preparing dishes under strict health recipes.",
            "key_principles": [
              "Clients present UI and capture user interactions.",
              "Servers authenticate requests and access databases."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Clients present UI and capture user interactions."
              },
              {
                "text": "Servers authenticate requests and access databases."
              },
              {
                "text": "Decoupling clients and servers enables security and multi-client support."
              }
            ]
          },
          {
            "type": "example",
            "title": "Inspecting Client-Server HTTP Fetch",
            "code": "fetch('https://api.example.com/status')\n  .then(res => res.json())\n  .then(data => console.log('Server response:', data));",
            "explanation": "Dispatches an asynchronous HTTP request to server endpoint and logs JSON response.",
            "expected_output": "Server response: { status: 'healthy' }"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Storing private database credentials directly inside frontend JavaScript.",
                "truth": "Frontend code is executed on untrusted user devices and can be decompiled.",
                "correction": "Never expose secret keys or direct database credentials in frontend code."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Client-Server",
              "Stateless",
              "Frontend",
              "Backend",
              "API Contract"
            ]
          },
          {
            "type": "summary",
            "items": [
              "The web operates on decoupled client-server request-response protocols."
            ]
          }
        ]
      },
      {
        "id": "d3_w1d1_c2",
        "title": "Web Browser Engine Architecture",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d3_w1d1_c1"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The browser engine coordinates between networking threads, HTML parsers, JavaScript runtimes (V8), and rendering engines (Blink/WebKit).",
              "HTML parsing constructs the Document Object Model (DOM), CSS parsing constructs the CSSOM, and the two combine into the Render Tree to layout and paint pixels."
            ],
            "analogy": "A browser engine is like a film director: the script (HTML) and style guide (CSS) are combined to stage the scene before actors (JavaScript) interact with the props.",
            "key_principles": [
              "Parsing HTML builds the DOM tree node hierarchy.",
              "CSS is render-blocking; parsing CSS builds the CSSOM."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Parsing HTML builds the DOM tree node hierarchy."
              },
              {
                "text": "CSS is render-blocking; parsing CSS builds the CSSOM."
              },
              {
                "text": "Render tree calculates geometry and paints visible pixels."
              }
            ]
          },
          {
            "type": "example",
            "title": "Inspecting DOM Node Construction",
            "code": "<!DOCTYPE html>\n<html>\n  <head><title>App</title></head>\n  <body>\n    <main id='root'><h1>Ready</h1></main>\n  </body>\n</html>",
            "explanation": "Standard HTML document structure parsed into Document and Element DOM nodes.",
            "expected_output": "<main id='root'><h1>Ready</h1></main>"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Placing heavy synchronous scripts in <head> without defer.",
                "truth": "Pauses HTML parsing and delays first paint.",
                "correction": "Use <script defer> or place scripts at the bottom of <body>."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "DOM",
              "CSSOM",
              "Render Tree",
              "Layout",
              "Paint"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Browser engines combine DOM and CSSOM trees into the Render Tree to paint pixels."
            ]
          }
        ]
      },
      {
        "id": "d3_w1d1_c3",
        "title": "Domain Name System (DNS) Resolution",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d3_w1d1_c2"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "DNS is the phonebook of the Internet, resolving domain names into IP addresses through a hierarchical query chain: Local Cache -> Recursive Resolver -> Root Server -> TLD Server -> Authoritative Nameserver.",
              "Modern browsers implement DNS prefetching (<link rel='dns-prefetch'>) to reduce network latency."
            ],
            "analogy": "DNS is like calling 411 directory assistance: you provide a person's name, and the operator looks up their phone number.",
            "key_principles": [
              "DNS translates domains to IPv4 (A record) or IPv6 (AAAA record).",
              "TTL (Time To Live) dictates how long DNS responses can be cached."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "DNS translates domains to IPv4 (A record) or IPv6 (AAAA record)."
              },
              {
                "text": "TTL (Time To Live) dictates how long DNS responses can be cached."
              }
            ]
          },
          {
            "type": "example",
            "title": "DNS Lookup Terminal Inspection",
            "code": "nslookup opportunity.ai\n# Server: 8.8.8.8\n# Address: 104.21.45.102",
            "explanation": "Performs DNS query resolving domain name to target IP address.",
            "expected_output": "Address: 104.21.45.102"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Expecting DNS updates to take effect globally instantly.",
                "truth": "DNS records are cached across intermediate resolvers until TTL expires.",
                "correction": "Lower TTL ahead of planned domain migrations."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "DNS",
              "A Record",
              "TTL",
              "Recursive Resolver",
              "IP Address"
            ]
          },
          {
            "type": "summary",
            "items": [
              "DNS translates domain names to machine IP addresses via cached hierarchical lookups."
            ]
          }
        ]
      },
      {
        "id": "d3_w1d1_c4",
        "title": "HTTP Protocol & Request-Response Lifecycle",
        "order_index": 4,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d3_w1d1_c3"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "HTTP is the application protocol for distributed media. A request includes Method, URL, Version, Headers, and optional Body; a response returns Status Code, Headers, and Body.",
              "HTTPS secures this exchange by establishing an encrypted TLS (Transport Layer Security) session over TCP port 443."
            ],
            "analogy": "HTTP is like sending a formal business letter: the envelope headers describe routing and security, and the enclosure contains the requested document.",
            "key_principles": [
              "Methods: GET, POST, PUT, DELETE, PATCH.",
              "Status: 200 (OK), 201 (Created), 400 (Bad Request), 404 (Not Found), 500 (Error)."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Methods: GET, POST, PUT, DELETE, PATCH."
              },
              {
                "text": "Status: 200 (OK), 201 (Created), 400 (Bad Request), 404 (Not Found), 500 (Error)."
              },
              {
                "text": "Headers convey content-type, authentication tokens, and caching policies."
              }
            ]
          },
          {
            "type": "example",
            "title": "Raw HTTP Request and Response Wire Format",
            "code": "GET /api/v1/health HTTP/1.1\nHost: api.opportunity.ai\nAccept: application/json\n\nHTTP/1.1 200 OK\nContent-Type: application/json\nContent-Length: 17\n\n{\"status\":\"ok\"}",
            "explanation": "Shows raw wire text format of HTTP request and matching response.",
            "expected_output": "{\"status\":\"ok\"}"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using GET requests to submit sensitive password forms.",
                "truth": "GET parameters appear in URLs, server access logs, and browser histories.",
                "correction": "Always use POST with HTTPS for credentials and state mutations."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "HTTP",
              "HTTPS",
              "TLS Handshake",
              "Status Codes",
              "Headers"
            ]
          },
          {
            "type": "summary",
            "items": [
              "HTTP governs structured communication between client and server across the web."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 184,
    "week_id": 27,
    "day_number": 2,
    "title": "Modern CSS Layouts I: Box Model, Specificity & The Cascade",
    "goal": "Master the CSS Box Model (margin, border, padding, content-box vs border-box), Cascade rules, specificity calculations, and modern responsive typography.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Open browser inspect tool to inspect box model dimensions",
      "Understand CSS specificity weights: inline > ID > class > tag"
    ],
    "recap_questions": [
      {
        "question": "Why is 'box-sizing: border-box' universally recommended in modern CSS?",
        "answer": "It ensures that padding and borders are included within the specified width and height, preventing unexpected container enlargement."
      },
      {
        "question": "How is CSS specificity calculated?",
        "answer": "Using a 4-part weight: inline styles (1000), ID selectors (0100), classes/attributes/pseudo-classes (0010), and element tags (0001)."
      }
    ],
    "concepts": [
      {
        "id": "d3_w1d2_c1",
        "title": "The CSS Box Model: Content, Padding, Border, Margin",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d3_w1d1_c4"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Every rendered element on a web page is represented as a rectangular box comprising four concentric layers: Content, Padding, Border, and Margin.",
              "The box model dictates how dimensions and element spacing are computed during browser layout passes."
            ],
            "analogy": "The Box Model is like shipping a framed artwork: the picture is Content, bubble wrap is Padding, the wooden frame is Border, and empty buffer space in the crate is Margin.",
            "key_principles": [
              "Content: where text and images render.",
              "Padding: internal spacing inside border."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Content: where text and images render."
              },
              {
                "text": "Padding: internal spacing inside border."
              },
              {
                "text": "Border: outline wrapping padding."
              },
              {
                "text": "Margin: external spacing separating adjacent boxes."
              }
            ]
          },
          {
            "type": "example",
            "title": "Inspecting the Box Model in CSS",
            "code": ".card {\n  width: 300px;\n  padding: 20px;\n  border: 2px solid #333;\n  margin: 16px;\n}",
            "explanation": "Defines a card element with explicit padding, border, and margin spacing.",
            "expected_output": "/* Renders 300px content + 40px padding + 4px border = 344px total width under content-box */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using margins for background colors.",
                "truth": "Margins are completely transparent; background color only fills content, padding, and border.",
                "correction": "Use padding if background color should extend around content."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Box Model",
              "Content",
              "Padding",
              "Border",
              "Margin"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Every HTML element is rendered as a concentric four-layer rectangular box."
            ]
          }
        ]
      },
      {
        "id": "d3_w1d2_c2",
        "title": "Box-Sizing: content-box vs border-box",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d3_w1d2_c1"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Under default 'box-sizing: content-box', setting width applies only to the content area; padding and borders add onto the width, easily breaking grid layouts.",
              "Modern CSS establishes universal 'box-sizing: border-box' (*, *::before, *::after) so that padding and border are absorbed into the declared width."
            ],
            "analogy": "border-box is like ordering a suitcase: a 28-inch suitcase includes its outer zippers and walls in the 28-inch limit, rather than growing larger when padded.",
            "key_principles": [
              "content-box: total width = width + padding + border.",
              "border-box: total width = width (padding and border subtracted from content)."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "content-box: total width = width + padding + border."
              },
              {
                "text": "border-box: total width = width (padding and border subtracted from content)."
              }
            ]
          },
          {
            "type": "example",
            "title": "Universal border-box Reset",
            "code": "*, *::before, *::after {\n  box-sizing: border-box;\n}\n.box {\n  width: 100%;\n  padding: 20px;\n  border: 2px solid blue;\n}",
            "explanation": "With border-box, the element stays exactly 100% width without triggering horizontal scrollbars.",
            "expected_output": "/* Total width remains 100% of parent container */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Omitting border-box reset and wondering why width: 100% elements overflow parents.",
                "truth": "Padding adds to 100%, causing parent horizontal overflow.",
                "correction": "Apply universal border-box reset to all projects."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "box-sizing",
              "border-box",
              "content-box",
              "CSS Reset",
              "Layout Overflow"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use box-sizing: border-box universally to keep element sizing intuitive and contained."
            ]
          }
        ]
      },
      {
        "id": "d3_w1d2_c3",
        "title": "The Cascade, Inheritance & Specificity Wars",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d3_w1d2_c2"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The Cascade resolves competing style rules through Origin (author, user, browser), Specificity, and Source Order (last rule wins).",
              "Specificity is calculated as a 4-part weight: inline styles (1,0,0,0) > IDs (0,1,0,0) > Classes/Pseudo-classes (0,0,1,0) > Elements (0,0,0,1). Avoid !important overrides."
            ],
            "analogy": "The Cascade is like a court legal system: federal supreme laws (high specificity) override state laws (classes), and the most recently passed statute wins ties.",
            "key_principles": [
              "Inline styles override external classes.",
              "ID selectors carry high specificity (0,1,0,0); prefer classes for reusable styling."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Inline styles override external classes."
              },
              {
                "text": "ID selectors carry high specificity (0,1,0,0); prefer classes for reusable styling."
              },
              {
                "text": "Using !important breaks natural cascade flow; use only as last resort utility."
              }
            ]
          },
          {
            "type": "example",
            "title": "Calculating CSS Specificity",
            "code": "/* Specificity: 0,0,0,1 (Element) */\np { color: black; }\n\n/* Specificity: 0,0,1,0 (Class) -> WINS */\n.highlight { color: blue; }\n\n/* Specificity: 0,1,0,0 (ID) -> WINS OVER CLASS */\n#main-banner { color: red; }",
            "explanation": "Shows class selector blue overriding element black, and ID selector red overriding class blue.",
            "expected_output": "/* Text renders red if id matches, blue if class matches */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using !important to fix styling bugs instead of fixing specificity.",
                "truth": "Creates specificity escalation where future changes require more !important.",
                "correction": "Refactor selector specificity or use CSS cascade layers (@layer)."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Cascade",
              "Specificity",
              "Inheritance",
              "!important",
              "Source Order"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Understand specificity weights to write predictable, maintainable stylesheets."
            ]
          }
        ]
      },
      {
        "id": "d3_w1d2_c4",
        "title": "CSS Units: Relative (rem, em, %) vs Absolute (px)",
        "order_index": 4,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d3_w1d2_c3"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Absolute units (px) are fixed physical pixel values that do not scale with user accessibility preferences. Relative units (rem, em, %, vh, vw) scale dynamically.",
              "1rem is relative to the root html font-size (default 16px), enabling responsive accessible scaling when users adjust system font settings."
            ],
            "analogy": "Relative rem units are like scaling a vector blueprint: doubling the base font size smoothly scales every margin and header across the building proportionately.",
            "key_principles": [
              "px: fixed pixels; use for thin borders and small fixed offsets.",
              "rem: relative to root font size; ideal for typography, padding, and layout."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "px: fixed pixels; use for thin borders and small fixed offsets."
              },
              {
                "text": "rem: relative to root font size; ideal for typography, padding, and layout."
              },
              {
                "text": "em: relative to immediate parent font size; ideal for component padding scaling."
              }
            ]
          },
          {
            "type": "example",
            "title": "Accessible Typography with rem",
            "code": "html {\n  font-size: 16px;\n}\nh1 {\n  font-size: 2rem; /* 32px */\n  margin-bottom: 1rem; /* 16px */\n}\np {\n  font-size: 1rem; /* 16px */\n}",
            "explanation": "Uses rem units so if user increases browser font size to 20px, headers scale to 40px automatically.",
            "expected_output": "/* Scales dynamically with user font preferences */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Setting font-size in fixed px across all headings.",
                "truth": "Disables user accessibility zooming and overrides browser font preferences.",
                "correction": "Use rem for scalable typography and layout spacing."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "rem",
              "em",
              "px",
              "Relative Units",
              "Accessibility"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use rem units for responsive, accessible typography and component spacing."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 185,
    "week_id": 27,
    "day_number": 3,
    "title": "Modern CSS Layouts II: Flexbox & 2D CSS Grid Responsive Systems",
    "goal": "Master 1-dimensional Flexbox layouts (main axis, cross axis, justify-content, align-items, flex-grow/shrink) and 2-dimensional CSS Grid systems with grid-template-columns and fr units.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Open browser inspect tool to inspect Flex and Grid overlay badges",
      "Understand 1D (rows or columns) vs 2D (rows and columns simultaneously) layout models"
    ],
    "recap_questions": [
      {
        "question": "When should you choose Flexbox over CSS Grid?",
        "answer": "Choose Flexbox for 1-dimensional component layouts (navbars, button groups); choose Grid for 2-dimensional page layouts and dashboards."
      },
      {
        "question": "What does the CSS Grid 'fr' unit represent?",
        "answer": "A fractional unit representing a share of the available free space in the grid container."
      }
    ],
    "concepts": [
      {
        "id": "d3_w1d3_c1",
        "title": "Flexbox Architecture: Main Axis & Cross Axis",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d3_w1d2_c4"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Flexbox (Flexible Box Layout) is a 1-dimensional layout model designed for distributing space and aligning items along a main axis (row or column) and cross axis.",
              "flex-direction determines the main axis orientation, while justify-content aligns along main axis and align-items aligns along cross axis."
            ],
            "analogy": "Flexbox is like hanging clothes on a clothing rack: the horizontal bar is the main axis, and you slide clothes left, center, or distribute evenly.",
            "key_principles": [
              "Main axis defined by flex-direction: row (horizontal) or column (vertical).",
              "justify-content aligns items along the main axis."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Main axis defined by flex-direction: row (horizontal) or column (vertical)."
              },
              {
                "text": "justify-content aligns items along the main axis."
              },
              {
                "text": "align-items aligns items along the cross axis."
              }
            ]
          },
          {
            "type": "example",
            "title": "Centered Navigation Bar via Flexbox",
            "code": ".navbar {\n  display: flex;\n  justify-content: space-between;\n  align-items: center;\n  padding: 1rem;\n}",
            "explanation": "Aligns logo to left and navigation links to right with vertical centering in clean syntax.",
            "expected_output": "/* Displays items aligned along horizontal main axis */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using float or absolute positioning to center content vertically.",
                "truth": "Brittle and breaks when content wraps.",
                "correction": "Use display: flex; align-items: center; justify-content: center;."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Flexbox",
              "Main Axis",
              "Cross Axis",
              "justify-content",
              "align-items"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Flexbox provides intuitive 1D alignment and space distribution."
            ]
          }
        ]
      },
      {
        "id": "d3_w1d3_c2",
        "title": "Flex Item Sizing: flex-grow, flex-shrink & flex-basis",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d3_w1d3_c1"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Flex items resize according to three shorthand properties: flex-grow (absorb extra space), flex-shrink (shrink when constrained), and flex-basis (default starting size).",
              "The standard shorthand 'flex: 1' expands an item to absorb all remaining free space in the container."
            ],
            "analogy": "Flex item sizing is like distributing leftover pizza: hungry guests (flex-grow: 2) take two slices for every one slice taken by regular guests (flex-grow: 1).",
            "key_principles": [
              "flex-grow: proportion of remaining free space to absorb.",
              "flex-shrink: rate of shrinking when container is too small."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "flex-grow: proportion of remaining free space to absorb."
              },
              {
                "text": "flex-shrink: rate of shrinking when container is too small."
              },
              {
                "text": "flex: 1 is shorthand for flex: 1 1 0%."
              }
            ]
          },
          {
            "type": "example",
            "title": "Two-Column Sidebar Layout with Flex Sizing",
            "code": ".layout {\n  display: flex;\n}\n.sidebar {\n  flex: 0 0 250px; /* Fixed 250px width */\n}\n.content {\n  flex: 1; /* Absorbs all remaining width */\n}",
            "explanation": "Creates fixed-width sidebar with fully responsive expanding content area.",
            "expected_output": "/* Sidebar remains 250px; content fills rest of viewport */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using width: 100% on a flex item expecting it to take remaining space.",
                "truth": "Can cause flex container overflow if other items are present.",
                "correction": "Use flex: 1 to absorb remaining space safely."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "flex-grow",
              "flex-shrink",
              "flex-basis",
              "flex shorthand",
              "Flexible Sizing"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Control flexible item expansion and shrinkage using flex shorthand."
            ]
          }
        ]
      },
      {
        "id": "d3_w1d3_c3",
        "title": "2D CSS Grid: grid-template-columns & fr Units",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d3_w1d3_c2"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "CSS Grid is a 2-dimensional layout engine capable of aligning items across both rows and columns simultaneously.",
              "The 'fr' (fractional) unit divides available space into flexible ratios, eliminating percentage math and gutter calculation errors."
            ],
            "analogy": "CSS Grid is like an architectural floor plan: you draw room grids on paper, and place furniture directly into designated grid coordinates.",
            "key_principles": [
              "Grid operates in 2 dimensions (rows and columns simultaneously).",
              "fr unit represents a fraction of remaining free space."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Grid operates in 2 dimensions (rows and columns simultaneously)."
              },
              {
                "text": "fr unit represents a fraction of remaining free space."
              },
              {
                "text": "repeat() and auto-fit/auto-fill create responsive columns without media queries."
              }
            ]
          },
          {
            "type": "example",
            "title": "Responsive 3-Column Product Grid",
            "code": ".grid-container {\n  display: grid;\n  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));\n  gap: 1.5rem;\n}",
            "explanation": "Automatically creates as many 250px columns as fit in the screen, expanding to fill remaining width.",
            "expected_output": "/* Renders responsive cards that wrap cleanly without media queries */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using nested Flexbox containers to emulate a 2D table or grid.",
                "truth": "Creates complex markup and misaligned column widths.",
                "correction": "Use CSS Grid for 2D page layouts and card grids."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "CSS Grid",
              "fr unit",
              "grid-template-columns",
              "gap",
              "auto-fit"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use CSS Grid for 2-dimensional layouts and auto-responsive card arrangements."
            ]
          }
        ]
      },
      {
        "id": "d3_w1d3_c4",
        "title": "Responsive Web Design: Mobile-First Media Queries",
        "order_index": 4,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d3_w1d3_c3"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Mobile-First Responsive Web Design styles the base stylesheet for mobile viewports, using 'min-width' media queries to progressively enhance layouts for tablets and desktops.",
              "Mobile-first CSS minimizes mobile payload overhead and ensures fast mobile rendering performance."
            ],
            "analogy": "Mobile-first design is like packing a carry-on backpack first: you bring the absolute essentials, and only unpack heavier luxuries if staying in a large hotel suite.",
            "key_principles": [
              "Base CSS targets mobile (single column, full width).",
              "@media (min-width: 768px) adds multi-column enhancements for desktop."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Base CSS targets mobile (single column, full width)."
              },
              {
                "text": "@media (min-width: 768px) adds multi-column enhancements for desktop."
              },
              {
                "text": "Always include <meta name='viewport' content='width=device-width, initial-scale=1.0'>."
              }
            ]
          },
          {
            "type": "example",
            "title": "Mobile-First Media Query Implementation",
            "code": ".container {\n  padding: 1rem;\n}\n@media (min-width: 768px) {\n  .container {\n    padding: 2rem;\n    max-width: 1200px;\n    margin: 0 auto;\n  }\n}",
            "explanation": "Applies 1rem padding on mobile, scaling to 2rem and centering container on screens 768px and above.",
            "expected_output": "/* Mobile: 1rem padding; Desktop: 2rem padding centered */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using max-width desktop-first media queries.",
                "truth": "Forces mobile devices to override complex desktop styles, increasing CSS bloat.",
                "correction": "Always build mobile-first with min-width queries."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Mobile-First",
              "Media Queries",
              "min-width",
              "Viewport Meta Tag",
              "Progressive Enhancement"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Build mobile-first stylesheets progressively enhanced with min-width media queries."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 186,
    "week_id": 27,
    "day_number": 4,
    "title": "JavaScript Foundations: Variables, Types, Functions & Scope",
    "goal": "Master modern JavaScript fundamentals: let/const vs var, primitive types vs reference objects, lexical scope, closures, and arrow functions.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Open browser developer console (F12)",
      "Understand dynamic typing in JavaScript"
    ],
    "recap_questions": [
      {
        "question": "Why is 'const' preferred over 'let' and 'var'?",
        "answer": "const prevents accidental variable reassignment, ensuring immutability of the reference pointer."
      },
      {
        "question": "What is a JavaScript closure?",
        "answer": "A function bundled together with references to its surrounding lexical scope, retaining access even when executed outside that scope."
      }
    ],
    "concepts": [
      {
        "id": "fs_v2_w1d4_js_engine",
        "title": "JavaScript Runtime Engine, Call Stack & let/const vs var",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d3_w1d3_c4"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Modern JavaScript engines (V8, SpiderMonkey) compile JavaScript to bytecode and optimized machine code via JIT compilation.",
              "ES6 introduced let and const with block scoping and Temporal Dead Zone (TDZ), replacing legacy function-scoped hoisted var."
            ],
            "analogy": "The Call Stack is like a stack of plates in a cafeteria: functions are pushed when called, executed on top, and popped off upon return.",
            "key_principles": [
              "const: block-scoped, non-reassignable reference.",
              "let: block-scoped, reassignable variable."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "const: block-scoped, non-reassignable reference."
              },
              {
                "text": "let: block-scoped, reassignable variable."
              },
              {
                "text": "var: function-scoped, hoisted to top with undefined; avoid in modern code."
              }
            ]
          },
          {
            "type": "example",
            "title": "Block Scoping and TDZ Demonstration",
            "code": "const appName = 'OpportunityAI';\nif (true) {\n  let localScore = 95;\n  console.log(`${appName} Score: ${localScore}`);\n}\n// localScore is out of scope here",
            "explanation": "Demonstrates block-scoped variables and template literals.",
            "expected_output": "OpportunityAI Score: 95"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using var in modern JavaScript.",
                "truth": "Causes variable leaking outside loops and unexpected hoisting bugs.",
                "correction": "Always use const by default, let when reassignment is needed."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "V8 Engine",
              "Call Stack",
              "let",
              "const",
              "Temporal Dead Zone"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use const and let for block-scoped, leak-free variable declarations."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w1d4_types_coercion",
        "title": "Data Types, Type Coercion & Strict Equality (===)",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w1d4_js_engine"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "JavaScript has 7 primitive types (number, string, boolean, null, undefined, symbol, bigint) and reference Objects (including arrays and functions).",
              "Loose equality (==) performs implicit type coercion ('5' == 5 is true); strict equality (===) checks both type and value without coercion."
            ],
            "analogy": "Type coercion is like a foreign exchange counter: loose equality tries to convert currencies using confusing exchange rules, while strict equality insists on exact identical bills.",
            "key_principles": [
              "Primitives store raw values and are immutable.",
              "Objects store memory references on the heap."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Primitives store raw values and are immutable."
              },
              {
                "text": "Objects store memory references on the heap."
              },
              {
                "text": "Always use === and !== to prevent bizarre coercion bugs."
              }
            ]
          },
          {
            "type": "example",
            "title": "Strict vs Loose Equality",
            "code": "console.log('5' == 5);\nconsole.log('5' === 5);\nconsole.log(null === undefined);\nconsole.log(null == undefined);",
            "explanation": "Shows how loose equality coerces types while strict equality verifies type matching.",
            "expected_output": "true\nfalse\nfalse\ntrue"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using == instead of ===.",
                "truth": "Triggers confusing edge cases (e.g. '' == 0 is true, [] == false is true).",
                "correction": "Always use strict equality ===."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Primitive Types",
              "Reference Types",
              "Type Coercion",
              "Strict Equality",
              "==="
            ]
          },
          {
            "type": "summary",
            "items": [
              "Always use strict equality (===) to eliminate unexpected JavaScript type coercion."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w1d4_functions_scope",
        "title": "Arrow Functions, Lexical Scope & Closures",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w1d4_types_coercion"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Functions in JavaScript are first-class objects. Arrow functions (=>) provide concise syntax and inherit 'this' lexically from their enclosing scope.",
              "A closure is created when an inner function retains access to variables in its outer enclosing function even after the outer function has finished executing."
            ],
            "analogy": "A closure is like a backpack: when a function leaves home (outer scope), it packs a backpack of memories (enclosing variables) to use anywhere.",
            "key_principles": [
              "Arrow functions do not bind their own 'this'.",
              "Closures enable private state encapsulation and factory functions."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Arrow functions do not bind their own 'this'."
              },
              {
                "text": "Closures enable private state encapsulation and factory functions."
              }
            ]
          },
          {
            "type": "example",
            "title": "Closure for Private State Encapsulation",
            "code": "function createCounter() {\n  let count = 0;\n  return () => ++count;\n}\nconst counter = createCounter();\nconsole.log(counter());\nconsole.log(counter());",
            "explanation": "Demonstrates closure maintaining private count state across invocations.",
            "expected_output": "1\n2"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Relying on traditional function 'this' inside callbacks.",
                "truth": "'this' rebinds to window/undefined in non-arrow callbacks.",
                "correction": "Use arrow functions to preserve lexical this context."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Closure",
              "Arrow Function",
              "Lexical Scope",
              "First-Class Functions",
              "this binding"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Leverage closures to encapsulate private state and arrow functions for clean lexical scoping."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 187,
    "week_id": 27,
    "day_number": 5,
    "title": "The Document Object Model (DOM): Selecting & Manipulating Elements",
    "goal": "Master the DOM tree structure, querySelector/querySelectorAll, reading and updating element text/HTML/attributes, and dynamic element creation with DocumentFragment.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Open browser inspect tool to inspect DOM tree",
      "Understand the difference between HTML source code and the live memory DOM tree"
    ],
    "recap_questions": [
      {
        "question": "What is the difference between innerHTML and textContent?",
        "answer": "textContent sets or gets raw text and prevents XSS vulnerabilities; innerHTML parses strings as HTML elements."
      },
      {
        "question": "Why is DocumentFragment used when appending multiple elements?",
        "answer": "It batches DOM additions in memory, triggering only a single reflow/repaint when appended to the live document."
      }
    ],
    "concepts": [
      {
        "id": "fs_v2_w1d5_dom_tree",
        "title": "DOM Tree Architecture & Node Hierarchy",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w1d4_functions_scope"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The DOM is a live, in-memory object tree representing the HTML document. Each HTML tag, attribute, and text snippet becomes a Node object in memory.",
              "JavaScript interacts with this tree via the global document object, enabling dynamic updates to webpage content without full page reloads."
            ],
            "analogy": "The DOM tree is like a living family tree: the Document is the root ancestor, elements are parent and child branches, and text snippets are leaves.",
            "key_principles": [
              "Every HTML element is an Element node inheriting from Node.",
              "DOM updates trigger browser layout (reflow) and repaint operations."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Every HTML element is an Element node inheriting from Node."
              },
              {
                "text": "DOM updates trigger browser layout (reflow) and repaint operations."
              }
            ]
          },
          {
            "type": "example",
            "title": "Inspecting Document Root",
            "code": "console.log(document.title);\nconsole.log(document.body.tagName);",
            "explanation": "Accesses document properties directly via the DOM interface.",
            "expected_output": "App\nBODY"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Confusing HTML source text with the live DOM tree.",
                "truth": "Inspecting elements in DevTools shows live DOM state, which may differ from source if altered by JS.",
                "correction": "Understand the DOM as a live reactive memory model."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "DOM Tree",
              "Node Hierarchy",
              "document",
              "Reflow",
              "Repaint"
            ]
          },
          {
            "type": "summary",
            "items": [
              "The DOM is the live memory representation of the HTML document."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w1d5_element_selection",
        "title": "Selecting Elements: querySelector, querySelectorAll & NodeList",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w1d5_dom_tree"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Modern DOM selection uses CSS selector syntax via document.querySelector() (first match) and document.querySelectorAll() (all matches).",
              "querySelectorAll returns a static NodeList that can be traversed via .forEach(). Unlike live HTMLCollections, static NodeLists do not mutate during traversal."
            ],
            "analogy": "querySelector is like using a search bar with filters: you type '#id' or '.class' and receive matching results directly.",
            "key_principles": [
              "querySelector returns single Element or null.",
              "querySelectorAll returns static NodeList."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "querySelector returns single Element or null."
              },
              {
                "text": "querySelectorAll returns static NodeList."
              }
            ]
          },
          {
            "type": "example",
            "title": "Element Selection with querySelector",
            "code": "// In browser console:\n// const title = document.querySelector('h1');\n// console.log(title.textContent);",
            "explanation": "Finds the first h1 element in the document tree.",
            "expected_output": "/* Returns Element or null */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Forgetting that querySelector returns null if element is not found.",
                "truth": "Calling .textContent on null throws TypeError: Cannot read properties of null.",
                "correction": "Always verify element existence: const el = querySelector(...); if (el) { ... }."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "querySelector",
              "querySelectorAll",
              "NodeList",
              "CSS Selectors",
              "Null Guard"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use querySelector and querySelectorAll with null guards for clean element selection."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w1d5_dynamic_dom_mutation",
        "title": "Dynamic DOM Creation, textContent vs innerHTML & DocumentFragment",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w1d5_element_selection"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Elements are created dynamically in memory using document.createElement('div'). Text content is updated securely using .textContent.",
              "Setting .innerHTML with unsanitized user input creates severe Cross-Site Scripting (XSS) vulnerabilities. Use DocumentFragment to batch multiple additions."
            ],
            "analogy": "DocumentFragment is like staging furniture in an empty garage before moving everything into the house in a single trip.",
            "key_principles": [
              "Use textContent for text; avoids XSS security holes.",
              "DocumentFragment batches DOM additions in memory with 1 reflow."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Use textContent for text; avoids XSS security holes."
              },
              {
                "text": "DocumentFragment batches DOM additions in memory with 1 reflow."
              }
            ]
          },
          {
            "type": "example",
            "title": "Batched DOM Insertion via DocumentFragment",
            "code": "const fragment = document.createDocumentFragment();\nfor (let i = 0; i < 3; i++) {\n  const li = document.createElement('li');\n  li.textContent = `Item ${i + 1}`;\n  fragment.appendChild(li);\n}\n// document.querySelector('ul').appendChild(fragment);",
            "explanation": "Creates elements in memory and appends in a single batch to minimize reflows.",
            "expected_output": "/* Appends 3 items in a single DOM reflow */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using innerHTML = userText to render user input.",
                "truth": "Enables attackers to inject <script> tags and steal cookies (XSS).",
                "correction": "Always use .textContent or sanitize with DOMPurify."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "createElement",
              "textContent",
              "innerHTML",
              "XSS Vulnerability",
              "DocumentFragment"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Create elements dynamically and use textContent to prevent XSS attacks."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 188,
    "week_id": 27,
    "day_number": 6,
    "title": "DOM Events, Event Listeners & Client-Side Form Validation",
    "goal": "Master browser event architecture: event listeners (addEventListener), the Event object, Event Bubbling and Capturing phases, Event Delegation, and client-side form validation.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review DOM elements and user interactions (click, submit, keydown)",
      "Understand event propagation through the DOM tree"
    ],
    "recap_questions": [
      {
        "question": "What is Event Bubbling in the browser DOM?",
        "answer": "When an event occurs on an element, it first runs handlers on that element, then bubbles up through its ancestors all the way to document and window."
      },
      {
        "question": "Why is Event Delegation preferred for dynamic lists?",
        "answer": "Instead of attaching listeners to hundreds of individual child items, a single listener is attached to the parent, handling clicks via e.target."
      }
    ],
    "concepts": [
      {
        "id": "fs_v2_w1d6_event_delegation",
        "title": "Event Listeners, Event Object & Event Delegation Pattern",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w1d5_dynamic_dom_mutation"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Event listeners are registered using element.addEventListener(type, handler). The browser passes an Event object containing target element, coordinates, and timestamp.",
              "Event Delegation leverages event bubbling by attaching a single listener to a common ancestor, checking event.target to handle events on dynamic child elements."
            ],
            "analogy": "Event Delegation is like having a single front desk receptionist collect mail for everyone in an office building rather than putting a mailbox at every desk.",
            "key_principles": [
              "addEventListener allows multiple handlers on the same element.",
              "event.target points to the element that triggered the event."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "addEventListener allows multiple handlers on the same element."
              },
              {
                "text": "event.target points to the element that triggered the event."
              }
            ]
          },
          {
            "type": "example",
            "title": "Event Delegation Implementation",
            "code": "const list = document.createElement('ul');\nlist.addEventListener('click', (e) => {\n  if (e.target.tagName === 'LI') {\n    console.log('Clicked item:', e.target.textContent);\n  }\n});",
            "explanation": "Attaches a single listener to ul handling clicks on any child li element.",
            "expected_output": "/* Logs clicked item */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Attaching individual event listeners inside loops for hundreds of items.",
                "truth": "Consumes massive memory and fails for elements added dynamically later.",
                "correction": "Use Event Delegation on the parent container."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "addEventListener",
              "Event Object",
              "Event Delegation",
              "event.target",
              "Memory Optimization"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use Event Delegation on parent containers to handle dynamic events efficiently."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w1d6_event_loop_bubbling",
        "title": "Event Propagation: Capturing, Target & Bubbling Phases",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w1d6_event_delegation"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "DOM events travel through three phases: 1) Capturing phase (travels down from window to target), 2) Target phase (executes on target), and 3) Bubbling phase (bubbles up from target to window).",
              "Calling event.stopPropagation() halts further bubbling up the tree; event.preventDefault() cancels standard browser actions (such as form submission reloads)."
            ],
            "analogy": "Event propagation is like scuba diving: you dive down from the water surface (Capturing), touch the sea floor (Target), and swim back to the top (Bubbling).",
            "key_principles": [
              "Bubbling is the default phase for addEventListener handlers.",
              "event.preventDefault() stops default browser actions (link navigation, form reload)."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Bubbling is the default phase for addEventListener handlers."
              },
              {
                "text": "event.preventDefault() stops default browser actions (link navigation, form reload)."
              }
            ]
          },
          {
            "type": "example",
            "title": "Stopping Propagation and Default Behavior",
            "code": "const button = document.createElement('button');\nbutton.addEventListener('click', (e) => {\n  e.preventDefault();\n  e.stopPropagation();\n  console.log('Handled exclusively without bubbling or form reload');\n});",
            "explanation": "Demonstrates stopping bubbling and canceling form submission defaults.",
            "expected_output": "Handled exclusively without bubbling or form reload"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using event.stopPropagation() recklessly.",
                "truth": "Breaks analytics trackers and global modal dismiss listeners listening on window.",
                "correction": "Only stop propagation when an explicit nested component collision occurs."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Event Bubbling",
              "Event Capturing",
              "stopPropagation",
              "preventDefault",
              "Propagation"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Control event propagation cleanly using preventDefault and targeted stopPropagation."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w1d6_form_validation",
        "title": "Client-Side Form Validation & Constraint Validation API",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w1d6_event_loop_bubbling"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Forms capture user inputs (input, select, textarea). Browsers provide native Constraint Validation (required, type='email', minlength, pattern) and JS validation via the ValidityState API.",
              "Client validation provides immediate user feedback, but never replaces server-side validation."
            ],
            "analogy": "Client-side validation is like a turnstile ticket validator: it helps passengers find the right gate quickly, but train conductors still inspect tickets on board (server validation).",
            "key_principles": [
              "Listen for 'submit' event on the <form>, not 'click' on the button.",
              "Never trust client validation alone; server must validate all incoming payloads."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Listen for 'submit' event on the <form>, not 'click' on the button."
              },
              {
                "text": "Never trust client validation alone; server must validate all incoming payloads."
              }
            ]
          },
          {
            "type": "example",
            "title": "Form Submission and Validation Guard",
            "code": "const form = document.createElement('form');\nform.addEventListener('submit', (e) => {\n  e.preventDefault();\n  const email = 'test@example.com';\n  if (!email.includes('@')) {\n    console.log('Invalid email address');\n    return;\n  }\n  console.log('Form validated successfully');\n});",
            "explanation": "Intercepts form submission, validates email format, and prevents page reload.",
            "expected_output": "Form validated successfully"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Attaching submit handlers to <button> click instead of <form> submit.",
                "truth": "Fails when users submit forms by pressing Enter in input fields.",
                "correction": "Always attach submit listeners to the form element."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Form Validation",
              "submit event",
              "ValidityState",
              "preventDefault",
              "User Feedback"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Validate forms on submit to provide instant feedback while backing up with server validation."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 189,
    "week_id": 27,
    "day_number": 7,
    "title": "Week 1 Assessment & Project: Interactive Dynamic Single-Page App",
    "goal": "Synthesize Week 1 front-end foundations by building an Interactive Task & Workflow Single-Page Application (SPA) with dynamic DOM rendering, state management, and localStorage persistence.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review Week 1: HTTP, HTML5, CSS layouts (Flexbox/Grid), JS basics, and DOM manipulation",
      "Plan application state schema"
    ],
    "recap_questions": [
      {
        "question": "How should an interactive SPA manage application data?",
        "answer": "Through a single central state array/object; UI re-renders deterministically based on state changes rather than scraping DOM text."
      },
      {
        "question": "What is localStorage in browser storage?",
        "answer": "A synchronous key-value persistent storage mechanism scoped to the domain origin that persists across browser restarts."
      }
    ],
    "concepts": [
      {
        "id": "fs_v2_w1d7_spa_state",
        "title": "Central Application State & Reactive UI Rendering",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w1d6_form_validation"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Modern web applications maintain a clean separation between State (in-memory data array/object) and View (the rendered DOM tree).",
              "Whenever state changes (e.g., adding a task), the application updates state first, then re-renders the UI deterministically based on current state."
            ],
            "analogy": "State-driven UI is like an airline departure monitor: the database state updates, and the screen automatically re-renders the flights table.",
            "key_principles": [
              "State is the single source of truth.",
              "Never read business data from DOM text."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "State is the single source of truth."
              },
              {
                "text": "Never read business data from DOM text."
              }
            ]
          },
          {
            "type": "example",
            "title": "State-Driven Task Management",
            "code": "let tasks = [{ id: 1, text: 'Audit Curriculum', done: false }];\nfunction addTask(text) {\n  tasks.push({ id: Date.now(), text, done: false });\n}\naddTask('Verify APIs');\nconsole.log('Task count:', tasks.length);",
            "explanation": "Manages tasks as an in-memory state array.",
            "expected_output": "Task count: 2"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Storing state directly inside DOM element attributes or classes.",
                "truth": "Leads to state desynchronization and hard-to-debug UI bugs.",
                "correction": "Keep state in a pure JavaScript array/object."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "State Management",
              "Single Source of Truth",
              "Reactive View",
              "SPA",
              "Data Layer"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Maintain application state as the authoritative source of truth for UI rendering."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w1d7_component_rendering",
        "title": "Component Rendering & LocalStorage Persistence",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w1d7_spa_state"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Render functions convert state arrays into DOM tree elements using DocumentFragment. localStorage persists state as serialized JSON strings across sessions.",
              "On page load, the application deserializes localStorage to restore user state seamlessly."
            ],
            "analogy": "localStorage is like a saved game file: when you reload the webpage, your progress and items are restored exactly where you left off.",
            "key_principles": [
              "localStorage stores strings; serialize with JSON.stringify and JSON.parse.",
              "Render functions should be pure and idempotent."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "localStorage stores strings; serialize with JSON.stringify and JSON.parse."
              },
              {
                "text": "Render functions should be pure and idempotent."
              }
            ]
          },
          {
            "type": "example",
            "title": "Persisting State in LocalStorage",
            "code": "const state = [{ id: 1, title: 'Item' }];\n// localStorage.setItem('tasks', JSON.stringify(state));\nconst json = JSON.stringify(state);\nconst restored = JSON.parse(json);\nconsole.log('Restored id:', restored[0].id);",
            "explanation": "Demonstrates JSON serialization for local client persistence.",
            "expected_output": "Restored id: 1"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Storing sensitive auth tokens or passwords in localStorage.",
                "truth": "localStorage is vulnerable to XSS theft by any malicious script running on the domain.",
                "correction": "Never store sensitive credentials in localStorage; use secure httpOnly cookies."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "localStorage",
              "JSON.stringify",
              "JSON.parse",
              "Persistence",
              "Component Rendering"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Persist non-sensitive client state using localStorage with JSON serialization."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w1d7_project_audit",
        "title": "Code Review, Accessibility (a11y) & Production Polish",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w1d7_component_rendering"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Professional web engineering mandates accessibility (a11y) compliance: ensuring proper ARIA roles, keyboard navigation (tabindex, focus styles), and screen reader labels.",
              "During code review, engineers optimize DOM reflows and eliminate memory leaks from orphaned event listeners."
            ],
            "analogy": "Accessibility is like wheelchair ramps on buildings: designing accessible ramps benefits everyone, including parents with strollers and delivery workers.",
            "key_principles": [
              "Ensure all interactive elements are focusable with Tab key.",
              "Use aria-label on icon buttons without text."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Ensure all interactive elements are focusable with Tab key."
              },
              {
                "text": "Use aria-label on icon buttons without text."
              }
            ]
          },
          {
            "type": "example",
            "title": "Accessible Button with ARIA Label",
            "code": "const btn = document.createElement('button');\nbtn.setAttribute('aria-label', 'Delete task item');\nbtn.textContent = '\u2715';\nconsole.log('Accessible label:', btn.getAttribute('aria-label'));",
            "explanation": "Creates an accessible icon button with screen-reader label.",
            "expected_output": "Accessible label: Delete task item"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using <div> or <span> as clickable buttons without keyboard listeners.",
                "truth": "Screen readers and keyboard users cannot trigger div buttons.",
                "correction": "Always use native <button> elements for clickable actions."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Accessibility (a11y)",
              "ARIA",
              "Keyboard Navigation",
              "Code Review",
              "Production Polish"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Ensure complete accessibility and semantic compliance across web applications."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 190,
    "week_id": 28,
    "day_number": 1,
    "title": "Asynchronous JavaScript: Event Loop, Promises & async/await",
    "goal": "Master JavaScript's asynchronous concurrency model: the single-threaded Event Loop, Call Stack, Web APIs, Task Queue vs Microtask Queue, Promise lifecycle, and async/await syntax.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review call stack execution from Day 4",
      "Understand non-blocking asynchronous execution"
    ],
    "recap_questions": [
      {
        "question": "How does single-threaded JavaScript handle concurrent I/O operations?",
        "answer": "Through the Event Loop, offloading blocking I/O to background browser/OS Web APIs and executing callbacks via microtask/macrotask queues."
      },
      {
        "question": "What is the priority difference between Promises (microtasks) and setTimeout (macrotasks)?",
        "answer": "The Microtask Queue (Promises) is completely emptied before the Event Loop picks the next macrotask (setTimeout)."
      }
    ],
    "concepts": [
      {
        "id": "fs_v2_w2d1_event_loop_microtasks",
        "title": "The Event Loop, Call Stack & Microtask Priority",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w1d7_project_audit"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "JavaScript is single-threaded, running one call stack. Asynchronous operations (timers, fetch) are delegated to browser Web APIs.",
              "When APIs finish, callbacks enter queues: Microtask Queue (Promise .then, queueMicrotask) has higher priority and executes immediately after the current call stack before Macrotask Queue (setTimeout, setInterval)."
            ],
            "analogy": "The Event Loop is like a chef: the chef cooks orders sequentially (Call Stack); simmering sauces (Web APIs) notify waiters, and VIP orders (microtasks) are served before standard orders (macrotasks).",
            "key_principles": [
              "Call stack executes synchronous code to completion.",
              "Microtasks (Promises) drain completely before macrotasks (setTimeout) execute."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Call stack executes synchronous code to completion."
              },
              {
                "text": "Microtasks (Promises) drain completely before macrotasks (setTimeout) execute."
              }
            ]
          },
          {
            "type": "example",
            "title": "Event Loop Execution Order",
            "code": "console.log('1: Sync');\nsetTimeout(() => console.log('4: Macrotask'), 0);\nPromise.resolve().then(() => console.log('3: Microtask'));\nconsole.log('2: Sync');",
            "explanation": "Demonstrates synchronous execution first, then microtask promise, then macrotask timer.",
            "expected_output": "1: Sync\n2: Sync\n3: Microtask\n4: Macrotask"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Assuming setTimeout(fn, 0) runs immediately.",
                "truth": "It yields to the macrotask queue and only runs after all synchronous code and microtasks finish.",
                "correction": "Understand task queue scheduling."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Event Loop",
              "Microtask Queue",
              "Macrotask Queue",
              "Single-Threaded",
              "Web APIs"
            ]
          },
          {
            "type": "summary",
            "items": [
              "The Event Loop drains all microtasks before picking the next macrotask."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d1_promises_states",
        "title": "Promise Lifecycle: Pending, Fulfilled, Rejected & .then() Chaining",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d1_event_loop_microtasks"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "A Promise represents an eventual completion or failure of an asynchronous operation. A promise is in one of three states: Pending, Fulfilled (resolved), or Rejected.",
              "Promises chain via .then(onFulfilled).catch(onRejected).finally(), eliminating deeply nested callback hell."
            ],
            "analogy": "A Promise is like a pager at a busy restaurant: while waiting (Pending), you walk around; it buzzes with food (Fulfilled) or alerts you that the kitchen closed (Rejected).",
            "key_principles": [
              "Promises are settled once (cannot change state after fulfilled/rejected).",
              "Returning a value in .then() wraps it in a fulfilled Promise."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Promises are settled once (cannot change state after fulfilled/rejected)."
              },
              {
                "text": "Returning a value in .then() wraps it in a fulfilled Promise."
              }
            ]
          },
          {
            "type": "example",
            "title": "Promise Creation and Chaining",
            "code": "const task = new Promise((resolve, reject) => {\n  resolve('Data loaded');\n});\ntask.then(msg => console.log('Promise resolved:', msg));",
            "explanation": "Creates a Promise and handles resolution via .then().",
            "expected_output": "Promise resolved: Data loaded"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Forgetting to return promises inside .then() chains.",
                "truth": "Breaks the asynchronous chain and causes unhandled race conditions.",
                "correction": "Always return inner promises in .then() callbacks."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Promise",
              "Pending",
              "Fulfilled",
              "Rejected",
              "Promise Chaining"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use Promises to manage asynchronous outcomes with clean error chaining."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d1_async_await_flow",
        "title": "Syntactic Sugar: async/await & try/catch Error Handling",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d1_promises_states"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The async/await syntax introduced in ES2017 is syntactic sugar built on top of Promises and generator coroutines.",
              "An 'async' function returns a Promise automatically. The 'await' operator pauses execution of the async function until the promise settles, allowing asynchronous code to be read and written like synchronous code."
            ],
            "analogy": "async/await is like reading a recipe book: instead of setting timers and walking away, you pause reading at 'await oven' until the timer rings, then continue reading.",
            "key_principles": [
              "async functions always return a Promise.",
              "await can only be used inside async functions (or top-level in ES modules)."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "async functions always return a Promise."
              },
              {
                "text": "await can only be used inside async functions (or top-level in ES modules)."
              },
              {
                "text": "Errors are caught using standard synchronous try/catch blocks."
              }
            ]
          },
          {
            "type": "example",
            "title": "async/await with try/catch",
            "code": "async function loadData() {\n  try {\n    const res = await Promise.resolve('Async Result');\n    console.log(res);\n  } catch (err) {\n    console.error(err);\n  }\n}\nloadData();",
            "explanation": "Executes asynchronous operation sequentially using await inside try/catch.",
            "expected_output": "Async Result"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using await inside a standard forEach loop: items.forEach(async (x) => await ...).",
                "truth": "forEach does not wait for async promises, executing iterations out of order.",
                "correction": "Use standard 'for (const x of items)' loop with await."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "async",
              "await",
              "try/catch",
              "Coroutines",
              "Non-Blocking"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Write readable, sequential asynchronous code using async/await with try/catch."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 191,
    "week_id": 28,
    "day_number": 2,
    "title": "Consuming APIs: fetch(), REST Principles, JSON & HTTP Headers",
    "goal": "Master the browser Fetch API: making GET and POST requests, handling response.ok and HTTP status codes, parsing JSON bodies, and passing authentication headers.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review HTTP protocols from Day 1",
      "Understand RESTful endpoint design"
    ],
    "recap_questions": [
      {
        "question": "Does fetch() reject its Promise on HTTP 404 or 500 error responses?",
        "answer": "No! fetch() only rejects on network failures or CORS blocks; for 404/500, the promise resolves and response.ok is false."
      },
      {
        "question": "Why is 'Content-Type: application/json' header required on POST requests?",
        "answer": "It informs the server that the request body is serialized JSON, enabling backend JSON body parsers."
      }
    ],
    "concepts": [
      {
        "id": "fs_v2_w2d2_fetch_api",
        "title": "The Fetch API & The response.ok Invariant",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d1_async_await_flow"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The modern browser fetch() API dispatches HTTP requests over the network, returning a Promise that resolves to a Response object.",
              "A critical gotcha of fetch() is that it does NOT reject the promise on HTTP 404 or 500 errors. Developers must check 'if (!response.ok)' to handle API errors."
            ],
            "analogy": "fetch() is like a postal courier: as long as the delivery truck reached the house, the delivery succeeded (resolved), even if the homeowner refused the package (404/500).",
            "key_principles": [
              "fetch() resolves on any valid HTTP response (including 4xx and 5xx).",
              "response.ok is true only for status codes 200\u2013299."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "fetch() resolves on any valid HTTP response (including 4xx and 5xx)."
              },
              {
                "text": "response.ok is true only for status codes 200\u2013299."
              }
            ]
          },
          {
            "type": "example",
            "title": "Defensive fetch() Pattern",
            "code": "async function queryAPI(url) {\n  const res = await fetch(url);\n  if (!res.ok) {\n    throw new Error(`HTTP error! status: ${res.status}`);\n  }\n  return await res.json();\n}",
            "explanation": "Checks response.ok explicitly and parses JSON on success.",
            "expected_output": "/* Returns parsed JSON or throws error */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Assuming catch(err) catches HTTP 404 and 500 errors in fetch.",
                "truth": "fetch only rejects on physical network failures (offline, DNS fail, CORS).",
                "correction": "Always check if (!response.ok) and throw an Error."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "fetch",
              "response.ok",
              "status",
              "Response Object",
              "Network Error"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Always check response.ok when consuming web APIs with fetch()."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d2_rest_json_parsing",
        "title": "POST Requests, Headers & JSON Serialization",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d2_fetch_api"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Sending data to a backend REST API requires configuring fetch with method: 'POST', setting 'Content-Type: application/json' headers, and serializing the body with JSON.stringify().",
              "The server parses this JSON stream to create new database records."
            ],
            "analogy": "A POST request is like sending a registered parcel: you declare the parcel contents on the label (Content-Type) so customs can inspect it.",
            "key_principles": [
              "method defaults to 'GET'; specify 'POST' for submissions.",
              "body must be serialized string: JSON.stringify(payload)."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "method defaults to 'GET'; specify 'POST' for submissions."
              },
              {
                "text": "body must be serialized string: JSON.stringify(payload)."
              }
            ]
          },
          {
            "type": "example",
            "title": "Dispatching a POST Request with JSON Body",
            "code": "async function createRecord(data) {\n  const res = await fetch('https://api.example.com/items', {\n    method: 'POST',\n    headers: {\n      'Content-Type': 'application/json',\n      'Authorization': 'Bearer token123'\n    },\n    body: JSON.stringify(data)\n  });\n  return res.ok;\n}",
            "explanation": "Dispatches POST request with headers and serialized payload.",
            "expected_output": "/* Returns boolean status */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Passing raw JavaScript object to fetch body without JSON.stringify().",
                "truth": "Sends [object Object] over network, causing backend 400 Bad Request.",
                "correction": "Always pass JSON.stringify(payload)."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "POST",
              "Headers",
              "Content-Type",
              "JSON.stringify",
              "Bearer Token"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Configure headers and serialize payloads when submitting POST requests with fetch."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d2_api_error_handling",
        "title": "Defensive API Error Handling & Loading States",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d2_rest_json_parsing"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Robust web applications provide clean UI feedback during API lifecycles: displaying loading spinners while requests are in flight, rendering error banners on failure, and showing data on success.",
              "AbortController can cancel in-flight requests if the user navigates away."
            ],
            "analogy": "Loading states are like waiting music on a customer support call: it confirms the connection is active so the customer doesn't hang up.",
            "key_principles": [
              "Manage tri-state UI: loading, error, success.",
              "Use AbortController to cancel stale network requests."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Manage tri-state UI: loading, error, success."
              },
              {
                "text": "Use AbortController to cancel stale network requests."
              }
            ]
          },
          {
            "type": "example",
            "title": "Loading and Error State Pattern",
            "code": "let isLoading = true;\nlet error = null;\nlet data = null;\nasync function fetchStatus() {\n  try {\n    isLoading = true;\n    // data = await queryAPI('/status');\n    data = { active: true };\n  } catch (err) {\n    error = err.message;\n  } finally {\n    isLoading = false;\n    console.log(`Loaded: ${!isLoading}, Error: ${error}, Data:`, data);\n  }\n}\nfetchStatus();",
            "explanation": "Demonstrates managing loading, error, and data states in try-catch-finally.",
            "expected_output": "Loaded: true, Error: null, Data: { active: true }"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Leaving UI stuck without feedback if an API call fails.",
                "truth": "Users click repeatedly, submitting duplicate requests.",
                "correction": "Always clear loading states in a finally block."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Loading State",
              "Error Handling",
              "AbortController",
              "UI Feedback",
              "finally block"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Manage explicit loading and error states to maintain responsive user interfaces."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 192,
    "week_id": 28,
    "day_number": 3,
    "title": "Backend Fundamentals: Introduction to Backend APIs & Routing",
    "goal": "Master backend server architecture: HTTP listener sockets, API routing pipelines, request and response lifecycle, middleware functions, and serving JSON endpoints.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review client-server communication from Day 1 and Day 9",
      "Understand server listening ports and routing paths"
    ],
    "recap_questions": [
      {
        "question": "What is the role of routing in backend servers?",
        "answer": "Routing matches incoming HTTP request paths and methods to specific handler controller functions."
      },
      {
        "question": "What is middleware in backend server architecture?",
        "answer": "Functions that execute sequentially in the request-response pipeline to perform logging, authentication, CORS, and body parsing before reaching the final route handler."
      }
    ],
    "concepts": [
      {
        "id": "fs_v2_w2d3_backend_architecture",
        "title": "Server Runtime, Listening Ports & TCP Sockets",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d2_api_error_handling"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "A backend server is a persistent daemon process that opens a TCP socket on a designated port (e.g., 3000, 8000) and listens for incoming client connections.",
              "When a connection arrives, the runtime parses HTTP headers, routes the request to handler functions, and streams the response back across the socket."
            ],
            "analogy": "A backend server is like an airport air traffic control tower: it continuously listens on a dedicated radio frequency (port) to coordinate flights (requests).",
            "key_principles": [
              "Servers bind to host IP (0.0.0.0 or 127.0.0.1) and listening port.",
              "Environment variables (PORT) configure server ports across deployment environments."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Servers bind to host IP (0.0.0.0 or 127.0.0.1) and listening port."
              },
              {
                "text": "Environment variables (PORT) configure server ports across deployment environments."
              }
            ]
          },
          {
            "type": "example",
            "title": "Backend Server Initialization Concept",
            "code": "const http = require('http');\nconst server = http.createServer((req, res) => {\n  res.writeHead(200, { 'Content-Type': 'application/json' });\n  res.end(JSON.stringify({ status: 'Online' }));\n});\nconsole.log('Server configured for port 3000');",
            "explanation": "Illustrates core HTTP server instantiation and response streaming.",
            "expected_output": "Server configured for port 3000"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Hardcoding port numbers directly in source code.",
                "truth": "Fails in cloud environments (Heroku, Render, AWS) where ports are assigned dynamically via process.env.PORT.",
                "correction": "Always write: const PORT = process.env.PORT || 3000;."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Backend Server",
              "Listening Port",
              "TCP Socket",
              "Environment Variables",
              "Daemon"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Backend servers listen on network sockets to service incoming HTTP requests."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d3_api_routing_middleware",
        "title": "REST Routing, Path Parameters & Middleware Pipelines",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d3_backend_architecture"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Backend frameworks (Express, FastAPI) structure applications into routing trees and middleware pipelines.",
              "Middleware functions intercept requests to execute cross-cutting concerns (logging, authentication, JSON body parsing). Routes define endpoints with path parameters (/users/:id) and query parameters."
            ],
            "analogy": "A middleware pipeline is like an assembly line with quality inspectors: each inspector checks the item, stamps it (adds data to req), or rejects it before final packaging.",
            "key_principles": [
              "Middleware executes in declaration order: (req, res, next).",
              "Path parameters capture dynamic URL segments: /api/users/:id."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Middleware executes in declaration order: (req, res, next)."
              },
              {
                "text": "Path parameters capture dynamic URL segments: /api/users/:id."
              }
            ]
          },
          {
            "type": "example",
            "title": "Routing and Middleware Pipeline Pattern",
            "code": "function logMiddleware(req, next) {\n  console.log(`[HTTP] ${req.method} ${req.url}`);\n  next();\n}\nconst mockReq = { method: 'GET', url: '/api/users/42' };\nlogMiddleware(mockReq, () => console.log('Passed to route handler'));",
            "explanation": "Demonstrates middleware execution before handing off to the route controller.",
            "expected_output": "[HTTP] GET /api/users/42\nPassed to route handler"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Forgetting to call next() inside custom middleware.",
                "truth": "Leaves the request hanging indefinitely, timing out the client.",
                "correction": "Always call next() or send a response (res.status().json())."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Routing",
              "Middleware",
              "next()",
              "Path Parameters",
              "Controller"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Route requests through structured middleware pipelines to enforce security and logging."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d3_request_response_lifecycle",
        "title": "Request Parsing & JSON Response Serialization",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d3_api_routing_middleware"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Backend handlers parse incoming query strings (req.query), route params (req.params), and parsed JSON bodies (req.body).",
              "Handlers respond by setting proper HTTP status codes (200, 201, 400) and serializing response objects with Content-Type: application/json."
            ],
            "analogy": "The request-response lifecycle is like a teller transaction: the teller verifies your deposit slip (req.body), updates the ledger, and hands you an official stamped receipt (res.json()).",
            "key_principles": [
              "Parse req.body using JSON middleware.",
              "Return consistent response envelopes: { success: true, data: ... }."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Parse req.body using JSON middleware."
              },
              {
                "text": "Return consistent response envelopes: { success: true, data: ... }."
              }
            ]
          },
          {
            "type": "example",
            "title": "REST Response Dispatching",
            "code": "function handleGetUser(userId) {\n  if (!userId) return { status: 400, error: 'User ID required' };\n  return { status: 200, data: { id: userId, role: 'Developer' } };\n}\nconsole.log(handleGetUser(10));",
            "explanation": "Processes user request and returns status and payload envelope.",
            "expected_output": "{ status: 200, data: { id: 10, role: 'Developer' } }"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Returning 200 OK with an error message in the payload: { status: 200, error: 'Failed' }.",
                "truth": "Violates REST principles; clients cannot rely on HTTP status codes.",
                "correction": "Always return appropriate 4xx/5xx status codes for failures."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Request Body",
              "Response Envelope",
              "Status Codes",
              "JSON API",
              "REST"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Return clean JSON response envelopes with accurate HTTP status codes."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 193,
    "week_id": 28,
    "day_number": 4,
    "title": "Relational Database Essentials: SQL Queries (SELECT, INSERT, UPDATE, DELETE, JOIN)",
    "goal": "Master relational database fundamentals: tables, columns, primary and foreign keys, writing standard SQL queries (CRUD), and joining tables with INNER and LEFT JOIN.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review relational tables (rows and columns)",
      "Understand primary keys as unique identifiers"
    ],
    "recap_questions": [
      {
        "question": "What is the difference between INNER JOIN and LEFT JOIN?",
        "answer": "INNER JOIN returns only rows that have matching keys in both tables; LEFT JOIN returns all rows from the left table and matching rows from the right table (or NULL)."
      },
      {
        "question": "Why must every relational table have a Primary Key?",
        "answer": "To uniquely identify each row, enforce entity integrity, and enable foreign key relationships."
      }
    ],
    "concepts": [
      {
        "id": "fs_v2_w2d4_sql_crud",
        "title": "Relational Database Architecture & SQL CRUD Basics",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d3_request_response_lifecycle"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Relational databases (PostgreSQL, SQLite, MySQL) store structured records in tabular relations with fixed schemas, primary keys, and data types.",
              "SQL (Structured Query Language) is the declarative language used to perform CRUD operations: SELECT, INSERT INTO, UPDATE, and DELETE FROM."
            ],
            "analogy": "A relational database is like a collection of linked spreadsheets: each sheet is a table, and foreign key columns connect rows across sheets.",
            "key_principles": [
              "Primary Keys uniquely identify rows.",
              "SQL is declarative: you describe what data you want, not how to fetch it."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Primary Keys uniquely identify rows."
              },
              {
                "text": "SQL is declarative: you describe what data you want, not how to fetch it."
              }
            ]
          },
          {
            "type": "example",
            "title": "Core SQL CRUD Operations",
            "code": "-- SELECT records\nSELECT id, name, email FROM users WHERE active = 1;\n\n-- INSERT record\nINSERT INTO users (name, email) VALUES ('Alice', 'alice@example.com');\n\n-- UPDATE record\nUPDATE users SET active = 0 WHERE id = 5;",
            "explanation": "Standard ANSI SQL statements for reading, inserting, and updating records.",
            "expected_output": "/* Executed in SQL engine */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Executing UPDATE or DELETE statements without a WHERE clause.",
                "truth": "Updates or deletes every single row in the entire table catastrophically.",
                "correction": "Always double-check the WHERE clause before executing UPDATE or DELETE."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "SQL",
              "CRUD",
              "Primary Key",
              "Schema",
              "Relational Database"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Manage structured persistent records using standard declarative SQL queries."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d4_relational_schema",
        "title": "Schema Constraints: Foreign Keys, Indexes & Normalization",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d4_sql_crud"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Relational schemas enforce data integrity through constraints: NOT NULL, UNIQUE, CHECK, and FOREIGN KEY references.",
              "B-Tree indexes speed up WHERE filtering and JOIN performance from O(N) full table scans to O(log N) tree lookups."
            ],
            "analogy": "A database index is like the index at the back of a textbook: instead of reading every page to find 'flexbox', you look up the word in the index and jump to page 185.",
            "key_principles": [
              "Foreign keys maintain referential integrity across parent-child relationships.",
              "Indexes speed up read queries but add overhead to writes."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Foreign keys maintain referential integrity across parent-child relationships."
              },
              {
                "text": "Indexes speed up read queries but add overhead to writes."
              }
            ]
          },
          {
            "type": "example",
            "title": "Table Schema Definition with Constraints",
            "code": "CREATE TABLE orders (\n  id INTEGER PRIMARY KEY AUTOINCREMENT,\n  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,\n  amount DECIMAL(10, 2) NOT NULL CHECK (amount > 0),\n  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n);",
            "explanation": "Defines relational table with primary key, foreign key cascade, and check constraints.",
            "expected_output": "/* Table orders created with constraints */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Over-indexing every single column in a database table.",
                "truth": "Drastically slows down INSERT, UPDATE, and DELETE operations because indexes must be updated on every write.",
                "correction": "Index only foreign keys and frequently queried filter columns."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Foreign Key",
              "B-Tree Index",
              "Constraints",
              "Referential Integrity",
              "ON DELETE CASCADE"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Enforce data integrity with foreign key constraints and optimize queries with B-Tree indexes."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d4_table_joins",
        "title": "Multi-Table Queries: INNER JOIN & LEFT JOIN Mechanics",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d4_relational_schema"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Relational queries combine data across tables using JOIN operations. INNER JOIN returns rows where matching keys exist in both tables.",
              "LEFT JOIN returns all rows from the left table, populating right-table columns with NULL when no match exists."
            ],
            "analogy": "INNER JOIN is like an invitation-only party: only people on the guest list can enter; LEFT JOIN is inviting everyone and marking VIP status for those with passes.",
            "key_principles": [
              "INNER JOIN: intersection of matching records.",
              "LEFT JOIN: preserves all left records, NULL for missing right records."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "INNER JOIN: intersection of matching records."
              },
              {
                "text": "LEFT JOIN: preserves all left records, NULL for missing right records."
              }
            ]
          },
          {
            "type": "example",
            "title": "Querying Across Tables with JOIN",
            "code": "SELECT u.name, o.id AS order_id, o.amount\nFROM users u\nINNER JOIN orders o ON u.id = o.user_id\nWHERE o.amount > 50;",
            "explanation": "Combines users and orders tables on foreign key matching.",
            "expected_output": "/* Returns combined user and order records */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using commas for implicit joins: SELECT * FROM users, orders.",
                "truth": "Can accidentally produce an accidental Cartesian product (users * orders rows).",
                "correction": "Always use explicit INNER JOIN ... ON syntax."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "INNER JOIN",
              "LEFT JOIN",
              "Cartesian Product",
              "ON Clause",
              "Table Aliasing"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Combine multi-table records cleanly using explicit INNER and LEFT JOIN operations."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 194,
    "week_id": 28,
    "day_number": 5,
    "title": "Backend Database Integration: Connecting API Routes to a SQL Database",
    "goal": "Master connecting backend application routes to relational databases: database connection drivers, connection pools, parameterized queries to prevent SQL Injection, and transaction management.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review SQL queries from Day 11 and backend routes from Day 10",
      "Understand SQL injection attacks"
    ],
    "recap_questions": [
      {
        "question": "How do parameterized queries protect against SQL Injection?",
        "answer": "They pass user inputs as raw parameters separated from the SQL command tree, preventing malicious input from altering query syntax."
      },
      {
        "question": "What is the purpose of a database connection pool?",
        "answer": "It maintains a pool of pre-opened database connections, avoiding the expensive overhead of TCP/TLS handshakes on every request."
      }
    ],
    "concepts": [
      {
        "id": "fs_v2_w2d5_db_drivers",
        "title": "Database Drivers, Connection Pools & Environment Secrets",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d4_table_joins"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Backend runtimes connect to SQL databases through client drivers (pg, sqlite3, mysql2) that manage wire protocols.",
              "Opening a database connection involves TCP and authentication overhead. Connection Pools maintain a pool of reusable connections to service concurrent requests efficiently."
            ],
            "analogy": "A connection pool is like a fleet of rental cars ready at the airport: passengers pick up a car immediately without waiting for factory manufacturing.",
            "key_principles": [
              "Store database credentials (DATABASE_URL) in environment variables (.env).",
              "Connection pools reuse connections and throttle database load."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Store database credentials (DATABASE_URL) in environment variables (.env)."
              },
              {
                "text": "Connection pools reuse connections and throttle database load."
              }
            ]
          },
          {
            "type": "example",
            "title": "Database Connection Pool Initialization Pattern",
            "code": "const { Pool } = require('pg');\nconst pool = new Pool({\n  connectionString: process.env.DATABASE_URL || 'postgresql://localhost:5432/app',\n  max: 20\n});\nconsole.log('Database pool initialized with max 20 connections');",
            "explanation": "Initializes database client pool using environment configuration.",
            "expected_output": "Database pool initialized with max 20 connections"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Opening a new database connection on every single incoming HTTP request without pooling.",
                "truth": "Exhausts database connection limits under moderate traffic, crashing the server.",
                "correction": "Always use a shared connection pool."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Connection Pool",
              "DATABASE_URL",
              "Database Driver",
              "Connection Limit",
              "Environment Secrets"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Connect backend APIs to databases using connection pools and environment variables."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d5_parameterized_queries",
        "title": "SQL Injection Prevention & Parameterized Queries",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d5_db_drivers"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "SQL Injection occurs when untrusted user inputs are concatenated directly into SQL command strings, allowing attackers to execute arbitrary database commands (' OR '1'='1).",
              "Parameterized queries (prepared statements) send SQL structure and parameters separately; the database treats user input strictly as literal values, completely neutralizing injection."
            ],
            "analogy": "A parameterized query is like a bank deposit tube: you can only send money slips through the slot, you cannot slip a bomb into the vault.",
            "key_principles": [
              "Never concatenate strings into SQL queries: `WHERE email = '${email}'` is vulnerable.",
              "Parameterized queries ($1, ?, :param) guarantee injection immunity."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Never concatenate strings into SQL queries: `WHERE email = '${email}'` is vulnerable."
              },
              {
                "text": "Parameterized queries ($1, ?, :param) guarantee injection immunity."
              }
            ]
          },
          {
            "type": "example",
            "title": "Parameterized Query Execution",
            "code": "async function getUserById(pool, userId) {\n  const query = 'SELECT id, name FROM users WHERE id = $1';\n  // const res = await pool.query(query, [userId]);\n  return { query, params: [userId] };\n}\nconsole.log(getUserById(null, 42));",
            "explanation": "Demonstrates parameterized SQL query binding input safely to $1 placeholder.",
            "expected_output": "{ query: 'SELECT id, name FROM users WHERE id = $1', params: [ 42 ] }"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Concatenating user input directly into SQL strings: `SELECT * FROM users WHERE user = '${input}'`.",
                "truth": "Critical security vulnerability allowing database wipeouts or credential theft.",
                "correction": "Always use parameterized queries with placeholder tokens."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "SQL Injection",
              "Parameterized Query",
              "Prepared Statement",
              "Placeholder",
              "Security Invariant"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Always use parameterized queries to guarantee immunity against SQL injection attacks."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d5_connection_pooling",
        "title": "Database Transactions (BEGIN, COMMIT, ROLLBACK) & Error Boundaries",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d5_parameterized_queries"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "A database Transaction bundles multiple SQL operations into an atomic unit satisfying ACID properties (Atomicity, Consistency, Isolation, Durability).",
              "Transactions start with BEGIN, finalize with COMMIT, and undo changes with ROLLBACK if any statement fails, preventing partial state corruption."
            ],
            "analogy": "A database transaction is like booking a vacation package: the flight and hotel are booked together; if the hotel is full, the flight reservation is automatically cancelled.",
            "key_principles": [
              "Atomicity: all statements succeed or none take effect.",
              "Wrap multi-table financial or inventory updates in transactions."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Atomicity: all statements succeed or none take effect."
              },
              {
                "text": "Wrap multi-table financial or inventory updates in transactions."
              }
            ]
          },
          {
            "type": "example",
            "title": "Transaction Execution Flow Pattern",
            "code": "async function transferFunds(client, fromId, toId, amount) {\n  try {\n    console.log('BEGIN TRANSACTION');\n    console.log(`UPDATE accounts SET balance = balance - ${amount} WHERE id = ${fromId}`);\n    console.log(`UPDATE accounts SET balance = balance + ${amount} WHERE id = ${toId}`);\n    console.log('COMMIT');\n  } catch (err) {\n    console.log('ROLLBACK');\n    throw err;\n  }\n}\ntransferFunds(null, 1, 2, 100);",
            "explanation": "Demonstrates atomic transaction workflow with rollback on failure.",
            "expected_output": "BEGIN TRANSACTION\nUPDATE accounts SET balance = balance - 100 WHERE id = 1\nUPDATE accounts SET balance = balance + 100 WHERE id = 2\nCOMMIT"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Failing to execute ROLLBACK when an error occurs during a transaction.",
                "truth": "Leaves the database connection locked in an uncommitted transaction state.",
                "correction": "Always issue ROLLBACK inside catch blocks."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Transaction",
              "ACID",
              "COMMIT",
              "ROLLBACK",
              "Atomicity"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Enforce multi-step data integrity using atomic database transactions with rollback guards."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 195,
    "week_id": 28,
    "day_number": 6,
    "title": "Full-Stack Integration: Connecting Frontend fetch() to Backend DB API + CORS",
    "goal": "Master end-to-end full-stack integration: Cross-Origin Resource Sharing (CORS) preflight OPTIONS requests, end-to-end data pipelines, JWT authorization headers, and environment deployment parity.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review frontend fetch() from Day 9 and backend database routes from Day 12",
      "Understand browser same-origin policy and cross-origin requests"
    ],
    "recap_questions": [
      {
        "question": "What is CORS in web browsers?",
        "answer": "Cross-Origin Resource Sharing is a browser security mechanism that uses HTTP headers to determine whether frontend scripts running on one origin can access resources from another origin."
      },
      {
        "question": "What is a CORS preflight request?",
        "answer": "An automatic HTTP OPTIONS request dispatched by the browser before complex requests (such as POST with JSON) to verify allowed methods and headers with the server."
      }
    ],
    "concepts": [
      {
        "id": "fs_v2_w2d6_cors_preflight",
        "title": "Same-Origin Policy & CORS Preflight (OPTIONS) Lifecycle",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d5_connection_pooling"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The Same-Origin Policy (SOP) restricts scripts on origin A (http://localhost:3000) from reading responses from origin B (http://localhost:8000).",
              "CORS relaxes this safely: the browser sends an OPTIONS preflight request; the server responds with Access-Control-Allow-Origin, Access-Control-Allow-Methods, and Access-Control-Allow-Headers."
            ],
            "analogy": "CORS preflight is like a diplomat sending an advance messenger to a foreign palace: the messenger asks 'Will you accept our official delegation?', and the palace replies with approval terms.",
            "key_principles": [
              "Origin = Protocol + Host + Port (any difference constitutes cross-origin).",
              "Preflight OPTIONS request verifies permissions before actual request."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Origin = Protocol + Host + Port (any difference constitutes cross-origin)."
              },
              {
                "text": "Preflight OPTIONS request verifies permissions before actual request."
              }
            ]
          },
          {
            "type": "example",
            "title": "CORS Headers Configuration Pattern",
            "code": "const corsHeaders = {\n  'Access-Control-Allow-Origin': 'http://localhost:3000',\n  'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',\n  'Access-Control-Allow-Headers': 'Content-Type, Authorization'\n};\nconsole.log('Configured CORS Origin:', corsHeaders['Access-Control-Allow-Origin']);",
            "explanation": "Shows standard server CORS configuration headers.",
            "expected_output": "Configured CORS Origin: http://localhost:3000"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using 'Access-Control-Allow-Origin: *' when credentials (cookies, auth headers) are included.",
                "truth": "Browsers reject wildcard CORS when credentials/cookies are transmitted.",
                "correction": "Specify the exact allowed client origin explicitly."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "CORS",
              "Same-Origin Policy",
              "OPTIONS Preflight",
              "Access-Control-Allow-Origin",
              "Origin"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Configure explicit CORS headers to allow authorized cross-origin client communication."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d6_fullstack_data_flow",
        "title": "End-to-End Full-Stack Data Flow & Error Translation",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d6_cors_preflight"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "An end-to-end full-stack data flow connects: UI interaction -> frontend fetch(POST) -> network request -> backend route -> middleware -> DB query -> DB result -> JSON serialization -> frontend DOM render.",
              "Errors must be translated gracefully at each boundary: database errors should never leak raw SQL to clients."
            ],
            "analogy": "Full-stack data flow is like an international postal delivery: local dispatch -> airport freight -> customs inspection -> local destination delivery -> recipient confirmation.",
            "key_principles": [
              "Sanitize database errors before returning to frontend.",
              "Keep API response contracts consistent across all endpoints."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Sanitize database errors before returning to frontend."
              },
              {
                "text": "Keep API response contracts consistent across all endpoints."
              }
            ]
          },
          {
            "type": "example",
            "title": "Full-Stack Data Flow Simulation",
            "code": "async function fullstackPipeline(userInput) {\n  // 1. Client sends request\n  const clientPayload = { name: userInput.trim() };\n  // 2. Server validates\n  if (!clientPayload.name) return { status: 400, error: 'Name required' };\n  // 3. Database inserts\n  const dbRecord = { id: 101, name: clientPayload.name };\n  // 4. Returns JSON to client\n  return { status: 201, data: dbRecord };\n}\nfullstackPipeline('FullStack Capstone').then(res => console.log('Pipeline Result:', res.data.name));",
            "explanation": "Simulates end-to-end data validation, database insertion, and client response.",
            "expected_output": "Pipeline Result: FullStack Capstone"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Leaking raw database error messages (e.g. relation 'users' does not exist) to frontend clients.",
                "truth": "Reveals internal schema details to potential attackers.",
                "correction": "Log internal errors on the server and return sanitized messages to clients."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Full-Stack",
              "Data Pipeline",
              "Error Translation",
              "Information Leakage",
              "API Contract"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Connect frontend and backend into an end-to-end pipeline with sanitized error boundaries."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d6_jwt_auth_headers",
        "title": "Authentication Protocols: JWT Tokens & Authorization Bearer Headers",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d6_fullstack_data_flow"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Stateless full-stack authentication utilizes JSON Web Tokens (JWT). Upon successful login, the server issues a cryptographically signed token.",
              "Clients include this token in the HTTP Authorization header ('Bearer <token>') on subsequent requests, allowing the backend to verify user identity statelessly."
            ],
            "analogy": "A JWT is like a stamped ski resort wristband: the resort stamps it once at the lodge (login); lift operators simply verify the holographic stamp without calling the main lodge.",
            "key_principles": [
              "JWT consists of Header, Payload, and Signature (encoded in Base64URL).",
              "Clients transmit tokens via 'Authorization: Bearer <token>' header."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "JWT consists of Header, Payload, and Signature (encoded in Base64URL)."
              },
              {
                "text": "Clients transmit tokens via 'Authorization: Bearer <token>' header."
              }
            ]
          },
          {
            "type": "example",
            "title": "Bearer Token Header Formatting",
            "code": "const token = 'eyJhbGciOi...';\nconst headers = {\n  'Authorization': `Bearer ${token}`,\n  'Content-Type': 'application/json'\n};\nconsole.log('Auth header:', headers['Authorization'].substring(0, 15) + '...');",
            "explanation": "Demonstrates attaching Bearer token to request headers.",
            "expected_output": "Auth header: Bearer eyJhbGci..."
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Storing sensitive access tokens in client cookies without httpOnly flag.",
                "truth": "Exposes tokens to theft via Cross-Site Scripting (XSS).",
                "correction": "Use secure, httpOnly, sameSite cookies for web session tokens."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "JWT",
              "Bearer Token",
              "Authorization Header",
              "Stateless Auth",
              "httpOnly"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Authenticate API requests statelessly using signed JWTs in Authorization headers."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 196,
    "week_id": 28,
    "day_number": 7,
    "title": "Week 2 Assessment & Project: End-to-End Full-Stack CRUD Application",
    "goal": "Build an end-to-end Full-Stack CRUD Application connecting a responsive frontend UI (DOM, CSS Grid/Flexbox) to a backend REST API with persistent relational database storage and complete error handling.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review all 14 days of Full Stack curriculum: HTML5, CSS layout, JavaScript, DOM, Events, Async, Fetch, Backend routing, SQL, and Full-Stack Integration"
    ],
    "recap_questions": [
      {
        "question": "What constitutes a complete Full-Stack CRUD application?",
        "answer": "An application where frontend user interactions trigger Create, Read, Update, and Delete API requests that persist in a backend database and dynamically update the UI."
      },
      {
        "question": "How should database connection strings be managed across staging and production?",
        "answer": "Via environment variables (DATABASE_URL) loaded at runtime without committing credentials to source control."
      }
    ],
    "concepts": [
      {
        "id": "fs_v2_w2d7_crud_fullstack_model",
        "title": "Full-Stack CRUD Application Architecture",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d6_jwt_auth_headers"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The Capstone Full-Stack CRUD application unites the complete 14-day progression: an intuitive responsive frontend UI dispatches HTTP REST requests to a modular backend server connected to a persistent SQL database.",
              "The architecture enforces clean separation of concerns: UI components, API routers, service layers, and database models."
            ],
            "analogy": "A full-stack application is like a modern smart restaurant: the customer orders on an iPad (Frontend), orders transmit over wireless networks (API), the kitchen prepares food (Backend), and inventory is logged in the ledger (Database).",
            "key_principles": [
              "Frontend manages UI state, form validation, and reactive rendering.",
              "Backend handles routing, authentication, and transactional database persistence."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Frontend manages UI state, form validation, and reactive rendering."
              },
              {
                "text": "Backend handles routing, authentication, and transactional database persistence."
              }
            ]
          },
          {
            "type": "example",
            "title": "Full-Stack Architecture Plan",
            "code": "const routes = [\n  { method: 'GET', path: '/api/items', handler: 'listItems' },\n  { method: 'POST', path: '/api/items', handler: 'createItem' },\n  { method: 'PUT', path: '/api/items/:id', handler: 'updateItem' },\n  { method: 'DELETE', path: '/api/items/:id', handler: 'deleteItem' }\n];\nconsole.log(`Configured ${routes.length} CRUD routes`);",
            "explanation": "Defines the standard RESTful route map for full CRUD support.",
            "expected_output": "Configured 4 CRUD routes"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Writing all database queries directly inside route handlers without service separation.",
                "truth": "Creates spaghetti code that is difficult to test or maintain.",
                "correction": "Separate routing controllers from database service models."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Full-Stack CRUD",
              "Architecture",
              "Separation of Concerns",
              "REST API",
              "Capstone"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Architect full-stack applications with clean separation between UI, API, and database layers."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d7_api_integration",
        "title": "Frontend Fetch Integration with Optimistic UI Updates",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d7_crud_fullstack_model"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Optimistic UI updates immediately update the frontend display before the backend network request finishes, delivering instantaneous user responsiveness.",
              "If the backend returns an error or fails, the frontend rolls back the optimistic update and displays an error banner."
            ],
            "analogy": "Optimistic UI is like a messaging app showing your sent message immediately with a tiny clock icon while the message transmits in the background.",
            "key_principles": [
              "Optimistic updates provide near-zero perceived latency for users.",
              "Always implement rollback guards if the server request fails."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Optimistic updates provide near-zero perceived latency for users."
              },
              {
                "text": "Always implement rollback guards if the server request fails."
              }
            ]
          },
          {
            "type": "example",
            "title": "Optimistic UI Update with Rollback Pattern",
            "code": "let localTasks = [{ id: 1, text: 'Clean Code' }];\nasync function optimisticDelete(id) {\n  const backup = [...localTasks];\n  // Optimistic removal from UI\n  localTasks = localTasks.filter(t => t.id !== id);\n  console.log('Optimistic count:', localTasks.length);\n  try {\n    // await apiDelete(id);\n    console.log('Server confirmed deletion');\n  } catch (err) {\n    localTasks = backup; // Rollback\n    console.log('Rolled back count:', localTasks.length);\n  }\n}\noptimisticDelete(1);",
            "explanation": "Demonstrates instant local state removal with rollback on failure.",
            "expected_output": "Optimistic count: 0\nServer confirmed deletion"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Optimistically updating UI without keeping a backup state for rollback.",
                "truth": "Leaves the UI out of sync with the database if the network request fails.",
                "correction": "Always retain a state snapshot to restore on error."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Optimistic UI",
              "Rollback",
              "Perceived Latency",
              "State Snapshot",
              "User Experience"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Implement optimistic UI updates with automatic rollback on network failure."
            ]
          }
        ]
      },
      {
        "id": "fs_v2_w2d7_capstone_deployment",
        "title": "Production Readiness: Environment Variables, Security & Production Build",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "fs_v2_w2d7_api_integration"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Preparing an application for production involves configuring environment variables, running production asset bundling (minification, tree-shaking), and enabling security headers (Helmet, CORS policies).",
              "Health check probes (/healthz) provide monitoring endpoints for uptime verification."
            ],
            "analogy": "Production readiness is like safety certification for a passenger airliner: before carrying passengers, engines are inspected, checklists verified, and emergency systems tested.",
            "key_principles": [
              "Never commit .env files to git repositories.",
              "Bundle and minify frontend assets for fast loading."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Never commit .env files to git repositories."
              },
              {
                "text": "Bundle and minify frontend assets for fast loading."
              }
            ]
          },
          {
            "type": "example",
            "title": "Health Check Probe Endpoint",
            "code": "function healthCheck() {\n  return {\n    status: 'healthy',\n    timestamp: new Date().toISOString(),\n    uptime: process.uptime ? process.uptime() : 120\n  };\n}\nconsole.log('Health check:', healthCheck().status);",
            "explanation": "Implements standard health probe endpoint for deployment monitoring.",
            "expected_output": "Health check: healthy"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Deploying development builds with source maps and debug logs enabled in production.",
                "truth": "Slows performance and leaks internal architecture details to public inspection.",
                "correction": "Always deploy optimized production builds with minified assets."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Production Readiness",
              "Environment Variables",
              "Health Check",
              "Asset Bundling",
              "Capstone"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Synthesize full-stack skills into a production-ready, secure, and monitored web application."
            ]
          }
        ]
      }
    ]
  }
]
