"""Phase 2B Practical Tasks: Data Analyst (Domain ID: 4, 14 Tasks across Days 1-14).

Institutional Quality Standards:
- Zero solution leakage: starter_code contains scaffolds, formulas/queries and # TODO action points.
- Modality: Spreadsheets, SQL queries, Data Analysis (NumPy, Pandas, EDA), and Dashboard design.
- Concrete verification criteria with explicit edge cases.
- Exactly 3 progressive hints per task (Conceptual, Strategy, Syntax/Clue).
- requires_concepts strictly mapped to active Phase 2A concept IDs for that day.
- Preserves Task ID 368 (student attempt historical integrity).
"""

DATA_ANALYST_TASKS_DATA = [
    # Day 1 (day_id: 365): Foundations of Analytics: Business Metrics, KPIs & The Analytics Lifecycle
    {
        "id": 368,
        "day_id": 365,
        "task_key": "task_d4_w1d1",
        "task_type": "data_analysis",
        "title": "SaaS Unit Economics & Core Financial KPI Calculation Engine",
        "order_index": 1,
        "requires_concepts": ["d4_w1d1_c1", "d4_w1d1_c2", "d4_w1d1_c3", "d4_w1d1_c4"],
        "statement": """### Scenario
As a business data analyst at a growth-stage B2B SaaS startup, the executive leadership team requires a diagnostic KPI model. Before presenting at the upcoming quarterly board meeting, you must calculate critical SaaS health metrics: Customer Acquisition Cost (CAC), Customer Lifetime Value (LTV), LTV-to-CAC Ratio, and Monthly Logo Churn Rate.

### Learning Objective
Analyze core business finance metrics, understand SaaS unit economics, and compute financial health indicators from raw operational telemetry.

### Prerequisites
- CAC = Total Sales & Marketing Expenses / New Customers Acquired
- Churn Rate = Customers Lost During Period / Customers at Start of Period
- Average Revenue Per User (ARPU) = Total MRR / Active Customers
- Customer Lifetime Value (LTV) = ARPU / Customer Churn Rate
- Healthy SaaS benchmark: LTV:CAC >= 3.0

### Requirements
Implement the function `calculate_saas_metrics(data)`:
`data` is a dictionary:
```python
{
    "marketing_spend": 50000.0,
    "sales_spend": 30000.0,
    "new_customers": 400,
    "start_customers": 2000,
    "lost_customers": 100,
    "mrr": 200000.0
}
```
Compute and return a dictionary formatted with rounded values (2 decimal places):
1. `cac`: Total acquisition cost per customer (`(marketing_spend + sales_spend) / new_customers`).
2. `churn_rate`: Percentage of customers churned (`lost_customers / start_customers`), rounded to 4 decimals (e.g. 0.0500).
3. `arpu`: Average monthly revenue per starting customer (`mrr / start_customers`).
4. `ltv`: Customer lifetime value (`arpu / churn_rate`).
5. `ltv_cac_ratio`: Ratio of LTV to CAC (`ltv / cac`), rounded to 2 decimals.
6. `is_healthy`: Boolean, `True` if `ltv_cac_ratio >= 3.0`, else `False`.

### Constraints & Edge Cases
- If `new_customers <= 0` or `start_customers <= 0` or `lost_customers <= 0`, raise `ValueError("Invalid operational metrics")`.
- Format all floats to 2 decimal places except `churn_rate` (4 decimal places).

### Deliverable
A Python function `calculate_saas_metrics` returning the verified unit economics dictionary.""",
        "verification_criteria": "Verifies accurate calculation of CAC, churn rate, ARPU, LTV, and LTV:CAC ratio benchmarks.",
        "starter_code": """def calculate_saas_metrics(data: dict) -> dict:
    # TODO: Validate input numbers > 0
    # TODO: Calculate CAC: (marketing_spend + sales_spend) / new_customers
    # TODO: Calculate churn_rate: lost_customers / start_customers
    # TODO: Calculate arpu: mrr / start_customers
    # TODO: Calculate ltv: arpu / churn_rate
    # TODO: Calculate ltv_cac_ratio and determine is_healthy (>= 3.0)
    return {}
""",
        "reference_solution": """def calculate_saas_metrics(data: dict) -> dict:
    if (data.get("new_customers", 0) <= 0 or
        data.get("start_customers", 0) <= 0 or
        data.get("lost_customers", 0) <= 0):
        raise ValueError("Invalid operational metrics")

    total_acq_spend = data["marketing_spend"] + data["sales_spend"]
    cac = round(total_acq_spend / data["new_customers"], 2)
    churn_rate = round(data["lost_customers"] / data["start_customers"], 4)
    arpu = round(data["mrr"] / data["start_customers"], 2)
    ltv = round(arpu / churn_rate, 2)
    ltv_cac_ratio = round(ltv / cac, 2)
    is_healthy = ltv_cac_ratio >= 3.0

    return {
        "cac": cac,
        "churn_rate": churn_rate,
        "arpu": arpu,
        "ltv": ltv,
        "ltv_cac_ratio": ltv_cac_ratio,
        "is_healthy": is_healthy
    }

if __name__ == "__main__":
    test_data = {
        "marketing_spend": 50000.0,
        "sales_spend": 30000.0,
        "new_customers": 400,
        "start_customers": 2000,
        "lost_customers": 100,
        "mrr": 200000.0
    }
    print(calculate_saas_metrics(test_data))
""",
        "expected_output": """{'cac': 200.0, 'churn_rate': 0.05, 'arpu': 100.0, 'ltv': 2000.0, 'ltv_cac_ratio': 10.0, 'is_healthy': True}""",
        "hints": [
            {"hint_level": 1, "content": "CAC represents total acquisition costs (Sales + Marketing) divided by the number of new customers acquired in that period."},
            {"hint_level": 2, "content": "ARPU is calculated as total Monthly Recurring Revenue (MRR) divided by total active customers at the start of the period."},
            {"hint_level": 3, "content": "LTV is ARPU divided by the churn rate. An LTV:CAC ratio >= 3.0 indicates strong unit economic health."}
        ]
    },

    # Day 2 (day_id: 366): Advanced Spreadsheet Modeling: Dynamic Formulas & Logic (IF, AND, OR)
    {
        "id": 369,
        "day_id": 366,
        "task_key": "task_d4_w1d2",
        "task_type": "spreadsheet_analysis",
        "title": "Spreadsheet Tiered Sales Commission Model with Dynamic Logical Formulas",
        "order_index": 1,
        "requires_concepts": ["da_v2_w1d2_cell_referencing", "da_v2_w1d2_logical_functions", "da_v2_w1d2_nested_logic"],
        "statement": """### Scenario
The sales operations department uses a master Excel workbook to calculate quarterly bonuses. Representatives qualify for tiered commission rates based on deal size and customer satisfaction scores (CSAT). You must write an Excel formula model that applies tiered rates and awards accelerators for high-performing reps.

### Learning Objective
Master spreadsheet cell referencing (`$A$1` absolute vs `A1` relative), logical functions (`IF`, `AND`, `OR`), and nested conditional formulas to build robust financial models.

### Business Rules & Table Layout
Data row 2:
- Cell `B2`: Sales Revenue ($)
- Cell `C2`: CSAT Score (1 to 5)
- Cell `D2`: New Enterprise Client (TRUE/FALSE)

Commission Tiers:
- Tier 1: Sales <= $50,000 -> 5% base commission.
- Tier 2: $50,000 < Sales <= $100,000 -> 8% base commission.
- Tier 3: Sales > $100,000 -> 12% base commission.

Bonus Accelerator:
- An additional 2.5% bonus is added to the base rate IF:
  `CSAT >= 4.5` AND (Sales > $80,000 OR `New Enterprise Client = TRUE`).

### Requirements
1. Construct the Excel formula for the **Effective Commission Rate** in cell `E2`.
2. Construct the Excel formula for the **Total Commission Payout ($)** in cell `F2`.
3. Provide the exact formula text starting with `=`.

### Constraints & Edge Cases
- Use standard Excel formula syntax: uppercase function names (`IF`, `AND`, `OR`).
- Use relative row referencing (`B2`, `C2`, `D2`) so the formula can be dragged down across rows.

### Deliverable
Enter the exact spreadsheet formulas for E2 and F2.""",
        "verification_criteria": "Verifies correct nested IF tiering logic, compound AND/OR condition evaluation, and payout formula.",
        "starter_code": """# TODO: Type your Excel formulas below starting with '=':
# E2 (Effective Commission Rate):
# F2 (Total Payout):
""",
        "reference_solution": """E2: =IF(B2>100000, 0.12, IF(B2>50000, 0.08, 0.05)) + IF(AND(C2>=4.5, OR(B2>80000, D2=TRUE)), 0.025, 0)
F2: =B2 * E2""",
        "expected_output": """E2: =IF(B2>100000, 0.12, IF(B2>50000, 0.08, 0.05)) + IF(AND(C2>=4.5, OR(B2>80000, D2=TRUE)), 0.025, 0)
F2: =B2 * E2""",
        "hints": [
            {"hint_level": 1, "content": "For tiered rates, evaluate from highest to lowest: IF(B2>100000, 0.12, IF(B2>50000, 0.08, 0.05))."},
            {"hint_level": 2, "content": "Combine the accelerator condition using IF(AND(C2>=4.5, OR(B2>80000, D2=TRUE)), 0.025, 0)."},
            {"hint_level": 3, "content": "Add the base rate and the accelerator bonus together for E2, and simply multiply B2 * E2 in F2."}
        ]
    },

    # Day 3 (day_id: 367): Advanced Lookups & Cleaning: XLOOKUP, INDEX/MATCH & Text Manipulation
    {
        "id": 370,
        "day_id": 367,
        "task_key": "task_d4_w1d3",
        "task_type": "spreadsheet_analysis",
        "title": "Spreadsheet Two-Way Matrix Lookup with INDEX/MATCH & Modern XLOOKUP",
        "order_index": 1,
        "requires_concepts": ["da_v2_w1d3_xlookup_index_match", "da_v2_w1d3_text_cleaning", "da_v2_w1d3_data_reconciliation"],
        "statement": """### Scenario
In supply chain pricing, freight shipping costs vary across both geographic shipping zones (rows) and weight classes (columns). Traditional `VLOOKUP` cannot dynamically locate columns or look to the left. You must build a two-way dynamic lookup model using both the modern `XLOOKUP` and classical `INDEX/MATCH/MATCH` architectures.

### Learning Objective
Master two-way matrix lookups, understand why `INDEX/MATCH` outperforms `VLOOKUP`, utilize modern nested `XLOOKUP`, and clean messy input keys with `TRIM` and `UPPER`.

### Matrix Grid Layout
Sheet `RateCard`:
- Cells `$B$1:$E$1`: Weight headers `["Under 5kg", "5-20kg", "21-50kg", "50kg+"]`
- Cells `$A$2:$A$6`: Zone headers `["Zone 1", "Zone 2", "Zone 3", "Zone 4", "Zone 5"]`
- Cells `$B$2:$E$6`: Rate matrix ($ values)

Order Entry (Row 10):
- Cell `A10`: Raw Zone text (e.g. `" zone 2 "`)
- Cell `B10`: Target Weight class (e.g. `"5-20kg"`)

### Requirements
1. Formula 1 (Classical Two-Way Lookup using `INDEX` and two `MATCH` calls):
   - In cell `C10`, write the formula to retrieve the rate from `$B$2:$E$6`. Clean the zone lookup value with `TRIM(UPPER(A10))` and match against cleaned zones or match case-insensitively.
2. Formula 2 (Modern Nested `XLOOKUP`):
   - In cell `D10`, write an equivalent nested `XLOOKUP` retrieving the rate row and column.

### Constraints & Edge Cases
- Use exact match parameters (`0` for `MATCH`, or default exact match for `XLOOKUP`).
- Use absolute references (`$`) on the lookup ranges.

### Deliverable
Enter both exact spreadsheet formulas.""",
        "verification_criteria": "Verifies dynamic two-way table lookups using both INDEX/MATCH/MATCH and nested XLOOKUP.",
        "starter_code": """# TODO: Type your lookup formulas below starting with '=':
# C10 (INDEX/MATCH):
# D10 (Nested XLOOKUP):
""",
        "reference_solution": """C10: =INDEX(RateCard!$B$2:$E$6, MATCH(TRIM(A10), RateCard!$A$2:$A$6, 0), MATCH(B10, RateCard!$B$1:$E$1, 0))
D10: =XLOOKUP(TRIM(A10), RateCard!$A$2:$A$6, XLOOKUP(B10, RateCard!$B$1:$E$1, RateCard!$B$2:$E$6))""",
        "expected_output": """C10: =INDEX(RateCard!$B$2:$E$6, MATCH(TRIM(A10), RateCard!$A$2:$A$6, 0), MATCH(B10, RateCard!$B$1:$E$1, 0))
D10: =XLOOKUP(TRIM(A10), RateCard!$A$2:$A$6, XLOOKUP(B10, RateCard!$B$1:$E$1, RateCard!$B$2:$E$6))""",
        "hints": [
            {"hint_level": 1, "content": "INDEX(array, row_num, col_num) takes two coordinates. You can compute row_num with MATCH(zone) and col_num with MATCH(weight)."},
            {"hint_level": 2, "content": "Wrap the lookup value in TRIM(A10) to remove leading and trailing whitespace that breaks exact matching."},
            {"hint_level": 3, "content": "Nested XLOOKUP: XLOOKUP(zone, zones, XLOOKUP(weight, weights, rates)) where the inner XLOOKUP returns the matching column array."}
        ]
    },

    # Day 4 (day_id: 368): Relational Databases for Analysts: Tables, Primary Keys & SQL Query Basics
    {
        "id": 371,
        "day_id": 368,
        "task_key": "task_d4_w1d4",
        "task_type": "sql_query",
        "title": "Defensive SQL Customer Query: Filtering, Sorting & Three-Valued Logic NULL Handling",
        "order_index": 1,
        "requires_concepts": ["da_v2_w1d4_tables_keys", "da_v2_w1d4_sql_select_filter", "da_v2_w1d4_data_types_nulls"],
        "statement": """### Scenario
In a business intelligence database, a customer marketing segment query returned inaccurate audience counts because the analyst wrote `WHERE referral_code != 'HOLIDAY25'`, which silently eliminated customers where `referral_code IS NULL` due to SQL's three-valued logic (`TRUE`, `FALSE`, `UNKNOWN`). You must author a clean query that correctly handles missing values.

### Learning Objective
Master basic SQL queries (`SELECT`, column aliasing, `WHERE` clauses, `IN`, `BETWEEN`), understand SQL Three-Valued Logic, and filter `NULL` values defensively.

### Schema: `customers`
```sql
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    country_code VARCHAR(3) NOT NULL,
    account_status VARCHAR(20) NOT NULL,
    lifetime_orders INTEGER DEFAULT 0,
    referral_code VARCHAR(50), -- CAN BE NULL
    signup_date DATE NOT NULL
);
```

### Requirements
Write a single SQL `SELECT` statement that:
1. Returns `customer_id`, `full_name`, `country_code`, and `lifetime_orders`.
2. Filters for customers where:
   - `account_status` is either `'ACTIVE'` or `'PENDING'` (use `IN`).
   - `country_code` is in `('US', 'CA', 'GB')`.
   - `lifetime_orders` is between 5 and 50 inclusive (use `BETWEEN`).
   - `referral_code` is NOT equal to `'VIP_EXCLUDE'` OR is `NULL` (defensively preserve `NULL` values).
3. Orders results by `lifetime_orders` DESC, then `full_name` ASC.

### Constraints & Edge Cases
- Must handle `NULL` in `referral_code` correctly: `(referral_code IS NULL OR referral_code != 'VIP_EXCLUDE')`.
- Use ANSI standard SQL syntax.

### Deliverable
A single ANSI SQL query fulfilling all requirements.""",
        "verification_criteria": "Verifies correct IN and BETWEEN filters, three-valued logic NULL safety, and multi-column ordering.",
        "starter_code": """-- Write your SQL query below:
SELECT
    -- TODO: Select required columns
FROM customers
WHERE
    -- TODO: Apply defensive filter conditions
ORDER BY
    -- TODO: Order by lifetime_orders DESC, full_name ASC
;
""",
        "reference_solution": """SELECT
    customer_id,
    full_name,
    country_code,
    lifetime_orders
FROM customers
WHERE account_status IN ('ACTIVE', 'PENDING')
  AND country_code IN ('US', 'CA', 'GB')
  AND lifetime_orders BETWEEN 5 AND 50
  AND (referral_code IS NULL OR referral_code != 'VIP_EXCLUDE')
ORDER BY lifetime_orders DESC, full_name ASC;
""",
        "expected_output": """customer_id | full_name   | country_code | lifetime_orders
105         | Alice Smith | US           | 42
112         | Bob Miller  | CA           | 28
101         | David Clark | GB           | 15""",
        "hints": [
            {"hint_level": 1, "content": "In SQL, comparing NULL with any value using '!=' evaluates to UNKNOWN, which WHERE treats as false."},
            {"hint_level": 2, "content": "Always group the referral code condition: (referral_code IS NULL OR referral_code != 'VIP_EXCLUDE') inside parentheses."},
            {"hint_level": 3, "content": "Use BETWEEN 5 AND 50 for the order range, which is inclusive of both endpoints."}
        ]
    },

    # Day 5 (day_id: 369): SQL Aggregation & Grouping: COUNT, SUM, AVG, GROUP BY & HAVING
    {
        "id": 372,
        "day_id": 369,
        "task_key": "task_d4_w1d5",
        "task_type": "sql_query",
        "title": "Regional Product Category Sales Aggregation & High-Volume HAVING Filter",
        "order_index": 1,
        "requires_concepts": ["da_v2_w1d5_aggregate_functions", "da_v2_w1d5_group_by_mechanics", "da_v2_w1d5_having_vs_where"],
        "statement": """### Scenario
The executive merchandising director needs to identify profitable product categories across sales regions. Non-analysts frequently confuse `WHERE` (which filters raw rows before aggregation) with `HAVING` (which filters grouped aggregate buckets). You must construct a query calculating transaction metrics and filtering for high-performing category segments.

### Learning Objective
Master SQL aggregate functions (`COUNT`, `SUM`, `AVG`, `ROUND`), understand `GROUP BY` execution order, and apply `HAVING` to filter aggregated metric values.

### Schema: `order_items`
```sql
CREATE TABLE order_items (
    item_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL,
    sales_region VARCHAR(50) NOT NULL,
    category VARCHAR(50) NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price NUMERIC(10, 2) NOT NULL,
    discount_pct NUMERIC(5, 2) DEFAULT 0.0,
    is_returned BOOLEAN DEFAULT FALSE
);
```

### Requirements
Write a SQL query that:
1. Excludes returned orders (`is_returned = FALSE`).
2. Groups by `sales_region` and `category`.
3. Calculates:
   - `total_units_sold`: Sum of `quantity`.
   - `total_net_revenue`: Sum of `(quantity * unit_price * (1 - discount_pct))`, rounded to 2 decimal places.
   - `avg_order_value`: Average of `(quantity * unit_price * (1 - discount_pct))`, rounded to 2 decimal places.
4. Uses `HAVING` to filter for segments where:
   - `total_units_sold >= 100` AND `total_net_revenue >= 5000.00`.
5. Orders by `total_net_revenue` DESC.

### Constraints & Edge Cases
- `is_returned` must be filtered in the `WHERE` clause, NOT in `HAVING`.
- All monetary columns must be rounded to 2 decimals using `ROUND(..., 2)`.

### Deliverable
A single ANSI SQL query fulfilling all requirements.""",
        "verification_criteria": "Verifies correct row filtering in WHERE vs aggregate filtering in HAVING, and accurate revenue calculations.",
        "starter_code": """-- Write your SQL query below:
SELECT
    -- TODO: Select region, category, sum of quantity, net revenue, and avg order value
FROM order_items
WHERE
    -- TODO: Filter out returned orders
GROUP BY
    -- TODO: Group by region and category
HAVING
    -- TODO: Filter segments with total units >= 100 and revenue >= 5000.00
ORDER BY
    -- TODO: Order by total_net_revenue DESC
;
""",
        "reference_solution": """SELECT
    sales_region,
    category,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(quantity * unit_price * (1 - discount_pct)), 2) AS total_net_revenue,
    ROUND(AVG(quantity * unit_price * (1 - discount_pct)), 2) AS avg_order_value
FROM order_items
WHERE is_returned = FALSE
GROUP BY sales_region, category
HAVING SUM(quantity) >= 100
   AND SUM(quantity * unit_price * (1 - discount_pct)) >= 5000.00
ORDER BY total_net_revenue DESC;
""",
        "expected_output": """sales_region | category    | total_units_sold | total_net_revenue | avg_order_value
North America| Electronics | 450              | 42500.00          | 283.33
Europe       | Furniture   | 180              | 14200.50          | 197.23
North America| Office      | 320              | 8640.00           | 72.00""",
        "hints": [
            {"hint_level": 1, "content": "WHERE filters rows before they are grouped. HAVING filters grouped rows after aggregation."},
            {"hint_level": 2, "content": "Compute net price per item as quantity * unit_price * (1 - discount_pct)."},
            {"hint_level": 3, "content": "In the HAVING clause, write aggregate expressions like SUM(quantity) >= 100 and SUM(...) >= 5000.00."}
        ]
    },

    # Day 6 (day_id: 370): Multi-Table SQL Analysis: INNER JOIN, LEFT JOIN & Data Reconciliation
    {
        "id": 373,
        "day_id": 370,
        "task_key": "task_d4_w1d6",
        "task_type": "sql_query",
        "title": "Payment Reconciliation & Unmatched Transaction Discrepancy SQL Audit",
        "order_index": 1,
        "requires_concepts": ["da_v2_w1d6_inner_join", "da_v2_w1d6_left_join_nulls", "da_v2_w1d6_reconciliation_audit"],
        "statement": """### Scenario
The finance accounting team is performing month-end audit reconciliation between the internal checkout `orders` ledger and the external payment gateway `settlements` log. Unsettled orders, chargeback discrepancies, and orphaned settlements must be pinpointed using relational join techniques.

### Learning Objective
Master table joins (`INNER JOIN`, `LEFT JOIN`, `FULL OUTER JOIN`), identify orphaned records using `WHERE foreign_key IS NULL`, and calculate reconciliation variance.

### Schemas
`orders`:
- `order_id` (PK, INTEGER)
- `order_number` (VARCHAR)
- `order_amount` (NUMERIC(10, 2))
- `order_date` (DATE)

`gateway_settlements`:
- `settlement_id` (PK, INTEGER)
- `order_id` (FK, INTEGER, nullable)
- `settled_amount` (NUMERIC(10, 2))
- `payout_status` (VARCHAR: `'SETTLED'`, `'FAILED'`, `'PENDING'`)

### Requirements
Write a SQL query that reconciles every order with its settlement record:
1. Perform a `LEFT JOIN` from `orders` to `gateway_settlements` on `orders.order_id = gateway_settlements.order_id`.
2. Return:
   - `order_number`
   - `order_amount`
   - `settled_amount`: Use `COALESCE(settled_amount, 0.00)`
   - `variance`: `(order_amount - COALESCE(settled_amount, 0.00))`
   - `audit_flag`:
     - If `settlement_id IS NULL`: `'UNSETTLED_ORDER'`
     - Else if `order_amount != settled_amount`: `'AMOUNT_MISMATCH'`
     - Else: `'RECONCILED'`
3. Filter to only return rows where `audit_flag != 'RECONCILED'`.
4. Order by `variance` DESC.

### Constraints & Edge Cases
- Use `CASE WHEN ... THEN ... END` to generate `audit_flag`.
- Ensure variance is formatted to 2 decimals.

### Deliverable
A single ANSI SQL query identifying reconciliation discrepancies.""",
        "verification_criteria": "Verifies correct LEFT JOIN with NULL detection, discrepancy categorization via CASE expression, and variance calculation.",
        "starter_code": """-- Write your SQL reconciliation query below:
SELECT
    -- TODO: Select order_number, order_amount, coalesce settled_amount, variance, and audit_flag CASE
FROM orders o
LEFT JOIN gateway_settlements gs
    ON o.order_id = gs.order_id
-- TODO: Filter for discrepancies and order by variance DESC
;
""",
        "reference_solution": """SELECT
    o.order_number,
    o.order_amount,
    COALESCE(gs.settled_amount, 0.00) AS settled_amount,
    ROUND(o.order_amount - COALESCE(gs.settled_amount, 0.00), 2) AS variance,
    CASE
        WHEN gs.settlement_id IS NULL THEN 'UNSETTLED_ORDER'
        WHEN o.order_amount != gs.settled_amount THEN 'AMOUNT_MISMATCH'
        ELSE 'RECONCILED'
    END AS audit_flag
FROM orders o
LEFT JOIN gateway_settlements gs
    ON o.order_id = gs.order_id
WHERE gs.settlement_id IS NULL
   OR o.order_amount != gs.settled_amount
ORDER BY variance DESC;
""",
        "expected_output": """order_number | order_amount | settled_amount | variance | audit_flag
ORD-902      | 250.00       | 0.00           | 250.00   | UNSETTLED_ORDER
ORD-811      | 150.00       | 135.00         | 15.00    | AMOUNT_MISMATCH""",
        "hints": [
            {"hint_level": 1, "content": "A LEFT JOIN preserves all rows from the left table (orders). Unmatched rows have NULL in all settlement columns."},
            {"hint_level": 2, "content": "Use CASE WHEN gs.settlement_id IS NULL THEN 'UNSETTLED_ORDER' to identify orders missing from the settlement gateway."},
            {"hint_level": 3, "content": "Filter out reconciled rows in WHERE with: WHERE gs.settlement_id IS NULL OR o.order_amount != gs.settled_amount."}
        ]
    },

    # Day 7 (day_id: 371): Week 1 Assessment & Project: E-Commerce Sales Performance SQL & Excel Audit
    {
        "id": 374,
        "day_id": 371,
        "task_key": "task_d4_w1d7",
        "task_type": "data_analysis",
        "title": "Week 1 Capstone Project: E-Commerce Multi-Channel Sales Performance & Revenue Audit",
        "order_index": 1,
        "requires_concepts": ["da_v2_w1d7_audit_schema", "da_v2_w1d7_sales_kpis", "da_v2_w1d7_reconciliation_report"],
        "statement": """### Scenario
As the Week 1 Capstone Project, you are conducting a full operational performance audit across multiple sales channels (Direct Web, Amazon Marketplace, Wholesale Partners). You must extract raw transaction records, reconcile channel platform fees, calculate net profit margins per channel, and identify top sales leakage factors.

### Learning Objective
Integrate spreadsheet modeling, relational SQL querying, and financial reconciliation into an executive sales performance audit.

### Prerequisites
- Gross Revenue = Total Order Sales
- Net Revenue = Gross Revenue - Returns - Channel Fees
- Profit Margin % = (Net Revenue - Cost of Goods Sold) / Gross Revenue * 100

### Channel Performance Data
```python
channel_data = [
    {"channel": "Direct Web", "gross_sales": 120000.0, "cogs": 45000.0, "fees": 3600.0, "returns": 6000.0},
    {"channel": "Amazon", "gross_sales": 250000.0, "cogs": 95000.0, "fees": 37500.0, "returns": 22000.0},
    {"channel": "Wholesale", "gross_sales": 80000.0, "cogs": 48000.0, "fees": 1600.0, "returns": 1000.0}
]
```

### Requirements
Implement the function `audit_channel_performance(channel_data)`:
1. For each channel, compute:
   - `net_revenue`: `gross_sales - returns - fees`
   - `gross_profit`: `net_revenue - cogs`
   - `profit_margin_pct`: `round((gross_profit / gross_sales) * 100, 2)`
2. Compute overall portfolio summary:
   - `total_gross_sales`: Sum of all `gross_sales`.
   - `total_net_revenue`: Sum of all `net_revenue`.
   - `overall_profit_margin_pct`: Overall `(total_gross_profit / total_gross_sales) * 100` rounded to 2 decimals.
   - `best_margin_channel`: Name of channel with highest `profit_margin_pct`.
3. Return a dictionary containing `"channels"` list and `"summary"` object.

### Constraints & Edge Cases
- All float values must be rounded to 2 decimal places.
- Preserve channel ordering as provided in input.

### Deliverable
A Python function `audit_channel_performance` returning the complete audit analysis.""",
        "verification_criteria": "Verifies multi-channel net revenue calculation, fee and return deductions, and portfolio margin synthesis.",
        "starter_code": """def audit_channel_performance(channel_data: list) -> dict:
    # TODO: Iterate over channels and calculate net_revenue, gross_profit, profit_margin_pct
    # TODO: Calculate portfolio total gross, total net, overall margin %, and best channel
    # TODO: Return formatted dictionary
    return {}
""",
        "reference_solution": """def audit_channel_performance(channel_data: list) -> dict:
    channels_result = []
    tot_gross = 0.0
    tot_net = 0.0
    tot_profit = 0.0
    best_channel = None
    best_margin = -float("inf")

    for ch in channel_data:
        gross = ch["gross_sales"]
        net = round(gross - ch["returns"] - ch["fees"], 2)
        profit = round(net - ch["cogs"], 2)
        margin = round((profit / gross) * 100, 2)

        if margin > best_margin:
            best_margin = margin
            best_channel = ch["channel"]

        tot_gross += gross
        tot_net += net
        tot_profit += profit

        channels_result.append({
            "channel": ch["channel"],
            "net_revenue": net,
            "gross_profit": profit,
            "profit_margin_pct": margin
        })

    overall_margin = round((tot_profit / tot_gross) * 100, 2)

    return {
        "channels": channels_result,
        "summary": {
            "total_gross_sales": round(tot_gross, 2),
            "total_net_revenue": round(tot_net, 2),
            "overall_profit_margin_pct": overall_margin,
            "best_margin_channel": best_channel
        }
    }

if __name__ == "__main__":
    sample = [
        {"channel": "Direct Web", "gross_sales": 120000.0, "cogs": 45000.0, "fees": 3600.0, "returns": 6000.0},
        {"channel": "Amazon", "gross_sales": 250000.0, "cogs": 95000.0, "fees": 37500.0, "returns": 22000.0},
        {"channel": "Wholesale", "gross_sales": 80000.0, "cogs": 48000.0, "fees": 1600.0, "returns": 1000.0}
    ]
    print(audit_channel_performance(sample))
""",
        "expected_output": """{'channels': [{'channel': 'Direct Web', 'net_revenue': 110400.0, 'gross_profit': 65400.0, 'profit_margin_pct': 54.5}, {'channel': 'Amazon', 'net_revenue': 190500.0, 'gross_profit': 95500.0, 'profit_margin_pct': 38.2}, {'channel': 'Wholesale', 'net_revenue': 77400.0, 'gross_profit': 29400.0, 'profit_margin_pct': 36.75}], 'summary': {'total_gross_sales': 450000.0, 'total_net_revenue': 378300.0, 'overall_profit_margin_pct': 42.29, 'best_margin_channel': 'Direct Web'}}""",
        "hints": [
            {"hint_level": 1, "content": "Net revenue is what remains after subtracting customer returns and platform processing fees from gross sales."},
            {"hint_level": 2, "content": "Profit margin percentage is (gross_profit / gross_sales) * 100."},
            {"hint_level": 3, "content": "Track the highest margin across iterations to identify best_margin_channel."}
        ]
    },

    # Day 8 (day_id: 372): Python for Analytics I: Python Syntax Refresher, Jupyter & NumPy Arrays
    {
        "id": 375,
        "day_id": 372,
        "task_key": "task_d4_w2d1",
        "task_type": "write_code",
        "title": "Vectorized Financial Portfolio Return & Volatility Computation with NumPy",
        "order_index": 1,
        "requires_concepts": ["da_v2_w2d1_jupyter_numpy", "da_v2_w2d1_vectorized_operations", "da_v2_w2d1_array_indexing"],
        "statement": """### Scenario
In quantitative risk analytics, calculating portfolio returns and volatility across thousands of asset price simulations with Python `for` loops is excessively slow. You must implement high-performance vectorized matrix computations using NumPy arrays, computing weighted expected portfolio returns and portfolio variance.

### Learning Objective
Master NumPy array creation, multidimensional indexing, broadcasting, vectorized math operations (`np.dot`, `np.sqrt`), and covariance matrix multiplication.

### Prerequisites
- Expected Portfolio Return = `w^T * r` (dot product of weights and mean asset returns)
- Portfolio Variance = `w^T * Sigma * w` (where `Sigma` is asset covariance matrix)
- Annualized Volatility = `sqrt(Portfolio Variance) * sqrt(252)`

### Requirements
Implement the function `calculate_portfolio_metrics(weights, returns, cov_matrix)`:
- `weights`: 1D NumPy array of asset weights summing to 1.0 (shape: `(N,)`).
- `returns`: 1D NumPy array of annualized mean returns per asset (shape: `(N,)`).
- `cov_matrix`: 2D NumPy array of asset return covariances (shape: `(N, N)`).
Compute and return a dictionary:
1. `expected_return`: Vectorized dot product `np.dot(weights, returns)`, rounded to 4 decimals.
2. `variance`: Quadratic form `np.dot(weights.T, np.dot(cov_matrix, weights))`, rounded to 6 decimals.
3. `volatility`: `np.sqrt(variance)`, rounded to 4 decimals.
4. `sharpe_ratio`: `round((expected_return - 0.02) / volatility, 2)` (assuming 2% risk-free rate).

### Constraints & Edge Cases
- Do not use explicit Python `for` loops; must use vectorized NumPy operations.
- Verify `np.isclose(np.sum(weights), 1.0)`. If not, raise `ValueError("Weights must sum to 1.0")`.

### Deliverable
A Python function `calculate_portfolio_metrics` utilizing vectorized NumPy calculations.""",
        "verification_criteria": "Verifies vectorized array operations without Python loops, matrix multiplication with np.dot, and Sharpe ratio calculation.",
        "starter_code": """import numpy as np

def calculate_portfolio_metrics(weights: np.ndarray, returns: np.ndarray, cov_matrix: np.ndarray) -> dict:
    # TODO: Verify weights sum to 1.0 using np.isclose
    # TODO: Calculate expected return via np.dot(weights, returns)
    # TODO: Calculate variance via np.dot(weights, np.dot(cov_matrix, weights))
    # TODO: Calculate volatility = np.sqrt(variance)
    # TODO: Calculate Sharpe ratio = (expected_return - 0.02) / volatility
    return {}
""",
        "reference_solution": """import numpy as np

def calculate_portfolio_metrics(weights: np.ndarray, returns: np.ndarray, cov_matrix: np.ndarray) -> dict:
    if not np.isclose(np.sum(weights), 1.0):
        raise ValueError("Weights must sum to 1.0")

    expected_return = float(np.dot(weights, returns))
    variance = float(np.dot(weights.T, np.dot(cov_matrix, weights)))
    volatility = float(np.sqrt(variance))
    sharpe_ratio = round((expected_return - 0.02) / volatility, 2)

    return {
        "expected_return": round(expected_return, 4),
        "variance": round(variance, 6),
        "volatility": round(volatility, 4),
        "sharpe_ratio": sharpe_ratio
    }

if __name__ == "__main__":
    w = np.array([0.4, 0.4, 0.2])
    r = np.array([0.12, 0.10, 0.05])
    cov = np.array([
        [0.04, 0.01, 0.005],
        [0.01, 0.03, 0.002],
        [0.005, 0.002, 0.01]
    ])
    print(calculate_portfolio_metrics(w, r, cov))
""",
        "expected_output": """{'expected_return': 0.098, 'variance': 0.01592, 'volatility': 0.1262, 'sharpe_ratio': 0.62}""",
        "hints": [
            {"hint_level": 1, "content": "Vectorized dot products: np.dot(a, b) replaces manual iteration and leverages compiled BLAS routines."},
            {"hint_level": 2, "content": "Quadratic form: to compute w^T * Sigma * w, write np.dot(weights.T, np.dot(cov_matrix, weights))."},
            {"hint_level": 3, "content": "Use np.isclose(np.sum(weights), 1.0) to guard against floating-point sum precision discrepancies."}
        ]
    },

    # Day 9 (day_id: 373): Python for Analytics II: Introduction to Pandas DataFrames & Series
    {
        "id": 376,
        "day_id": 373,
        "task_key": "task_d4_w2d2",
        "task_type": "data_analysis",
        "title": "Pandas DataFrame Ingestion, Column Alignment & Index-Based Slicing",
        "order_index": 1,
        "requires_concepts": ["da_v2_w2d2_series_dataframe", "da_v2_w2d2_csv_loading_inspection", "da_v2_w2d2_loc_iloc_selection"],
        "statement": """### Scenario
In customer telemetry processing, data analysts frequently confuse `.loc[]` (label-based indexing) with `.iloc[]` (integer-position indexing), leading to off-by-one errors and indexing bugs. You must load raw server logs into a Pandas DataFrame, filter records using both `.loc` and `.iloc`, and compute summary metrics.

### Learning Objective
Master Pandas DataFrames and Series, understand the difference between label-based `.loc` and integer position-based `.iloc`, and perform structural data manipulation.

### Prerequisites
- Series as 1D labeled arrays, DataFrame as 2D tabular structures
- `.loc[row_label, col_label]` vs `.iloc[row_idx, col_idx]`
- Creating derived columns and calculating series aggregates

### Requirements
Implement the function `process_server_telemetry(raw_records)`:
- `raw_records` is a list of dictionaries with keys: `['timestamp', 'server_id', 'cpu_pct', 'memory_pct', 'status']`.
1. Load `raw_records` into a `pd.DataFrame`.
2. Add a boolean column `'is_overloaded'` which is `True` if `cpu_pct > 85.0` OR `memory_pct > 90.0`.
3. Use `.loc` to extract all rows where `status == 'CRITICAL'`.
4. Use `.iloc` to extract the top 3 rows across the first 3 columns (`['timestamp', 'server_id', 'cpu_pct']`).
5. Compute:
   - `avg_cpu`: Mean CPU percentage across all records, rounded to 2 decimals.
   - `overload_count`: Total number of records where `is_overloaded` is True.
6. Return a dictionary containing `'avg_cpu'`, `'overload_count'`, and `'critical_servers'` (list of unique `server_id`s in critical status).

### Constraints & Edge Cases
- Handle empty DataFrame gracefully by returning defaults: `{'avg_cpu': 0.0, 'overload_count': 0, 'critical_servers': []}`.
- Use vectorized Pandas boolean indexing.

### Deliverable
A Python function `process_server_telemetry` returning the extracted metrics.""",
        "verification_criteria": "Verifies correct Pandas DataFrame creation, vectorized column derivation, and proper .loc vs .iloc selection.",
        "starter_code": """import pandas as pd

def process_server_telemetry(raw_records: list) -> dict:
    # TODO: Load raw_records into pd.DataFrame
    # TODO: Handle empty records edge case
    # TODO: Create is_overloaded column using vectorized OR (|)
    # TODO: Extract critical servers and compute metrics
    return {}
""",
        "reference_solution": """import pandas as pd

def process_server_telemetry(raw_records: list) -> dict:
    if not raw_records:
        return {"avg_cpu": 0.0, "overload_count": 0, "critical_servers": []}

    df = pd.DataFrame(raw_records)
    df["is_overloaded"] = (df["cpu_pct"] > 85.0) | (df["memory_pct"] > 90.0)

    critical_df = df.loc[df["status"] == "CRITICAL"]
    critical_servers = critical_df["server_id"].unique().tolist()

    avg_cpu = round(float(df["cpu_pct"].mean()), 2)
    overload_count = int(df["is_overloaded"].sum())

    return {
        "avg_cpu": avg_cpu,
        "overload_count": overload_count,
        "critical_servers": sorted(critical_servers)
    }

if __name__ == "__main__":
    records = [
        {"timestamp": "2026-11-20 10:00", "server_id": "srv-1", "cpu_pct": 72.0, "memory_pct": 65.0, "status": "HEALTHY"},
        {"timestamp": "2026-11-20 10:01", "server_id": "srv-2", "cpu_pct": 88.5, "memory_pct": 92.0, "status": "CRITICAL"},
        {"timestamp": "2026-11-20 10:02", "server_id": "srv-3", "cpu_pct": 91.0, "memory_pct": 50.0, "status": "CRITICAL"}
    ]
    print(process_server_telemetry(records))
""",
        "expected_output": """{'avg_cpu': 83.83, 'overload_count': 2, 'critical_servers': ['srv-2', 'srv-3']}""",
        "hints": [
            {"hint_level": 1, "content": "In Pandas, vectorized logical OR between boolean Series uses the pipe operator: (series_a > 85) | (series_b > 90)."},
            {"hint_level": 2, "content": ".loc[condition] filters rows based on a boolean mask. Extract critical_df['server_id'].unique().tolist()."},
            {"hint_level": 3, "content": "df['is_overloaded'].sum() counts the number of True values because booleans coerce to 1 and 0 in NumPy/Pandas."}
        ]
    },

    # Day 10 (day_id: 374): Data Wrangling with Pandas: Filtering, Missing Values & GroupBy
    {
        "id": 377,
        "day_id": 374,
        "task_key": "task_d4_w2d3",
        "task_type": "data_analysis",
        "title": "Robust Missing Data Imputation & Multi-Agg Customer Cohort Analysis",
        "order_index": 1,
        "requires_concepts": ["da_v2_w2d3_boolean_filtering", "da_v2_w2d3_missing_data_imputation", "da_v2_w2d3_pandas_groupby_agg"],
        "statement": """### Scenario
Real-world e-commerce customer transaction datasets arrive with missing values (`NaN` in `order_amount` or `discount`). Dropping missing rows haphazardly biases cohort analytics. You must implement defensive data cleaning, impute missing values with group medians, and generate multi-metric aggregations across customer subscription cohorts.

### Learning Objective
Master Pandas data wrangling: handling missing data (`isna`, `fillna`, `transform`), boolean filtering, and multi-column `groupby().agg()` operations.

### Prerequisites
- Why median imputation is preferred over mean for skewed distributions
- Groupby transform pattern: `df.groupby('cohort')['amount'].transform('median')`
- Named aggregations: `df.groupby(...).agg(total_sales=('amount', 'sum'), avg_sales=('amount', 'mean'))`

### Requirements
Implement the function `wrangle_customer_cohorts(df)`:
- Input is a `pd.DataFrame` with columns: `['customer_id', 'cohort', 'orders', 'order_amount', 'is_churned']`.
1. Data Cleaning:
   - Identify missing values in `'order_amount'`. Impute missing values with the median of their respective `'cohort'`.
   - If a cohort has all missing values, fill with `0.0`.
2. Filter:
   - Exclude rows where `orders < 1`.
3. Cohort Aggregations:
   - Group by `'cohort'`.
   - Calculate:
     - `active_customers`: Count of customers where `is_churned == False`.
     - `churn_rate`: Percentage of churned customers `(is_churned.sum() / count) * 100`, rounded to 2 decimals.
     - `total_revenue`: Sum of `order_amount`, rounded to 2 decimals.
     - `avg_order_value`: Average of `(order_amount / orders)`, rounded to 2 decimals.
4. Return the aggregated DataFrame sorted by `total_revenue` descending.

### Constraints & Edge Cases
- Do not use a global median to fill cohort-specific values.
- Handle zero orders safely.

### Deliverable
A Python function `wrangle_customer_cohorts` returning the cleaned, aggregated DataFrame.""",
        "verification_criteria": "Verifies group-specific median imputation, cohort grouping with multi-metric named aggregations, and revenue sorting.",
        "starter_code": """import pandas as pd

def wrangle_customer_cohorts(df: pd.DataFrame) -> pd.DataFrame:
    # TODO: Impute missing order_amount using cohort median transform
    # TODO: Filter orders >= 1
    # TODO: Group by cohort and compute active_customers, churn_rate, total_revenue, avg_order_value
    # TODO: Return sorted DataFrame
    return pd.DataFrame()
""",
        "reference_solution": """import pandas as pd
import numpy as np

def wrangle_customer_cohorts(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Impute missing order_amount with cohort median
    cohort_medians = df.groupby("cohort")["order_amount"].transform("median")
    df["order_amount"] = df["order_amount"].fillna(cohort_medians).fillna(0.0)

    # Filter orders >= 1
    clean_df = df[df["orders"] >= 1].copy()

    clean_df["aov_per_customer"] = clean_df["order_amount"] / clean_df["orders"]

    # Cohort summary
    summary = clean_df.groupby("cohort").apply(lambda g: pd.Series({
        "active_customers": int((~g["is_churned"]).sum()),
        "churn_rate": round(float(g["is_churned"].mean() * 100), 2),
        "total_revenue": round(float(g["order_amount"].sum()), 2),
        "avg_order_value": round(float(g["aov_per_customer"].mean()), 2)
    }), include_groups=False).reset_index()

    summary["active_customers"] = summary["active_customers"].astype(int)
    return summary.sort_values(by="total_revenue", ascending=False).reset_index(drop=True)

if __name__ == "__main__":
    test_df = pd.DataFrame([
        {"customer_id": 1, "cohort": "2026-Q1", "orders": 5, "order_amount": 500.0, "is_churned": False},
        {"customer_id": 2, "cohort": "2026-Q1", "orders": 2, "order_amount": np.nan, "is_churned": True},
        {"customer_id": 3, "cohort": "2026-Q2", "orders": 10, "order_amount": 1200.0, "is_churned": False},
        {"customer_id": 4, "cohort": "2026-Q2", "orders": 0, "order_amount": 0.0, "is_churned": True}
    ])
    print(wrangle_customer_cohorts(test_df))
""",
        "expected_output": """    cohort  active_customers  churn_rate  total_revenue  avg_order_value
0  2026-Q2                 1         0.0         1200.0            120.0
1  2026-Q1                 1        50.0         1000.0            175.0""",
        "hints": [
            {"hint_level": 1, "content": "df.groupby('cohort')['order_amount'].transform('median') returns a series aligned with the original dataframe rows."},
            {"hint_level": 2, "content": "Chain .fillna(cohort_medians).fillna(0.0) to handle cohorts that have no valid amounts at all."},
            {"hint_level": 3, "content": "For churn rate, g['is_churned'].mean() * 100 gives the percentage of churned customers directly."}
        ]
    },

    # Day 11 (day_id: 375): Exploratory Data Analysis (EDA): Summary Statistics & Outlier Detection
    {
        "id": 378,
        "day_id": 375,
        "task_key": "task_d4_w2d4",
        "task_type": "data_analysis",
        "title": "Interquartile Range (IQR) Outlier Detection & Correlation Analysis",
        "order_index": 1,
        "requires_concepts": ["da_v2_w2d4_descriptive_stats", "da_v2_w2d4_outlier_detection_iqr", "da_v2_w2d4_correlation_analysis"],
        "statement": """### Scenario
In customer lifetime value forecasting, extreme anomalous transactions (e.g., automated bot purchases or test orders) skew standard regression models. Standard deviations are sensitive to outliers. You must implement robust statistical outlier detection using the Interquartile Range (IQR) method and generate a feature correlation matrix.

### Learning Objective
Master Exploratory Data Analysis (EDA): five-number summary (min, Q1, median, Q3, max), computing IQR outlier boundaries, Tukey's fences (`Q1 - 1.5 * IQR` and `Q3 + 1.5 * IQR`), and Pearson correlation coefficients.

### Prerequisites
- `Q1 = df['val'].quantile(0.25)`, `Q3 = df['val'].quantile(0.75)`
- `IQR = Q3 - Q1`
- Lower Fence = `Q1 - 1.5 * IQR`, Upper Fence = `Q3 + 1.5 * IQR`
- Pearson correlation `df.corr()`

### Requirements
Implement the function `detect_outliers_and_correlations(df, target_col)`:
- `df`: `pd.DataFrame` containing numerical features.
- `target_col`: string column name to analyze for outliers.
1. Outlier Detection:
   - Compute `Q1` (25th percentile) and `Q3` (75th percentile) for `target_col`.
   - Calculate `IQR = Q3 - Q1`.
   - Determine `lower_bound = Q1 - (1.5 * IQR)` and `upper_bound = Q3 + (1.5 * IQR)`.
   - Filter rows where values are strictly `< lower_bound` or `> upper_bound`.
2. Correlation Analysis:
   - Compute Pearson correlation matrix across all numeric columns using `.corr()`.
3. Return a dictionary:
   - `"q1"`: rounded to 2 decimals.
   - `"q3"`: rounded to 2 decimals.
   - `"iqr"`: rounded to 2 decimals.
   - `"lower_bound"`: rounded to 2 decimals.
   - `"upper_bound"`: rounded to 2 decimals.
   - `"outlier_count"`: integer count of outliers.
   - `"outlier_indices"`: list of index labels of the detected outliers.

### Constraints & Edge Cases
- Do not assume target distribution is normal; IQR is non-parametric.
- Ensure correct float rounding to 2 decimal places.

### Deliverable
A Python function `detect_outliers_and_correlations` implementing Tukey's IQR fence method.""",
        "verification_criteria": "Verifies accurate Q1/Q3 quantile computation, 1.5*IQR bounds calculation, and outlier index extraction.",
        "starter_code": """import pandas as pd

def detect_outliers_and_correlations(df: pd.DataFrame, target_col: str) -> dict:
    # TODO: Compute Q1, Q3, IQR, lower_bound, upper_bound for target_col
    # TODO: Identify outliers strictly outside the bounds
    # TODO: Return formatted dictionary
    return {}
""",
        "reference_solution": """import pandas as pd

def detect_outliers_and_correlations(df: pd.DataFrame, target_col: str) -> dict:
    series = df[target_col].dropna()
    q1 = float(series.quantile(0.25))
    q3 = float(series.quantile(0.75))
    iqr = q3 - q1
    lower_bound = q1 - (1.5 * iqr)
    upper_bound = q3 + (1.5 * iqr)

    outliers = df[(df[target_col] < lower_bound) | (df[target_col] > upper_bound)]

    return {
        "q1": round(q1, 2),
        "q3": round(q3, 2),
        "iqr": round(iqr, 2),
        "lower_bound": round(lower_bound, 2),
        "upper_bound": round(upper_bound, 2),
        "outlier_count": len(outliers),
        "outlier_indices": outliers.index.tolist()
    }

if __name__ == "__main__":
    data = pd.DataFrame({
        "order_id": [1, 2, 3, 4, 5, 6, 7, 8],
        "spend": [10.0, 12.0, 14.0, 15.0, 16.0, 18.0, 20.0, 150.0]
    })
    print(detect_outliers_and_correlations(data, "spend"))
""",
        "expected_output": """{'q1': 13.5, 'q3': 18.5, 'iqr': 5.0, 'lower_bound': 6.0, 'upper_bound': 26.0, 'outlier_count': 1, 'outlier_indices': [7]}""",
        "hints": [
            {"hint_level": 1, "content": "Tukey's IQR method defines bounds as [Q1 - 1.5 * IQR, Q3 + 1.5 * IQR]. Any point beyond these is an outlier."},
            {"hint_level": 2, "content": "Use series.quantile(0.25) and series.quantile(0.75) to extract the first and third quartiles."},
            {"hint_level": 3, "content": "Filter outliers using df[(df[col] < lower) | (df[col] > upper)] and extract .index.tolist()."}
        ]
    },

    # Day 12 (day_id: 376): Data Visualization Principles: Chart Selection, Matplotlib & Seaborn
    {
        "id": 379,
        "day_id": 376,
        "task_key": "task_d4_w2d5",
        "task_type": "data_analysis",
        "title": "Publication-Ready Statistical Chart Selection & Matplotlib/Seaborn Generation",
        "order_index": 1,
        "requires_concepts": ["da_v2_w2d5_visualization_grammar", "da_v2_w2d5_matplotlib_figures", "da_v2_w2d5_seaborn_statistical_charts"],
        "statement": """### Scenario
Business stakeholders often complain of cluttered, misleading pie charts and 3D graphs. A professional data analyst applies Edward Tufte's principles of data-ink ratio and the grammar of graphics: choosing bar charts for discrete comparisons, line charts for continuous temporal trends, and boxplots for distribution spreads. You must build a clean multi-panel figure generator using Matplotlib.

### Learning Objective
Master the Grammar of Graphics, understand chart selection principles (distribution vs relationship vs composition), configure Matplotlib figure and axis objects (`plt.subplots`), format titles, axis labels, legends, and gridlines.

### Prerequisites
- Creating multi-panel figures: `fig, axes = plt.subplots(1, 2, figsize=(12, 5))`
- Bar chart: `ax.bar(categories, values)`
- Line chart: `ax.plot(dates, metrics)`
- Formatting: `ax.set_title`, `ax.set_xlabel`, `ax.grid(True, linestyle='--', alpha=0.6)`

### Requirements
Implement the function `create_executive_sales_charts(monthly_sales, regional_sales)`:
- `monthly_sales`: dict of `{"months": ["Jan", "Feb", "Mar", "Apr"], "revenue": [45000, 52000, 61000, 58000]}`
- `regional_sales`: dict of `{"regions": ["North", "South", "East", "West"], "revenue": [120000, 85000, 95000, 110000]}`
1. Create a figure with 1 row and 2 columns of subplots (`figsize=(14, 6)`).
2. Panel 1 (Left): Monthly Revenue Trend
   - Line plot of `months` vs `revenue` with marker `'o'` and color `'#1f77b4'`.
   - Title: `'Monthly Revenue Trend (Q1-Q2)'`.
   - Y-axis label: `'Revenue ($)'`.
   - Enable grid with `alpha=0.5`.
3. Panel 2 (Right): Regional Revenue Breakdown
   - Bar chart of `regions` vs `revenue` with color `'#2ca02c'`.
   - Title: `'Regional Revenue Performance'`.
   - Y-axis label: `'Revenue ($)'`.
4. Apply `fig.tight_layout()`.
5. Return the `fig` object.

### Constraints & Edge Cases
- Do not use pyplot state machine (`plt.plot`); use explicit object-oriented `axes[0]`, `axes[1]`.
- Clean, readable labels with no overlapping text.

### Deliverable
A Python function `create_executive_sales_charts` returning the Matplotlib figure object.""",
        "verification_criteria": "Verifies object-oriented Matplotlib subplots, correct chart types (line for trend, bar for category), and title/grid configurations.",
        "starter_code": """import matplotlib.pyplot as plt

def create_executive_sales_charts(monthly_sales: dict, regional_sales: dict):
    # TODO: Initialize fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    # TODO: Plot line chart on axes[0] with title and labels
    # TODO: Plot bar chart on axes[1] with title and labels
    # TODO: Call tight_layout() and return fig
    return None
""",
        "reference_solution": """import matplotlib.pyplot as plt

def create_executive_sales_charts(monthly_sales: dict, regional_sales: dict):
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Panel 1: Line Chart
    axes[0].plot(monthly_sales["months"], monthly_sales["revenue"],
                 marker="o", linewidth=2.5, color="#1f77b4")
    axes[0].set_title("Monthly Revenue Trend (Q1-Q2)", fontsize=13, fontweight="bold")
    axes[0].set_xlabel("Month", fontsize=11)
    axes[0].set_ylabel("Revenue ($)", fontsize=11)
    axes[0].grid(True, linestyle="--", alpha=0.5)

    # Panel 2: Bar Chart
    axes[1].bar(regional_sales["regions"], regional_sales["revenue"],
                color="#2ca02c", edgecolor="black", alpha=0.85)
    axes[1].set_title("Regional Revenue Performance", fontsize=13, fontweight="bold")
    axes[1].set_xlabel("Region", fontsize=11)
    axes[1].set_ylabel("Revenue ($)", fontsize=11)
    axes[1].grid(True, linestyle="--", alpha=0.3, axis="y")

    fig.tight_layout()
    return fig

if __name__ == "__main__":
    m = {"months": ["Jan", "Feb", "Mar", "Apr"], "revenue": [45000, 52000, 61000, 58000]}
    r = {"regions": ["North", "South", "East", "West"], "revenue": [120000, 85000, 95000, 110000]}
    f = create_executive_sales_charts(m, r)
    print("Figure generated with", len(f.axes), "subplots")
""",
        "expected_output": """Figure generated with 2 subplots""",
        "hints": [
            {"hint_level": 1, "content": "Object-oriented Matplotlib: always use fig, axes = plt.subplots(...) rather than global plt calls for reliable multi-panel charts."},
            {"hint_level": 2, "content": "Line charts illustrate continuous trends over time; bar charts compare discrete, categorical groups."},
            {"hint_level": 3, "content": "Use fig.tight_layout() to automatically adjust spacing and prevent title/axis label overlap."}
        ]
    },

    # Day 13 (day_id: 377): Business Intelligence Dashboards: Power BI Visualizations, DAX Measures & Executive Storytelling
    {
        "id": 380,
        "day_id": 377,
        "task_key": "task_d4_w2d6",
        "task_type": "dashboard_design",
        "title": "Power BI Star Schema Modeling, DAX Time Intelligence & KPI Card Blueprint",
        "order_index": 1,
        "requires_concepts": ["da_v2_w2d6_powerbi_interface_star_schema", "da_v2_w2d6_dax_measures", "da_v2_w2d6_executive_storytelling"],
        "statement": """### Scenario
In enterprise Business Intelligence (Power BI), naive tabular architectures cause slow dashboard refresh times and circular relationship errors. You must design a clean Star Schema data model (separating Fact tables from Dimension tables) and author formal DAX (Data Analysis Expressions) measures for Year-to-Date (YTD) Revenue, Prior Year Sales, and Year-over-Year (YoY) Growth %.

### Learning Objective
Master BI dimensional modeling (Star Schema facts vs dimensions, 1-to-many single-direction relationships), write production DAX measures utilizing `CALCULATE`, `TOTALYTD`, `SAMEPERIODLASTYEAR`, and `DIVIDE`, and architect executive dashboard KPI layouts.

### Schema Blueprint
- Fact Table: `FactSales` (OrderDate, CustomerKey, ProductKey, SalesAmount, Quantity)
- Dimension Tables: `DimDate` (DateKey, FullDate, Year, Quarter, Month), `DimCustomer`, `DimProduct`
- Relationships: `DimDate[FullDate] 1 --- * FactSales[OrderDate]`

### Requirements
Author the three foundational DAX measures:
1. `Total Sales`: Simple sum of `FactSales[SalesAmount]`.
2. `Sales YTD`: Year-to-date calculation using `TOTALYTD` evaluated over `DimDate[FullDate]`.
3. `Sales SPLY`: Prior year sales using `CALCULATE` and `SAMEPERIODLASTYEAR`.
4. `YoY Sales Growth %`: Safe percentage difference `DIVIDE([Total Sales] - [Sales SPLY], [Sales SPLY], 0)`.

### Constraints & Edge Cases
- Always use `DIVIDE(numerator, denominator, alternate_result)` to prevent divide-by-zero errors.
- Measures must explicitly reference the date column in `DimDate`, not the fact table.

### Deliverable
Provide the exact DAX formula definitions for all 4 measures.""",
        "verification_criteria": "Verifies Star Schema relationship integrity, proper DAX Time Intelligence function usage, and safe DIVIDE execution.",
        "starter_code": """// TODO: Write your 4 DAX Measure definitions below:
// 1. Total Sales = ...
// 2. Sales YTD = ...
// 3. Sales SPLY = ...
// 4. YoY Sales Growth % = ...
""",
        "reference_solution": """[Total Sales] = SUM(FactSales[SalesAmount])

[Sales YTD] = TOTALYTD([Total Sales], DimDate[FullDate])

[Sales SPLY] = CALCULATE([Total Sales], SAMEPERIODLASTYEAR(DimDate[FullDate]))

[YoY Sales Growth %] = DIVIDE([Total Sales] - [Sales SPLY], [Sales SPLY], 0)""",
        "expected_output": """[Total Sales] = SUM(FactSales[SalesAmount])

[Sales YTD] = TOTALYTD([Total Sales], DimDate[FullDate])

[Sales SPLY] = CALCULATE([Total Sales], SAMEPERIODLASTYEAR(DimDate[FullDate]))

[YoY Sales Growth %] = DIVIDE([Total Sales] - [Sales SPLY], [Sales SPLY], 0)""",
        "hints": [
            {"hint_level": 1, "content": "Star Schemas maintain high performance by keeping numerical facts in FactSales and descriptive lookup attributes in Dimension tables."},
            {"hint_level": 2, "content": "Time intelligence DAX functions (TOTALYTD, SAMEPERIODLASTYEAR) must always reference a contiguous date column in DimDate."},
            {"hint_level": 3, "content": "Never use the '/' operator for division in DAX. Always use DIVIDE(num, den, 0) to guard against zero denominators."}
        ]
    },

    # Day 14 (day_id: 378): Week 2 Assessment & Project: End-to-End Customer Churn Investigation & Executive Insight Report
    {
        "id": 381,
        "day_id": 378,
        "task_key": "task_d4_w2d7",
        "task_type": "data_analysis",
        "title": "Week 2 Capstone Project: End-to-End SaaS Customer Churn Diagnostic & Executive Retention Plan",
        "order_index": 1,
        "requires_concepts": ["da_v2_w2d7_churn_data_prep", "da_v2_w2d7_diagnostic_cross_tab", "da_v2_w2d7_executive_retention_report"],
        "statement": """### Scenario
As the Week 2 Capstone Project, you are leading a high-priority customer churn investigation for the VP of Customer Success. Over the past two quarters, annual customer churn spiked unexpectedly from 4% to 9%. You will perform an end-to-end diagnostic analysis in Python: cleaning the churn dataset, cross-tabulating churn by contract type and support tickets, quantifying revenue at risk, and synthesizing executive recommendations.

### Learning Objective
Integrate all Phase 2A Data Analyst skills: data ingestion, missing value imputation, exploratory diagnostic cross-tabulation, financial impact calculation, and executive data storytelling.

### Prerequisites
- Cross-tabulation / contingency tables with `pd.crosstab()`
- Normalizing percentages by row (`normalize='index'`)
- Quantifying Revenue at Risk = Sum of MRR for churned or at-risk accounts

### Requirements
Implement the function `analyze_customer_churn(df)`:
- `df` contains: `['customer_id', 'contract_type', 'support_tickets', 'monthly_charges', 'churn']`.
  - `contract_type`: `'Month-to-Month'`, `'One-Year'`, `'Two-Year'`.
  - `churn`: Boolean (`True`/`False`).
1. Diagnostic Cross-Tab:
   - Compute the churn rate percentage for each `contract_type` (percentage of customers within that contract type who churned, rounded to 2 decimals).
2. Risk Segmentation:
   - Identify high-risk customers: non-churned customers with `contract_type == 'Month-to-Month'` AND `support_tickets >= 4`.
3. Financial Exposure:
   - `churned_mrr_loss`: Total `monthly_charges` lost from customers where `churn == True`, rounded to 2 decimals.
   - `mrr_at_risk`: Total `monthly_charges` from the identified high-risk customer cohort, rounded to 2 decimals.
4. Return a structured dictionary:
   - `"churn_rate_by_contract"`: dict mapping contract type to churn rate percentage.
   - `"high_risk_customer_count"`: integer count.
   - `"churned_mrr_loss"`: float.
   - `"mrr_at_risk"`: float.
   - `"primary_churn_driver"`: The contract type with the highest churn rate.

### Constraints & Edge Cases
- Clean missing values before computing aggregations.
- Ensure all float results are rounded to 2 decimal places.

### Deliverable
A Python function `analyze_customer_churn` delivering the complete diagnostic churn analysis.""",
        "verification_criteria": "Verifies cross-tabulation of churn by contract type, multi-condition risk segmentation, and revenue-at-risk financial quantification.",
        "starter_code": """import pandas as pd

def analyze_customer_churn(df: pd.DataFrame) -> dict:
    # TODO: Calculate churn rate % per contract type
    # TODO: Identify high-risk cohort (Month-to-Month with support_tickets >= 4 and churn == False)
    # TODO: Calculate churned MRR loss and MRR at risk
    # TODO: Return structured dictionary
    return {}
""",
        "reference_solution": """import pandas as pd

def analyze_customer_churn(df: pd.DataFrame) -> dict:
    df = df.copy()

    # Churn rate by contract type
    contract_churn = df.groupby("contract_type")["churn"].mean() * 100
    churn_rate_by_contract = {k: round(float(v), 2) for k, v in contract_churn.items()}

    # High-risk cohort: Month-to-Month, support_tickets >= 4, not churned yet
    high_risk_mask = (df["contract_type"] == "Month-to-Month") & (df["support_tickets"] >= 4) & (~df["churn"])
    high_risk_df = df[high_risk_mask]

    churned_mrr_loss = round(float(df.loc[df["churn"], "monthly_charges"].sum()), 2)
    mrr_at_risk = round(float(high_risk_df["monthly_charges"].sum()), 2)

    primary_driver = max(churn_rate_by_contract, key=churn_rate_by_contract.get)

    return {
        "churn_rate_by_contract": churn_rate_by_contract,
        "high_risk_customer_count": int(len(high_risk_df)),
        "churned_mrr_loss": churned_mrr_loss,
        "mrr_at_risk": mrr_at_risk,
        "primary_churn_driver": primary_driver
    }

if __name__ == "__main__":
    sample_df = pd.DataFrame([
        {"customer_id": 1, "contract_type": "Month-to-Month", "support_tickets": 5, "monthly_charges": 80.0, "churn": False},
        {"customer_id": 2, "contract_type": "Month-to-Month", "support_tickets": 2, "monthly_charges": 60.0, "churn": True},
        {"customer_id": 3, "contract_type": "One-Year", "support_tickets": 1, "monthly_charges": 100.0, "churn": False},
        {"customer_id": 4, "contract_type": "Month-to-Month", "support_tickets": 4, "monthly_charges": 90.0, "churn": False}
    ])
    print(analyze_customer_churn(sample_df))
""",
        "expected_output": """{'churn_rate_by_contract': {'Month-to-Month': 33.33, 'One-Year': 0.0}, 'high_risk_customer_count': 2, 'churned_mrr_loss': 60.0, 'mrr_at_risk': 170.0, 'primary_churn_driver': 'Month-to-Month'}""",
        "hints": [
            {"hint_level": 1, "content": "df.groupby('contract_type')['churn'].mean() * 100 calculates the churn percentage directly per contract type."},
            {"hint_level": 2, "content": "Combine boolean masks with '&': (df['contract_type'] == 'Month-to-Month') & (df['support_tickets'] >= 4) & (~df['churn'])."},
            {"hint_level": 3, "content": "Sum monthly_charges on the high_risk_df slice to compute MRR at risk."}
        ]
    }
]
