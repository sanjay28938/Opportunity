import type { Metadata } from "next";
import { cookies, headers } from "next/headers";
import Navbar from "@/components/Navbar";
import AgentDockButton from "@/components/agents/AgentDockButton";
import SessionBoundary from "@/components/SessionBoundary";
import { fetchBackendMe } from "@/lib/bffServer";
import { SESSION_COOKIE_NAME } from "@/lib/routeSecurity";
import { User } from "@/types";
import "./globals.css";

export const metadata: Metadata = {
  title: "OpportunityAI - Career Planning for College Students",
  description: "Personalized AI roadmaps, skill gaps, and project ideas for Indian college students",
};

export default async function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const hdrs = await headers();
  const nonce = hdrs.get("x-nonce") ?? undefined;
  void nonce;

  const cookieStore = await cookies();
  const serverToken =
    hdrs.get("x-bff-session-token") ||
    cookieStore.get(SESSION_COOKIE_NAME)?.value ||
    "";
  const initialUser = serverToken
    ? ((await fetchBackendMe(serverToken)) as User | null)
    : null;

  return (
    <html lang="en">
      <body className="min-h-screen flex flex-col bg-slate-50 antialiased text-slate-900 selection:bg-indigo-100 selection:text-indigo-900">
        <SessionBoundary initialUser={initialUser}>
          <Navbar />
          <main className="flex-1 min-w-0 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 pb-24 sm:pb-10">
            {children}
          </main>
          <AgentDockButton />
          <footer className="border-t border-slate-200 bg-white py-6 mt-auto">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-slate-500">
              <span>&copy; {new Date().getFullYear()} OpportunityAI. Built for college students in India.</span>
              <div className="flex items-center gap-4">
                <a href="/privacy" className="hover:text-indigo-600 transition-colors underline">
                  Privacy Policy
                </a>
                <span>&middot;</span>
                <a href="mailto:contact@opportunityai.org" className="hover:text-indigo-600 transition-colors">
                  Support: contact@opportunityai.org
                </a>
              </div>
            </div>
          </footer>
        </SessionBoundary>
      </body>
    </html>
  );
}
