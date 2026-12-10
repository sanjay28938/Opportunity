/**
 * Pure safe recursive-descent expression & preview evaluator for CodePlayground (SEC-010).
 *
 * Strictly side-effect-free: never uses Function(), eval(), or dynamic JS execution.
 * Evaluates only literals, local scalar/array variable bindings, arithmetic/boolean
 * operators, and print(...) / console.log(...) / len(...) previews.
 */

export interface PlaygroundCheckItem {
  expected: string;
  description?: string;
}

export interface PlaygroundCheckResult {
  passed: boolean;
  message: string;
}

export interface PlaygroundEvaluationResult {
  output: string;
  exitCode: number;
  checkResults: PlaygroundCheckResult[];
  blocked: boolean;
}

type SafeValue = number | string | boolean | null | SafeValue[];

type TokenKind = "number" | "string" | "ident" | "op" | "punct" | "eof";

interface Token {
  kind: TokenKind;
  value: string;
}

const DISALLOWED_IDENTIFIERS_LIST = [
  "Function",
  "AsyncFunction",
  "GeneratorFunction",
  "eval",
  "window",
  "document",
  "globalThis",
  "global",
  "self",
  "localStorage",
  "sessionStorage",
  "fetch",
  "XMLHttpRequest",
  "alert",
  "confirm",
  "prompt",
  "setTimeout",
  "setInterval",
  "Reflect",
  "Proxy",
  "WebAssembly",
  "process",
  "require",
  "import",
  "__proto__",
  "constructor",
  "prototype",
] as const;

const DISALLOWED_IDENTIFIERS = new Set<string>(DISALLOWED_IDENTIFIERS_LIST);

const MAX_STEPS = 500;
const MAX_ARRAY_LEN = 200;

class SafePreviewError extends Error {
  readonly isSecurityBlock: boolean;
  constructor(message: string, isSecurityBlock = false) {
    super(message);
    this.isSecurityBlock = isSecurityBlock;
  }
}

function tokenizeExpr(expr: string): Token[] {
  const tokens: Token[] = [];
  let i = 0;
  const n = expr.length;

  while (i < n) {
    const ch = expr[i];
    if (/\s/.test(ch)) {
      i++;
      continue;
    }

    if (ch === '"' || ch === "'") {
      const quote = ch;
      i++;
      let buf = "";
      let closed = false;
      while (i < n) {
        const c = expr[i];
        if (c === quote) {
          closed = true;
          i++;
          break;
        }
        if (c === "\\") {
          i++;
          if (i >= n) throw new SafePreviewError("Unterminated string escape.");
          const esc = expr[i];
          const map: Record<string, string> = { n: "\n", r: "\r", t: "\t", "\\": "\\", '"': '"', "'": "'" };
          buf += map[esc] ?? esc;
          i++;
          continue;
        }
        buf += c;
        i++;
      }
      if (!closed) throw new SafePreviewError("Unterminated string literal.");
      tokens.push({ kind: "string", value: buf });
      continue;
    }

    if (/[0-9]/.test(ch) || (ch === "." && i + 1 < n && /[0-9]/.test(expr[i + 1]))) {
      let end = i;
      let sawDot = false;
      while (end < n) {
        const c = expr[end];
        if (/[0-9]/.test(c)) {
          end++;
        } else if (c === "." && !sawDot) {
          sawDot = true;
          end++;
        } else {
          break;
        }
      }
      tokens.push({ kind: "number", value: expr.slice(i, end) });
      i = end;
      continue;
    }

    if (/[a-zA-Z_$]/.test(ch)) {
      let end = i;
      while (end < n && /[a-zA-Z0-9_$]/.test(expr[end])) end++;
      const ident = expr.slice(i, end);
      if (DISALLOWED_IDENTIFIERS.has(ident)) {
        throw new SafePreviewError(
          `Preview blocked: unsafe or dynamic expression '${ident}' is disabled in client preview.`,
          true
        );
      }
      tokens.push({ kind: "ident", value: ident });
      i = end;
      continue;
    }

    const multiOps = ["===", "!==", "**", "//", "<=", ">=", "==", "!=", "&&", "||"];
    let matchedOp: string | null = null;
    for (const op of multiOps) {
      if (expr.startsWith(op, i)) {
        matchedOp = op;
        break;
      }
    }
    if (matchedOp) {
      tokens.push({ kind: "op", value: matchedOp });
      i += matchedOp.length;
      continue;
    }

    if ("+-*/%<>!".includes(ch)) {
      tokens.push({ kind: "op", value: ch });
      i++;
      continue;
    }

    if ("()[].,:".includes(ch)) {
      tokens.push({ kind: "punct", value: ch });
      i++;
      continue;
    }

    throw new SafePreviewError(`Unsupported token '${ch}' in client preview.`);
  }

  tokens.push({ kind: "eof", value: "" });
  return tokens;
}

class SafeExprParser {
  private readonly tokens: Token[];
  private readonly env: Map<string, SafeValue>;
  private pos = 0;
  private steps = 0;

  constructor(tokens: Token[], env: Map<string, SafeValue>) {
    this.tokens = tokens;
    this.env = env;
  }

  private tick() {
    this.steps++;
    if (this.steps > MAX_STEPS) {
      throw new SafePreviewError("Expression complexity limit exceeded in client preview.", true);
    }
  }

  private peek(): Token {
    return this.tokens[this.pos] || { kind: "eof", value: "" };
  }

  private consume(): Token {
    const t = this.peek();
    this.pos++;
    return t;
  }

  private match(kind: TokenKind, value?: string): boolean {
    const t = this.peek();
    if (t.kind === kind && (value === undefined || t.value === value)) {
      this.pos++;
      return true;
    }
    return false;
  }

  parse(): SafeValue {
    const val = this.parseOr();
    if (this.peek().kind !== "eof") {
      throw new SafePreviewError(`Unexpected token '${this.peek().value}' in client preview.`);
    }
    return val;
  }

  parseArgList(): SafeValue[] {
    const args: SafeValue[] = [];
    if (this.peek().kind === "eof") return args;
    args.push(this.parseOr());
    while (this.match("punct", ",")) {
      if (this.peek().kind === "eof") break;
      args.push(this.parseOr());
    }
    if (this.peek().kind !== "eof") {
      throw new SafePreviewError(`Unexpected token '${this.peek().value}' in arguments.`);
    }
    return args;
  }

  private parseOr(): SafeValue {
    let left = this.parseAnd();
    while (
      this.match("op", "||") ||
      (this.peek().kind === "ident" && this.peek().value === "or" && !!this.consume())
    ) {
      this.tick();
      const right = this.parseAnd();
      left = Boolean(left) || Boolean(right);
    }
    return left;
  }

  private parseAnd(): SafeValue {
    let left = this.parseComparison();
    while (
      this.match("op", "&&") ||
      (this.peek().kind === "ident" && this.peek().value === "and" && !!this.consume())
    ) {
      this.tick();
      const right = this.parseComparison();
      left = Boolean(left) && Boolean(right);
    }
    return left;
  }

  private parseComparison(): SafeValue {
    let left = this.parseAdditive();
    const ops = ["===", "!==", "==", "!=", "<=", ">=", "<", ">"];
    while (this.peek().kind === "op" && ops.includes(this.peek().value)) {
      this.tick();
      const op = this.consume().value;
      const right = this.parseAdditive();
      switch (op) {
        case "===":
        case "==":
          left = left === right;
          break;
        case "!==":
        case "!=":
          left = left !== right;
          break;
        case "<":
          left = (left as any) < (right as any);
          break;
        case "<=":
          left = (left as any) <= (right as any);
          break;
        case ">":
          left = (left as any) > (right as any);
          break;
        case ">=":
          left = (left as any) >= (right as any);
          break;
      }
    }
    return left;
  }

  private parseAdditive(): SafeValue {
    let left = this.parseMultiplicative();
    while (this.peek().kind === "op" && (this.peek().value === "+" || this.peek().value === "-")) {
      this.tick();
      const op = this.consume().value;
      const right = this.parseMultiplicative();
      if (op === "+") {
        if (typeof left === "string" || typeof right === "string") {
          left = String(left) + String(right);
        } else if (typeof left === "number" && typeof right === "number") {
          left = left + right;
        } else {
          throw new SafePreviewError("Invalid operands for '+' in client preview.");
        }
      } else {
        if (typeof left !== "number" || typeof right !== "number") {
          throw new SafePreviewError("Invalid operands for '-' in client preview.");
        }
        left = left - right;
      }
    }
    return left;
  }

  private parseMultiplicative(): SafeValue {
    let left = this.parsePower();
    while (this.peek().kind === "op" && ["*", "/", "//", "%"].includes(this.peek().value)) {
      this.tick();
      const op = this.consume().value;
      const right = this.parsePower();
      if (typeof left !== "number" || typeof right !== "number") {
        if (op === "*" && typeof left === "string" && typeof right === "number" && right >= 0 && right <= 100) {
          left = left.repeat(Math.floor(right));
          continue;
        }
        throw new SafePreviewError(`Invalid operands for '${op}' in client preview.`);
      }
      if ((op === "/" || op === "//" || op === "%") && right === 0) {
        throw new SafePreviewError("Division by zero.");
      }
      if (op === "*") left = left * right;
      else if (op === "/") left = left / right;
      else if (op === "//") left = Math.floor(left / right);
      else left = left % right;
    }
    return left;
  }

  private parsePower(): SafeValue {
    const base = this.parseUnary();
    if (this.match("op", "**")) {
      this.tick();
      const exp = this.parsePower();
      if (typeof base !== "number" || typeof exp !== "number") {
        throw new SafePreviewError("Invalid operands for '**' in client preview.");
      }
      return Math.pow(base, exp);
    }
    return base;
  }

  private parseUnary(): SafeValue {
    this.tick();
    if (this.match("op", "-")) {
      const val = this.parseUnary();
      if (typeof val !== "number") throw new SafePreviewError("Invalid unary '-' operand.");
      return -val;
    }
    if (this.match("op", "+")) {
      const val = this.parseUnary();
      if (typeof val !== "number") throw new SafePreviewError("Invalid unary '+' operand.");
      return +val;
    }
    if (
      this.match("op", "!") ||
      (this.peek().kind === "ident" && this.peek().value === "not" && !!this.consume())
    ) {
      return !this.parseUnary();
    }
    return this.parsePostfix();
  }

  private parsePostfix(): SafeValue {
    let val = this.parsePrimary();
    while (true) {
      this.tick();
      if (this.match("punct", "[")) {
        // Slice or index on strings/arrays only
        let startIdx: number | null = null;
        if (this.peek().kind !== "punct" || this.peek().value !== ":") {
          const idxVal = this.parseOr();
          if (typeof idxVal !== "number") throw new SafePreviewError("Index must be numeric.");
          startIdx = idxVal;
        }
        if (this.match("punct", ":")) {
          let endIdx: number | undefined;
          if (this.peek().kind !== "punct" || this.peek().value !== "]") {
            const eVal = this.parseOr();
            if (typeof eVal !== "number") throw new SafePreviewError("Slice end must be numeric.");
            endIdx = eVal;
          }
          if (!this.match("punct", "]")) throw new SafePreviewError("Missing ']' in slice.");
          if (typeof val !== "string" && !Array.isArray(val)) {
            throw new SafePreviewError("Slicing is supported only on strings and arrays.");
          }
          val = val.slice(startIdx ?? 0, endIdx);
        } else {
          if (!this.match("punct", "]")) throw new SafePreviewError("Missing ']' in index.");
          if (typeof val !== "string" && !Array.isArray(val)) {
            throw new SafePreviewError("Indexing is supported only on strings and arrays.");
          }
          const idx = startIdx ?? 0;
          const resolved = idx < 0 ? val.length + idx : idx;
          val = resolved >= 0 && resolved < val.length ? val[resolved] : null;
        }
      } else if (this.match("punct", ".")) {
        const propTok = this.consume();
        if (propTok.kind !== "ident") throw new SafePreviewError("Expected property name.");
        if (DISALLOWED_IDENTIFIERS.has(propTok.value)) {
          throw new SafePreviewError(
            `Preview blocked: access to '.${propTok.value}' is disabled in client preview.`,
            true
          );
        }
        if (propTok.value === "length" && (typeof val === "string" || Array.isArray(val))) {
          val = val.length;
        } else {
          throw new SafePreviewError(
            `Unsupported property '.${propTok.value}' in client preview.`
          );
        }
      } else {
        break;
      }
    }
    return val;
  }

  private parsePrimary(): SafeValue {
    this.tick();
    const tok = this.consume();

    if (tok.kind === "number") {
      return Number(tok.value);
    }
    if (tok.kind === "string") {
      return tok.value;
    }
    if (tok.kind === "punct" && tok.value === "(") {
      const inner = this.parseOr();
      if (!this.match("punct", ")")) throw new SafePreviewError("Missing closing ')'.");
      return inner;
    }
    if (tok.kind === "punct" && tok.value === "[") {
      const items: SafeValue[] = [];
      if (!this.match("punct", "]")) {
        items.push(this.parseOr());
        while (this.match("punct", ",")) {
          if (this.peek().kind === "punct" && this.peek().value === "]") break;
          if (items.length >= MAX_ARRAY_LEN) throw new SafePreviewError("Array literal too large.");
          items.push(this.parseOr());
        }
        if (!this.match("punct", "]")) throw new SafePreviewError("Missing closing ']'.");
      }
      return items;
    }
    if (tok.kind === "ident") {
      if (tok.value === "true" || tok.value === "True") return true;
      if (tok.value === "false" || tok.value === "False") return false;
      if (tok.value === "null" || tok.value === "None") return null;
      if (tok.value === "len" && this.match("punct", "(")) {
        const arg = this.parseOr();
        if (!this.match("punct", ")")) throw new SafePreviewError("Missing ')' in len().");
        if (typeof arg !== "string" && !Array.isArray(arg)) {
          throw new SafePreviewError("len() expects a string or array.");
        }
        return arg.length;
      }
      if (this.peek().kind === "punct" && this.peek().value === "(") {
        throw new SafePreviewError(
          `Preview blocked: arbitrary function call '${tok.value}()' is disabled in client preview.`,
          true
        );
      }
      if (this.env.has(tok.value)) {
        return this.env.get(tok.value) ?? null;
      }
      throw new SafePreviewError(`Undefined identifier '${tok.value}' in client preview.`);
    }

    throw new SafePreviewError(`Unexpected syntax '${tok.value}' in client preview.`);
  }
}

function formatSafeValue(val: SafeValue): string {
  if (val === null) return "None";
  if (Array.isArray(val)) return `[${val.map(formatSafeValue).join(", ")}]`;
  return String(val);
}

function stripOuterParensCall(line: string, fnPattern: RegExp): string | null {
  const m = line.match(fnPattern);
  if (!m) return null;
  const openIdx = line.indexOf("(", m.index ?? 0);
  if (openIdx === -1) return null;
  let depth = 0;
  let quote: string | null = null;
  for (let i = openIdx; i < line.length; i++) {
    const c = line[i];
    if (quote) {
      if (c === "\\") {
        i++;
        continue;
      }
      if (c === quote) quote = null;
      continue;
    }
    if (c === '"' || c === "'") {
      quote = c;
      continue;
    }
    if (c === "(") depth++;
    else if (c === ")") {
      depth--;
      if (depth === 0) {
        const trailing = line.slice(i + 1).trim();
        if (trailing && trailing !== ";") return null;
        return line.slice(openIdx + 1, i);
      }
    }
  }
  return null;
}

/**
 * Safely previews simple educational print/console.log scripts without any Function()/eval() execution.
 */
export function evaluateSafePlayground(
  code: string,
  checks: PlaygroundCheckItem[] = []
): PlaygroundEvaluationResult {
  const env = new Map<string, SafeValue>();
  const printLogs: string[] = [];
  let blocked = false;
  let output = "";
  let exitCode = 0;

  try {
    const rawLines = code.split(/\r?\n/);
    for (const rawLine of rawLines) {
      const line = rawLine.trim();
      if (!line || line.startsWith("#") || line.startsWith("//")) continue;

      // Reject dynamic execution keywords anywhere on non-comment lines
      for (const kw of DISALLOWED_IDENTIFIERS_LIST) {
        const re = new RegExp(`\\b${kw}\\b`);
        if (re.test(line)) {
          throw new SafePreviewError(
            `Preview blocked: unsafe or dynamic expression '${kw}' is disabled in client preview.`,
            true
          );
        }
      }

      // 1. print(...) or console.log(...)
      const printInner =
        stripOuterParensCall(line, /^print\s*\(/) ??
        stripOuterParensCall(line, /^console\.log\s*\(/);
      if (printInner !== null) {
        const tokens = tokenizeExpr(printInner);
        const parser = new SafeExprParser(tokens, env);
        const args = parser.parseArgList();
        printLogs.push(args.map(formatSafeValue).join(" "));
        continue;
      }

      // 2. Simple local variable assignment: [const|let|var] name = expr
      const assignLine = line.endsWith(";") ? line.slice(0, -1).trim() : line;
      const assignMatch = assignLine.match(/^(?:(?:const|let|var)\s+)?([a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*(.+)$/);
      if (assignMatch && !assignLine.startsWith("==") && !assignMatch[2].startsWith("=")) {
        const [, varName, rhs] = assignMatch;
        if (DISALLOWED_IDENTIFIERS.has(varName)) {
          throw new SafePreviewError(`Preview blocked: reserved identifier '${varName}' is not allowed.`, true);
        }
        const tokens = tokenizeExpr(rhs.trim());
        const parser = new SafeExprParser(tokens, env);
        env.set(varName, parser.parse());
        continue;
      }

      // Other non-empty statements are not dynamically evaluated on client
      throw new SafePreviewError(
        "Client-side preview supports local assignments and print()/console.log() expressions only. Use the backend task runner for full code execution."
      );
    }

    output = printLogs.length > 0 ? printLogs.join("\n") : "Program preview ready (no stdout).";
  } catch (err: any) {
    exitCode = 1;
    blocked = err instanceof SafePreviewError ? err.isSecurityBlock : false;
    output = err instanceof SafePreviewError ? err.message : `Preview Error: ${err?.message || "Invalid expression"}`;
  }

  const checkResults: PlaygroundCheckResult[] = checks.map((c) => {
    const passed = exitCode === 0 && output.includes(c.expected);
    return {
      passed,
      message: passed
        ? `Check passed: output contains "${c.expected}"`
        : `Check failed: expected "${c.expected}" in stdout`,
    };
  });

  return { output, exitCode, checkResults, blocked };
}
