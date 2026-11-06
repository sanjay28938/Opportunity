"use client";

import { useEffect, useState, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { profileApi, domainApi, authApi } from "@/lib/api";
import { isAuthenticated, getUser } from "@/lib/auth";
import { Domain, SkillLevel, SelfRatedSkill, User, Profile } from "@/types";
import DomainDiscoveryModal from "@/components/DomainDiscoveryModal";

interface DomainTrackOption {
  months: number;
  label: string;
  tag: string;
  tagColor: string;
  tagBg: string;
  description: string;
  highlights: string[];
}

function getDomainTrackOptions(domainName?: string): DomainTrackOption[] {
  const lower = (domainName || "").toLowerCase();
  const isWeb = lower.includes("web") || lower.includes("full stack");
  const isJava = lower.includes("java");
  const isData = lower.includes("data") || lower.includes("analyst") || lower.includes("analytics");

  if (isWeb) {
    return [
      {
        months: 6,
        label: "6 Months",
        tag: "Accelerated Mastery",
        tagBg: "bg-indigo-100",
        tagColor: "text-indigo-800",
        description: "Zero-to-Hero Full-Stack Developer Track",
        highlights: [
          "Basics: Semantic HTML/CSS, Modern ES6+ JavaScript, DOM manipulation",
          "Intermediate: React component architecture, TypeScript, Tailwind CSS",
          "Advanced: Next.js App Router, Node/FastAPI REST APIs, PostgreSQL & Docker",
        ],
      },
      {
        months: 8,
        label: "8 Months",
        tag: "Comprehensive Foundation",
        tagBg: "bg-blue-100",
        tagColor: "text-blue-800",
        description: "Deep Architectural, Distributed & Production Systems",
        highlights: [
          "Complete foundational progression with guided theory drills & coding challenges",
          "Distributed systems: Redis caching, WebSockets, Kafka message queues",
          "2+ production capstones, multi-stage Docker containerization & CI/CD deployment",
        ],
      },
    ];
  }

  if (isJava) {
    return [
      {
        months: 5,
        label: "5 Months",
        tag: "Accelerated Mastery",
        tagBg: "bg-indigo-100",
        tagColor: "text-indigo-800",
        description: "Enterprise Java & Spring Boot Specialist Track",
        highlights: [
          "Basics: Java syntax, OOP inheritance, interfaces, exception handling",
          "Intermediate: Java Collections Framework, Streams API, multi-threading basics",
          "Advanced: Spring Boot 3 REST APIs, Hibernate/JPA relational persistence",
        ],
      },
      {
        months: 7,
        label: "7 Months",
        tag: "Comprehensive Foundation",
        tagBg: "bg-blue-100",
        tagColor: "text-blue-800",
        description: "High-Concurrency, Microservices & Cloud Enterprise Architecture",
        highlights: [
          "Deep dive: Java Virtual Threads (Project Loom), memory profiling & GC tuning",
          "Enterprise Microservices with Spring Cloud, Eureka, Resilience4j & Kafka",
          "Docker containerization, TestContainers integration suites, and cloud deployment",
        ],
      },
    ];
  }

  if (isData) {
    return [
      {
        months: 5,
        label: "5 Months",
        tag: "Accelerated Mastery",
        tagBg: "bg-indigo-100",
        tagColor: "text-indigo-800",
        description: "Modern Data Analytics & Business Intelligence Track",
        highlights: [
          "Basics: Relational database principles, SQL querying, multi-table joins",
          "Intermediate: Advanced SQL window functions, CTEs, Python Pandas & DuckDB",
          "Advanced: Interactive analytics dashboards with Streamlit and KPI metrics",
        ],
      },
      {
        months: 6,
        label: "6 Months",
        tag: "Comprehensive Foundation",
        tagBg: "bg-blue-100",
        tagColor: "text-blue-800",
        description: "Data Analysis, Warehousing & Applied AI Specialist Track",
        highlights: [
          "Dimensional modeling (Star Schema) and automated ETL data ingestion",
          "Applied Machine Learning: Scikit-learn regression, classification & RAG search",
          "End-to-end production data warehouse capstone with automated BI telemetry",
        ],
      },
    ];
  }

  // Python Systems / Cloud
  return [
    {
      months: 5,
      label: "5 Months",
      tag: "Accelerated Mastery",
      tagBg: "bg-indigo-100",
      tagColor: "text-indigo-800",
      description: "Python Backend & REST API Developer Track",
      highlights: [
        "Basics: Python syntax, control flow, functions, OOP & file operations",
        "Intermediate: FastAPI REST architecture, Pydantic v2 schemas & SQLAlchemy ORM",
        "Advanced: Asynchronous worker tasks with Celery/Redis & Pytest suites",
      ],
    },
    {
      months: 6,
      label: "6 Months",
      tag: "Comprehensive Foundation",
      tagBg: "bg-blue-100",
      tagColor: "text-blue-800",
      description: "High-Concurrency & Cloud Systems Architecture",
      highlights: [
        "Python AsyncIO event loop internals, concurrency patterns & non-blocking I/O",
        "Distributed task queues, rate limiting, and structured observability",
        "Multi-stage Docker builds, GitHub Actions CI/CD pipelines & production capstone",
      ],
    },
  ];
}

const COURSE_OPTIONS = [
  "B.Tech CSE/IT",
  "BCA",
  "MCA",
  "Other",
];

const YEAR_OPTIONS = [
  { value: 1, label: "1st Year (1st / 2nd Sem)" },
  { value: 2, label: "2nd Year (3rd / 4th Sem)" },
  { value: 3, label: "3rd Year (5th / 6th Sem)" },
  { value: 4, label: "4th Year / Final Year (7th / 8th Sem)" },
  { value: 5, label: "5th Year (Dual Degree)" },
];

function OnboardingContent() {
  const router = useRouter();
  const searchParams = useSearchParams();

  // Wizard state: 1 = Profile, 2 = Domain, 3 = Skills Checklist, 4 = Duration, 5 = Review
  const [step, setStep] = useState<number>(1);
  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // User & Domain metadata
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [domains, setDomains] = useState<Domain[]>([]);

  // Step 1: Academic Profile
  const [fullName, setFullName] = useState("");
  const [collegeName, setCollegeName] = useState("");
  const [course, setCourse] = useState("B.Tech CSE/IT");
  const [yearOfStudy, setYearOfStudy] = useState<number>(4);
  const [shortGoal, setShortGoal] = useState("");

  // Step 2: Domain
  const [selectedDomainId, setSelectedDomainId] = useState<number | null>(null);
  const [showDiscoveryModal, setShowDiscoveryModal] = useState(false);

  // Step 3: Self-rated skills
  // Map of skill name -> SkillLevel
  const [ratedSkills, setRatedSkills] = useState<Record<string, SkillLevel>>({});
  const [isTotalBeginner, setIsTotalBeginner] = useState(false);

  // Step 4: Duration (Domain-adaptive track: min 5 months)
  const [durationMonths, setDurationMonths] = useState<number>(5);

  useEffect(() => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    const initData = async () => {
      try {
        setInitialLoading(true);
        // Fetch current user and domain list in parallel
        const [me, domainList] = await Promise.all([
          authApi.getMe(),
          domainApi.list(),
        ]);
        setCurrentUser(me);
        setDomains(domainList);
        setFullName(me.full_name);
        if (me.college_name) {
          setCollegeName(me.college_name);
        }

        // Check if there is an existing profile
        const existingProfile = await profileApi.getProfile();
        if (existingProfile) {
          if (existingProfile.college_name) setCollegeName(existingProfile.college_name);
          if (existingProfile.course) setCourse(existingProfile.course);
          if (existingProfile.year_of_study) setYearOfStudy(existingProfile.year_of_study);
          if (existingProfile.short_goal) setShortGoal(existingProfile.short_goal);
          if (existingProfile.duration_months) {
            setDurationMonths(existingProfile.duration_months);
          }
          if (existingProfile.domain_id) {
            setSelectedDomainId(existingProfile.domain_id);
          } else if (existingProfile.target_role && domainList.length > 0) {
            const found = domainList.find(
              (d) => d.name.toLowerCase() === existingProfile.target_role.toLowerCase()
            );
            if (found) setSelectedDomainId(found.id);
          }

          if (existingProfile.self_rated_skills && existingProfile.self_rated_skills.length > 0) {
            const skillMap: Record<string, SkillLevel> = {};
            existingProfile.self_rated_skills.forEach((s) => {
              skillMap[s.skill] = s.level;
            });
            setRatedSkills(skillMap);
          }
        } else if (domainList.length > 0) {
          setSelectedDomainId(domainList[0].id);
        }

        // Support direct step jump if triggered via change domain (e.g., ?step=2)
        const stepParam = searchParams.get("step");
        if (stepParam && ["1", "2", "3", "4"].includes(stepParam)) {
          setStep(parseInt(stepParam, 10));
        }
      } catch (err: any) {
        console.error("Initialization error:", err);
      } finally {
        setInitialLoading(false);
      }
    };

    initData();
  }, [router, searchParams]);

  // Selected Domain object
  const currentDomain = domains.find((d) => d.id === selectedDomainId) || domains[0];

  // Toggle skill check in Step 3
  const handleToggleSkill = (skillName: string) => {
    setIsTotalBeginner(false);
    setRatedSkills((prev) => {
      const next = { ...prev };
      if (next[skillName]) {
        delete next[skillName];
      } else {
        next[skillName] = "Basic";
      }
      return next;
    });
  };

  // Change rating for checked skill
  const handleSetSkillLevel = (skillName: string, level: SkillLevel) => {
    setIsTotalBeginner(false);
    setRatedSkills((prev) => ({
      ...prev,
      [skillName]: level,
    }));
  };

  // Mark starting from scratch
  const handleMarkBeginner = () => {
    setIsTotalBeginner(true);
    setRatedSkills({});
  };

  // Validation before proceeding between steps
  const handleNextFromStep1 = () => {
    setError(null);
    if (!collegeName.trim()) {
      setError("Please provide your college name.");
      return;
    }
    setStep(2);
  };

  const handleNextFromStep2 = () => {
    setError(null);
    if (!selectedDomainId) {
      setError("Please select one technical domain to proceed.");
      return;
    }
    const domainObj = domains.find((d) => d.id === selectedDomainId);
    if (domainObj) {
      const options = getDomainTrackOptions(domainObj.name);
      if (!options.some((o) => o.months === durationMonths)) {
        setDurationMonths(options[0].months);
      }
    }
    setStep(3);
  };

  const handleNextFromStep3 = () => {
    setError(null);
    setStep(4);
  };

  const handleNextFromStep4 = () => {
    setError(null);
    setStep(5);
  };

  // Final submission of profile
  const handleFinalSubmit = async () => {
    if (!currentDomain) {
      setError("No domain selected.");
      return;
    }

    try {
      setLoading(true);
      setError(null);

      const selfRatedArray: SelfRatedSkill[] = Object.entries(ratedSkills).map(
        ([skill, level]) => ({ skill, level })
      );

      // Backwards-compatible skills array
      const flatSkills = selfRatedArray.length > 0
        ? selfRatedArray.map((s) => s.skill)
        : [`${currentDomain.name} Fundamentals`];

      await profileApi.upsertProfile({
        college_name: collegeName.trim(),
        course: course.trim(),
        year_of_study: Number(yearOfStudy),
        target_role: currentDomain.name,
        domain_id: currentDomain.id,
        duration_months: durationMonths,
        onboarding_completed: true,
        self_rated_skills: selfRatedArray,
        skills: flatSkills,
        interests: [currentDomain.name, "Software Development"],
        hours_per_week: 15,
        short_goal: shortGoal.trim() ? shortGoal.trim() : null,
      });

      // Navigate to the diagnostic splash benchmark page
      router.push("/diagnostic");
    } catch (err: any) {
      setError(err.message || "Failed to save profile. Please verify your details.");
      setLoading(false);
    }
  };

  if (initialLoading) {
    return (
      <div className="min-h-[70vh] flex items-center justify-center text-slate-500">
        <div className="text-center">
          <div className="w-10 h-10 border-4 border-indigo-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-sm font-medium">Setting up your onboarding workspace...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto py-6 px-4">
      {/* Header and Step Indicator */}
      <div className="mb-8 text-center">
        <span className="inline-block px-3 py-1 bg-indigo-50 text-indigo-700 text-xs font-semibold rounded-full border border-indigo-100 mb-2">
          Step {step} of 5 &bull; Student Onboarding
        </span>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
          {step === 1 && "Academic Profile & Education"}
          {step === 2 && "Choose Your Career Domain"}
          {step === 3 && "Core Domain Skills Checklist"}
          {step === 4 && "Select Program Duration"}
          {step === 5 && "Review & Benchmark Readiness"}
        </h1>
        <p className="text-slate-500 text-sm mt-1 max-w-lg mx-auto">
          {step === 1 && "Verify your university credentials and branch background."}
          {step === 2 && "Select the core specialization you want to master."}
          {step === 3 && "Tell us what you already know so we can customize your gaps."}
          {step === 4 && "Choose the timeline that fits your academic calendar."}
          {step === 5 && "Confirm your track details and proceed to diagnostic benchmark."}
        </p>

        {/* Progress Bar */}
        <div className="w-full bg-slate-100 h-2 rounded-full mt-6 overflow-hidden max-w-md mx-auto">
          <div
            className="bg-indigo-600 h-full transition-all duration-300 rounded-full"
            style={{ width: `${(step / 5) * 100}%` }}
          ></div>
        </div>
      </div>

      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-xl text-red-700 text-sm flex items-start gap-3">
          <span className="text-lg leading-none">⚠️</span>
          <div className="flex-1">{error}</div>
        </div>
      )}

      {/* Card Body */}
      <div className="bg-white border border-slate-200 rounded-2xl p-6 sm:p-8 shadow-sm">
        {/* ================= STEP 1: ACADEMIC PROFILE ================= */}
        {step === 1 && (
          <div className="space-y-6">
            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1.5">
                Full Name
              </label>
              <input
                type="text"
                disabled
                value={fullName}
                className="w-full px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-slate-600 text-sm cursor-not-allowed"
              />
              <span className="text-[11px] text-slate-400 mt-1 block">
                From your student registration account.
              </span>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1.5">
                Degree / Course <span className="text-red-500">*</span>
              </label>
              <select
                value={course}
                onChange={(e) => setCourse(e.target.value)}
                className="w-full px-4 py-2.5 bg-white border border-slate-300 rounded-xl text-slate-900 text-sm focus:ring-2 focus:ring-indigo-500 focus:outline-none"
              >
                {COURSE_OPTIONS.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
              {course === "Other" ? (
                <div className="mt-2.5 p-3 bg-amber-50 border border-amber-200 rounded-xl text-xs text-amber-900">
                  ⚠️ <strong>Notice:</strong> OpportunityAI is currently tailor-made for CSE/IT, BCA & MCA syllabi. Other branches are coming soon in future cohorts, but you can still follow any computer science domain track!
                </div>
              ) : (
                <div className="mt-1.5 text-[11px] text-slate-500">
                  Targeted directly for your technical university curriculum.
                </div>
              )}
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1.5">
                Current Year of Study <span className="text-red-500">*</span>
              </label>
              <select
                value={yearOfStudy}
                onChange={(e) => setYearOfStudy(Number(e.target.value))}
                className="w-full px-4 py-2.5 bg-white border border-slate-300 rounded-xl text-slate-900 text-sm focus:ring-2 focus:ring-indigo-500 focus:outline-none"
              >
                {YEAR_OPTIONS.map((y) => (
                  <option key={y.value} value={y.value}>
                    {y.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1.5">
                College / Institution <span className="text-red-500">*</span>
              </label>
              <input
                type="text"
                value={collegeName}
                onChange={(e) => setCollegeName(e.target.value)}
                placeholder="e.g. Demo Institute of Technology"
                className="w-full px-4 py-2.5 bg-white border border-slate-300 rounded-xl text-slate-900 text-sm focus:ring-2 focus:ring-indigo-500 focus:outline-none"
              />
              <span className="text-[11px] text-slate-500 mt-1 block">
                {currentUser?.college_name
                  ? "✓ Verified via your registered college invite code."
                  : "Enter your official college or university name."}
              </span>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1.5">
                Career Goal or Target Timeline (Optional)
              </label>
              <textarea
                value={shortGoal}
                onChange={(e) => setShortGoal(e.target.value)}
                rows={2}
                maxLength={300}
                placeholder="e.g. Crack campus placement as a developer within 6 months"
                className="w-full px-4 py-2.5 bg-white border border-slate-300 rounded-xl text-slate-900 text-sm focus:ring-2 focus:ring-indigo-500 focus:outline-none resize-none"
              />
              <span className="text-[11px] text-slate-400 mt-1 block text-right">
                {shortGoal.length}/300
              </span>
            </div>

            <div className="pt-4 border-t border-slate-100 flex justify-end">
              <button
                type="button"
                onClick={handleNextFromStep1}
                className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold text-sm shadow-sm transition-all flex items-center gap-2"
              >
                <span>Continue to Choose Domain</span>
                <span>&rarr;</span>
              </button>
            </div>
          </div>
        )}

        {/* ================= STEP 2: CHOOSE ONE DOMAIN ================= */}
        {step === 2 && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Select 1 Specialized Technical Track
              </p>
              <button
                type="button"
                onClick={() => setShowDiscoveryModal(true)}
                className="text-xs font-semibold text-indigo-600 hover:text-indigo-800 underline flex items-center gap-1"
              >
                <span>🤔 I&apos;m not sure yet</span>
              </button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {domains.map((d) => {
                const isSelected = selectedDomainId === d.id;
                return (
                  <div
                    key={d.id}
                    onClick={() => setSelectedDomainId(d.id)}
                    className={`p-5 rounded-2xl border-2 cursor-pointer transition-all relative ${
                      isSelected
                        ? "border-indigo-600 bg-indigo-50/40 shadow-sm"
                        : "border-slate-200 hover:border-indigo-300 bg-white"
                    }`}
                  >
                    <div className="flex items-start justify-between mb-2">
                      <h3 className="font-bold text-slate-900 text-base">
                        {d.name}
                      </h3>
                      <div
                        className={`w-5 h-5 rounded-full border-2 flex items-center justify-center ${
                          isSelected
                            ? "border-indigo-600 bg-indigo-600 text-white text-xs"
                            : "border-slate-300 bg-white"
                        }`}
                      >
                        {isSelected && "✓"}
                      </div>
                    </div>
                    <p className="text-xs text-slate-600 line-clamp-3 leading-relaxed mb-3">
                      {d.description}
                    </p>
                    <div className="text-[11px] font-semibold text-indigo-600 bg-indigo-50/80 px-2.5 py-1 rounded-md inline-block">
                      {d.skills?.length || 0} Core Skills
                    </div>
                  </div>
                );
              })}
            </div>

            <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
              <button
                type="button"
                onClick={() => setStep(1)}
                className="px-5 py-2.5 border border-slate-200 text-slate-700 hover:bg-slate-50 rounded-xl font-medium text-sm transition-all"
              >
                &larr; Back
              </button>
              <button
                type="button"
                onClick={handleNextFromStep2}
                className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold text-sm shadow-sm transition-all flex items-center gap-2"
              >
                <span>Continue to Skills Checklist</span>
                <span>&rarr;</span>
              </button>
            </div>
          </div>
        )}

        {/* ================= STEP 3: SKILL CHECKLIST ================= */}
        {step === 3 && (
          <div className="space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-slate-100">
              <div>
                <span className="text-xs font-semibold text-indigo-600 uppercase tracking-wider block">
                  Domain: {currentDomain?.name}
                </span>
                <p className="text-xs text-slate-500 mt-0.5">
                  Check the skills you have encountered and self-rate your level.
                </p>
              </div>
              <button
                type="button"
                onClick={handleMarkBeginner}
                className={`text-xs px-3 py-1.5 rounded-lg border font-medium transition-all ${
                  isTotalBeginner
                    ? "bg-amber-100 border-amber-300 text-amber-900"
                    : "border-slate-200 text-slate-600 hover:bg-slate-50"
                }`}
              >
                🌱 I&apos;m starting from scratch
              </button>
            </div>

            {isTotalBeginner && (
              <div className="p-3.5 bg-amber-50 border border-amber-200 rounded-xl text-xs text-amber-900 flex items-center gap-2">
                <span>🌱</span>
                <span>
                  No problem! Your roadmap will introduce each foundational concept from zero before progressing to advanced patterns.
                </span>
              </div>
            )}

            <div className="space-y-3 max-h-[380px] overflow-y-auto pr-1">
              {(currentDomain?.skills || []).map((s) => {
                const isChecked = !!ratedSkills[s.name];
                const currentLevel = ratedSkills[s.name] || "Basic";

                return (
                  <div
                    key={s.id}
                    className={`p-3.5 rounded-xl border transition-all ${
                      isChecked
                        ? "border-indigo-300 bg-indigo-50/20"
                        : "border-slate-200 hover:border-slate-300 bg-white"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-3">
                      <label className="flex items-center gap-3 cursor-pointer select-none flex-1">
                        <input
                          type="checkbox"
                          checked={isChecked}
                          onChange={() => handleToggleSkill(s.name)}
                          className="w-4 h-4 text-indigo-600 rounded border-slate-300 focus:ring-indigo-500"
                        />
                        <span className={`text-sm font-semibold ${isChecked ? "text-indigo-950" : "text-slate-800"}`}>
                          {s.name}
                        </span>
                        {s.is_core && (
                          <span className="text-[10px] uppercase font-bold text-slate-400 bg-slate-100 px-1.5 py-0.5 rounded">
                            Core
                          </span>
                        )}
                      </label>

                      {isChecked && (
                        <div className="flex items-center gap-1.5 bg-white p-1 rounded-lg border border-slate-200">
                          {(["Basic", "Intermediate", "Advanced"] as SkillLevel[]).map((lvl) => (
                            <button
                              key={lvl}
                              type="button"
                              onClick={() => handleSetSkillLevel(s.name, lvl)}
                              className={`px-2.5 py-1 text-[11px] font-semibold rounded-md transition-all ${
                                currentLevel === lvl
                                  ? "bg-indigo-600 text-white shadow-xs"
                                  : "text-slate-600 hover:bg-slate-100"
                              }`}
                            >
                              {lvl}
                            </button>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>

            <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
              <button
                type="button"
                onClick={() => setStep(2)}
                className="px-5 py-2.5 border border-slate-200 text-slate-700 hover:bg-slate-50 rounded-xl font-medium text-sm transition-all"
              >
                &larr; Back
              </button>
              <button
                type="button"
                onClick={handleNextFromStep3}
                className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold text-sm shadow-sm transition-all flex items-center gap-2"
              >
                <span>Continue to Duration</span>
                <span>&rarr;</span>
              </button>
            </div>
          </div>
        )}

        {/* ================= STEP 4: PROGRAM DURATION ================= */}
        {step === 4 && (() => {
          const trackOptions = getDomainTrackOptions(currentDomain?.name);
          return (
            <div className="space-y-6">
              <div>
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                  Calibrated Curriculum For:{" "}
                  <span className="text-indigo-600 font-bold">{currentDomain?.name}</span>
                </p>
                <h3 className="text-sm text-slate-600 mt-1">
                  Every curriculum is engineered to progress step-by-step from <strong>Basic syntax &amp; foundations</strong> to <strong>Production architecture &amp; capstones</strong>. Minimum duration is 5 months.
                </h3>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
                {trackOptions.map((opt) => {
                  const isSelected = durationMonths === opt.months;
                  return (
                    <div
                      key={opt.months}
                      onClick={() => setDurationMonths(opt.months)}
                      className={`p-6 rounded-2xl border-2 cursor-pointer transition-all relative ${
                        isSelected
                          ? "border-indigo-600 bg-indigo-50/40 shadow-sm"
                          : "border-slate-200 hover:border-indigo-300 bg-white"
                      }`}
                    >
                      <div className="flex items-center justify-between mb-3">
                        <span className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider ${opt.tagBg} ${opt.tagColor}`}>
                          {opt.tag}
                        </span>
                        <div
                          className={`w-5 h-5 rounded-full border-2 flex items-center justify-center ${
                            isSelected
                              ? "border-indigo-600 bg-indigo-600 text-white text-xs"
                              : "border-slate-300 bg-white"
                          }`}
                        >
                          {isSelected && "✓"}
                        </div>
                      </div>
                      <h3 className="text-2xl font-black text-slate-900 mb-1">
                        {opt.label}
                      </h3>
                      <p className="text-xs font-semibold text-indigo-700 mb-3">
                        {opt.description}
                      </p>
                      <ul className="text-xs text-slate-600 space-y-2 leading-relaxed">
                        {opt.highlights.map((h, idx) => (
                          <li key={idx} className="flex items-start gap-2">
                            <span className="text-emerald-500 font-bold">✓</span>
                            <span>{h}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  );
                })}
              </div>

              {/* Adaptive Calibration Explanatory Banner */}
              <div className="p-4 bg-indigo-50/70 border border-indigo-200/80 rounded-2xl text-xs text-indigo-950 space-y-2">
                <div className="flex items-center gap-2 font-bold text-indigo-900">
                  <span className="text-base">🧠</span>
                  <span>Adaptive Calibration via Diagnostic Test</span>
                </div>
                <p className="leading-relaxed text-indigo-900/90">
                  Your baseline diagnostic exam score automatically selects your personalized roadmap pattern: scoring <strong>&ge; 50%</strong> qualifies you for <strong>Pattern 1 ({trackOptions[0]?.label} Accelerated Mastery)</strong>, while scoring <strong>&lt; 50%</strong> qualifies you for <strong>Pattern 2 ({trackOptions[1]?.label} Comprehensive Foundation)</strong> with additional hands-on guidance.
                </p>
                <div className="text-[11px] text-indigo-700 font-medium pt-1 border-t border-indigo-200/60 flex items-center gap-1.5">
                  <span>📅</span>
                  <span>Daily schedule features structured conceptual Q&amp;A drills, hands-on coding challenges, and milestone exams every 20 days.</span>
                </div>
              </div>

              <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
                <button
                  type="button"
                  onClick={() => setStep(3)}
                  className="px-5 py-2.5 border border-slate-200 text-slate-700 hover:bg-slate-50 rounded-xl font-medium text-sm transition-all"
                >
                  &larr; Back
                </button>
                <button
                  type="button"
                  onClick={handleNextFromStep4}
                  className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold text-sm shadow-sm transition-all flex items-center gap-2"
                >
                  <span>Review &amp; Benchmark</span>
                  <span>&rarr;</span>
                </button>
              </div>
            </div>
          );
        })()}

        {/* ================= STEP 5: REVIEW & CONFIRM ================= */}
        {step === 5 && (
          <div className="space-y-6">
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
              Review Your Onboarding Details
            </p>

            <div className="bg-slate-50/70 rounded-2xl p-5 border border-slate-200 space-y-4 text-xs">
              <div className="grid grid-cols-2 gap-4 pb-3 border-b border-slate-200/80">
                <div>
                  <span className="text-slate-400 block font-medium">Student</span>
                  <span className="font-semibold text-slate-800 text-sm">{fullName}</span>
                </div>
                <div>
                  <span className="text-slate-400 block font-medium">College</span>
                  <span className="font-semibold text-slate-800 text-sm">{collegeName}</span>
                </div>
                <div>
                  <span className="text-slate-400 block font-medium">Degree &amp; Year</span>
                  <span className="font-semibold text-slate-800 text-sm">
                    {course} (Year {yearOfStudy})
                  </span>
                </div>
                <div>
                  <span className="text-slate-400 block font-medium">Chosen Track</span>
                  <span className="font-semibold text-indigo-700 text-sm">
                    {currentDomain?.name}
                  </span>
                </div>
              </div>

              <div>
                <span className="text-slate-400 block font-medium mb-1">
                  Duration &amp; Program Path
                </span>
                <span className="inline-block px-3 py-1 rounded-full font-bold bg-indigo-100 text-indigo-900">
                  {durationMonths} Months Track ({durationMonths * 4} Weeks &bull; ~20-day milestone checkpoints)
                </span>
              </div>

              <div>
                <span className="text-slate-400 block font-medium mb-1.5">
                  Self-Rated Skills ({Object.keys(ratedSkills).length})
                </span>
                {Object.keys(ratedSkills).length === 0 ? (
                  <span className="text-slate-500 italic">Starting from scratch (Beginner)</span>
                ) : (
                  <div className="flex flex-wrap gap-2">
                    {Object.entries(ratedSkills).map(([skill, level]) => (
                      <span
                        key={skill}
                        className="px-2.5 py-1 bg-white border border-slate-200 rounded-lg text-slate-700 font-medium"
                      >
                        {skill}: <strong className="text-indigo-600">{level}</strong>
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>

            <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
              <button
                type="button"
                onClick={() => setStep(4)}
                disabled={loading}
                className="px-5 py-2.5 border border-slate-200 text-slate-700 hover:bg-slate-50 rounded-xl font-medium text-sm transition-all"
              >
                &larr; Back
              </button>
              <button
                type="button"
                onClick={handleFinalSubmit}
                disabled={loading}
                className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold text-sm shadow-md shadow-indigo-100 hover:shadow-lg transition-all flex items-center gap-2 disabled:opacity-60"
              >
                {loading ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    <span>Saving Profile...</span>
                  </>
                ) : (
                  <>
                    <span>Complete Onboarding &amp; Start Diagnostic</span>
                    <span>&rarr;</span>
                  </>
                )}
              </button>
            </div>
          </div>
        )}
      </div>

      {/* AI Domain Discovery Quiz Modal (Phase 7) */}
      <DomainDiscoveryModal
        isOpen={showDiscoveryModal}
        onClose={() => setShowDiscoveryModal(false)}
        domains={domains}
        onSelectDomain={(domainId) => {
          setSelectedDomainId(domainId);
          setShowDiscoveryModal(false);
        }}
      />
    </div>
  );
}

export default function OnboardingPage() {
  return (
    <Suspense
      fallback={
        <div className="py-20 text-center text-slate-500">
          Loading onboarding wizard...
        </div>
      }
    >
      <OnboardingContent />
    </Suspense>
  );
}
