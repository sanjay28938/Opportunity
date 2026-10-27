import Link from "next/link";

export default function Home() {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-50 border border-indigo-200 text-indigo-700 text-xs font-semibold uppercase tracking-wider mb-6">
        Tailored for College Students in India
      </div>

      <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-slate-900 max-w-3xl">
        Your Personalized Career Roadmap with{" "}
        <span className="text-indigo-600">OpportunityAI</span>
      </h1>

      <p className="mt-6 text-lg sm:text-xl text-slate-600 max-w-2xl">
        Fill your student profile, select your target role, and get a week-by-week
        actionable roadmap, skill gap analysis, and industry project ideas.
      </p>

      {/* Track badges */}
      <div className="mt-8 flex flex-wrap justify-center gap-3">
        <span className="px-4 py-2 rounded-lg bg-white border border-slate-200 text-slate-700 text-sm font-medium shadow-sm">
          🎯 Target Track: <strong className="text-indigo-600">Web Developer</strong>
        </span>
        <span className="px-4 py-2 rounded-lg bg-white border border-slate-200 text-slate-700 text-sm font-medium shadow-sm">
          🤖 Target Track: <strong className="text-indigo-600">Data/AI Beginner</strong>
        </span>
      </div>

      <div className="mt-10 flex flex-col sm:flex-row gap-4">
        <Link
          href="/signup"
          className="px-6 py-3.5 rounded-xl bg-indigo-600 text-white font-medium hover:bg-indigo-700 transition-all shadow-md hover:shadow-indigo-500/25 text-center"
        >
          Get Started — It&apos;s Free
        </Link>
        <Link
          href="/login"
          className="px-6 py-3.5 rounded-xl bg-white border border-slate-300 text-slate-700 font-medium hover:bg-slate-50 transition-all text-center"
        >
          Sign In to Your Account
        </Link>
      </div>
    </div>
  );
}
