/**
 * Safe URL sanitization utilities (SEC-010).
 *
 * Allows only explicit http:// or https:// URLs (and optional internal relative paths),
 * while rejecting javascript:, data:, vbscript:, file:, protocol-relative //, control chars,
 * and whitespace/percent/HTML-entity obfuscated URI schemes.
 */

const CONTROL_CHARS_RE = /[\u0000-\u001F\u007F-\u009F]/;
const ANY_WHITESPACE_RE = /\s/;
const SCHEME_PREFIX_RE = /^([a-zA-Z][a-zA-Z0-9+.-]*):/;
const DANGEROUS_SCHEMES = new Set([
  "javascript",
  "vbscript",
  "data",
  "file",
  "blob",
  "about",
]);

function decodeEntitiesMinimal(input: string): string {
  return input
    .replace(/&#x([0-9a-fA-F]+);?/gi, (_, hex) => {
      const cp = parseInt(hex, 16);
      return Number.isFinite(cp) && cp >= 0 && cp <= 0x10ffff ? String.fromCodePoint(cp) : "";
    })
    .replace(/&#([0-9]+);?/g, (_, dec) => {
      const cp = parseInt(dec, 10);
      return Number.isFinite(cp) && cp >= 0 && cp <= 0x10ffff ? String.fromCodePoint(cp) : "";
    })
    .replace(/&colon;/gi, ":")
    .replace(/&tab;/gi, "\t")
    .replace(/&newline;/gi, "\n");
}

function hasUnsafeObfuscatedScheme(raw: string): boolean {
  const candidates: string[] = [raw];
  let current = raw;
  for (let i = 0; i < 2; i++) {
    let pctDecoded = current;
    try {
      pctDecoded = decodeURIComponent(current);
    } catch {
      // Malformed percent encoding; still check entity decode
    }
    const next = decodeEntitiesMinimal(pctDecoded);
    if (next === current) break;
    candidates.push(next);
    current = next;
  }

  for (const candidate of candidates) {
    const collapsed = candidate.replace(/[\u0000-\u001F\u007F-\u009F\s]+/g, "").toLowerCase();
    const match = collapsed.match(SCHEME_PREFIX_RE);
    if (match && DANGEROUS_SCHEMES.has(match[1])) {
      return true;
    }
    // Block protocol-relative URLs (//attacker.example)
    if (collapsed.startsWith("//") || collapsed.startsWith("\\\\")) {
      return true;
    }
  }
  return false;
}

/**
 * Validate and normalize an untrusted external URL strictly to http:// or https://.
 * Returns normalized URL string on success, or null if unsafe/malformed.
 */
export function sanitizeExternalUrl(rawUrl?: string | null): string | null {
  if (!rawUrl || typeof rawUrl !== "string") return null;
  if (CONTROL_CHARS_RE.test(rawUrl)) return null;

  const trimmed = rawUrl.trim();
  if (!trimmed) return null;
  if (ANY_WHITESPACE_RE.test(trimmed)) return null;
  if (trimmed.includes("\\")) return null;
  if (hasUnsafeObfuscatedScheme(trimmed)) return null;

  try {
    const parsed = new URL(trimmed);
    const proto = parsed.protocol.toLowerCase();
    if (proto !== "http:" && proto !== "https:") {
      return null;
    }
    if (!parsed.hostname) {
      return null;
    }
    return parsed.href;
  } catch {
    return null;
  }
}

export interface SanitizeHrefOptions {
  allowRelative?: boolean;
}

/**
 * Sanitize an anchor href allowing explicit http(s) URLs and, when enabled,
 * safe same-origin relative paths (/path, ?query, #hash). Rejects //host and unsafe schemes.
 */
export function sanitizeHref(
  rawUrl?: string | null,
  options: SanitizeHrefOptions = {}
): string | null {
  const { allowRelative = false } = options;
  if (!rawUrl || typeof rawUrl !== "string") return null;
  if (CONTROL_CHARS_RE.test(rawUrl)) return null;

  const trimmed = rawUrl.trim();
  if (!trimmed) return null;
  if (ANY_WHITESPACE_RE.test(trimmed)) return null;
  if (trimmed.includes("\\")) return null;
  if (hasUnsafeObfuscatedScheme(trimmed)) return null;

  if (allowRelative) {
    const isSafeRelative =
      (trimmed.startsWith("/") && !trimmed.startsWith("//") && !trimmed.startsWith("/\\")) ||
      trimmed.startsWith("#") ||
      trimmed.startsWith("?");
    if (isSafeRelative) {
      // Extra defense: reject any colon before first '/' unless after '#' / '?' query separator
      const preQuery = trimmed.split(/[?#]/, 1)[0];
      const collapsed = preQuery.replace(/\s+/g, "").toLowerCase();
      if (SCHEME_PREFIX_RE.test(collapsed)) {
        return null;
      }
      return trimmed;
    }
  }

  return sanitizeExternalUrl(trimmed);
}

export function isExternalHttpUrl(href: string): boolean {
  const lowered = href.toLowerCase();
  return lowered.startsWith("http://") || lowered.startsWith("https://");
}
