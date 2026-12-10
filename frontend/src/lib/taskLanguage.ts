import { DayTask } from "@/types/curriculum";

export type TaskRuntimeLanguage = "python" | "javascript" | "sql" | "java" | "spreadsheet";

const SQL_TASK_PATTERNS =
  /^\s*(?:SELECT|CREATE\s+(?:TABLE|INDEX|VIEW)|INSERT\s+INTO|WITH\s+[A-Za-z_]\w*\s+AS|UPDATE\s+\w+\s+SET|DELETE\s+FROM)\b/im;
const JAVA_CODE_PATTERNS =
  /(?:\b(?:public|private|protected|final)\s+(?:abstract\s+)?(?:class|interface|enum)\s+[A-Z]\w*|\babstract\s+class\s+[A-Z]\w*|^\s*interface\s+[A-Z]\w*\s*\{|\bpublic\s+static\s+void\s+main\b|\bimport\s+java\.|\bSystem\.out\.print)/m;
const PYTHON_CODE_PATTERNS =
  /^\s*(?:def\s+[A-Za-z_]\w*\s*\(|class\s+[A-Za-z_]\w*\s*(?:\(|:)|from\s+[A-Za-z_][\w.]*\s+import\s+|if\s+__name__\s*==)/m;
const JS_CODE_PATTERNS =
  /(?:^\s*(?:function\s+[A-Za-z_$]|const\s+[A-Za-z_$]|let\s+[A-Za-z_$]|var\s+[A-Za-z_$]|export\s+(?:default\s+|function\s+|const\s+|class\s+)|import\s+.+?\s+from\s+['"])|\bconsole\.log\s*\(|\bclass\s+[A-Z]\w*\s*\{)/m;

function stripCodeComments(starterCode: string): string {
  const withoutBlockComments = starterCode.replace(/\/\*[\s\S]*?\*\//g, "");
  return withoutBlockComments
    .split(/\r?\n/)
    .filter((line) => {
      const trimmed = line.trim();
      return trimmed.length > 0 && !trimmed.startsWith("#") && !trimmed.startsWith("--") && !trimmed.startsWith("//");
    })
    .join("\n");
}

function inferDomainIdFromTaskKey(taskKey?: string | null): number | null {
  const key = (taskKey || "").trim().toLowerCase();
  if (key.startsWith("d1_")) return 1;
  if (key.startsWith("py_")) return 2;
  if (key.startsWith("task_w")) return 3;
  if (key.startsWith("task_d4_")) return 4;
  const match = key.match(/^d(\d+)_/);
  if (match) return Number(match[1]);
  return null;
}

/**
 * Resolves the canonical sandbox runtime language for a task without scanning
 * natural-language problem statement prose for programming keywords.
 */
export function resolveTaskLanguage(
  task: Pick<DayTask, "task_key" | "task_type" | "starter_code" | "language" | "domain_id">,
  domainId?: number | null
): TaskRuntimeLanguage {
  if (task.task_type === "spreadsheet_analysis" || task.language === "spreadsheet") {
    return "spreadsheet";
  }

  if (
    task.language === "python" ||
    task.language === "javascript" ||
    task.language === "sql" ||
    task.language === "java"
  ) {
    return task.language;
  }

  if (task.task_type === "sql_query") {
    return "sql";
  }

  const starterCode = (task.starter_code || "").trim();
  if (starterCode) {
    if (
      /#\s*TODO:.*excel formula/i.test(starterCode) ||
      /^\s*(?:#\s*)?[A-Z]+\d+\s*[:=]\s*=/m.test(starterCode)
    ) {
      return "spreadsheet";
    }
    if (SQL_TASK_PATTERNS.test(starterCode)) {
      return "sql";
    }
    const codeBody = stripCodeComments(starterCode);
    if (codeBody) {
      if (PYTHON_CODE_PATTERNS.test(codeBody)) {
        return "python";
      }
      if (JAVA_CODE_PATTERNS.test(codeBody)) {
        return "java";
      }
      if (JS_CODE_PATTERNS.test(codeBody)) {
        return "javascript";
      }
    } else if (/^\s*--\s+/m.test(starterCode)) {
      return "sql";
    }
  }

  const effectiveDomainId = domainId ?? task.domain_id ?? inferDomainIdFromTaskKey(task.task_key);
  if (effectiveDomainId === 1) return "java";
  if (effectiveDomainId === 3) return "javascript";
  return "python";
}

export function getTaskRuntimeLabel(language: TaskRuntimeLanguage): string {
  switch (language) {
    case "spreadsheet":
      return "Spreadsheet Formula Exercise (Non-Executable Guided Mode) • Reference Formula Comparison";
    case "java":
      return "Java 21 Secure Docker Sandbox • Isolated Container & Timeout";
    case "sql":
      return "SQLite In-Memory Sandbox • Query Safety Shield & Timeout";
    case "javascript":
      return "Node.js v22 Sandbox • AST Security Shield & Timeout";
    case "python":
    default:
      return "Python 3.13 Sandbox • AST Security Shield & Timeout";
  }
}
