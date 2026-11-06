"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { getToken } from "@/lib/auth";

export default function Home() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const contactEmail =
    process.env.NEXT_PUBLIC_CONTACT_EMAIL || "contact@opportunityai.org";

  useEffect(() => {
    setIsLoggedIn(!!getToken());
  }, []);

  return (
    <div className="max-w-5xl mx-auto pb-20 pt-8 sm:pt-14">
      {/* Hero Section */}
      <div className="text-center max-w-3xl mx-auto mb-16">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-50 border border-indigo-200 text-indigo-700 text-xs font-semibold uppercase tracking-wider mb-6">
          Tailored for Indian College Degree Students (BSc, BCA, BCom, MCA &amp; More)
        </div>

        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-slate-900 leading-tight">
          From confused to job-ready:{" "}
          <span className="text-indigo-600 block sm:inline">
            a personal career plan with real projects
          </span>
        </h1>

        <p className="mt-6 text-lg text-slate-600 leading-relaxed max-w-2xl mx-auto">
          Tell us your branch, year and target role. We analyze your skill gaps
          and build a week-by-week roadmap with portfolio projects that stand out
          to recruiters.
        </p>

        {/* CTA Buttons */}
        <div className="mt-8 flex flex-col sm:flex-row items-center justify-center gap-4">
          <Link
            href={isLoggedIn ? "/dashboard" : "/signup"}
            className="w-full sm:w-auto px-7 py-3.5 rounded-xl bg-indigo-600 text-white font-bold text-base hover:bg-indigo-700 transition-all shadow-md hover:shadow-indigo-500/25 text-center"
          >
            {isLoggedIn ? "Go to Dashboard &rarr;" : "Get Started — It's Free"}
          </Link>
          {!isLoggedIn && (
            <Link
              href="/login"
              className="w-full sm:w-auto px-7 py-3.5 rounded-xl bg-white border border-slate-300 text-slate-700 font-semibold text-base hover:bg-slate-50 transition-all text-center"
            >
              Log In
            </Link>
          )}
        </div>
      </div>

      {/* 4-Step How It Works */}
      <section className="mb-20">
        <div className="text-center mb-10">
          <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900">
            How It Works
          </h2>
          <p className="text-sm text-slate-500 mt-1">
            4 simple steps to bridge the gap between college coursework and industry expectations
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-between">
            <div>
              <div className="w-10 h-10 rounded-xl bg-indigo-50 text-indigo-600 font-extrabold text-base flex items-center justify-center mb-4 border border-indigo-100">
                1
              </div>
              <h3 className="font-bold text-slate-900 text-base mb-1">
                Share your profile
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Provide your branch, year of study, college, current skills, and weekly hours available for dedicated learning.
              </p>
            </div>
            <span className="text-[11px] font-medium text-indigo-600 mt-4 block">
              Takes 2 minutes &rarr;
            </span>
          </div>

          <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-between">
            <div>
              <div className="w-10 h-10 rounded-xl bg-indigo-50 text-indigo-600 font-extrabold text-base flex items-center justify-center mb-4 border border-indigo-100">
                2
              </div>
              <h3 className="font-bold text-slate-900 text-base mb-1">
                Role fit analysis
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Receive honest, qualitative fit assessments for Web Developer and Data/AI tracks with specific reasons and transferrable strengths.
              </p>
            </div>
            <span className="text-[11px] font-medium text-indigo-600 mt-4 block">
              No fake percentages &rarr;
            </span>
          </div>

          <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-between">
            <div>
              <div className="w-10 h-10 rounded-xl bg-indigo-50 text-indigo-600 font-extrabold text-base flex items-center justify-center mb-4 border border-indigo-100">
                3
              </div>
              <h3 className="font-bold text-slate-900 text-base mb-1">
                Follow your roadmap
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Work through a sequential, week-by-week curriculum calibrated to your available hours, checking off steps as you finish.
              </p>
            </div>
            <span className="text-[11px] font-medium text-indigo-600 mt-4 block">
              Paced with hour estimates &rarr;
            </span>
          </div>

          <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm flex flex-col justify-between">
            <div>
              <div className="w-10 h-10 rounded-xl bg-indigo-50 text-indigo-600 font-extrabold text-base flex items-center justify-center mb-4 border border-indigo-100">
                4
              </div>
              <h3 className="font-bold text-slate-900 text-base mb-1">
                Build real projects
              </h3>
              <p className="text-xs text-slate-600 leading-relaxed">
                Build 3 distinctive, practical software systems (no cloned tutorials) with suggested tech stacks and recruiter talking points.
              </p>
            </div>
            <span className="text-[11px] font-medium text-indigo-600 mt-4 block">
              Resume-ready evidence &rarr;
            </span>
          </div>
        </div>
      </section>

      {/* Static Sample Plan Preview Card */}
      <section className="mb-20">
        <div className="text-center mb-8">
          <span className="text-xs font-bold uppercase tracking-wider text-indigo-600 bg-indigo-50 px-3 py-1 rounded-full border border-indigo-200">
            Interactive Preview
          </span>
          <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 mt-2">
            What your personalized plan looks like
          </h2>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 shadow-lg p-6 sm:p-8 max-w-3xl mx-auto space-y-6">
          {/* Sample Plan Header */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-5 border-b border-slate-100">
            <div>
              <div className="flex items-center gap-2">
                <span className="text-xs font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700 border border-indigo-200 px-2.5 py-0.5 rounded-full">
                  🌐 Web Developer Track
                </span>
                <span className="text-xs font-semibold bg-emerald-50 text-emerald-800 border border-emerald-200 px-2.5 py-0.5 rounded-full">
                  High Fit
                </span>
              </div>
              <h3 className="text-xl font-bold text-slate-900 mt-2">
                Sample: Year 3 CSE Student (15 hrs/week)
              </h3>
            </div>
            <span className="text-xs font-medium text-slate-400">
              10-Week Roadmap &middot; 3 Projects
            </span>
          </div>

          {/* Sample Steps Preview */}
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-3">
              Sample Roadmap Steps:
            </h4>
            <div className="space-y-2.5">
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 flex items-center justify-between gap-3 text-xs">
                <div className="flex items-center gap-2.5">
                  <span className="w-5 h-5 rounded-full bg-emerald-500 text-white flex items-center justify-center font-bold text-[10px]">
                    ✓
                  </span>
                  <div>
                    <span className="font-bold text-slate-900 block">
                      FastAPI CRUD Endpoints & Pydantic Validation
                    </span>
                    <span className="text-slate-500 text-[11px]">
                      Phase 1: REST API Architecture &middot; Est. 7 hours
                    </span>
                  </div>
                </div>
                <span className="text-[10px] font-semibold bg-emerald-100 text-emerald-800 px-2 py-0.5 rounded">
                  Completed
                </span>
              </div>

              <div className="p-3 bg-white rounded-xl border border-indigo-200 flex items-center justify-between gap-3 text-xs shadow-sm">
                <div className="flex items-center gap-2.5">
                  <span className="w-5 h-5 rounded-full border-2 border-indigo-600 flex items-center justify-center text-[10px] text-indigo-600 font-bold">
                    2
                  </span>
                  <div>
                    <span className="font-bold text-slate-900 block">
                      JWT Authentication & Hashed Password Storage
                    </span>
                    <span className="text-slate-500 text-[11px]">
                      Phase 2: Security & Session Integrity &middot; Est. 8 hours
                    </span>
                  </div>
                </div>
                <span className="text-[10px] font-semibold bg-indigo-50 text-indigo-700 px-2 py-0.5 rounded border border-indigo-200">
                  Next Step
                </span>
              </div>
            </div>
          </div>

          {/* Sample Project Preview */}
          <div className="p-4 bg-indigo-50/60 rounded-xl border border-indigo-100 text-xs">
            <span className="text-[10px] font-bold uppercase tracking-wider text-indigo-600 block mb-1">
              Sample Project Suggestion
            </span>
            <h5 className="font-bold text-slate-900 text-sm mb-1">
              Campus Resource Exchange Platform
            </h5>
            <p className="text-slate-600 mb-2 leading-relaxed">
              Peer-to-peer equipment and lab book reservation system with overlapping booking prevention constraints and token authentication.
            </p>
            <div className="flex flex-wrap gap-1.5">
              <span className="bg-white border border-indigo-200 px-2 py-0.5 rounded text-[11px] font-medium text-indigo-700">
                FastAPI
              </span>
              <span className="bg-white border border-indigo-200 px-2 py-0.5 rounded text-[11px] font-medium text-indigo-700">
                SQLAlchemy
              </span>
              <span className="bg-white border border-indigo-200 px-2 py-0.5 rounded text-[11px] font-medium text-indigo-700">
                Next.js
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* For Colleges Section */}
      <section className="mb-20 bg-slate-50 rounded-2xl border border-slate-200 p-8 sm:p-10 text-center max-w-3xl mx-auto">
        <span className="text-2xl block mb-2">🏛️</span>
        <h2 className="text-2xl font-bold text-slate-900 mb-2">
          For Colleges & Placement Cells
        </h2>
        <p className="text-slate-600 text-sm max-w-xl mx-auto mb-6 leading-relaxed">
          OpportunityAI helps institutions bridge curriculum gaps, mentor students
          at scale with personalized tracks, and prepare cohorts for technical campus drives.
          Partner with us to support your students.
        </p>
        <a
          href={`mailto:${contactEmail}?subject=Partnership%20Inquiry%20from%20College`}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-white border border-slate-300 text-slate-800 font-semibold text-sm hover:bg-slate-100 transition-colors shadow-sm"
        >
          <span>✉️</span> Contact: {contactEmail}
        </a>
      </section>
    </div>
  );
}

