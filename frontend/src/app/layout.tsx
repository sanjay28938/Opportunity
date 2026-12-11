import type { Metadata } from "next";
import Navbar from "@/components/Navbar";
import AgentDockButton from "@/components/agents/AgentDockButton";
import "./globals.css";

export const metadata: Metadata = {
  title: "OpportunityAI - Career Planning for College Students",
  description: "Personalized AI roadmaps, skill gaps, and project ideas for Indian college students",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen flex flex-col bg-slate-50 antialiased text-slate-900 selection:bg-indigo-100 selection:text-indigo-900">
        <Navbar />
        <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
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
      </body>
    </html>
  );
}

