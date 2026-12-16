/** @type {import('next').NextConfig} */
const isProduction = process.env.NODE_ENV === "production";
const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

let apiOrigin = "http://localhost:8000";
try {
  apiOrigin = new URL(apiUrl).origin;
} catch {
  apiOrigin = "http://localhost:8000";
}

// SECURITY REMEDIATION (D6 / M-SEC-11): no bare https: wildcard and no
// 'unsafe-inline' in production script-src; middleware (routeSecurity.ts) adds
// per-request CSP nonces on page responses.
const connectSources = isProduction
  ? `'self' ${apiOrigin}`
  : `'self' ${apiOrigin} http://127.0.0.1:8000 ws://localhost:3000 ws://127.0.0.1:3000`;

const cspHeader = [
  "default-src 'self'",
  isProduction ? "script-src 'self'" : "script-src 'self' 'unsafe-inline' 'unsafe-eval'",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data: blob:",
  "font-src 'self' data:",
  `connect-src ${connectSources}`,
  "frame-ancestors 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "object-src 'none'",
].join("; ");

const securityHeaders = [
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "X-Frame-Options", value: "DENY" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()" },
  { key: "Content-Security-Policy", value: cspHeader },
];

const nextConfig = {
  reactStrictMode: true,
  poweredByHeader: false,
  skipMiddlewareUrlNormalize: true,
  async headers() {
    return [
      {
        source: "/(.*)",
        headers: securityHeaders,
      },
    ];
  },
};

export default nextConfig;
