"""OpportunityAI Cognitive Misconception Detection Engine.

Deterministic, explainable rule catalog using language-specific AST inspection
and structured analysis to detect student misconceptions across Python, JavaScript, and SQL.
"""

import ast
import re
from dataclasses import dataclass
from typing import Literal, Optional


CertaintyLevel = Literal["definitive", "probable", "ambiguous"]


@dataclass
class MisconceptionDetectionResult:
    misconception_code: str
    certainty: CertaintyLevel
    likely_incorrect_mental_model: str
    correct_mental_model: str
    targeted_corrective_example: str
    remediation_pedagogy_tier: str = "beginner"


class PythonASTMisconceptionVisitor(ast.NodeVisitor):
    def __init__(self):
        self.detections: list[MisconceptionDetectionResult] = []

    def visit_FunctionDef(self, node: ast.FunctionDef):
        # 1. Mutable Default Arguments
        for default in node.args.defaults + getattr(node.args, "kw_defaults", []):
            if default is not None and isinstance(default, (ast.List, ast.Dict, ast.Set)):
                self.detections.append(
                    MisconceptionDetectionResult(
                        misconception_code="PY_MUTABLE_DEFAULT_ARG",
                        certainty="definitive",
                        likely_incorrect_mental_model=(
                            "Default argument expressions are evaluated every time the function is called, "
                            "creating a brand new empty collection per call."
                        ),
                        correct_mental_model=(
                            "In Python, default arguments are evaluated ONCE at function definition time. "
                            "Every call that omits the parameter shares and mutates the exact same collection object in memory."
                        ),
                        targeted_corrective_example=(
                            "# Incorrect:\n"
                            "def append_item(x, items=[]):\n"
                            "    items.append(x)\n"
                            "    return items\n\n"
                            "# Correct pattern:\n"
                            "def append_item(x, items=None):\n"
                            "    if items is None:\n"
                            "        items = []\n"
                            "    items.append(x)\n"
                            "    return items"
                        ),
                    )
                )

        # 2. Shadowing Python Built-ins
        builtins = {"list", "dict", "str", "int", "set", "tuple", "type", "id", "input", "print", "len"}
        for arg in node.args.args:
            if arg.arg in builtins:
                self.detections.append(
                    MisconceptionDetectionResult(
                        misconception_code="PY_SHADOWED_BUILTIN",
                        certainty="definitive",
                        likely_incorrect_mental_model=(
                            f"Using '{arg.arg}' as a parameter name is harmless local syntax and does not affect the standard library function."
                        ),
                        correct_mental_model=(
                            f"Naming a local variable or parameter '{arg.arg}' shadows Python's built-in {arg.arg}() constructor, "
                            f"breaking calls to {arg.arg}(...) within that function scope."
                        ),
                        targeted_corrective_example=f"# Rename '{arg.arg}' to '{arg.arg}_items' or 'user_{arg.arg}'",
                    )
                )
        self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare):
        # 3. Identity 'is' used with primitive literals
        for op, comparator in zip(node.ops, node.comparators):
            if isinstance(op, (ast.Is, ast.IsNot)):
                if isinstance(comparator, ast.Constant) and isinstance(comparator.value, (int, str, float)):
                    self.detections.append(
                        MisconceptionDetectionResult(
                            misconception_code="PY_IS_IDENTITY_PRIMITIVE",
                            certainty="definitive",
                            likely_incorrect_mental_model=(
                                "The 'is' operator checks value equivalence just like '==', but is faster or cleaner."
                            ),
                            correct_mental_model=(
                                "The 'is' operator checks MEMORY IDENTITY (id(a) == id(b)), not value equality. "
                                "Python interns small integers (-5 to 256) and short strings by implementation detail, "
                                "making 'is' appear to work on small numbers but silently fail on larger values or dynamically parsed input."
                            ),
                            targeted_corrective_example=(
                                "# Incorrect: if status is 'active':\n"
                                "# Correct:   if status == 'active':\n"
                                "# Note: Use 'is' strictly for singletons like 'is None' and 'is True/False'."
                            ),
                        )
                    )
        self.generic_visit(node)


def detect_python_misconceptions(code_text: str) -> list[MisconceptionDetectionResult]:
    """Inspects Python code for cognitive misconceptions using deterministic AST analysis."""
    if not code_text or not code_text.strip():
        return []

    results: list[MisconceptionDetectionResult] = []
    try:
        tree = ast.parse(code_text)
        visitor = PythonASTMisconceptionVisitor()
        visitor.visit(tree)
        results.extend(visitor.detections)
    except SyntaxError:
        # Fallback to pattern analysis for syntax errors indicating conceptual confusion
        if re.search(r"else\s+if\s*\(", code_text):
            results.append(
                MisconceptionDetectionResult(
                    misconception_code="PY_ELSE_IF_SYNTAX",
                    certainty="definitive",
                    likely_incorrect_mental_model="Python supports 'else if' like C/C++/Java/JavaScript.",
                    correct_mental_model="Python requires the keyword 'elif' for chained conditional branching.",
                    targeted_corrective_example="if score >= 90:\n    grade = 'A'\nelif score >= 80:\n    grade = 'B'\nelse:\n    grade = 'C'",
                )
            )

    return results


def detect_javascript_misconceptions(code_text: str) -> list[MisconceptionDetectionResult]:
    """Inspects JavaScript code for scope, closure, and type-coercion misconceptions."""
    if not code_text or not code_text.strip():
        return []

    results: list[MisconceptionDetectionResult] = []

    # 1. Closure loop with var capturing shared counter in asynchronous callback
    var_loop_async = re.search(
        r"for\s*\(\s*var\s+(\w+)\s*=\s*\d+[^;]*;[^;]*;\s*\w+\+\+\s*\)[\s\S]*?(?:setTimeout|setInterval|addEventListener|fetch)\s*\(\s*(?:function|\([^)]*\)\s*=>)",
        code_text,
    )
    if var_loop_async:
        captured_var = var_loop_async.group(1)
        results.append(
            MisconceptionDetectionResult(
                misconception_code="JS_CLOSURE_VAR_ASYNC_LOOP",
                certainty="definitive",
                likely_incorrect_mental_model=(
                    f"Each callback function captures an independent snapshot copy of '{captured_var}' at the moment the loop iteration runs."
                ),
                correct_mental_model=(
                    f"'var' has function scope, creating a single shared binding for '{captured_var}'. "
                    f"By the time asynchronous callbacks execute, the loop has finished and all callbacks read the final terminal value."
                ),
                targeted_corrective_example=(
                    f"// Incorrect (prints 3, 3, 3):\n"
                    f"for (var {captured_var} = 0; {captured_var} < 3; {captured_var}++) {{\n"
                    f"  setTimeout(() => console.log({captured_var}), 100);\n"
                    f"}}\n\n"
                    f"// Correct (prints 0, 1, 2) using block-scoped let:\n"
                    f"for (let {captured_var} = 0; {captured_var} < 3; {captured_var}++) {{\n"
                    f"  setTimeout(() => console.log({captured_var}), 100);\n"
                    f"}}"
                ),
            )
        )

    # 2. Reassigning a const variable
    const_assign = re.search(r"const\s+(\w+)\s*=[\s\S]*?\n\s*\1\s*=(?!=)", code_text)
    if const_assign:
        const_var = const_assign.group(1)
        results.append(
            MisconceptionDetectionResult(
                misconception_code="JS_CONST_REASSIGNMENT",
                certainty="definitive",
                likely_incorrect_mental_model=(
                    f"Declaring a variable with 'const' allows re-assigning values as long as the data type matches."
                ),
                correct_mental_model=(
                    f"'const' creates an immutable identifier binding. The variable '{const_var}' can never be reassigned. "
                    f"If the value needs reassignment, declare with 'let'."
                ),
                targeted_corrective_example=f"let {const_var} = initialValue;\n{const_var} = updatedValue;",
            )
        )

    return results


def detect_sql_misconceptions(sql_text: str) -> list[MisconceptionDetectionResult]:
    """Inspects SQL queries for relational joins and NULL handling misconceptions."""
    if not sql_text or not sql_text.strip():
        return []

    results: list[MisconceptionDetectionResult] = []
    clean_sql = " ".join(sql_text.split()).upper()

    # 1. Equality comparison with NULL
    if re.search(r"(?:WHERE|AND|OR|ON)\s+[\w.]+\s*(=|!=|<>)\s*NULL", clean_sql):
        results.append(
            MisconceptionDetectionResult(
                misconception_code="SQL_NULL_EQUALITY_COMPARISON",
                certainty="definitive",
                likely_incorrect_mental_model=(
                    "NULL is a concrete value that can be matched using standard '= NULL' or '!= NULL' comparisons."
                ),
                correct_mental_model=(
                    "In SQL, NULL represents UNKNOWN state. Comparing anything with NULL using '=' yields UNKNOWN (falsy in WHERE). "
                    "You must use 'IS NULL' or 'IS NOT NULL' to test for null values."
                ),
                targeted_corrective_example=(
                    "-- Incorrect:\nSELECT * FROM employees WHERE dept_id = NULL;\n\n"
                    "-- Correct:\nSELECT * FROM employees WHERE dept_id IS NULL;"
                ),
            )
        )

    # 2. Implicit Cartesian Product (comma join without WHERE or ON)
    if re.search(r"FROM\s+\w+\s*,\s*\w+(?!.*(?:WHERE|JOIN|ON))", clean_sql):
        results.append(
            MisconceptionDetectionResult(
                misconception_code="SQL_IMPLICIT_CARTESIAN_PRODUCT",
                certainty="probable",
                likely_incorrect_mental_model=(
                    "Listing multiple tables in the FROM clause automatically connects them by matching column names."
                ),
                correct_mental_model=(
                    "A comma between tables in FROM without an ON or WHERE join condition computes a full Cartesian Cross Product, "
                    "pairing every row of Table A with every row of Table B (N x M rows)."
                ),
                targeted_corrective_example=(
                    "-- Incorrect:\nSELECT * FROM employees, departments;\n\n"
                    "-- Correct:\nSELECT * FROM employees e\nINNER JOIN departments d ON e.dept_id = d.dept_id;"
                ),
            )
        )

    return results


def detect_misconceptions(
    language: Literal["python", "javascript", "sql"],
    code_text: str,
) -> list[MisconceptionDetectionResult]:
    """Unified entrypoint dispatching language-specific misconception detection."""
    lang = language.lower().strip()
    if lang == "python":
        return detect_python_misconceptions(code_text)
    elif lang in ("javascript", "node", "js"):
        return detect_javascript_misconceptions(code_text)
    elif lang == "sql":
        return detect_sql_misconceptions(code_text)
    return []
