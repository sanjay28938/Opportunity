"""Phase 2A Curriculum Definitions for Domain 4: Data Analyst (14 Days).
Preserves Day 1 concept IDs and introduces authored Days 2-14 concepts (da_v2_...).
Explicitly covers Power BI on Day 13 and descriptive/diagnostic churn on Day 14.
"""
true = True
false = False
null = None


DATA_ANALYST_DAYS_DATA = [
  {
    "id": 365,
    "week_id": 53,
    "day_number": 1,
    "title": "Foundations of Analytics: Business Metrics, KPIs & The Analytics Lifecycle",
    "goal": "Master the 6-stage data analytics lifecycle (Ask, Prepare, Process, Analyze, Share, Act), differentiate business metrics from operational KPIs, and translate business questions into measurable analytical objectives.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review business metrics in enterprise software (CAC, LTV, Churn)",
      "Understand the role of the Data Analyst in data-driven decision making"
    ],
    "recap_questions": [
      {
        "question": "What are the 6 stages of the Google Data Analytics lifecycle?",
        "answer": "Ask, Prepare, Process, Analyze, Share, Act."
      },
      {
        "question": "What is the difference between a vanity metric and an actionable KPI?",
        "answer": "Vanity metrics (e.g. page views) look impressive but do not drive decisions; actionable KPIs (e.g. Customer Acquisition Cost, Churn Rate) directly inform strategic business actions."
      }
    ],
    "concepts": [
      {
        "id": "d4_w1d1_c1",
        "title": "What is Data Analysis & The 6-Stage Analytics Lifecycle",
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
              "Data analysis is the systematic process of inspecting, cleansing, transforming, and modeling data to discover actionable insights and support strategic decision-making.",
              "The industry-standard 6-stage lifecycle (Ask, Prepare, Process, Analyze, Share, Act) guides analysts from vague business dilemmas to measurable, data-driven outcomes."
            ],
            "analogy": "The analytics lifecycle is like a medical diagnosis: Ask symptoms, Prepare patient history, Process lab tests, Analyze bloodwork, Share findings with patient, and Act on treatment.",
            "key_principles": [
              "Data analysis translates raw data into executive decisions.",
              "The 6 stages: Ask, Prepare, Process, Analyze, Share, Act."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Data analysis translates raw data into executive decisions."
              },
              {
                "text": "The 6 stages: Ask, Prepare, Process, Analyze, Share, Act."
              }
            ]
          },
          {
            "type": "example",
            "title": "Analyzing Monthly Revenue Growth",
            "code": "monthly_revenue = [12000, 14500, 16200, 19000]\ngrowth_rates = [(monthly_revenue[i] - monthly_revenue[i-1]) / monthly_revenue[i-1] * 100 for i in range(1, len(monthly_revenue))]\nprint(f'Average MoM Growth: {sum(growth_rates)/len(growth_rates):.1f}%')",
            "explanation": "Calculates Month-over-Month (MoM) revenue growth rate across four quarters.",
            "expected_output": "Average MoM Growth: 16.6%"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Jumping straight to creating charts before clarifying the business question (Ask).",
                "truth": "Produces beautiful dashboards that answer the wrong question and waste organizational time.",
                "correction": "Always define clear SMART business objectives during the Ask stage."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Analytics Lifecycle",
              "Ask",
              "Prepare",
              "Process",
              "MoM Growth"
            ]
          },
          {
            "type": "summary",
            "items": [
              "The 6-stage lifecycle provides a structured framework for data-driven problem solving."
            ]
          }
        ]
      },
      {
        "id": "d4_w1d1_c2",
        "title": "Data Analyst vs Data Engineer vs Data Scientist",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d4_w1d1_c1"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The data ecosystem comprises three distinct roles: Data Engineers build pipelines and data infrastructure (ETL, warehouses); Data Analysts query data to evaluate historical trends and business KPIs; Data Scientists develop predictive machine learning models.",
              "Understanding these boundaries ensures analysts focus on descriptive and diagnostic business clarity without overstepping into predictive modeling."
            ],
            "analogy": "Think of a restaurant: Data Engineers are suppliers delivering fresh ingredients to clean pantry shelves; Data Analysts are line cooks assembling nutritious meals from recipes; Data Scientists are food scientists formulating novel synthetic ingredients.",
            "key_principles": [
              "Data Engineer: builds pipelines and warehouses.",
              "Data Analyst: diagnoses business performance and builds dashboards."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Data Engineer: builds pipelines and warehouses."
              },
              {
                "text": "Data Analyst: diagnoses business performance and builds dashboards."
              },
              {
                "text": "Data Scientist: trains predictive statistical and ML models."
              }
            ]
          },
          {
            "type": "example",
            "title": "Descriptive vs Predictive Analytics Simulation",
            "code": "def analyze_sales(historical_sales):\n    # Descriptive analytics (Analyst role)\n    avg_sales = sum(historical_sales) / len(historical_sales)\n    return f'Historical Average Sales: ${avg_sales:,.2f}'\nprint(analyze_sales([2500, 3100, 2800, 3400]))",
            "explanation": "Demonstrates the core analytical responsibility of computing descriptive metrics.",
            "expected_output": "Historical Average Sales: $2,950.00"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Confusing Data Analysis with training Machine Learning models.",
                "truth": "Data Analysts solve business problems using descriptive/diagnostic tools (SQL, Excel, BI), not black-box ML.",
                "correction": "Focus on actionable diagnostic insights and business storytelling."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Data Analyst",
              "Data Engineer",
              "Data Scientist",
              "Descriptive Analytics",
              "ETL"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Data Analysts specialize in extracting actionable business insights from historical data."
            ]
          }
        ]
      },
      {
        "id": "d4_w1d1_c3",
        "title": "Data Analyst vs Business Analyst",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d4_w1d1_c2"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "While both roles drive business impact, Data Analysts work deeper with technical tools (SQL, Python, statistical formulas, raw database schemas) to extract quantitative facts.",
              "Business Analysts focus heavily on organizational processes, stakeholder workflows, requirement gathering, and financial modeling."
            ],
            "analogy": "A Data Analyst is like an ultrasound imaging technician providing clear factual diagnostic scans; a Business Analyst is the hospital operations director optimizing patient admission workflows.",
            "key_principles": [
              "Data Analyst: technical data manipulation, SQL, Python, metrics.",
              "Business Analyst: functional requirements, stakeholder processes, workflows."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Data Analyst: technical data manipulation, SQL, Python, metrics."
              },
              {
                "text": "Business Analyst: functional requirements, stakeholder processes, workflows."
              }
            ]
          },
          {
            "type": "example",
            "title": "Translating Business Goals to SQL Metric Specifications",
            "code": "def metric_contract():\n    return {\n        'business_goal': 'Reduce churn among annual subscribers',\n        'analytical_metric': 'Churn Rate = Cancelled Users / Total Active Users',\n        'sql_table': 'subscriptions'\n    }\nprint(metric_contract()['analytical_metric'])",
            "explanation": "Bridges business goals to precise quantitative formulas.",
            "expected_output": "Churn Rate = Cancelled Users / Total Active Users"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Believing Business Analysts and Data Analysts do identical work.",
                "truth": "Business Analysts work primarily on requirements; Data Analysts engineer queries and statistical audits.",
                "correction": "Coordinate both roles to align business strategy with empirical data."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Business Analyst",
              "Quantitative Analysis",
              "Requirements Gathering",
              "Metric Contract",
              "Domain Context"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Data Analysts provide empirical technical depth to support business strategic decisions."
            ]
          }
        ]
      },
      {
        "id": "d4_w1d1_c4",
        "title": "Business Value of Analytics & Key Financial Metrics (CAC, LTV, Churn)",
        "order_index": 4,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d4_w1d1_c3"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Analytics creates business value by reducing customer acquisition cost (CAC), maximizing customer lifetime value (LTV), and detecting churn risks early.",
              "The LTV/CAC ratio is a golden metric in enterprise SaaS: an LTV/CAC ratio >= 3.0 indicates a healthy, scalable business model."
            ],
            "analogy": "CAC and LTV are like purchasing seeds for a farm: CAC is what you pay for the seed bag; LTV is the total harvest yield over seasons. If the seed costs more than the crop, the farm fails.",
            "key_principles": [
              "CAC = Total Sales & Marketing Spend / New Customers Acquired.",
              "LTV = Average Revenue Per User * Gross Margin * Customer Lifespan."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "CAC = Total Sales & Marketing Spend / New Customers Acquired."
              },
              {
                "text": "LTV = Average Revenue Per User * Gross Margin * Customer Lifespan."
              },
              {
                "text": "LTV/CAC ratio >= 3x is standard SaaS benchmark."
              }
            ]
          },
          {
            "type": "example",
            "title": "Calculating LTV to CAC Ratio",
            "code": "cac = 250.0\narpu_annual = 1200.0\nchurn_rate = 0.20 # 20% annual churn -> 5 year lifespan\nlifetime_years = 1 / churn_rate\nltv = arpu_annual * lifetime_years\nratio = ltv / cac\nprint(f'LTV: ${ltv:,.2f} | CAC: ${cac:,.2f} | LTV/CAC Ratio: {ratio:.1f}x')",
            "explanation": "Calculates customer lifetime value and evaluates the SaaS unit economics ratio.",
            "expected_output": "LTV: $6,000.00 | CAC: $250.00 | LTV/CAC Ratio: 24.0x"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Calculating CAC without including sales team salaries and overhead.",
                "truth": "Understates acquisition costs and yields misleadingly optimistic profitability forecasts.",
                "correction": "Always include all acquisition expenditures (ad spend + sales payroll) in CAC."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "CAC",
              "LTV",
              "Churn Rate",
              "SaaS Metrics",
              "Unit Economics"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Evaluate unit economics using standard formulas: CAC, LTV, and LTV/CAC ratios."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 366,
    "week_id": 53,
    "day_number": 2,
    "title": "Advanced Spreadsheet Modeling: Dynamic Formulas & Logic (IF, AND, OR)",
    "goal": "Master advanced spreadsheet mechanics: relative vs absolute cell referencing ($A$1), logical branching (IF, AND, OR, IFS), error containment with IFERROR, and financial scenario modeling.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Open Excel or Google Sheets",
      "Understand the difference between relative and absolute cell references"
    ],
    "recap_questions": [
      {
        "question": "What is the difference between $A1, A$1, and $A$1 in spreadsheets?",
        "answer": "$A1 locks the column; A$1 locks the row; $A$1 locks both column and row during autofill."
      },
      {
        "question": "How does IFERROR protect dashboard models?",
        "answer": "It intercepts #DIV/0!, #N/A, or #VALUE! errors and substitutes a clean fallback (such as 0 or 'N/A')."
      }
    ],
    "concepts": [
      {
        "id": "da_v2_w1d2_cell_referencing",
        "title": "Cell Referencing: Relative, Absolute ($A$1) & Mixed References",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "d4_w1d1_c4"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Spreadsheet formulas reference cells relatively (A1) or absolutely ($A$1). When copying formulas across rows or columns, relative references shift while absolute references remain locked.",
              "Mixed referencing ($A1 or A$1) locks only the column or row, enabling dynamic 2-dimensional modeling tables (e.g. sensitivity matrices)."
            ],
            "analogy": "Absolute referencing ($A$1) is like anchoring a boat to a dock pin: no matter how much the tide moves (copying formulas), the boat stays locked to that pin.",
            "key_principles": [
              "A1: shifts both row and column.",
              "$A$1: locks both row and column."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "A1: shifts both row and column."
              },
              {
                "text": "$A$1: locks both row and column."
              },
              {
                "text": "$A1 locks column A; A$1 locks row 1."
              }
            ]
          },
          {
            "type": "example",
            "title": "Spreadsheet Reference Simulation",
            "code": "base_price = 100\ntax_rate = 0.08 # Locked cell $B$1\nquantities = [1, 2, 5]\ntotals = [qty * base_price * (1 + tax_rate) for qty in quantities]\nprint(f'Totals using locked tax rate: {totals}')",
            "explanation": "Simulates locking tax rate reference while multiplying by variable quantities.",
            "expected_output": "Totals using locked tax rate: [108.0, 216.0, 540.0]"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Forgetting to lock reference cells ($) when autofilling formulas down a column.",
                "truth": "Causes the referenced tax or discount cell to drift down to empty cells, yielding zeros.",
                "correction": "Press F4 in Excel to toggle absolute reference dollar signs."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Relative Reference",
              "Absolute Reference",
              "Mixed Reference",
              "F4 Shortcut",
              "Autofill"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Lock reference cells using $ to prevent reference drift when dragging formulas."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w1d2_logical_functions",
        "title": "Logical Decision Modeling: IF, AND, OR & Nested Conditions",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d2_cell_referencing"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Spreadsheets execute conditional logic using IF(logical_test, value_if_true, value_if_false). Compound conditions combine AND() and OR().",
              "Modern spreadsheets provide IFS() to evaluate sequential criteria without deeply nested IF statements, keeping financial models readable and auditable."
            ],
            "analogy": "An IF statement is like a customs officer: if nationality matches, proceed to domestic exit; otherwise, proceed to passport control.",
            "key_principles": [
              "IF(test, true_val, false_val) evaluates conditions.",
              "AND(c1, c2) requires all true; OR(c1, c2) requires at least one true."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "IF(test, true_val, false_val) evaluates conditions."
              },
              {
                "text": "AND(c1, c2) requires all true; OR(c1, c2) requires at least one true."
              }
            ]
          },
          {
            "type": "example",
            "title": "Spreadsheet Logic Simulation",
            "code": "def evaluate_discount(tenure_years, total_spend):\n    if tenure_years >= 2 and total_spend >= 1000:\n        return 'VIP 15%'\n    elif tenure_years >= 1 or total_spend >= 500:\n        return 'Loyal 10%'\n    return 'Standard 0%'\nprint(evaluate_discount(3, 1200))",
            "explanation": "Evaluates multi-condition business logic matching spreadsheet IFS function.",
            "expected_output": "VIP 15%"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Writing deeply nested IF statements (more than 4 levels) in a single cell.",
                "truth": "Creates brittle, unreadable formulas that are impossible to audit or debug.",
                "correction": "Use IFS() or dedicated lookup tables (XLOOKUP)."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "IF",
              "AND",
              "OR",
              "IFS",
              "Logical Modeling"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Structure conditional business rules using IF, AND, OR, and IFS formulas."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w1d2_nested_logic",
        "title": "Defensive Spreadsheet Engineering: IFERROR & Error Containment",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d2_logical_functions"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Formula errors (#DIV/0!, #N/A, #VALUE!) look unprofessional and break downstream aggregation formulas (e.g. SUM or AVERAGE on a range containing #N/A fails).",
              "IFERROR(value, value_if_error) intercepts errors cleanly, returning default sentinels (0, 'Not Found') to maintain dashboard integrity."
            ],
            "analogy": "IFERROR is like a shock absorber on a vehicle: when hitting a pothole (division by zero), the spring cushions the impact so the car continues smoothly.",
            "key_principles": [
              "Wrap division operations in IFERROR: =IFERROR(Revenue / Users, 0).",
              "Prevents error propagation across financial models."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Wrap division operations in IFERROR: =IFERROR(Revenue / Users, 0)."
              },
              {
                "text": "Prevents error propagation across financial models."
              }
            ]
          },
          {
            "type": "example",
            "title": "IFERROR Protection Simulation",
            "code": "def safe_divide(numerator, denominator):\n    try:\n        return numerator / denominator\n    except ZeroDivisionError:\n        return 0.0\nprint(f'Safe division with 0 denominator: {safe_divide(500, 0)}')",
            "explanation": "Demonstrates graceful error substitution preventing application crashes.",
            "expected_output": "Safe division with 0 denominator: 0.0"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Leaving raw #DIV/0! errors visible on client-facing dashboard cards.",
                "truth": "Degrades executive trust and breaks downstream pivot tables.",
                "correction": "Wrap division and lookup formulas in IFERROR."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "IFERROR",
              "#DIV/0!",
              "#N/A",
              "Error Containment",
              "Dashboard Hygiene"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Wrap sensitive calculation formulas in IFERROR to maintain presentation integrity."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 367,
    "week_id": 53,
    "day_number": 3,
    "title": "Advanced Lookups & Cleaning: XLOOKUP, INDEX/MATCH & Text Manipulation",
    "goal": "Master modern data lookups with XLOOKUP (and classic INDEX/MATCH), text manipulation functions (TRIM, UPPER, LOWER, TEXTSPLIT), and data reconciliation techniques.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review VLOOKUP limitations (left lookup restriction, brittle column index numbers)",
      "Open sample messy customer spreadsheet"
    ],
    "recap_questions": [
      {
        "question": "Why has XLOOKUP replaced VLOOKUP in modern spreadsheets?",
        "answer": "XLOOKUP can look left and right, defaults to exact match, does not break when columns are inserted, and handles missing values natively."
      },
      {
        "question": "What is the purpose of the TRIM function in data cleaning?",
        "answer": "To remove leading, trailing, and repeated whitespace characters from text strings."
      }
    ],
    "concepts": [
      {
        "id": "da_v2_w1d3_xlookup_index_match",
        "title": "Modern Lookup Mechanics: XLOOKUP vs INDEX/MATCH",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d2_nested_logic"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Legacy VLOOKUP suffered from major flaws: it could not look to the left of the key column, required hardcoded column numbers that broke on schema changes, and defaulted to approximate match.",
              "XLOOKUP(lookup_value, lookup_array, return_array, [if_not_found]) resolves lookups in any direction, defaults to exact match, and provides native error handling."
            ],
            "analogy": "XLOOKUP is like a modern computerized library catalogue: type the book ISBN, and the system points directly to the shelf location regardless of whether the title is printed to the left or right.",
            "key_principles": [
              "XLOOKUP looks left or right seamlessly.",
              "Defaults to exact match (no FALSE parameter needed)."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "XLOOKUP looks left or right seamlessly."
              },
              {
                "text": "Defaults to exact match (no FALSE parameter needed)."
              },
              {
                "text": "INDEX/MATCH remains the universal standard for legacy Excel compatibility."
              }
            ]
          },
          {
            "type": "example",
            "title": "XLOOKUP Simulation",
            "code": "customers = {'C101': 'Alice Corp', 'C102': 'Beta LLC'}\ndef xlookup(key, mapping, default='Not Found'):\n    return mapping.get(key, default)\nprint(f'Found customer: {xlookup(\"C101\", customers)}')\nprint(f'Missing customer: {xlookup(\"C999\", customers)}')",
            "explanation": "Demonstrates exact key lookup with built-in fallback for missing values.",
            "expected_output": "Found customer: Alice Corp\nMissing customer: Not Found"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using VLOOKUP with hardcoded column index numbers like 4.",
                "truth": "Inserting a new column shifts data and returns wrong values silently.",
                "correction": "Use XLOOKUP or INDEX/MATCH which reference columns dynamically."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "XLOOKUP",
              "INDEX/MATCH",
              "VLOOKUP",
              "Exact Match",
              "Data Lookup"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Use XLOOKUP for robust, direction-independent data lookups with built-in missing value handling."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w1d3_text_cleaning",
        "title": "Text Cleansing Functions: TRIM, CLEAN, UPPER, PROPER & CONCAT",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d3_xlookup_index_match"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Real-world data imported from web forms or ERPs is frequently corrupted with leading/trailing spaces, inconsistent capitalization, and non-printable characters.",
              "Spreadsheets provide specialized text functions: TRIM() strips extra spaces, UPPER()/LOWER()/PROPER() standardize casing, and CONCAT()/TEXTJOIN() combine fields."
            ],
            "analogy": "Text cleansing is like running clothes through a laundry cycle: raw dirty data enters, wrinkles and lint (spaces and bad casing) are removed, leaving crisp, uniform garments.",
            "key_principles": [
              "TRIM removes invisible leading and trailing whitespace.",
              "PROPER converts text to Title Case (e.g., 'john doe' -> 'John Doe')."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "TRIM removes invisible leading and trailing whitespace."
              },
              {
                "text": "PROPER converts text to Title Case (e.g., 'john doe' -> 'John Doe')."
              },
              {
                "text": "TEXTJOIN combines ranges with a custom delimiter."
              }
            ]
          },
          {
            "type": "example",
            "title": "Text Cleaning Pipeline Simulation",
            "code": "raw_name = '  jOHn dOE  '\ncleaned = raw_name.strip().title()\nprint(f'Cleaned Name: \"{cleaned}\"')",
            "explanation": "Simulates TRIM and PROPER text cleansing functions.",
            "expected_output": "Cleaned Name: \"John Doe\""
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Failing to TRIM strings before performing lookups.",
                "truth": "Lookup fails with #N/A because 'Alice' does not match 'Alice ' with a trailing space.",
                "correction": "Always apply TRIM to lookup keys and target columns."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "TRIM",
              "CLEAN",
              "PROPER",
              "TEXTJOIN",
              "Data Cleansing"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Cleanse text fields with TRIM and casing functions to eliminate lookup mismatches."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w1d3_data_reconciliation",
        "title": "Data Reconciliation & Multi-Source Cross-Auditing",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d3_text_cleaning"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Data analysts frequently audit figures from two disparate systems (e.g. CRM revenue vs Stripe bank deposits).",
              "Reconciliation models align transaction IDs using XLOOKUP, compute variance (Delta = System A - System B), and flag discrepancies using conditional formatting or IF alerts."
            ],
            "analogy": "Data reconciliation is like balancing a checkbook: you compare your personal receipt totals against the official bank statement to find missing checks.",
            "key_principles": [
              "Reconciliation identifies systemic discrepancies across platforms.",
              "Variance = Source_A - Source_B (zero variance confirms balance)."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Reconciliation identifies systemic discrepancies across platforms."
              },
              {
                "text": "Variance = Source_A - Source_B (zero variance confirms balance)."
              }
            ]
          },
          {
            "type": "example",
            "title": "Financial Reconciliation Model",
            "code": "crm_sales = {'TX1': 100.0, 'TX2': 250.0, 'TX3': 400.0}\nbank_deposits = {'TX1': 100.0, 'TX2': 250.0, 'TX3': 380.0} # $20 fee\nfor tx_id, amount in crm_sales.items():\n    diff = amount - bank_deposits.get(tx_id, 0)\n    if diff != 0:\n        print(f'Variance on {tx_id}: Delta = ${diff:.2f}')",
            "explanation": "Identifies variance discrepancies across two financial systems.",
            "expected_output": "Variance on TX3: Delta = $20.00"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Assuming matching total sums proves individual records match.",
                "truth": "One order overpaid by $100 and another underpaid by $100 yields net zero difference while hiding two errors.",
                "correction": "Reconcile at the individual transaction ID level, not just overall sums."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Data Reconciliation",
              "Variance Analysis",
              "Delta",
              "Audit Trail",
              "Discrepancy Detection"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Audit financial data across systems at the granular record level to detect hidden variances."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 368,
    "week_id": 53,
    "day_number": 4,
    "title": "Relational Databases for Analysts: Tables, Primary Keys & SQL Query Basics",
    "goal": "Master relational database architecture for analytics: tables, data types, primary and foreign keys, NULL value semantics, and writing foundational SQL queries (SELECT, FROM, WHERE, ORDER BY, LIMIT).",
    "estimated_minutes": 150,
    "prepare_items": [
      "Open SQL database query tool (DBeaver, pgAdmin, SQLite CLI)",
      "Understand why enterprise data lives in SQL databases rather than spreadsheets"
    ],
    "recap_questions": [
      {
        "question": "What is the difference between NULL and empty string '' in SQL?",
        "answer": "NULL represents the absence of a value (unknown/missing); an empty string is a known string value of zero length."
      },
      {
        "question": "In what order are SQL clauses logically executed by the database engine?",
        "answer": "FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY -> LIMIT."
      }
    ],
    "concepts": [
      {
        "id": "da_v2_w1d4_tables_keys",
        "title": "Relational Architecture: Tables, Primary Keys & Foreign Keys",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d3_data_reconciliation"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Relational databases store business data in tables composed of rows (records) and columns (attributes). Every table has a Primary Key guaranteeing row uniqueness.",
              "Foreign Keys establish relationships across tables (e.g. orders.customer_id -> customers.id), maintaining referential integrity across the enterprise."
            ],
            "analogy": "A relational database is like a national ID registry: every citizen has a unique Social Security Number (Primary Key); tax and vehicle registrations reference that SSN (Foreign Key).",
            "key_principles": [
              "Primary Key: unique, non-null identifier.",
              "Foreign Key: links a record to another table's primary key."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Primary Key: unique, non-null identifier."
              },
              {
                "text": "Foreign Key: links a record to another table's primary key."
              }
            ]
          },
          {
            "type": "example",
            "title": "Relational Schema Inspection",
            "code": "-- Sample Customer Schema\n-- customers(customer_id PK, name, country, signup_date)\n-- orders(order_id PK, customer_id FK, amount, order_date)\nSELECT 'Schema verified' AS status;",
            "explanation": "Illustrates relational linkage between customers and orders tables.",
            "expected_output": "status: Schema verified"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Storing repeating multi-item data in a single comma-separated column.",
                "truth": "Violates First Normal Form (1NF) and prevents indexing or aggregation.",
                "correction": "Break repeating items into a child table with foreign key linkage."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Relational Database",
              "Primary Key",
              "Foreign Key",
              "Referential Integrity",
              "1NF"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Relational databases organize enterprise data into linked tables with key constraints."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w1d4_sql_select_filter",
        "title": "Foundational SQL: SELECT, FROM, WHERE, ORDER BY & LIMIT",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d4_tables_keys"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The core analytical SQL query extracts and filters data: SELECT chooses columns, FROM designates source tables, WHERE filters rows, ORDER BY sorts results, and LIMIT bounds output size.",
              "WHERE clauses support relational comparisons (=, !=, <, >), range checks (BETWEEN), list membership (IN), and pattern matching (LIKE)."
            ],
            "analogy": "A SQL query is like ordering tailored goods from a warehouse catalog: choose specific items (SELECT), name the warehouse (FROM), specify requirements (WHERE), sort by price (ORDER BY), and take top 10 (LIMIT).",
            "key_principles": [
              "SELECT specific columns rather than SELECT * in production.",
              "ORDER BY defaults to ASC (ascending); specify DESC for descending."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "SELECT specific columns rather than SELECT * in production."
              },
              {
                "text": "ORDER BY defaults to ASC (ascending); specify DESC for descending."
              }
            ]
          },
          {
            "type": "example",
            "title": "Foundational SQL Query Example",
            "code": "SELECT customer_id, name, total_orders\nFROM customers\nWHERE country = 'USA' AND total_orders >= 5\nORDER BY total_orders DESC\nLIMIT 5;",
            "explanation": "Retrieves the top 5 high-order customers in the USA.",
            "expected_output": "/* Returns top 5 rows sorted by total_orders */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using SELECT * on large production tables.",
                "truth": "Forces the database to read all columns from disk and saturate network bandwidth.",
                "correction": "Always specify only the required columns explicitly."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "SELECT",
              "WHERE",
              "ORDER BY",
              "LIMIT",
              "Column Projection"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Filter and project database records using declarative SQL clauses."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w1d4_data_types_nulls",
        "title": "SQL Data Types & Three-Valued Logic (NULL Semantics)",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d4_sql_select_filter"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "SQL databases enforce strict column data types: INTEGER, NUMERIC/DECIMAL, VARCHAR, DATE, and TIMESTAMP.",
              "SQL operates on Three-Valued Logic (TRUE, FALSE, UNKNOWN). A comparison with NULL (e.g. x = NULL) evaluates to UNKNOWN, not TRUE or FALSE. Analysts must use 'IS NULL' or 'IS NOT NULL'."
            ],
            "analogy": "NULL is like an unopened sealed mystery box: you cannot say the box contents equal 5, nor can you say they don't equal 5; the answer is UNKNOWN.",
            "key_principles": [
              "NULL represents missing or unknown data.",
              "Never compare with '= NULL'; always use 'IS NULL' or 'IS NOT NULL'."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "NULL represents missing or unknown data."
              },
              {
                "text": "Never compare with '= NULL'; always use 'IS NULL' or 'IS NOT NULL'."
              },
              {
                "text": "COALESCE(col, fallback) replaces NULLs with default values."
              }
            ]
          },
          {
            "type": "example",
            "title": "Handling NULL Values with COALESCE",
            "code": "SELECT customer_id, COALESCE(phone, 'No Phone Provided') AS contact_phone\nFROM customers\nWHERE phone IS NULL;",
            "explanation": "Replaces missing phone values cleanly using the COALESCE function.",
            "expected_output": "/* Returns records with fallback phone string */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Writing 'WHERE discount = NULL'.",
                "truth": "Always evaluates to UNKNOWN and returns zero rows, hiding all records with NULL discounts.",
                "correction": "Always write 'WHERE discount IS NULL'."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "NULL",
              "Three-Valued Logic",
              "IS NULL",
              "COALESCE",
              "Data Types"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Handle missing database values safely using Three-Valued Logic and COALESCE."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 369,
    "week_id": 53,
    "day_number": 5,
    "title": "SQL Aggregation & Grouping: COUNT, SUM, AVG, GROUP BY & HAVING",
    "goal": "Master SQL analytical aggregation: aggregate functions (COUNT, SUM, AVG, MIN, MAX), dimensionality grouping with GROUP BY, and aggregate filtering with HAVING vs row filtering with WHERE.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review logical query processing order",
      "Understand why WHERE cannot filter aggregate functions"
    ],
    "recap_questions": [
      {
        "question": "What is the critical difference between WHERE and HAVING in SQL?",
        "answer": "WHERE filters individual rows BEFORE aggregation; HAVING filters grouped summary rows AFTER aggregation."
      },
      {
        "question": "What is the difference between COUNT(*) and COUNT(column_name)?",
        "answer": "COUNT(*) counts all rows including those with NULLs; COUNT(column_name) counts only rows where that specific column is NOT NULL."
      }
    ],
    "concepts": [
      {
        "id": "da_v2_w1d5_aggregate_functions",
        "title": "SQL Aggregate Functions: COUNT, SUM, AVG, MIN, MAX",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d4_data_types_nulls"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Aggregate functions compute a single summary value across a set of column values: COUNT tallies rows, SUM adds numeric amounts, AVG computes arithmetic mean, while MIN and MAX identify extremes.",
              "Aggregate functions (except COUNT(*)) automatically ignore NULL values during computation."
            ],
            "analogy": "Aggregate functions are like a cash register daily close-out: counting receipts (COUNT), calculating total cash (SUM), and finding average sale size (AVG).",
            "key_principles": [
              "COUNT(*) counts all rows; COUNT(col) counts non-null values.",
              "AVG ignores NULLs, which can skew averages if NULL implies zero."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "COUNT(*) counts all rows; COUNT(col) counts non-null values."
              },
              {
                "text": "AVG ignores NULLs, which can skew averages if NULL implies zero."
              }
            ]
          },
          {
            "type": "example",
            "title": "Aggregate Functions in Action",
            "code": "SELECT \n  COUNT(*) AS total_orders,\n  SUM(amount) AS total_revenue,\n  AVG(amount) AS average_order_value,\n  MAX(amount) AS largest_order\nFROM orders;",
            "explanation": "Aggregates revenue metrics across the entire orders table.",
            "expected_output": "/* Returns single summary row */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Assuming AVG includes rows with NULL values.",
                "truth": "If 4 rows have values 10, 20, 30, and NULL, AVG calculates (10+20+30)/3 = 20, not /4.",
                "correction": "Use COALESCE(col, 0) inside AVG if NULL implies zero value."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "COUNT",
              "SUM",
              "AVG",
              "MIN",
              "MAX"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Compute high-level summary metrics across database tables using aggregate functions."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w1d5_group_by_mechanics",
        "title": "Dimensional Grouping: GROUP BY Mechanics & Rules",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d5_aggregate_functions"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The GROUP BY clause collapses rows sharing identical values across specified columns into summary rows, enabling dimensional slicing (e.g. revenue by category or region).",
              "A foundational SQL rule: any column appearing in the SELECT list that is not wrapped in an aggregate function MUST be included in the GROUP BY clause."
            ],
            "analogy": "GROUP BY is like sorting mail into postal bins: all letters for Chicago enter one bin, New York into another, and then you weigh each bin.",
            "key_principles": [
              "GROUP BY groups identical values into single summary rows.",
              "Non-aggregated SELECT columns must appear in the GROUP BY clause."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "GROUP BY groups identical values into single summary rows."
              },
              {
                "text": "Non-aggregated SELECT columns must appear in the GROUP BY clause."
              }
            ]
          },
          {
            "type": "example",
            "title": "Grouping Sales by Region",
            "code": "SELECT region, COUNT(id) AS sales_count, SUM(revenue) AS regional_revenue\nFROM transactions\nGROUP BY region\nORDER BY regional_revenue DESC;",
            "explanation": "Groups transactions by geographic region and calculates total revenue per region.",
            "expected_output": "/* Returns summary row per unique region */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Selecting non-aggregated columns without including them in GROUP BY.",
                "truth": "In strict SQL engines (PostgreSQL), raises error: 'column must appear in the GROUP BY clause'.",
                "correction": "Add all non-aggregated columns to GROUP BY."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "GROUP BY",
              "Dimensionality",
              "Aggregation",
              "Grain",
              "Summary Rows"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Slice analytical aggregates across business dimensions using GROUP BY."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w1d5_having_vs_where",
        "title": "Filtering Aggregates: HAVING vs WHERE Clauses",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d5_group_by_mechanics"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Because WHERE executes before grouping occurs, it cannot filter aggregate values (e.g. 'WHERE SUM(revenue) > 1000' is a syntax error).",
              "The HAVING clause executes after GROUP BY, filtering the resulting group summaries based on aggregate criteria."
            ],
            "analogy": "WHERE is like checking IDs at the club door (individual entry); HAVING is like checking table party size before seating in VIP booths.",
            "key_principles": [
              "WHERE filters raw rows before aggregation.",
              "HAVING filters grouped aggregates after GROUP BY."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "WHERE filters raw rows before aggregation."
              },
              {
                "text": "HAVING filters grouped aggregates after GROUP BY."
              }
            ]
          },
          {
            "type": "example",
            "title": "HAVING Clause for High-Value Customers",
            "code": "SELECT customer_id, COUNT(order_id) AS total_orders, SUM(amount) AS lifetime_spend\nFROM orders\nWHERE order_status = 'COMPLETED' -- Filter rows first\nGROUP BY customer_id\nHAVING SUM(amount) >= 5000 -- Filter groups after\nORDER BY lifetime_spend DESC;",
            "explanation": "Filters completed orders first with WHERE, then isolates customers with >= $5000 spend using HAVING.",
            "expected_output": "/* Returns only customers with lifetime spend >= $5000 */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Placing aggregate conditions in the WHERE clause: WHERE COUNT(*) > 5.",
                "truth": "Syntax error: aggregate functions are not allowed in WHERE.",
                "correction": "Place aggregate conditions in the HAVING clause."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "HAVING",
              "WHERE vs HAVING",
              "Logical Order",
              "Aggregate Filter",
              "Execution Pipeline"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Filter individual rows with WHERE and filtered grouped aggregates with HAVING."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 370,
    "week_id": 53,
    "day_number": 6,
    "title": "Multi-Table SQL Analysis: INNER JOIN, LEFT JOIN & Data Reconciliation",
    "goal": "Master multi-table relational analysis: INNER JOIN, LEFT JOIN, identifying orphaned records with NULL checks, and reconciling transactional data across tables.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review table primary and foreign keys from Day 4",
      "Understand set intersections vs left outer preservation"
    ],
    "recap_questions": [
      {
        "question": "How do you find customers who have never placed an order using SQL?",
        "answer": "Use a LEFT JOIN from customers to orders on customer_id, and filter with 'WHERE orders.order_id IS NULL'."
      },
      {
        "question": "What happens if a foreign key matches multiple rows in the joined table?",
        "answer": "The join duplicates the row for each match, multiplying row counts and potentially inflating aggregate SUM calculations."
      }
    ],
    "concepts": [
      {
        "id": "da_v2_w1d6_inner_join",
        "title": "INNER JOIN: Entity Intersection Across Tables",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d5_having_vs_where"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "INNER JOIN matches rows between two tables based on an explicit join predicate (usually Primary Key = Foreign Key). Only rows that satisfy the condition in both tables appear in the output.",
              "INNER JOIN is the standard method for combining transactional fact tables (orders) with dimensional attribute tables (customers, products)."
            ],
            "analogy": "INNER JOIN is like a synchronized dance partner pairing: only dancers with an active partner take the dance floor; unpaired dancers sit out.",
            "key_principles": [
              "INNER JOIN outputs the intersection of matching keys.",
              "Table aliases (e.g. 'FROM customers c') improve readability."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "INNER JOIN outputs the intersection of matching keys."
              },
              {
                "text": "Table aliases (e.g. 'FROM customers c') improve readability."
              }
            ]
          },
          {
            "type": "example",
            "title": "Multi-Table Sales Reporting via INNER JOIN",
            "code": "SELECT c.name, p.product_name, o.amount\nFROM orders o\nINNER JOIN customers c ON o.customer_id = c.id\nINNER JOIN products p ON o.product_id = p.id\nWHERE o.order_date >= '2024-01-01';",
            "explanation": "Joins orders to both customers and products to construct detailed invoice reports.",
            "expected_output": "/* Returns combined order, customer, and product records */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Failing to qualify column names shared across tables: SELECT id FROM orders JOIN customers.",
                "truth": "Throws ambiguous column error.",
                "correction": "Always prefix column names with table aliases: SELECT o.id, c.id."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "INNER JOIN",
              "Join Predicate",
              "Table Alias",
              "Ambiguous Column",
              "Intersection"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Combine related tables on primary/foreign key relationships using INNER JOIN."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w1d6_left_join_nulls",
        "title": "LEFT JOIN & Identifying Orphaned Records",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d6_inner_join"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "LEFT JOIN (Left Outer Join) preserves all rows from the left table regardless of whether a matching record exists in the right table. Missing right-side columns are filled with NULL.",
              "Filtering with 'WHERE right_table.id IS NULL' is the canonical SQL pattern for identifying inactive customers, unsold products, or orphaned data."
            ],
            "analogy": "LEFT JOIN is like taking roll call in a classroom: every student on the master roster is called; if a student is absent, they are marked absent (NULL).",
            "key_principles": [
              "LEFT JOIN preserves all rows from the primary left table.",
              "NULL in right-side columns indicates absence of relationship."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "LEFT JOIN preserves all rows from the primary left table."
              },
              {
                "text": "NULL in right-side columns indicates absence of relationship."
              }
            ]
          },
          {
            "type": "example",
            "title": "Finding Inactive Customers via LEFT JOIN and IS NULL",
            "code": "SELECT c.id, c.name, c.email\nFROM customers c\nLEFT JOIN orders o ON c.id = o.customer_id\nWHERE o.id IS NULL;",
            "explanation": "Isolates customers who registered but have never placed an order.",
            "expected_output": "/* Returns inactive customer records */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Placing right-table filter conditions in the WHERE clause during a LEFT JOIN.",
                "truth": "Writing 'WHERE o.status = 'ACTIVE'' converts the LEFT JOIN into an INNER JOIN because NULL does not equal 'ACTIVE'.",
                "correction": "Place right-table filter conditions directly in the ON clause."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "LEFT JOIN",
              "Outer Join",
              "Orphaned Records",
              "IS NULL",
              "Anti-Join"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Identify missing and orphaned records across systems using LEFT JOIN and IS NULL filters."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w1d6_reconciliation_audit",
        "title": "Cross-Table Data Reconciliation & Join Fan-Out Auditing",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d6_left_join_nulls"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Join Fan-Out occurs when a 1-to-many relationship matches multiple records, multiplying rows and catastrophically inflating aggregate SUM calculations.",
              "Analysts audit join integrity by verifying row counts before and after joining, and aggregating child tables in subqueries or CTEs before joining."
            ],
            "analogy": "Join fan-out is like multiplying recipes: if an order has 3 line items, joining without care triples the order total in customer aggregates.",
            "key_principles": [
              "Auditing row counts before and after joins detects unexpected fan-out.",
              "Aggregate child tables before joining to parent tables."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Auditing row counts before and after joins detects unexpected fan-out."
              },
              {
                "text": "Aggregate child tables before joining to parent tables."
              }
            ]
          },
          {
            "type": "example",
            "title": "Pre-Aggregating Child Tables to Prevent Fan-Out",
            "code": "SELECT c.id, c.name, COALESCE(o.total_spend, 0) AS lifetime_spend\nFROM customers c\nLEFT JOIN (\n  SELECT customer_id, SUM(amount) AS total_spend\n  FROM orders\n  GROUP BY customer_id\n) o ON c.id = o.customer_id;",
            "explanation": "Pre-aggregates orders in a subquery before joining to customers, preventing row inflation.",
            "expected_output": "/* Returns exactly 1 row per customer with accurate spend */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Joining orders and support_tickets directly to customers in one query.",
                "truth": "Creates a Cartesian explosion (orders * tickets) that multiplies revenue calculations.",
                "correction": "Pre-aggregate separate child dimensions independently before joining."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Join Fan-Out",
              "Cartesian Explosion",
              "Data Reconciliation",
              "CTE",
              "Pre-Aggregation"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Protect aggregate accuracy by pre-aggregating child tables to avoid join fan-out."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 371,
    "week_id": 53,
    "day_number": 7,
    "title": "Week 1 Assessment & Project: E-Commerce Sales Performance SQL & Excel Audit",
    "goal": "Synthesize Week 1 analytical foundations by executing an end-to-end audit of an e-commerce sales database: writing multi-table SQL queries, exporting to Excel, building PivotTables, and calculating business KPIs.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review Week 1: Business metrics, advanced spreadsheets (XLOOKUP, IF), and SQL (SELECT, GROUP BY, JOIN)",
      "Prepare SQL query editor and spreadsheet software"
    ],
    "recap_questions": [
      {
        "question": "How do you calculate Customer Lifetime Value (LTV) from historical order tables?",
        "answer": "By summing order revenue grouped by customer_id and calculating average spend across customer lifespans."
      },
      {
        "question": "Why is cross-validating SQL totals against spreadsheet PivotTables standard practice?",
        "answer": "To independently verify that SQL query grouping and spreadsheet aggregation yield identical financial totals without hidden omissions."
      }
    ],
    "concepts": [
      {
        "id": "da_v2_w1d7_audit_schema",
        "title": "E-Commerce Database Schema Audit & Query Extraction",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d6_reconciliation_audit"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "An analytical audit begins with validating schema relationships: inspecting orders, order_items, products, and customers.",
              "Analysts write parameterized extraction queries to extract clean, denormalized datasets for executive auditing."
            ],
            "analogy": "A schema audit is like inspecting an aircraft's pre-flight checklist: verifying all fuel and engine readings before takeoff.",
            "key_principles": [
              "Verify foreign key relationships before extraction.",
              "Extract aggregated grain matching executive audit requirements."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Verify foreign key relationships before extraction."
              },
              {
                "text": "Extract aggregated grain matching executive audit requirements."
              }
            ]
          },
          {
            "type": "example",
            "title": "Extracting Master Sales Audit Dataset",
            "code": "SELECT \n  o.id AS order_id,\n  o.order_date,\n  c.id AS customer_id,\n  c.country,\n  p.category,\n  oi.quantity * oi.unit_price AS line_revenue\nFROM orders o\nINNER JOIN customers c ON o.customer_id = c.id\nINNER JOIN order_items oi ON o.id = oi.order_id\nINNER JOIN products p ON oi.product_id = p.id\nWHERE o.status = 'COMPLETED';",
            "explanation": "Extracts clean denormalized audit dataset joining four tables.",
            "expected_output": "/* Returns denormalized sales audit records */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Filtering status in spreadsheet rather than SQL extraction query.",
                "truth": "Transfers millions of unneeded cancelled orders over the network, wasting memory.",
                "correction": "Filter unwanted rows at the database layer with SQL WHERE."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Schema Audit",
              "Denormalization",
              "Extraction Query",
              "Foreign Key Audit",
              "E-Commerce"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Extract clean denormalized analytical datasets from relational databases for auditing."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w1d7_sales_kpis",
        "title": "PivotTable Modeling & Sales Performance KPIs",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d7_audit_schema"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Exported SQL extracts are ingested into spreadsheets for dimensional PivotTable analysis: revenue by product category, average order value by country, and monthly trendlines.",
              "PivotTables dynamically compute dimensional metrics without manual formula maintenance."
            ],
            "analogy": "A PivotTable is like a multi-axis turntable: you spin categories into rows, months into columns, and watch total sales summarize instantly.",
            "key_principles": [
              "PivotTables slice and dice dimensional metrics without formula errors.",
              "Add Calculated Fields for custom margin and conversion KPIs."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "PivotTables slice and dice dimensional metrics without formula errors."
              },
              {
                "text": "Add Calculated Fields for custom margin and conversion KPIs."
              }
            ]
          },
          {
            "type": "example",
            "title": "PivotTable Aggregation Simulation",
            "code": "sales_data = [\n  {'cat': 'Electronics', 'rev': 1200},\n  {'cat': 'Books', 'rev': 300},\n  {'cat': 'Electronics', 'rev': 800}\n]\ncat_summary = {}\nfor row in sales_data:\n    cat_summary[row['cat']] = cat_summary.get(row['cat'], 0) + row['rev']\nprint('Pivot Category Totals:', cat_summary)",
            "explanation": "Simulates PivotTable aggregation by product category.",
            "expected_output": "Pivot Category Totals: {'Electronics': 2000, 'Books': 300}"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Hardcoding cell formulas when PivotTables provide dynamic recalculation.",
                "truth": "Requires rewriting formulas whenever new rows are appended.",
                "correction": "Use dynamic PivotTables connected to structured tables."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "PivotTable",
              "Calculated Field",
              "Dimensional Slicing",
              "Sales KPIs",
              "Summarization"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Analyze sales performance dimensions dynamically using spreadsheet PivotTables."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w1d7_reconciliation_report",
        "title": "Financial Reconciliation Audit & Executive Presentation",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d7_sales_kpis"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The audit culminates in an executive summary comparing database financial sums against Stripe payment processor logs.",
              "Analysts document identified discrepancies (e.g. chargeback fees, uncaptured refunds), assess revenue impact, and present actionable executive recommendations."
            ],
            "analogy": "An audit report is like an annual financial audit: it certifies the integrity of records and flags operational areas for leadership improvement.",
            "key_principles": [
              "Certify zero variance between SQL extracts and billing provider logs.",
              "Present findings using clear data tables and executive bullet points."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Certify zero variance between SQL extracts and billing provider logs."
              },
              {
                "text": "Present findings using clear data tables and executive bullet points."
              }
            ]
          },
          {
            "type": "example",
            "title": "Executive Audit Reconciliation Summary",
            "code": "def generate_audit_summary(db_total, stripe_total):\n    diff = db_total - stripe_total\n    return f'Database: ${db_total:,.2f} | Stripe: ${stripe_total:,.2f} | Variance: ${diff:,.2f}'\nprint(generate_audit_summary(125000.0, 124850.0))",
            "explanation": "Produces formal reconciliation status comparing database totals with payment processor.",
            "expected_output": "Database: $125,000.00 | Stripe: $124,850.00 | Variance: $150.00"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Presenting raw SQL queries to executive stakeholders.",
                "truth": "Executives need high-level business findings, financial impacts, and recommendations, not technical code.",
                "correction": "Package insights into clean executive briefing reports."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Executive Briefing",
              "Reconciliation Audit",
              "Variance",
              "Business Impact",
              "Capstone"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Synthesize SQL queries, spreadsheets, and business metrics into an executive audit report."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 372,
    "week_id": 54,
    "day_number": 1,
    "title": "Python for Analytics I: Python Syntax Refresher, Jupyter & NumPy Arrays",
    "goal": "Master Python for data analysis: Jupyter Notebook environments, NumPy contiguous n-dimensional arrays (ndarray), vectorized arithmetic without slow loops, and array slicing.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Launch Jupyter Notebook or JupyterLab in virtualenv",
      "Import numpy as np and inspect array memory"
    ],
    "recap_questions": [
      {
        "question": "Why is NumPy significantly faster than native Python lists for numeric processing?",
        "answer": "NumPy stores homogeneous data in contiguous C-level memory blocks and executes operations via SIMD vectorization, avoiding Python PyObject pointer indirection."
      },
      {
        "question": "What is vectorization in NumPy?",
        "answer": "Applying mathematical operations element-wise across entire arrays without writing explicit Python for-loops."
      }
    ],
    "concepts": [
      {
        "id": "da_v2_w2d1_jupyter_numpy",
        "title": "Jupyter Notebook Architecture & NumPy ndarray Layout",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w1d7_reconciliation_report"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Jupyter Notebooks combine live executable code cells, markdown documentation, and visualizations in an interactive literate programming environment.",
              "NumPy is the foundational scientific library in Python: its ndarray stores homogeneous primitive types (int64, float64) in contiguous memory buffers, enabling cache-friendly numeric computing."
            ],
            "analogy": "A NumPy array is like an egg carton: each egg sits directly in a contiguous slot without wrapping; a Python list is like a basket of labeled envelopes pointing to eggs scattered across the room.",
            "key_principles": [
              "NumPy arrays store homogeneous primitive data in contiguous C memory.",
              "Array attributes: shape (dimensions), dtype (data type), ndim (number of axes)."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "NumPy arrays store homogeneous primitive data in contiguous C memory."
              },
              {
                "text": "Array attributes: shape (dimensions), dtype (data type), ndim (number of axes)."
              }
            ]
          },
          {
            "type": "example",
            "title": "NumPy Array Creation and Memory Inspection",
            "code": "import numpy as np\narr = np.array([10, 20, 30, 40], dtype=np.float64)\nprint(f'Shape: {arr.shape}, Dtype: {arr.dtype}, Bytes: {arr.nbytes}')",
            "explanation": "Creates a NumPy array and inspects its memory attributes.",
            "expected_output": "Shape: (4,), Dtype: float64, Bytes: 32"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Storing mixed data types (strings and numbers) in a NumPy array.",
                "truth": "Forces NumPy to fall back to generic 'object' dtype, losing all C-speed advantages.",
                "correction": "Always maintain homogeneous numeric types in NumPy arrays."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Jupyter",
              "NumPy",
              "ndarray",
              "dtype",
              "Contiguous Memory"
            ]
          },
          {
            "type": "summary",
            "items": [
              "NumPy ndarrays store homogeneous numeric data in contiguous memory for fast computation."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d1_vectorized_operations",
        "title": "Vectorized Arithmetic & Broadcasting Mechanics",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d1_jupyter_numpy"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Vectorization expresses operations on entire arrays at once, delegating loops to compiled C/Fortran routines.",
              "Broadcasting allows arithmetic operations between arrays of different shapes by virtually stretching smaller arrays across compatible dimensions without copying memory."
            ],
            "analogy": "Broadcasting is like projecting a slide onto a movie screen: the small slide stretches to cover the large canvas without duplicating the physical film.",
            "key_principles": [
              "Vectorized math avoids slow Python interpreter loop overhead.",
              "Broadcasting rules: dimensions match if they are equal or one of them is 1."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Vectorized math avoids slow Python interpreter loop overhead."
              },
              {
                "text": "Broadcasting rules: dimensions match if they are equal or one of them is 1."
              }
            ]
          },
          {
            "type": "example",
            "title": "Vectorized Arithmetic vs Python Loop",
            "code": "import numpy as np\nprices = np.array([100.0, 250.0, 400.0])\ntaxed_prices = prices * 1.08 # Vectorized scalar multiplication\nprint(f'Taxed Prices: {taxed_prices}')",
            "explanation": "Multiplies entire array by tax scalar in a single vectorized instruction.",
            "expected_output": "Taxed Prices: [108.  270.  432. ]"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Writing manual Python for loops to process NumPy arrays element by element.",
                "truth": "Defeats the entire purpose of NumPy and runs up to 100x slower.",
                "correction": "Use vectorized expressions: arr * 2, not [x * 2 for x in arr]."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Vectorization",
              "Broadcasting",
              "SIMD",
              "Element-Wise Math",
              "C Performance"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Perform arithmetic using vectorized operations and broadcasting to maximize performance."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d1_array_indexing",
        "title": "Array Indexing, Slicing & Boolean Masks",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d1_vectorized_operations"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "NumPy supports multi-axis slicing ([row_start:row_stop, col_start:col_stop]) and boolean masking (filtering arrays using boolean arrays of matching shape).",
              "Slicing a NumPy array returns a view on the original memory, not a copy; mutating a slice mutates the underlying array."
            ],
            "analogy": "Boolean masking is like an optical stencil: you place a cut-out cardboard stencil over a canvas, and spray paint only passes through the cut-out holes (True values).",
            "key_principles": [
              "Array slicing returns memory views; use .copy() to force independent copy.",
              "Boolean mask: arr[arr > 20] filters elements meeting criteria."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Array slicing returns memory views; use .copy() to force independent copy."
              },
              {
                "text": "Boolean mask: arr[arr > 20] filters elements meeting criteria."
              }
            ]
          },
          {
            "type": "example",
            "title": "Boolean Masking on NumPy Array",
            "code": "import numpy as np\nscores = np.array([85, 42, 90, 68, 95])\nhonors = scores[scores >= 90]\nprint(f'Honors scores: {honors}')",
            "explanation": "Filters scores >= 90 using boolean indexing mask.",
            "expected_output": "Honors scores: [90 95]"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Mutating a slice without realizing it mutates the original array.",
                "truth": "sub_arr = arr[:2]; sub_arr[0] = 999 changes arr[0] because slices are memory views.",
                "correction": "Use sub_arr = arr[:2].copy() if independent mutation is required."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Boolean Mask",
              "Array Slicing",
              "Memory View",
              "Fancy Indexing",
              "Copy vs View"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Filter and slice multi-dimensional arrays using boolean masks and memory views."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 373,
    "week_id": 54,
    "day_number": 2,
    "title": "Python for Analytics II: Introduction to Pandas DataFrames & Series",
    "goal": "Master the primary Python data analytics library (Pandas): 1D Series, 2D DataFrames with row indexes and column labels, CSV ingestion (read_csv), data inspection, and selection with loc and iloc.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Import pandas as pd in Jupyter Notebook",
      "Download sample CSV dataset (e.g. sales records)"
    ],
    "recap_questions": [
      {
        "question": "What is the structural difference between a Pandas Series and a DataFrame?",
        "answer": "A Series is a 1-dimensional labeled array; a DataFrame is a 2-dimensional labeled tabular data structure where each column is a Series."
      },
      {
        "question": "What is the difference between df.loc and df.iloc?",
        "answer": "df.loc selects data using label-based indexes; df.iloc selects data using integer position-based indexes (0 to N-1)."
      }
    ],
    "concepts": [
      {
        "id": "da_v2_w2d2_series_dataframe",
        "title": "Pandas Architecture: Series vs DataFrame & Indexing",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d1_array_indexing"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Pandas is built on top of NumPy, providing labeled tabular data structures. A Series is a 1D array with an explicit index; a DataFrame is a 2D table composed of multiple Series sharing a common row Index.",
              "The Index provides fast alignment across operations and enables label-based queries."
            ],
            "analogy": "A DataFrame is like an interactive Excel worksheet: columns have string names, rows have indexes, and each column has a strict data type.",
            "key_principles": [
              "Series: 1D labeled array.",
              "DataFrame: 2D labeled data matrix with heterogeneous columns."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Series: 1D labeled array."
              },
              {
                "text": "DataFrame: 2D labeled data matrix with heterogeneous columns."
              },
              {
                "text": "Index aligns data automatically during arithmetic."
              }
            ]
          },
          {
            "type": "example",
            "title": "Creating Series and DataFrame",
            "code": "import pandas as pd\ndf = pd.DataFrame({\n  'name': ['Alice', 'Bob'],\n  'sales': [1200, 850]\n})\nprint(f'DataFrame shape: {df.shape}')\nprint(df)",
            "explanation": "Constructs DataFrame from dictionary and prints tabular representation.",
            "expected_output": "DataFrame shape: (2, 2)\n    name  sales\n0  Alice   1200\n1    Bob    850"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Treating a DataFrame like a list of dictionaries.",
                "truth": "Iterating over DataFrame rows with Python loops (for row in df) is extremely slow.",
                "correction": "Use vectorized column operations: df['tax'] = df['sales'] * 0.08."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Pandas",
              "DataFrame",
              "Series",
              "Index",
              "Tabular Data"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Model analytical datasets using 2D Pandas DataFrames and 1D Series."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d2_csv_loading_inspection",
        "title": "Data Ingestion (read_csv) & Exploratory Inspection",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d2_series_dataframe"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Data ingestion begins with pd.read_csv(filepath), loading external files into memory. Analysts immediately inspect data shape and hygiene using .info(), .head(), .describe(), and .isnull().sum().",
              "Setting parse_dates=['col'] during read_csv converts date strings into proper Timestamp objects."
            ],
            "analogy": "Inspecting a DataFrame is like a mechanic doing a multi-point vehicle inspection: checking oil level (.info), looking under the hood (.head), and testing tire pressure (.describe).",
            "key_principles": [
              "read_csv loads CSVs into DataFrames.",
              ".info() displays column datatypes and non-null counts."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "read_csv loads CSVs into DataFrames."
              },
              {
                "text": ".info() displays column datatypes and non-null counts."
              },
              {
                "text": ".describe() computes summary statistics (mean, std, quartiles)."
              }
            ]
          },
          {
            "type": "example",
            "title": "Data Ingestion and Summary Inspection",
            "code": "import pandas as pd\ndf = pd.DataFrame({'age': [25, 30, 35, 40], 'salary': [50000, 60000, 75000, 90000]})\nprint('Summary Stats:')\nprint(df.describe().to_string())",
            "explanation": "Computes five-number summary and statistical distributions for numeric columns.",
            "expected_output": "Summary Stats:\n             age        salary\ncount   4.000000      4.000000\nmean   32.500000  68750.000000\nstd     6.454972  17500.000000\nmin    25.000000  50000.000000\n25%    28.750000  57500.000000\n50%    32.500000  67500.000000\n75%    36.250000  78750.000000\nmax    40.000000  90000.000000"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Assuming numeric columns with missing values load as integers.",
                "truth": "In older Pandas, columns containing NaN values are automatically converted to float.",
                "correction": "Use nullable integer type 'Int64' if integer integrity is required."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "read_csv",
              "info()",
              "describe()",
              "head()",
              "Exploratory Inspection"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Ingest and inspect data integrity using read_csv, info, and describe."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d2_loc_iloc_selection",
        "title": "Data Selection & Slicing: loc[] vs iloc[]",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d2_csv_loading_inspection"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Pandas provides two primary indexers: .loc[] for label-based selection and .iloc[] for integer position-based selection.",
              "A critical gotcha: .loc[1:3] is inclusive of the endpoint '3' (label match); .iloc[1:3] follows standard Python slicing where the endpoint '3' is exclusive."
            ],
            "analogy": ".loc is like finding an apartment by the resident's name on the door; .iloc is like counting doors down the hallway: 1st door, 2nd door, 3rd door.",
            "key_principles": [
              "df.loc[rows, cols]: label-based selection (inclusive endpoints).",
              "df.iloc[rows, cols]: integer position selection (exclusive endpoints)."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "df.loc[rows, cols]: label-based selection (inclusive endpoints)."
              },
              {
                "text": "df.iloc[rows, cols]: integer position selection (exclusive endpoints)."
              },
              {
                "text": "Never use chained indexing df[col][row] which causes SettingWithCopyWarning."
              }
            ]
          },
          {
            "type": "example",
            "title": "Label vs Integer Selection",
            "code": "import pandas as pd\ndf = pd.DataFrame({'val': [10, 20, 30]}, index=['a', 'b', 'c'])\nprint(f'loc by label \"b\": {df.loc[\"b\", \"val\"]}')\nprint(f'iloc by position 1: {df.iloc[1, 0]}')",
            "explanation": "Demonstrates exact matching of loc label lookup vs iloc positional lookup.",
            "expected_output": "loc by label \"b\": 20\niloc by position 1: 20"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using chained indexing: df['col'][0] = 5.",
                "truth": "Triggers SettingWithCopyWarning and may fail to update the original DataFrame.",
                "correction": "Always use .loc for assignments: df.loc[0, 'col'] = 5."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "loc",
              "iloc",
              "Label Selection",
              "Positional Indexing",
              "SettingWithCopyWarning"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Select and slice DataFrame rows and columns reliably using loc and iloc."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 374,
    "week_id": 54,
    "day_number": 3,
    "title": "Data Wrangling with Pandas: Filtering, Missing Values & GroupBy",
    "goal": "Master real-world data wrangling in Pandas: boolean filtering with bitwise operators (&, |), missing value handling (isna, dropna, fillna), and dimensional aggregation with groupby() and .agg().",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review boolean masks from Day 8 and SQL GROUP BY from Day 5",
      "Understand missing data imputation strategies"
    ],
    "recap_questions": [
      {
        "question": "Why must bitwise operators (&, |) and parentheses be used in Pandas boolean filtering?",
        "answer": "Python's standard 'and'/'or' evaluate single boolean truthiness; & and | execute element-wise boolean operations across Series, and parentheses override operator precedence."
      },
      {
        "question": "How does df.groupby('col').agg() differ from SQL GROUP BY?",
        "answer": "They are conceptually identical: Pandas groupby collapses rows sharing identical values and applies aggregate functions like sum, mean, or custom lambdas."
      }
    ],
    "concepts": [
      {
        "id": "da_v2_w2d3_boolean_filtering",
        "title": "Boolean Filtering & Conditional Querying",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d2_loc_iloc_selection"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Filtering rows in Pandas uses boolean indexing: passing a Series of boolean flags inside df[...] or df.loc[...].",
              "Compound conditions require bitwise operators (& for AND, | for OR, ~ for NOT) and each condition must be wrapped in parentheses due to operator precedence rules."
            ],
            "analogy": "Boolean filtering is like a security checkpoint scanner: each row passes through the criteria; only rows with True flags pass through to the output DataFrame.",
            "key_principles": [
              "Wrap each condition in parentheses: (df['a'] > 5) & (df['b'] == 'X').",
              "df.query('a > 5 and b == \"X\"') provides clean SQL-like string filtering."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Wrap each condition in parentheses: (df['a'] > 5) & (df['b'] == 'X')."
              },
              {
                "text": "df.query('a > 5 and b == \"X\"') provides clean SQL-like string filtering."
              }
            ]
          },
          {
            "type": "example",
            "title": "Compound Boolean Filtering",
            "code": "import pandas as pd\ndf = pd.DataFrame({'age': [22, 35, 45, 19], 'active': [True, True, False, True]})\nfiltered = df[(df['age'] >= 21) & (df['active'] == True)]\nprint('Filtered Rows count:', len(filtered))",
            "explanation": "Filters DataFrame using compound boolean condition.",
            "expected_output": "Filtered Rows count: 2"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Writing 'df[df['age'] > 20 and df['active']]'.",
                "truth": "Throws ValueError: 'The truth value of a Series is ambiguous'.",
                "correction": "Use bitwise & with parentheses: df[(df['age'] > 20) & (df['active'])]."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Boolean Indexing",
              "Bitwise Operators",
              "& and |",
              "query()",
              "Filtering"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Filter DataFrame rows conditionally using bitwise operators and parentheses."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d3_missing_data_imputation",
        "title": "Missing Data Hygiene: isna(), dropna() & fillna() Imputation",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d3_boolean_filtering"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Missing data in Pandas is represented as np.nan (Not a Number) or pd.NA. Detecting missing values uses .isna() and .isna().sum().",
              "Handling strategies include deletion (dropna()) when missingness is rare (< 2%), or imputation (fillna()) using column median, mean, or domain-specific sentinels."
            ],
            "analogy": "Imputing missing data is like restoring an antique ceramic vase: if a tiny chip is missing, fill it with matching clay (median); if half the vase is shattered, discard it (dropna).",
            "key_principles": [
              "df.isna().sum() audits missing count per column.",
              "dropna() removes rows; fillna() replaces NaNs with imputed values."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "df.isna().sum() audits missing count per column."
              },
              {
                "text": "dropna() removes rows; fillna() replaces NaNs with imputed values."
              },
              {
                "text": "Impute skewed distributions with median rather than mean."
              }
            ]
          },
          {
            "type": "example",
            "title": "Auditing and Imputing Missing Values",
            "code": "import pandas as pd\nimport numpy as np\ndf = pd.DataFrame({'salary': [50000, np.nan, 70000, np.nan]})\nmedian_val = df['salary'].median()\ndf['salary_imputed'] = df['salary'].fillna(median_val)\nprint(f'Imputed median ({median_val}):')\nprint(df['salary_imputed'].tolist())",
            "explanation": "Imputes missing salary values with the column median.",
            "expected_output": "Imputed median (60000.0):\n[50000.0, 60000.0, 70000.0, 60000.0]"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Imputing missing values with the mean on heavily skewed data (like income).",
                "truth": "Extreme wealth outliers pull the mean up, assigning unrealistic salaries to missing records.",
                "correction": "Use median for skewed distributions."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "isna",
              "dropna",
              "fillna",
              "Imputation",
              "NaN"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Audit and treat missing data using dropna or statistical median imputation."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d3_pandas_groupby_agg",
        "title": "Aggregation Engines: groupby() & Multi-Metric .agg()",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d3_missing_data_imputation"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The split-apply-combine strategy in Pandas is executed via df.groupby('col'). It splits the DataFrame into groups, applies aggregation functions, and combines results into a new DataFrame.",
              "The .agg() method allows multi-metric calculations simultaneously across different columns."
            ],
            "analogy": "groupby is like organizing a library: group books by genre (split), count titles and compute average page length (apply), and print the catalog summary (combine).",
            "key_principles": [
              "df.groupby('col').agg({'val': ['sum', 'mean']}) computes multiple aggregates.",
              "reset_index() turns the grouped Index back into standard DataFrame columns."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "df.groupby('col').agg({'val': ['sum', 'mean']}) computes multiple aggregates."
              },
              {
                "text": "reset_index() turns the grouped Index back into standard DataFrame columns."
              }
            ]
          },
          {
            "type": "example",
            "title": "Multi-Metric Groupby Aggregation",
            "code": "import pandas as pd\ndf = pd.DataFrame({\n  'dept': ['Sales', 'Sales', 'Eng', 'Eng'],\n  'bonus': [1000, 1500, 3000, 2500]\n})\nsummary = df.groupby('dept').agg(total_bonus=('bonus', 'sum'), avg_bonus=('bonus', 'mean')).reset_index()\nprint(summary.to_string(index=False))",
            "explanation": "Groups by department and computes both sum and mean bonuses.",
            "expected_output": " dept  total_bonus  avg_bonus\n  Eng         5500     2750.0\nSales         2500     1250.0"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Forgetting .reset_index() after groupby.",
                "truth": "Leaves the grouping key as a multi-index, complicating subsequent joins and exports.",
                "correction": "Call .reset_index() to restore standard 0-indexed DataFrame format."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "groupby",
              "agg()",
              "split-apply-combine",
              "reset_index",
              "Aggregation Engine"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Aggregate dimensional subsets cleanly using groupby and multi-metric agg()."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 375,
    "week_id": 54,
    "day_number": 4,
    "title": "Exploratory Data Analysis (EDA): Summary Statistics & Outlier Detection",
    "goal": "Master Exploratory Data Analysis (EDA): parametric (mean, std) vs non-parametric (median, IQR) summary statistics, outlier detection with the 1.5 * IQR rule, and correlation matrix analysis.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review statistical distributions (normal vs skewed)",
      "Understand interquartile range (IQR) and percentiles"
    ],
    "recap_questions": [
      {
        "question": "How is the Interquartile Range (IQR) calculated?",
        "answer": "IQR = Q3 (75th percentile) - Q1 (25th percentile)."
      },
      {
        "question": "How does the Tukey 1.5 * IQR rule identify statistical outliers?",
        "answer": "Values falling below Q1 - 1.5 * IQR or above Q3 + 1.5 * IQR are flagged as potential outliers."
      }
    ],
    "concepts": [
      {
        "id": "da_v2_w2d4_descriptive_stats",
        "title": "Parametric vs Non-Parametric Statistics & Skewness",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d3_pandas_groupby_agg"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Descriptive statistics summarize data distributions. Parametric statistics (mean, standard deviation) assume normal distributions; non-parametric statistics (median, interquartile range) are robust against extreme outliers.",
              "Skewness measures distribution asymmetry: positive skew (right tail) pulls the mean above the median."
            ],
            "analogy": "Mean vs median is like 9 average citizens sitting in a diner when a billionaire walks in: the average net worth jumps to $100M (parametric mean distorted), while the median net worth stays unchanged.",
            "key_principles": [
              "Normal data: mean and std provide accurate description.",
              "Skewed data: median and IQR provide robust description."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Normal data: mean and std provide accurate description."
              },
              {
                "text": "Skewed data: median and IQR provide robust description."
              },
              {
                "text": "Positive skew: Mean > Median; Negative skew: Mean < Median."
              }
            ]
          },
          {
            "type": "example",
            "title": "Evaluating Skewness and Distribution Metrics",
            "code": "import pandas as pd\ns = pd.Series([20, 22, 21, 23, 20, 22, 250]) # Extreme outlier\nprint(f'Parametric Mean: {s.mean():.1f}')\nprint(f'Robust Median: {s.median():.1f}')\nprint(f'Skewness: {s.skew():.2f}')",
            "explanation": "Demonstrates how an outlier inflates the mean while median remains representative.",
            "expected_output": "Parametric Mean: 54.0\nRobust Median: 22.0\nSkewness: 2.65"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Reporting mean as the average salary when data has high positive skew.",
                "truth": "Presents an inflated, misleading picture of typical employee compensation.",
                "correction": "Report median alongside mean when analyzing skewed economic data."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Parametric",
              "Non-Parametric",
              "Median",
              "Skewness",
              "Descriptive Statistics"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Choose parametric or robust non-parametric statistics based on distribution skewness."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d4_outlier_detection_iqr",
        "title": "Outlier Detection: Tukey's 1.5 * IQR Fences & Z-Scores",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d4_descriptive_stats"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Outliers are observations that deviate markedly from the overall distribution. Tukey's 1.5 * IQR rule establishes upper and lower fences: Lower = Q1 - 1.5*IQR, Upper = Q3 + 1.5*IQR.",
              "Z-score detection identifies values where |z| > 3.0 standard deviations from the mean (valid only for normal distributions)."
            ],
            "analogy": "Tukey's fences are like boundary ropes at a golf tournament: balls inside the ropes are in play; balls landing past the 1.5*IQR boundary rope are flagged as out of bounds.",
            "key_principles": [
              "IQR = Q3 - Q1.",
              "Outliers fall outside [Q1 - 1.5*IQR, Q3 + 1.5*IQR]."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "IQR = Q3 - Q1."
              },
              {
                "text": "Outliers fall outside [Q1 - 1.5*IQR, Q3 + 1.5*IQR]."
              },
              {
                "text": "Investigate whether outliers are measurement errors or genuine extreme events."
              }
            ]
          },
          {
            "type": "example",
            "title": "Tukey 1.5 * IQR Outlier Identification",
            "code": "import pandas as pd\ndata = pd.Series([10, 12, 14, 15, 16, 18, 19, 100])\nq1 = data.quantile(0.25)\nq3 = data.quantile(0.75)\niqr = q3 - q1\nupper_fence = q3 + 1.5 * iqr\noutliers = data[data > upper_fence]\nprint(f'Upper Fence: {upper_fence}, Outliers found: {outliers.tolist()}')",
            "explanation": "Calculates IQR fences and flags the outlier value 100.",
            "expected_output": "Upper Fence: 27.25, Outliers found: [100]"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Automatically deleting all outliers without investigation.",
                "truth": "Outliers may represent high-value fraud, major VIP customers, or server failures.",
                "correction": "Investigate root cause before deciding to filter or impute outliers."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "IQR",
              "Tukey Fences",
              "Outlier Detection",
              "Z-Score",
              "Percentiles"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Detect and audit data anomalies using Tukey's 1.5 * IQR boundary fences."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d4_correlation_analysis",
        "title": "Bivariate Relationships & Pearson vs Spearman Correlation",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "standard",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d4_outlier_detection_iqr"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Correlation evaluates the statistical association between two numeric variables (-1.0 to +1.0). Pearson correlation (r) measures linear relationships; Spearman correlation (rho) measures monotonic rank relationships.",
              "A fundamental analytical axiom: Correlation does not imply causation."
            ],
            "analogy": "Correlation is like ice cream sales and sunburn rates: both spike in July (high correlation), but ice cream does not cause sunburn (summer heat causes both).",
            "key_principles": [
              "Pearson r: linear relationship (-1 to +1).",
              "Spearman rho: monotonic rank relationship (robust to outliers)."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Pearson r: linear relationship (-1 to +1)."
              },
              {
                "text": "Spearman rho: monotonic rank relationship (robust to outliers)."
              },
              {
                "text": "df.corr() generates a correlation matrix across all numeric columns."
              }
            ]
          },
          {
            "type": "example",
            "title": "Computing Correlation Matrix",
            "code": "import pandas as pd\ndf = pd.DataFrame({'ad_spend': [100, 200, 300, 400], 'signups': [10, 22, 29, 41]})\ncorr = df['ad_spend'].corr(df['signups'])\nprint(f'Pearson correlation: {corr:.3f}')",
            "explanation": "Calculates strong positive linear correlation between advertising spend and signups.",
            "expected_output": "Pearson correlation: 0.998"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Concluding that variable A causes variable B based purely on correlation.",
                "truth": "Ignores confounding third variables and reverse causality.",
                "correction": "State correlations as associations, not causal proof."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Correlation",
              "Pearson",
              "Spearman",
              "Causation vs Correlation",
              "Correlation Matrix"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Evaluate linear and monotonic relationships between variables using correlation coefficients."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 376,
    "week_id": 54,
    "day_number": 5,
    "title": "Data Visualization Principles: Chart Selection, Matplotlib & Seaborn",
    "goal": "Master the grammar of graphics and data visualization: choosing the correct chart type (bar, line, scatter, boxplot), eliminating chart junk, building figures with Matplotlib, and statistical plotting with Seaborn.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Import matplotlib.pyplot as plt and seaborn as sns",
      "Understand chart selection heuristics"
    ],
    "recap_questions": [
      {
        "question": "When should you use a Bar Chart vs a Line Chart?",
        "answer": "Use Bar Charts for discrete categorical comparisons; use Line Charts to display continuous trends over time."
      },
      {
        "question": "What is Edward Tufte's 'Data-Ink Ratio'?",
        "answer": "The proportion of ink on a graphic devoted to displaying actual data information; maximizing the ratio means removing redundant borders, backgrounds, and chart junk."
      }
    ],
    "concepts": [
      {
        "id": "da_v2_w2d5_visualization_grammar",
        "title": "Chart Selection Heuristics & Edward Tufte's Data-Ink Ratio",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d4_correlation_analysis"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Effective data visualization communicates insights clearly without cognitive distortion. Chart selection depends on data dimensions: Bar charts for discrete categories, Line charts for continuous time trends, Scatter plots for bivariate correlations, and Box plots for distributions.",
              "Edward Tufte's Data-Ink Ratio dictates maximizing ink dedicated to data while stripping non-essential gridlines, 3D effects, and decorative chart junk."
            ],
            "analogy": "A clean chart is like a highway road sign: it delivers the essential navigation information in high contrast within a split-second glance without distracting billboards.",
            "key_principles": [
              "Bar: categorical comparison (always start baseline at 0).",
              "Line: trends over continuous time."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Bar: categorical comparison (always start baseline at 0)."
              },
              {
                "text": "Line: trends over continuous time."
              },
              {
                "text": "Scatter: correlation between two numeric variables."
              },
              {
                "text": "Boxplot: distribution and outliers across categories."
              }
            ]
          },
          {
            "type": "example",
            "title": "Chart Selection Decision Mapping",
            "code": "def pick_chart(data_type, objective):\n    if objective == 'trend_over_time': return 'Line Chart'\n    if objective == 'compare_categories': return 'Bar Chart'\n    if objective == 'distribution': return 'Box Plot / Histogram'\n    return 'Scatter Plot'\nprint('Recommended chart for monthly revenue:', pick_chart('timeseries', 'trend_over_time'))",
            "explanation": "Maps analytical objectives to appropriate chart types.",
            "expected_output": "Recommended chart for monthly revenue: Line Chart"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using 3D charts or exploding pie charts with 10+ slices.",
                "truth": "Distorts visual perception and makes angles impossible to compare accurately.",
                "correction": "Use 2D horizontal bar charts instead of cluttered pie charts."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Chart Selection",
              "Data-Ink Ratio",
              "Edward Tufte",
              "Chart Junk",
              "Visual Grammar"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Choose chart types matching data geometry and maximize the data-ink ratio."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d5_matplotlib_figures",
        "title": "Matplotlib Object-Oriented API: Figures, Axes & Subplots",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d5_visualization_grammar"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Matplotlib provides two interfaces: stateful pyplot (plt.plot) and the professional Object-Oriented (OO) API (fig, ax = plt.subplots()).",
              "The OO API provides explicit control over the Figure canvas and individual Axes subplots, allowing custom axis limits, ticks, legends, and multi-panel figures."
            ],
            "analogy": "The OO API is like an artist's studio: the Figure is the easel holding the canvas; the Axes are the individual drawing panels mounted onto the canvas.",
            "key_principles": [
              "fig, ax = plt.subplots() creates canvas and subplot axes.",
              "Use ax.set_title(), ax.set_xlabel(), ax.set_ylabel()."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "fig, ax = plt.subplots() creates canvas and subplot axes."
              },
              {
                "text": "Use ax.set_title(), ax.set_xlabel(), ax.set_ylabel()."
              },
              {
                "text": "Always call plt.tight_layout() to prevent label overlap."
              }
            ]
          },
          {
            "type": "example",
            "title": "Matplotlib Object-Oriented Plotting Pattern",
            "code": "import matplotlib.pyplot as plt\nfig, ax = plt.subplots(figsize=(6, 4))\nx = [1, 2, 3, 4]\ny = [10, 25, 40, 60]\nax.plot(x, y, marker='o', color='#1f77b4')\nax.set_title('Growth Trendline')\nprint(f'Figure created with 1 axes: {len(fig.axes)}')\nplt.close(fig)",
            "explanation": "Constructs figure and axis object using clean OO API.",
            "expected_output": "Figure created with 1 axes: 1"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Mixing stateful plt.title() calls with object-oriented ax methods.",
                "truth": "Leads to styling applied to wrong active axes in multi-panel plots.",
                "correction": "Standardize entirely on the Object-Oriented ax interface."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Matplotlib",
              "Figure",
              "Axes",
              "Subplots",
              "Object-Oriented API"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Build multi-panel visualizations using Matplotlib's explicit Object-Oriented API."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d5_seaborn_statistical_charts",
        "title": "Statistical Visualizations with Seaborn: Boxplots, Heatmaps & Pairplots",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d5_matplotlib_figures"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Seaborn is a high-level statistical visualization library integrated with Pandas DataFrames. It automatically computes error bars, confidence intervals, and categorical groupings.",
              "Key functions include sns.boxplot() for distribution comparisons, sns.heatmap() for correlation matrices, and sns.histplot() with KDE curves."
            ],
            "analogy": "Seaborn is like a professional graphic design agency built on top of Matplotlib: it applies cohesive color palettes and statistical computations in a single function call.",
            "key_principles": [
              "sns.boxplot() visualizes median and IQR fences across categories.",
              "sns.heatmap(df.corr(), annot=True) plots correlation matrices."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "sns.boxplot() visualizes median and IQR fences across categories."
              },
              {
                "text": "sns.heatmap(df.corr(), annot=True) plots correlation matrices."
              },
              {
                "text": "Pass data=df and column names as strings."
              }
            ]
          },
          {
            "type": "example",
            "title": "Seaborn Statistical Correlation Heatmap Pattern",
            "code": "import seaborn as sns\nimport pandas as pd\nimport matplotlib.pyplot as plt\ndf = pd.DataFrame({'A': [1, 2, 3], 'B': [3, 2, 1]})\ncorr = df.corr()\n# sns.heatmap(corr, annot=True, cmap='coolwarm')\nprint('Correlation Matrix computed for Heatmap:\\n', corr.to_string())",
            "explanation": "Calculates correlation matrix ready for Seaborn heatmap visualization.",
            "expected_output": "Correlation Matrix computed for Heatmap:\n      A    B\nA  1.0 -1.0\nB -1.0  1.0"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using rainbow color maps (jet) for numeric heatmaps.",
                "truth": "Creates artificial boundaries that mislead human visual perception.",
                "correction": "Use perceptually uniform colormaps like viridis, coolwarm, or blues."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Seaborn",
              "Boxplot",
              "Heatmap",
              "KDE Curve",
              "Statistical Visualization"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Generate statistical visualizations and correlation heatmaps with Seaborn."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 377,
    "week_id": 54,
    "day_number": 6,
    "title": "Business Intelligence Dashboards: Power BI Visualizations, DAX Measures & Executive Storytelling",
    "goal": "Master modern enterprise Business Intelligence: Power BI interface, Star Schema data modeling, authoring essential DAX measures (CALCULATE, SUM, DIVIDE, time intelligence heuristics), and executive visual storytelling.",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review dimensional modeling concepts (fact tables vs dimension tables)",
      "Understand row context vs filter context in analytical business intelligence"
    ],
    "recap_questions": [
      {
        "question": "What is the role of the CALCULATE function in Power BI DAX?",
        "answer": "CALCULATE evaluates an expression in a modified filter context, acting as the primary engine for custom business logic in Power BI."
      },
      {
        "question": "Why is the Star Schema the industry standard data model for Power BI?",
        "answer": "It minimizes relationship traversal paths, optimizes VertiPaq columnar compression, and ensures unambiguous filter propagation from 1-side dimension tables to *-side fact tables."
      }
    ],
    "concepts": [
      {
        "id": "da_v2_w2d6_powerbi_interface_star_schema",
        "title": "Power BI Desktop Architecture, Data Modeling & Star Schema",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "basic",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d5_seaborn_statistical_charts"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Power BI Desktop is the enterprise standard BI platform powered by the VertiPaq in-memory columnar database engine. Analytics begins with the Model View, establishing relationships between tables.",
              "The industry standard Star Schema separates centralized Fact tables (containing numerical transactions like Sales, Invoices) from surrounding Dimension tables (containing attributes like Customers, Products, Dates). Relationships must follow 1-to-many (1:*) cardinalities with single-direction filter propagation."
            ],
            "analogy": "A Star Schema is like a solar system: the massive Sun at the center is the Fact table (orders); the orbiting planets are Dimension tables (Customers, Stores, Dates) providing gravitational perspective.",
            "key_principles": [
              "Fact tables contain numeric keys and measurable metrics.",
              "Dimension tables contain descriptive textual attributes used for slicing."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Fact tables contain numeric keys and measurable metrics."
              },
              {
                "text": "Dimension tables contain descriptive textual attributes used for slicing."
              },
              {
                "text": "Always establish 1-to-many relationships (Dimension [1] -> Fact [*])."
              }
            ]
          },
          {
            "type": "example",
            "title": "Star Schema Relationship Modeling Pattern",
            "code": "# Star Schema Architecture Verification:\n# Dim_Customer [1] ------< (*) Fact_Sales\n# Dim_Product  [1] ------< (*) Fact_Sales\n# Dim_Date     [1] ------< (*) Fact_Sales\nprint('Star Schema: 3 Dimensions connected to 1 central Fact table')",
            "explanation": "Defines standard Star Schema relationships for enterprise Power BI models.",
            "expected_output": "Star Schema: 3 Dimensions connected to 1 central Fact table"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Creating bidirectional (cross-filtering) relationships between tables unnecessarily.",
                "truth": "Causes ambiguous filter paths, slow performance, and incorrect DAX measure totals.",
                "correction": "Keep relationship cross-filter direction set to Single (Dimension filters Fact)."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Power BI",
              "Star Schema",
              "Fact Table",
              "Dimension Table",
              "VertiPaq Engine"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Architect Power BI models using clean Star Schemas with 1-to-many single-direction relationships."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d6_dax_measures",
        "title": "Essential DAX Measures: CALCULATE, SUM, DIVIDE & Time Intelligence",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d6_powerbi_interface_star_schema"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "DAX (Data Analysis Expressions) is the formula language of Power BI. Unlike calculated columns (which consume disk memory), DAX Measures are evaluated dynamically at query time based on user filter context.",
              "CALCULATE(Expression, Filter1, ...) modifies the active filter context. DIVIDE(num, den, 0) handles zero division safely, while Time Intelligence heuristics (TOTALYTD, SAMEPERIODLASTYEAR) compute period-over-period growth."
            ],
            "analogy": "Filter Context in DAX is like wearing tinted sunglasses: when you click 'Year = 2024' on a slicer, every measure in the report recalculates through the 2024 lens; CALCULATE can swap the sunglasses on demand.",
            "key_principles": [
              "Measures evaluate dynamically at query time based on report filter context.",
              "DIVIDE(Numerator, Denominator, 0) prevents division-by-zero errors."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Measures evaluate dynamically at query time based on report filter context."
              },
              {
                "text": "DIVIDE(Numerator, Denominator, 0) prevents division-by-zero errors."
              },
              {
                "text": "CALCULATE modifies or overrides existing filter context."
              }
            ]
          },
          {
            "type": "example",
            "title": "Core DAX Measure Formulations",
            "code": "-- Total Revenue Measure\nTotal Revenue = SUM(Fact_Sales[Amount])\n\n-- Safe Profit Margin with DIVIDE\nProfit Margin = DIVIDE([Total Profit], [Total Revenue], 0)\n\n-- Filter Context Override with CALCULATE\nHigh Value Revenue = CALCULATE([Total Revenue], Fact_Sales[Amount] > 1000)\n\n-- Year-Over-Year Growth Heuristic\nSales YoY Growth = DIVIDE([Total Revenue] - [Sales SPLY], [Sales SPLY], 0)",
            "explanation": "Defines foundational DAX measures used across enterprise business dashboards.",
            "expected_output": "/* DAX Measures compiled in VertiPaq engine */"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Using calculated columns for aggregation metrics instead of DAX measures.",
                "truth": "Bloats file size in memory and cannot respond dynamically to slicer selections.",
                "correction": "Always use DAX Measures for aggregations and KPIs."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "DAX",
              "CALCULATE",
              "Filter Context",
              "DIVIDE",
              "Time Intelligence"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Author dynamic analytical metrics in Power BI using DAX measures and filter context modifiers."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d6_executive_storytelling",
        "title": "Executive Dashboard Design & Visual Storytelling Heuristics",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "intermediate",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d6_dax_measures"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "A business intelligence dashboard is not merely a collection of charts; it is a structured communication tool designed to drive executive decisions. Visual hierarchy places high-level KPI cards at the top-left (the natural F-pattern reading zone), followed by categorical breakdowns, and detailed drill-through tables at the bottom.",
              "Executive storytelling translates data variances into actionable strategic recommendations: explaining What happened, Why it happened, and What action leadership should take."
            ],
            "analogy": "An executive dashboard is like an automobile dashboard: speedometer and fuel gauge (KPI cards) are front and center; diagnostic warning lights illuminate only when action is needed.",
            "key_principles": [
              "Follow the 'F-Pattern' layout: high-level summary cards at top, details below.",
              "Maintain a coherent color palette: neutral grays for baseline data, vivid accent for alerts."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Follow the 'F-Pattern' layout: high-level summary cards at top, details below."
              },
              {
                "text": "Maintain a coherent color palette: neutral grays for baseline data, vivid accent for alerts."
              },
              {
                "text": "Every dashboard view must answer a specific business dilemma and suggest action."
              }
            ]
          },
          {
            "type": "example",
            "title": "Executive KPI Card and Layout Specification",
            "code": "dashboard_layout = {\n  'top_row': ['KPI: Total Revenue', 'KPI: MoM Growth %', 'KPI: Churn Rate %'],\n  'middle_row': ['Chart: Revenue by Region (Bar)', 'Chart: Monthly Trend (Line)'],\n  'bottom_row': ['Table: Top 10 Enterprise Account Details']\n}\nprint('Dashboard Visual Hierarchy:', dashboard_layout['top_row'])",
            "explanation": "Specifies clean F-pattern executive dashboard layout.",
            "expected_output": "Dashboard Visual Hierarchy: ['KPI: Total Revenue', 'KPI: MoM Growth %', 'KPI: Churn Rate %']"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Cramming 15 different chart types and vibrant rainbow colors into a single screen.",
                "truth": "Overwhelms users with cognitive fatigue, obscuring critical business signals.",
                "correction": "Limit dashboards to 4-6 focused visuals with clean visual hierarchy."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Visual Hierarchy",
              "Executive Storytelling",
              "KPI Cards",
              "F-Pattern",
              "Business Strategy"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Design executive dashboards that communicate actionable insights through clear visual hierarchy."
            ]
          }
        ]
      }
    ]
  },
  {
    "id": 378,
    "week_id": 54,
    "day_number": 7,
    "title": "Week 2 Assessment & Project: End-to-End Customer Churn Investigation & Executive Insight Report",
    "goal": "Execute an end-to-end descriptive and diagnostic customer churn investigation: audit churn across customer tenure cohorts and contract types, perform diagnostic cross-tabulation, quantify revenue risk, and deliver an executive report (strictly non-predictive).",
    "estimated_minutes": 150,
    "prepare_items": [
      "Review all 14 days of Data Analyst curriculum: metrics, SQL, Python, Pandas wrangling, EDA, visualization, and Power BI",
      "Load customer retention dataset"
    ],
    "recap_questions": [
      {
        "question": "Why is this churn project strictly descriptive and diagnostic rather than predictive?",
        "answer": "The project analyzes historical churn patterns and diagnoses root-cause cohorts (What happened & Why) without training predictive machine learning models."
      },
      {
        "question": "Which customer cohorts historically exhibit the highest churn vulnerability?",
        "answer": "Month-to-month contract customers in their first 0\u201312 months of tenure with high monthly charges."
      }
    ],
    "concepts": [
      {
        "id": "da_v2_w2d7_churn_data_prep",
        "title": "Churn Cohort Modeling & Customer Tenure Segmentation",
        "order_index": 1,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d6_executive_storytelling"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The Customer Churn Investigation begins with descriptive data preparation: validating customer identifiers, converting contract tenure into cohort bins (0-12 months, 13-24 months, 25-48 months, 49+ months), and checking missingness.",
              "Analysts calculate the overall baseline Churn Rate: (Cancelled Customers / Total Customer Base) * 100."
            ],
            "analogy": "Tenure cohort analysis is like inspecting a bridge: checking whether wear and tear occurs immediately during construction (onboarding) or after decades of traffic.",
            "key_principles": [
              "Segment continuous tenure into discrete analytical cohorts.",
              "Baseline Churn Rate = Total Churned / Total Customers."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Segment continuous tenure into discrete analytical cohorts."
              },
              {
                "text": "Baseline Churn Rate = Total Churned / Total Customers."
              }
            ]
          },
          {
            "type": "example",
            "title": "Tenure Cohort Binning and Churn Baseline",
            "code": "import pandas as pd\ndf = pd.DataFrame({\n  'tenure': [3, 14, 36, 60, 2, 8],\n  'churn': [1, 0, 0, 0, 1, 1]\n})\nbins = [0, 12, 24, 48, 100]\nlabels = ['0-12m', '13-24m', '25-48m', '49m+']\ndf['cohort'] = pd.cut(df['tenure'], bins=bins, labels=labels)\noverall_churn = df['churn'].mean() * 100\nprint(f'Overall Baseline Churn Rate: {overall_churn:.1f}%')",
            "explanation": "Segments customer tenure into cohorts and computes baseline churn rate.",
            "expected_output": "Overall Baseline Churn Rate: 50.0%"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Treating churn investigation as a machine learning prediction task.",
                "truth": "The task is diagnostic business analysis (evaluating historical cohorts), not model training.",
                "correction": "Focus on cohort cross-tabulation and root-cause drivers."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Cohort Analysis",
              "Tenure Binning",
              "Churn Rate",
              "Descriptive Analytics",
              "Baseline Metric"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Segment customer populations into tenure cohorts to measure baseline churn rates."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d7_diagnostic_cross_tab",
        "title": "Diagnostic Cross-Tabulation & Churn Driver Analysis",
        "order_index": 2,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d7_churn_data_prep"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "Diagnostic analytics answers 'Why did churn happen?' by cross-tabulating churn rates across multi-dimensional customer segments: Contract Type (Month-to-Month vs 1-Year vs 2-Year), Payment Method, Tech Support subscriptions, and Monthly Charges distribution.",
              "Analysis reveals that Month-to-Month contract holders exhibit drastically higher churn than multi-year contract holders."
            ],
            "analogy": "Diagnostic cross-tabulation is like a forensic autopsy: separating cases by lifestyle factors to identify the primary contributing cause of mortality.",
            "key_principles": [
              "pd.crosstab() computes percentage distributions across two categorical variables.",
              "Identify disproportionately vulnerable customer cohorts."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "pd.crosstab() computes percentage distributions across two categorical variables."
              },
              {
                "text": "Identify disproportionately vulnerable customer cohorts."
              }
            ]
          },
          {
            "type": "example",
            "title": "Diagnostic Cross-Tabulation Analysis",
            "code": "import pandas as pd\ndf = pd.DataFrame({\n  'contract': ['Month-to-Month', 'Month-to-Month', 'Two-Year', 'One-Year', 'Month-to-Month'],\n  'churn': ['Yes', 'Yes', 'No', 'No', 'No']\n})\nct = pd.crosstab(df['contract'], df['churn'], normalize='index') * 100\nprint('Churn Rate by Contract Type (%):')\nprint(ct[['Yes']].to_string())",
            "explanation": "Computes percentage churn rate cross-tabulated by contract duration.",
            "expected_output": "Churn Rate by Contract Type (%):\nchurn                 Yes\ncontract                 \nMonth-to-Month  66.666667\nOne-Year         0.000000\nTwo-Year         0.000000"
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Looking only at univariate distributions (churn overall) without cross-tabulating dimensions.",
                "truth": "Misses the root cause (e.g. month-to-month contracts driving 85% of all cancellations).",
                "correction": "Cross-tabulate churn across contract, tenure, and payment dimensions."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Diagnostic Analytics",
              "Cross-Tabulation",
              "crosstab",
              "Churn Drivers",
              "Contract Breakdown"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Diagnose root-cause churn drivers by cross-tabulating segments across contract and billing dimensions."
            ]
          }
        ]
      },
      {
        "id": "da_v2_w2d7_executive_retention_report",
        "title": "Revenue At Risk Quantification & Strategic Retention Recommendations",
        "order_index": 3,
        "estimated_minutes": 10,
        "difficulty": "advanced",
        "tier": "essential",
        "is_core": true,
        "prerequisites": [
          "da_v2_w2d7_diagnostic_cross_tab"
        ],
        "content_blocks": [
          {
            "type": "theory_deep_dive",
            "paragraphs": [
              "The analytical investigation concludes with quantifying Monthly Recurring Revenue (MRR) at risk and authoring strategic executive recommendations.",
              "The final report presents: 1) Executive Summary, 2) Primary Churn Drivers (Month-to-Month contract vulnerability in months 0-12), 3) Financial Impact ($MRR lost), and 4) Actionable Recommendations (onboarding incentives to convert month-to-month users to annual plans)."
            ],
            "analogy": "An executive report is like a briefing to a city mayor: describe the exact flood damage, explain the broken levy, quantify repair costs, and propose the reinforcement plan.",
            "key_principles": [
              "Quantify total revenue lost to churn (sum of monthly charges of churned accounts).",
              "Deliver concrete, actionable recommendations: contract migration incentives."
            ]
          },
          {
            "type": "points",
            "items": [
              {
                "text": "Quantify total revenue lost to churn (sum of monthly charges of churned accounts)."
              },
              {
                "text": "Deliver concrete, actionable recommendations: contract migration incentives."
              }
            ]
          },
          {
            "type": "example",
            "title": "Quantifying Revenue at Risk and Executive Summary",
            "code": "churned_mrr = 42500.0\ntotal_mrr = 280000.0\nmrr_loss_pct = (churned_mrr / total_mrr) * 100\nprint(f'Monthly Revenue Lost: ${churned_mrr:,.2f} ({mrr_loss_pct:.1f}% of total MRR)')\nprint('Recommendation: Implement 15% discount incentive for annual contract migration.')",
            "explanation": "Quantifies financial revenue impact and outputs executive strategy recommendation.",
            "expected_output": "Monthly Revenue Lost: $42,500.00 (15.2% of total MRR)\nRecommendation: Implement 15% discount incentive for annual contract migration."
          },
          {
            "type": "common_mistakes",
            "items": [
              {
                "misconception": "Ending an analytical report with charts but no concrete business recommendations.",
                "truth": "Leaves executives wondering 'So what do we do next?'",
                "correction": "Always provide clear, prioritized strategic retention recommendations backed by data."
              }
            ]
          },
          {
            "type": "key_terms",
            "items": [
              "Revenue at Risk",
              "MRR Impact",
              "Retention Strategy",
              "Executive Insight",
              "Capstone"
            ]
          },
          {
            "type": "summary",
            "items": [
              "Synthesize end-to-end analytical findings into a quantified executive retention report."
            ]
          }
        ]
      }
    ]
  }
]
