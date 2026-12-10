/**
 * SEC-010 Frontend Security Test Suite (Node built-in test runner + TypeScript transpiler).
 * Tests URL sanitization, CodePlayground safe evaluator (Function()/eval() removal),
 * MarkdownRenderer link/image protocol sanitization, and absence of unsafe eval sinks.
 */

import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const frontendDir = path.resolve(__dirname, "..");
const srcDir = path.join(frontendDir, "src");
const require = createRequire(import.meta.url);
const ts = require(path.join(frontendDir, "node_modules", "typescript"));
const React = require(path.join(frontendDir, "node_modules", "react"));
const ReactDOMServer = require(path.join(frontendDir, "node_modules", "react-dom", "server"));

const moduleCache = new Map();

function loadTsModule(relPath) {
  const absPath = path.join(srcDir, relPath);
  if (moduleCache.has(absPath)) {
    return moduleCache.get(absPath).exports;
  }

  const source = fs.readFileSync(absPath, "utf8");
  const { outputText } = ts.transpileModule(source, {
    compilerOptions: {
      module: ts.ModuleKind.CommonJS,
      target: ts.ScriptTarget.ES2020,
      jsx: ts.JsxEmit.ReactJSX,
      esModuleInterop: true,
    },
    fileName: absPath,
  });

  const mod = { exports: {} };
  moduleCache.set(absPath, mod);

  const localRequire = (specifier) => {
    if (specifier === "react") return React;
    if (specifier === "react/jsx-runtime") {
      return require(path.join(frontendDir, "node_modules", "react", "jsx-runtime.js"));
    }
    if (specifier.startsWith("@/")) {
      const targetRel = specifier.slice(2) + (specifier.endsWith(".tsx") ? "" : ".ts");
      const candidateTsx = specifier.slice(2) + ".tsx";
      if (fs.existsSync(path.join(srcDir, targetRel))) {
        return loadTsModule(targetRel);
      }
      if (fs.existsSync(path.join(srcDir, candidateTsx))) {
        return loadTsModule(candidateTsx);
      }
    }
    return require(specifier);
  };

  const wrapped = `(function(exports, require, module, __filename, __dirname) {\n${outputText}\n})`;
  const fn = vm.runInThisContext(wrapped, { filename: absPath });
  fn(mod.exports, localRequire, mod, absPath, path.dirname(absPath));
  return mod.exports;
}

const { sanitizeExternalUrl, sanitizeHref, isExternalHttpUrl } = loadTsModule("lib/safeUrl.ts");
const { evaluateSafePlayground } = loadTsModule("lib/safePlaygroundEval.ts");
const MarkdownRenderer = loadTsModule("components/MarkdownRenderer.tsx").default;

const UNSAFE_PAYLOADS = [
  "javascript:alert(1)",
  "JaVaScRiPt:alert(document.domain)",
  "   javascript:alert(1)",
  "java\tscript:alert(1)",
  "java\nscript:alert(1)",
  "java\rscript:alert(1)",
  "javascript\u0000:alert(1)",
  "java%73cript:alert(1)",
  "%6a%61%76%61%73%63%72%69%70%74:alert(1)",
  "&#106;avascript:alert(1)",
  "&#x6a;avascript:alert(1)",
  "java&colon;script",
  "javascript&colon;alert(1)",
  "data:text/html,<script>alert(1)</script>",
  "DATA:image/svg+xml,<svg onload=alert(1)>",
  "vbscript:msgbox(1)",
  "file:///etc/passwd",
  "//evil.example.com/phish",
  "/\\evil.example.com",
];

test("sanitizeExternalUrl rejects javascript:, data:, vbscript:, whitespace/control/encoded schemes", () => {
  for (const payload of UNSAFE_PAYLOADS) {
    assert.equal(sanitizeExternalUrl(payload), null, `Expected null for external URL ${JSON.stringify(payload)}`);
  }
  assert.equal(sanitizeExternalUrl("/relative/path"), null);
  assert.equal(sanitizeExternalUrl(""), null);
  assert.equal(sanitizeExternalUrl(null), null);
});

test("sanitizeExternalUrl and sanitizeHref permit safe HTTPS/HTTP and internal relative URLs", () => {
  assert.equal(sanitizeExternalUrl("https://opportunity.ai/docs"), "https://opportunity.ai/docs");
  assert.equal(sanitizeExternalUrl("HTTP://example.com/test?a=1"), "http://example.com/test?a=1");
  assert.equal(isExternalHttpUrl("https://opportunity.ai/docs"), true);

  assert.equal(sanitizeHref("/curriculum", { allowRelative: true }), "/curriculum");
  assert.equal(sanitizeHref("#checkpoints", { allowRelative: true }), "#checkpoints");
  assert.equal(sanitizeHref("?tab=overview", { allowRelative: true }), "?tab=overview");
  assert.equal(isExternalHttpUrl("/curriculum"), false);

  for (const payload of UNSAFE_PAYLOADS) {
    assert.equal(sanitizeHref(payload, { allowRelative: true }), null, `Expected null for href ${JSON.stringify(payload)}`);
  }
});

test("MarkdownRenderer blocks unsafe link/image URLs while preserving safe links, rel protections, and markdown features", () => {
  const md = [
    "# Lesson Title",
    "",
    "Safe [Docs](https://opportunity.ai/docs) and [Home](/dashboard).",
    "Unsafe [ClickMe](javascript:alert(1)) and [Obf](java%73cript:alert(1)) and [Ctrl](&#106;avascript:alert(1)).",
    "Safe ![Diagram](https://opportunity.ai/img.png) and unsafe ![BadImg](data:text/html,<script>alert(1)</script>).",
    "",
    "- **Bold** item with `inline_code` and *italic*",
    "",
    "```python",
    "print(1 + 2)",
    "```",
  ].join("\n");

  const html = ReactDOMServer.renderToStaticMarkup(
    React.createElement(MarkdownRenderer, { content: md })
  );

  // Safe external link gets target=_blank and rel="noopener noreferrer"
  assert.match(html, /href="https:\/\/opportunity\.ai\/docs"[^>]*target="_blank"[^>]*rel="noopener noreferrer"/);
  // Safe internal link does not force _blank
  assert.match(html, /href="\/dashboard"/);
  // Safe image renders with no-referrer
  assert.match(html, /<img[^>]*src="https:\/\/opportunity\.ai\/img\.png"[^>]*referrerPolicy="no-referrer"|<img[^>]*src="https:\/\/opportunity\.ai\/img\.png"[^>]*referrerpolicy="no-referrer"/i);

  // Unsafe URLs never enter href or src attributes
  assert.doesNotMatch(html, /javascript:/i);
  assert.doesNotMatch(html, /data:text\/html/i);
  assert.match(html, />ClickMe<\/span>/);
  assert.match(html, /\[Blocked unsafe image: BadImg\]/);

  // Existing markdown blocks still render properly
  assert.match(html, /<h4[^>]*>Lesson Title<\/h4>/);
  assert.match(html, /<strong[^>]*>Bold<\/strong>/);
  assert.match(html, /<code[^>]*>inline_code<\/code>/);
  assert.match(html, /<pre[^>]*><code>print\(1 \+ 2\)<\/code><\/pre>/);
});

test("CodePlayground safe evaluator rejects Function(), eval(), and DOM globals", () => {
  const attacks = [
    "print(Function('return window.localStorage.getItem(\"opportunity_ai_token\")')())",
    "console.log(new Function('return document.cookie')())",
    "print(eval('1 + 1'))",
    "console.log(window.location.href)",
    "print(document.cookie)",
    "print(localStorage.getItem('opportunity_ai_token'))",
    "x = fetch('https://evil.example')",
    "y = 1\nprint(y.__proto__)",
  ];

  for (const atk of attacks) {
    const res = evaluateSafePlayground(atk, [{ expected: "token" }]);
    assert.equal(res.exitCode, 1, `Expected exitCode=1 for ${atk}`);
    assert.equal(res.checkResults[0].passed, false);
    assert.match(res.output, /blocked|disabled|unsupported|undefined/i);
  }
});

test("CodePlayground safe evaluator runs legitimate arithmetic, variable, and string previews", () => {
  const code = [
    "x = 6",
    "let factor = 7",
    "arr = [10, 20, 30]",
    "print(x * factor)",
    "console.log('Sum:', arr[0] + arr[2])",
    "print(len(arr))",
  ].join("\n");

  const res = evaluateSafePlayground(code, [
    { expected: "42" },
    { expected: "Sum: 40" },
    { expected: "3" },
  ]);

  assert.equal(res.exitCode, 0, `Unexpected error: ${res.output}`);
  assert.equal(res.blocked, false);
  assert.equal(res.output, "42\nSum: 40\n3");
  assert.ok(res.checkResults.every((c) => c.passed));
});

test("Frontend source contains zero remaining Function() or eval() evaluation sinks (AST check)", () => {
  const stack = [srcDir];
  const violations = [];

  function checkAst(node, rel) {
    if (ts.isCallExpression(node) || ts.isNewExpression(node)) {
      if (ts.isIdentifier(node.expression)) {
        const name = node.expression.text;
        if (name === "Function" || name === "eval") {
          violations.push(`${rel}:${name}`);
        }
      }
    }
    ts.forEachChild(node, (child) => checkAst(child, rel));
  }

  while (stack.length > 0) {
    const dir = stack.pop();
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      const fullPath = path.join(dir, entry.name);
      if (entry.isDirectory()) {
        stack.push(fullPath);
      } else if (/\.(ts|tsx|js|jsx)$/.test(entry.name)) {
        const rel = path.relative(srcDir, fullPath).replace(/\\/g, "/");
        const content = fs.readFileSync(fullPath, "utf8");
        const sf = ts.createSourceFile(fullPath, content, ts.ScriptTarget.Latest, true);
        checkAst(sf, rel);
      }
    }
  }

  assert.deepEqual(violations, []);
});
