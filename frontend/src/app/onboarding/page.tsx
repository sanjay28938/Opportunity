"use client";

import { useEffect, useState, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import {
  ArrowLeft,
  ArrowRight,
  Calendar,
  Check,
  Clock,
  Compass,
  Layers,
  Sparkles,
  GraduationCap,
  Award,
  CheckCircle2,
} from "lucide-react";
import { profileApi, domainApi, authApi, isDomainInAuthoring } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import {
  Domain,
  SkillLevel,
  SelfRatedSkill,
  StartingKnowledgeLevel,
  User,
} from "@/types";
import DomainDiscoveryModal from "@/components/DomainDiscoveryModal";
import { Card } from "@/components/ui/Card";
import { AlertBanner } from "@/components/ui/AlertBanner";
import { Badge } from "@/components/ui/Badge";

interface SemesterSetItem {
  setNumber: number;
  title: string;
  tier: string;
  tierBg: string;
  tierColor: string;
  weeks: number;
  focus: string;
  capstone: string;
}

interface ProgramSetsInfo {
  setCount: number;
  tiers: string[];
  tierLabel: string;
  description: string;
  weeklyHours: number;
  sets: SemesterSetItem[];
}

function getProgramSetsInfo(course: string, year: number, domainName?: string): ProgramSetsInfo {
  const isMCA = (course || "").toUpperCase().includes("MCA");
  const track = domainName || "Technical Domain";

  if (isMCA) {
    if (year === 1) {
      return {
        setCount: 3,
        tiers: ["essential", "standard"],
        tierLabel: "Essential + Standard",
        description: "Comprehensive 3-Set Masters Pathway covering Essential core syntax through Standard enterprise backend engineering.",
        weeklyHours: 10,
        sets: [
          {
            setNumber: 1,
            title: `Set 1: Advanced Core Foundations in ${track}`,
            tier: "Essential",
            tierBg: "bg-emerald-100",
            tierColor: "text-emerald-800",
            weeks: 26,
            focus: "Language runtime, memory models, core data structures & algorithms.",
            capstone: "Foundational Client/CLI Capstone",
          },
          {
            setNumber: 2,
            title: `Set 2: Enterprise Backend & Persistence`,
            tier: "Standard",
            tierBg: "bg-indigo-100",
            tierColor: "text-indigo-800",
            weeks: 26,
            focus: "Relational database schema design, ORMs, REST APIs & service architecture.",
            capstone: "Authenticated REST API Project",
          },
          {
            setNumber: 3,
            title: `Set 3: Full Integration & Deployment`,
            tier: "Standard",
            tierBg: "bg-indigo-100",
            tierColor: "text-indigo-800",
            weeks: 26,
            focus: "Automated QA testing, authentication security, Docker & cloud deployment.",
            capstone: "Full-Stack Enterprise Integration Capstone",
          },
        ],
      };
    } else {
      return {
        setCount: 2,
        tiers: ["essential"],
        tierLabel: "Essential Only",
        description: "Fast-Track 2-Set Placement Sprint for final year MCA students focusing on high-yield essential competencies.",
        weeklyHours: 8,
        sets: [
          {
            setNumber: 1,
            title: `Set 1: High-Yield Core Essentials in ${track}`,
            tier: "Essential",
            tierBg: "bg-emerald-100",
            tierColor: "text-emerald-800",
            weeks: 26,
            focus: "Core syntax, dynamic memory, control structures & problem-solving drills.",
            capstone: "Core Systems Project",
          },
          {
            setNumber: 2,
            title: `Set 2: Placement & System Design Sprint`,
            tier: "Essential",
            tierBg: "bg-emerald-100",
            tierColor: "text-emerald-800",
            weeks: 26,
            focus: "Web fundamentals, relational database querying & final defense portfolio.",
            capstone: "Placement Capstone Portfolio",
          },
        ],
      };
    }
  } else {
    // BCA Program
    if (year === 1) {
      return {
        setCount: 4,
        tiers: ["essential", "standard", "deep"],
        tierLabel: "Essential + Standard + Deep",
        description: "Full 4-Set Complete Mastery covering all tiers from foundational syntax to deep distributed systems and cloud architecture.",
        weeklyHours: 12,
        sets: [
          {
            setNumber: 1,
            title: `Set 1: Foundations & Core Logic in ${track}`,
            tier: "Essential",
            tierBg: "bg-emerald-100",
            tierColor: "text-emerald-800",
            weeks: 26,
            focus: "Syntax, memory models, data structures & algorithmic problem solving.",
            capstone: "Foundational Client Capstone",
          },
          {
            setNumber: 2,
            title: `Set 2: Modern Frameworks & Component Architecture`,
            tier: "Standard",
            tierBg: "bg-indigo-100",
            tierColor: "text-indigo-800",
            weeks: 26,
            focus: "Component design, client state management, routing & responsive UI.",
            capstone: "Interactive Full-Stack Project",
          },
          {
            setNumber: 3,
            title: `Set 3: Backend APIs & Relational Data`,
            tier: "Standard",
            tierBg: "bg-indigo-100",
            tierColor: "text-indigo-800",
            weeks: 26,
            focus: "RESTful API engineering, relational SQL, ORMs, JWT auth & security.",
            capstone: "Enterprise REST Microservice",
          },
          {
            setNumber: 4,
            title: `Set 4: Distributed Systems & Cloud Infrastructure`,
            tier: "Deep",
            tierBg: "bg-purple-100",
            tierColor: "text-purple-800",
            weeks: 26,
            focus: "Distributed caching with Redis, message queues, Docker & CI/CD pipelines.",
            capstone: "Distributed Enterprise Architecture Capstone",
          },
        ],
      };
    } else if (year === 2) {
      return {
        setCount: 3,
        tiers: ["essential", "standard"],
        tierLabel: "Essential + Standard",
        description: "Balanced 3-Set Pathway for second year BCA students covering essential foundations and intermediate full-stack engineering.",
        weeklyHours: 10,
        sets: [
          {
            setNumber: 1,
            title: `Set 1: Core Fundamentals & Primitives in ${track}`,
            tier: "Essential",
            tierBg: "bg-emerald-100",
            tierColor: "text-emerald-800",
            weeks: 26,
            focus: "Language foundations, responsive layouts & core memory mechanics.",
            capstone: "Interactive Client Capstone",
          },
          {
            setNumber: 2,
            title: `Set 2: Frameworks & Application Architecture`,
            tier: "Standard",
            tierBg: "bg-indigo-100",
            tierColor: "text-indigo-800",
            weeks: 26,
            focus: "Component architecture, REST APIs & relational persistence.",
            capstone: "Full Stack Integration Project",
          },
          {
            setNumber: 3,
            title: `Set 3: Enterprise Integration & Testing`,
            tier: "Standard",
            tierBg: "bg-indigo-100",
            tierColor: "text-indigo-800",
            weeks: 26,
            focus: "Automated QA testing, authentication security & production deployment.",
            capstone: "Enterprise Integration Capstone",
          },
        ],
      };
    } else {
      return {
        setCount: 2,
        tiers: ["essential"],
        tierLabel: "Essential Only",
        description: "Focused 2-Set Placement Sprint for final year BCA students emphasizing core competencies and interview readiness.",
        weeklyHours: 8,
        sets: [
          {
            setNumber: 1,
            title: `Set 1: Core Technical Foundations in ${track}`,
            tier: "Essential",
            tierBg: "bg-emerald-100",
            tierColor: "text-emerald-800",
            weeks: 26,
            focus: "Core syntax, control flow, memory allocations & practical logic drills.",
            capstone: "Core Portfolio Project",
          },
          {
            setNumber: 2,
            title: `Set 2: Placement Sprint & Final Capstone`,
            tier: "Essential",
            tierBg: "bg-emerald-100",
            tierColor: "text-emerald-800",
            weeks: 26,
            focus: "Web primitives, Git collaboration, SQL queries & final capstone defense.",
            capstone: "Placement Capstone Portfolio",
          },
        ],
      };
    }
  }
}

const COURSE_OPTIONS = [
  { code: "BCA", label: "BCA — Bachelor of Computer Applications", years: 3, totalSemesters: 6 },
  { code: "MCA", label: "MCA — Master of Computer Applications", years: 2, totalSemesters: 4 },
] as const;

const STARTING_KNOWLEDGE_OPTIONS: {
  value: StartingKnowledgeLevel;
  summary: string;
}[] = [
  { value: "Beginner", summary: "New to core syntax & fundamentals; step-by-step scaffolding." },
  { value: "Intermediate", summary: "Comfortable with core concepts; ready for APIs & projects." },
  { value: "Advanced", summary: "Strong practical skills; focus on architecture & systems." },
  { value: "Master", summary: "Deep specialization, performance tuning & capstone rigor." },
];

function getMaxSemesters(course: string): number {
  return (course || "").toUpperCase().includes("MCA") ? 4 : 6;
}

function getSemesterOptions(course: string) {
  const maxSem = getMaxSemesters(course);
  return Array.from({ length: maxSem }, (_, idx) => {
    const sem = idx + 1;
    const year = Math.ceil(sem / 2);
    return {
      value: sem,
      year,
      label: `Semester ${sem}`,
      sublabel: `Year ${year}`,
    };
  });
}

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

  // Step 1: Academic Profile & Semester Context
  const [fullName, setFullName] = useState("");
  const [collegeName, setCollegeName] = useState("");
  const [course, setCourse] = useState("BCA");
  const [currentSemester, setCurrentSemester] = useState<number | null>(null);
  const [hoursPerWeek, setHoursPerWeek] = useState<number>(15);
  const [usableWeeksPerSemester, setUsableWeeksPerSemester] = useState<number>(18);
  const [startingKnowledge, setStartingKnowledge] = useState<StartingKnowledgeLevel | null>(null);
  const [degreeSwitchNotice, setDegreeSwitchNotice] = useState<string | null>(null);
  const [existingUnconfirmedNotice, setExistingUnconfirmedNotice] = useState(false);
  const [shortGoal, setShortGoal] = useState("");

  const maxSemesters = getMaxSemesters(course);
  const degreeDurationYears = course.toUpperCase().includes("MCA") ? 2 : 3;
  const yearOfStudy = currentSemester ? Math.ceil(currentSemester / 2) : 1;
  const remainingSemesters =
    currentSemester !== null && currentSemester >= 1 && currentSemester <= maxSemesters
      ? maxSemesters - currentSemester + 1
      : null;
  const availableHoursPerSemester = usableWeeksPerSemester * hoursPerWeek;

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
          domainApi.listRegistryAll().catch(() => domainApi.list()),
        ]);
        setCurrentUser(me);
        setDomains(domainList);
        setFullName(me.full_name);
        if (me.college_name) {
          setCollegeName(me.college_name);
        }

        const isEnrollableDomain = (d: Domain) =>
          d.is_enrollable && !isDomainInAuthoring(d) && d.status !== "COMING_SOON" && d.status !== "AUTHORING_ONLY";

        // Check if there is an existing profile
        const existingProfile = await profileApi.getProfile().catch(() => null);
        if (existingProfile) {
          if (existingProfile.college_name) setCollegeName(existingProfile.college_name);
          const resolvedCourse = (existingProfile.course || "").toUpperCase().includes("MCA")
            ? "MCA"
            : "BCA";
          setCourse(resolvedCourse);

          // Never silently fabricate Semester 1 for existing profiles with missing semester
          const allowedMax = getMaxSemesters(resolvedCourse);
          if (
            typeof existingProfile.current_semester === "number" &&
            existingProfile.current_semester >= 1 &&
            existingProfile.current_semester <= allowedMax
          ) {
            setCurrentSemester(existingProfile.current_semester);
          } else {
            setCurrentSemester(null);
            setExistingUnconfirmedNotice(true);
          }

          if (
            typeof existingProfile.hours_per_week === "number" &&
            existingProfile.hours_per_week >= 5 &&
            existingProfile.hours_per_week <= 30
          ) {
            setHoursPerWeek(existingProfile.hours_per_week);
          }
          if (
            typeof existingProfile.usable_weeks_per_semester === "number" &&
            existingProfile.usable_weeks_per_semester >= 16 &&
            existingProfile.usable_weeks_per_semester <= 20
          ) {
            setUsableWeeksPerSemester(existingProfile.usable_weeks_per_semester);
          }
          if (existingProfile.starting_knowledge) {
            setStartingKnowledge(existingProfile.starting_knowledge);
            setIsTotalBeginner(existingProfile.starting_knowledge === "Beginner");
          }

          if (existingProfile.short_goal) setShortGoal(existingProfile.short_goal);
          if (existingProfile.duration_months) {
            setDurationMonths(existingProfile.duration_months);
          }
          if (existingProfile.domain_id) {
            const enrolledDomain = domainList.find((d) => d.id === existingProfile.domain_id);
            if (enrolledDomain && isEnrollableDomain(enrolledDomain)) {
              setSelectedDomainId(existingProfile.domain_id);
            } else {
              const firstActive = domainList.find(isEnrollableDomain);
              if (firstActive) setSelectedDomainId(firstActive.id);
            }
          } else if (existingProfile.target_role && domainList.length > 0) {
            const found = domainList.find(
              (d) => d.name.toLowerCase() === existingProfile.target_role.toLowerCase()
            );
            if (found && isEnrollableDomain(found)) {
              setSelectedDomainId(found.id);
            } else {
              const firstActive = domainList.find(isEnrollableDomain);
              if (firstActive) setSelectedDomainId(firstActive.id);
            }
          }

          if (existingProfile.self_rated_skills && existingProfile.self_rated_skills.length > 0) {
            const skillMap: Record<string, SkillLevel> = {};
            existingProfile.self_rated_skills.forEach((s) => {
              skillMap[s.skill] = s.level;
            });
            setRatedSkills(skillMap);
          }
        } else if (domainList.length > 0) {
          const firstActive = domainList.find(isEnrollableDomain);
          if (firstActive) {
            setSelectedDomainId(firstActive.id);
          } else {
            setSelectedDomainId(domainList[0].id);
          }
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
  const handleSelectCourse = (nextCourse: string) => {
    const nextMax = getMaxSemesters(nextCourse);
    setCourse(nextCourse);
    setError(null);
    if (currentSemester !== null && currentSemester > nextMax) {
      const prevSem = currentSemester;
      setCurrentSemester(null);
      setDegreeSwitchNotice(
        `Semester ${prevSem} exceeds ${nextCourse}'s 1-${nextMax} limit. Please select your current ${nextCourse} semester.`
      );
    } else {
      setDegreeSwitchNotice(null);
    }
  };

  const handleNextFromStep1 = () => {
    setError(null);
    if (!collegeName.trim() || collegeName.trim().length < 2) {
      setError("Please provide your college name (at least 2 characters).");
      return;
    }
    if (course !== "BCA" && course !== "MCA") {
      setError("Please choose either BCA or MCA as your degree program.");
      return;
    }
    if (
      currentSemester === null ||
      !Number.isInteger(currentSemester) ||
      currentSemester < 1 ||
      currentSemester > maxSemesters
    ) {
      setError(`Please select a valid semester (1-${maxSemesters}) for ${course}.`);
      return;
    }
    if (!Number.isInteger(hoursPerWeek) || hoursPerWeek < 5 || hoursPerWeek > 30) {
      setError("Weekly study hours must be a whole number between 5 and 30.");
      return;
    }
    if (
      !Number.isInteger(usableWeeksPerSemester) ||
      usableWeeksPerSemester < 16 ||
      usableWeeksPerSemester > 20
    ) {
      setError("Usable study weeks per semester must be between 16 and 20.");
      return;
    }
    if (!startingKnowledge) {
      setError("Please select your starting knowledge level (Beginner, Intermediate, Advanced, or Master).");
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
    if (!domainObj || !domainObj.is_enrollable || isDomainInAuthoring(domainObj) || domainObj.status === "AUTHORING_ONLY") {
      setError(
        "The Forward Deployed Engineer track is currently in authoring. Please select one of the active tracks: Java Developer, Python Developer, Full Stack Web Developer, or Data Analyst."
      );
      return;
    }
    if (domainObj.status === "COMING_SOON") {
      setError(
        `The ${domainObj.name} track is coming soon. Enrollment is currently open for active tracks: Java Developer, Python Developer, Full Stack Web Developer, and Data Analyst.`
      );
      return;
    }
    const pSets = getProgramSetsInfo(course, yearOfStudy, domainObj.name);
    setDurationMonths(Math.max(5, pSets.setCount * 2));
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
    if (
      currentSemester === null ||
      currentSemester < 1 ||
      currentSemester > maxSemesters
    ) {
      setError(`Please select a valid semester (1-${maxSemesters}) for ${course}.`);
      setStep(1);
      return;
    }
    if (!Number.isInteger(hoursPerWeek) || hoursPerWeek < 5 || hoursPerWeek > 30) {
      setError("Weekly study hours must be between 5 and 30.");
      setStep(1);
      return;
    }
    if (!startingKnowledge) {
      setError("Please select your starting knowledge level.");
      setStep(1);
      return;
    }
    if (!currentDomain || !currentDomain.is_enrollable || isDomainInAuthoring(currentDomain) || currentDomain.status === "AUTHORING_ONLY") {
      setError(
        "The Forward Deployed Engineer track is currently in authoring. Please select one of the active tracks: Java Developer, Python Developer, Full Stack Web Developer, or Data Analyst."
      );
      return;
    }
    if (currentDomain.status === "COMING_SOON") {
      setError(
        `The ${currentDomain.name} track is coming soon. Enrollment is currently open for active tracks: Java Developer, Python Developer, Full Stack Web Developer, and Data Analyst.`
      );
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
        year_of_study: yearOfStudy,
        degree_duration_years: degreeDurationYears,
        current_semester: currentSemester,
        target_role: currentDomain.name,
        domain_id: currentDomain.id,
        duration_months: durationMonths,
        onboarding_completed: true,
        self_rated_skills: selfRatedArray,
        skills: flatSkills,
        interests: [currentDomain.name, "Software Development"],
        hours_per_week: hoursPerWeek,
        usable_weeks_per_semester: usableWeeksPerSemester,
        starting_knowledge: startingKnowledge,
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
          {step === 4 && "Calibrated Semester Sets"}
          {step === 5 && "Review & Benchmark Readiness"}
        </h1>
        <p className="text-slate-500 text-sm mt-1 max-w-lg mx-auto">
          {step === 1 && "Verify your university credentials and branch background."}
          {step === 2 && "Select the core specialization you want to master."}
          {step === 3 && "Tell us what you already know so we can customize your gaps."}
          {step === 4 && "Multi-semester curriculum roadmap calibrated to your degree and year of study."}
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
        <AlertBanner variant="error" className="mb-6" onDismiss={() => setError(null)}>
          {error}
        </AlertBanner>
      )}

      {/* Card Body */}
      <Card padding="none" className="p-6 sm:p-8 shadow-xs border-slate-200/90">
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

            {existingUnconfirmedNotice && currentSemester === null && (
              <div className="p-3.5 rounded-xl bg-amber-50 border border-amber-200 text-xs text-amber-900">
                <strong className="font-bold block">Confirm Your Current Semester</strong>
                <span>
                  Your existing profile does not have a confirmed semester yet. Please select your exact current semester and starting knowledge level below so your schedule is accurately calibrated.
                </span>
              </div>
            )}

            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1.5">
                Degree / Program <span className="text-red-500">*</span>
              </label>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {COURSE_OPTIONS.map((opt) => {
                  const isSelected = course === opt.code;
                  return (
                    <button
                      key={opt.code}
                      type="button"
                      onClick={() => handleSelectCourse(opt.code)}
                      aria-pressed={isSelected}
                      className={`p-3.5 rounded-xl border-2 text-left transition-all ${
                        isSelected
                          ? "border-indigo-600 bg-indigo-50/50 text-slate-900 shadow-2xs"
                          : "border-slate-200 bg-white text-slate-700 hover:border-indigo-300"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-extrabold text-sm text-slate-900">{opt.code}</span>
                        <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
                          {opt.years} Years &bull; {opt.totalSemesters} Semesters
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-600 mt-1">{opt.label}</p>
                    </button>
                  );
                })}
              </div>
              {degreeSwitchNotice && (
                <p className="mt-2 text-xs font-medium text-amber-800 bg-amber-50 border border-amber-200 rounded-lg px-3 py-2">
                  {degreeSwitchNotice}
                </p>
              )}
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label
                  htmlFor="onboarding-semester-select"
                  className="block text-xs font-semibold text-slate-700 uppercase tracking-wider"
                >
                  Current Semester ({course}: 1–{maxSemesters}) <span className="text-red-500">*</span>
                </label>
                {remainingSemesters !== null && (
                  <span className="text-[11px] font-bold text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded-full border border-indigo-200">
                    {remainingSemesters} {remainingSemesters === 1 ? "semester" : "semesters"} remaining
                  </span>
                )}
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
                {getSemesterOptions(course).map((sOpt) => {
                  const active = currentSemester === sOpt.value;
                  return (
                    <button
                      key={sOpt.value}
                      type="button"
                      onClick={() => {
                        setCurrentSemester(sOpt.value);
                        setDegreeSwitchNotice(null);
                      }}
                      aria-pressed={active}
                      className={`px-3 py-2.5 rounded-xl border text-left transition-all ${
                        active
                          ? "border-indigo-600 bg-indigo-600 text-white shadow-xs"
                          : "border-slate-200 bg-white text-slate-800 hover:border-indigo-300"
                      }`}
                    >
                      <div className="text-xs font-bold">{sOpt.label}</div>
                      <div className={`text-[11px] ${active ? "text-indigo-100" : "text-slate-500"}`}>
                        {sOpt.sublabel}
                      </div>
                    </button>
                  );
                })}
              </div>
              <select
                id="onboarding-semester-select"
                aria-label="Current Semester"
                value={currentSemester ?? ""}
                onChange={(e) => {
                  const val = e.target.value ? Number(e.target.value) : null;
                  setCurrentSemester(val);
                  setDegreeSwitchNotice(null);
                }}
                className="sr-only"
              >
                <option value="">Select semester...</option>
                {getSemesterOptions(course).map((sOpt) => (
                  <option key={sOpt.value} value={sOpt.value}>
                    {sOpt.label} ({sOpt.sublabel})
                  </option>
                ))}
              </select>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-2.5">
                <div className="flex items-center justify-between gap-2">
                  <label
                    htmlFor="onboarding-hours-input"
                    className="text-xs font-semibold text-slate-700 uppercase tracking-wider flex items-center gap-1.5"
                  >
                    <Clock className="w-3.5 h-3.5 text-indigo-600" />
                    <span>Weekly Study Hours (5–30) <span className="text-red-500">*</span></span>
                  </label>
                </div>
                <div className="flex items-center gap-3">
                  <input
                    type="range"
                    min={5}
                    max={30}
                    value={Math.min(30, Math.max(5, Number(hoursPerWeek) || 15))}
                    onChange={(e) => setHoursPerWeek(Number(e.target.value))}
                    aria-label="Weekly Study Hours Slider"
                    className="flex-1 accent-indigo-600 cursor-pointer"
                  />
                  <input
                    id="onboarding-hours-input"
                    type="number"
                    min={5}
                    max={30}
                    value={hoursPerWeek}
                    onChange={(e) => setHoursPerWeek(Number(e.target.value))}
                    className="w-20 px-2.5 py-1.5 bg-white border border-slate-300 rounded-lg text-sm font-bold text-slate-900 text-center focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                  />
                </div>
                <p className="text-[11px] text-slate-500">
                  Dedicated study hours per week (5 to 30 hrs).
                </p>
              </div>

              <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-2.5">
                <div className="flex items-center justify-between gap-2">
                  <label
                    htmlFor="onboarding-usable-weeks"
                    className="text-xs font-semibold text-slate-700 uppercase tracking-wider flex items-center gap-1.5"
                  >
                    <Calendar className="w-3.5 h-3.5 text-indigo-600" />
                    <span>Usable Weeks / Sem (16–20)</span>
                  </label>
                  <span className="text-xs font-bold text-indigo-700">{usableWeeksPerSemester} wks</span>
                </div>
                <input
                  id="onboarding-usable-weeks"
                  type="range"
                  min={16}
                  max={20}
                  value={usableWeeksPerSemester}
                  onChange={(e) => setUsableWeeksPerSemester(Number(e.target.value))}
                  className="w-full accent-indigo-600 cursor-pointer"
                />
                <p className="text-[11px] text-slate-600">
                  1 semester = 6 months (26 calendar weeks) &bull;{" "}
                  <strong className="text-slate-900">{availableHoursPerSemester} hrs/sem</strong>{" "}
                  available ({usableWeeksPerSemester} &times; {hoursPerWeek})
                </p>
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1.5">
                Starting Knowledge Level <span className="text-red-500">*</span>
              </label>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                {STARTING_KNOWLEDGE_OPTIONS.map((opt) => {
                  const selected = startingKnowledge === opt.value;
                  return (
                    <button
                      key={opt.value}
                      type="button"
                      onClick={() => {
                        setStartingKnowledge(opt.value);
                        setIsTotalBeginner(opt.value === "Beginner");
                      }}
                      aria-pressed={selected}
                      className={`p-3 rounded-xl border-2 text-left transition-all ${
                        selected
                          ? "border-indigo-600 bg-indigo-50/50 shadow-2xs"
                          : "border-slate-200 bg-white hover:border-indigo-300"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-extrabold text-slate-900">{opt.value}</span>
                        {selected && <Check className="w-3.5 h-3.5 text-indigo-600" />}
                      </div>
                      <p className="text-[11px] text-slate-600 mt-1 leading-snug">{opt.summary}</p>
                    </button>
                  );
                })}
              </div>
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
              <span className="text-[11px] text-slate-500 mt-1 flex items-center gap-1.5">
                {currentUser?.college_name ? (
                  <>
                    <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                    <span>Verified via your registered college invite code.</span>
                  </>
                ) : (
                  <span>Enter your official college or university name.</span>
                )}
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
                className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold text-sm shadow-sm transition-all flex items-center gap-2 group"
              >
                <span>Continue to Choose Domain</span>
                <ArrowRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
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
                className="text-xs font-semibold text-indigo-600 hover:text-indigo-800 underline flex items-center gap-1.5"
              >
                <Compass className="w-3.5 h-3.5 text-indigo-600" />
                <span>I&apos;m not sure yet</span>
              </button>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {domains.map((d) => {
                const isAuthoring = isDomainInAuthoring(d) || d.status === "AUTHORING_ONLY";
                const isComingSoon = d.status === "COMING_SOON";
                const isEnrollable = d.is_enrollable && !isAuthoring && !isComingSoon;
                const isSelected = selectedDomainId === d.id;
                return (
                  <div
                    key={d.id}
                    onClick={() => {
                      if (isEnrollable) {
                        setSelectedDomainId(d.id);
                      }
                    }}
                    className={`p-5 rounded-2xl border-2 transition-all relative ${
                      !isEnrollable
                        ? "border-slate-200 bg-slate-50/70 opacity-65 cursor-not-allowed"
                        : isSelected
                        ? "border-indigo-600 bg-indigo-50/40 shadow-sm cursor-pointer"
                        : "border-slate-200 hover:border-indigo-300 bg-white cursor-pointer"
                    }`}
                  >
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex items-center gap-2 flex-wrap">
                        <h3 className="font-bold text-slate-900 text-base">
                          {d.name}
                        </h3>
                        {isAuthoring && (
                          <span className="text-[10px] font-bold uppercase tracking-wider text-amber-800 bg-amber-100 border border-amber-300 px-2 py-0.5 rounded-full">
                            Curriculum in Authoring
                          </span>
                        )}
                        {isComingSoon && (
                          <span className="text-[10px] font-bold uppercase tracking-wider text-slate-700 bg-slate-100 border border-slate-300 px-2 py-0.5 rounded-full">
                            Proposed Track • Coming Soon
                          </span>
                        )}
                        {isEnrollable && (
                          <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-800 bg-emerald-100 border border-emerald-300 px-2 py-0.5 rounded-full">
                            Active Track • 26 Weeks Ready
                          </span>
                        )}
                      </div>
                      {isEnrollable && (
                        <div
                          className={`w-5 h-5 rounded-full border-2 flex items-center justify-center shrink-0 ${
                            isSelected
                              ? "border-indigo-600 bg-indigo-600 text-white text-xs"
                              : "border-slate-300 bg-white"
                          }`}
                        >
                          {isSelected && <Check className="w-3.5 h-3.5 stroke-[2.5]" />}
                        </div>
                      )}
                    </div>
                    <p className="text-xs text-slate-600 line-clamp-3 leading-relaxed mb-3">
                      {isAuthoring
                        ? "This specialized track is currently in active curriculum development. Enrollment is temporarily paused while lessons and units are being authored."
                        : isComingSoon
                        ? d.description || "This proposed domain is under curriculum development and will be available in an upcoming release."
                        : d.description}
                    </p>
                    <div className="flex items-center gap-2 flex-wrap">
                      <div className="text-[11px] font-semibold text-indigo-600 bg-indigo-50/80 px-2.5 py-1 rounded-md inline-block">
                        {isAuthoring
                          ? "In Authoring"
                          : isComingSoon
                          ? `${d.suggested_competencies?.length || 0} Proposed Competencies`
                          : `${d.skills?.length || 0} Core Skills`}
                      </div>
                      {d.category && (
                        <span className="text-[10px] font-medium text-slate-500 bg-slate-100 px-2 py-0.5 rounded">
                          {d.category}
                        </span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>

            <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
              <button
                type="button"
                onClick={() => setStep(1)}
                className="px-5 py-2.5 border border-slate-200 text-slate-700 hover:bg-slate-50 rounded-xl font-medium text-sm transition-all inline-flex items-center gap-1.5"
              >
                <ArrowLeft className="w-4 h-4" />
                <span>Back</span>
              </button>
              <button
                type="button"
                onClick={handleNextFromStep2}
                className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold text-sm shadow-sm transition-all flex items-center gap-2 group"
              >
                <span>Continue to Skills Checklist</span>
                <ArrowRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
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
                className={`text-xs px-3.5 py-2 rounded-xl border font-semibold transition-all ${
                  isTotalBeginner
                    ? "bg-amber-100 border-amber-300 text-amber-900 shadow-2xs"
                    : "border-slate-200 text-slate-700 hover:bg-slate-50"
                }`}
              >
                <span className="inline-flex items-center gap-1.5">
                  <Sparkles className="w-3.5 h-3.5 text-amber-700" />
                  <span>I&apos;m starting from scratch (Beginner)</span>
                </span>
              </button>
            </div>

            {isTotalBeginner && (
              <div className="p-4 bg-amber-50 border border-amber-200 rounded-xl text-xs text-amber-950 flex items-start gap-2.5">
                <Sparkles className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                <div>
                  <strong className="font-semibold block text-amber-900">Zero prior coding experience assumed!</strong>
                  <span>Your personalized roadmap will begin directly at Week 1 Day 1 with foundational syntax, visual mental models, and step-by-step guidance.</span>
                </div>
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
                className="px-5 py-2.5 border border-slate-200 text-slate-700 hover:bg-slate-50 rounded-xl font-medium text-sm transition-all inline-flex items-center gap-1.5"
              >
                <ArrowLeft className="w-4 h-4" />
                <span>Back</span>
              </button>
              <button
                type="button"
                onClick={handleNextFromStep3}
                className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold text-sm shadow-sm transition-all flex items-center gap-2 group"
              >
                <span>Continue to Duration</span>
                <ArrowRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
              </button>
            </div>
          </div>
        )}

        {/* ================= STEP 4: CALIBRATED SEMESTER SETS ================= */}
        {step === 4 && (() => {
          const programSets = getProgramSetsInfo(course, yearOfStudy, currentDomain?.name);
          return (
            <div className="space-y-6">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-slate-100">
                <div>
                  <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                    Program Calibration:{" "}
                    <span className="text-indigo-600 font-bold">
                      {course} &bull; Semester {currentSemester} of {maxSemesters} (Year {yearOfStudy})
                    </span>
                  </p>
                  <h3 className="text-sm font-semibold text-slate-800 mt-1">
                    {remainingSemesters ?? programSets.setCount} Remaining Semesters &bull; {hoursPerWeek} hrs/week &bull;{" "}
                    {availableHoursPerSemester} hrs/sem ({usableWeeksPerSemester} usable wks) &bull;{" "}
                    <span className="text-indigo-700">{startingKnowledge}</span>
                  </h3>
                </div>
                <span className="text-xs px-3 py-1 rounded-full font-bold bg-indigo-50 border border-indigo-200 text-indigo-700">
                  Domain: {currentDomain?.name}
                </span>
              </div>

              <div className="p-4 bg-indigo-50/70 border border-indigo-200/80 rounded-2xl text-xs text-indigo-950 space-y-2">
                <div className="flex items-center gap-2 font-bold text-indigo-900">
                  <GraduationCap className="w-5 h-5 text-indigo-600 shrink-0" />
                  <span>OpportunityAI Multi-Semester Model (6 Months / 26 Calendar Weeks per Semester)</span>
                </div>
                <p className="leading-relaxed text-indigo-900/90">
                  {programSets.description} Calibrated to <strong>{usableWeeksPerSemester} usable study weeks</strong> per semester ({availableHoursPerSemester} total study hours per semester across {remainingSemesters ?? programSets.setCount} remaining semesters), starting at <strong>{startingKnowledge}</strong> level.
                </p>
              </div>

              <div className="grid grid-cols-1 gap-4">
                {programSets.sets.map((s) => (
                  <div
                    key={s.setNumber}
                    className="p-5 rounded-2xl border-2 border-slate-200 bg-white hover:border-indigo-300 transition-all shadow-xs"
                  >
                    <div className="flex items-start justify-between mb-2">
                      <div className="flex items-center gap-2.5">
                        <span className="w-7 h-7 rounded-lg bg-indigo-600 text-white font-bold text-xs flex items-center justify-center">
                          {s.setNumber}
                        </span>
                        <div>
                          <h4 className="font-bold text-slate-900 text-sm">{s.title}</h4>
                          <span className="text-[11px] text-slate-500">
                            ~{s.weeks} Weeks &bull; 7-Day Rhythm
                          </span>
                        </div>
                      </div>
                      <span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold ${s.tierBg} ${s.tierColor}`}>
                        {s.tier} Tier
                      </span>
                    </div>

                    <p className="text-xs text-slate-600 mt-2 mb-3 leading-relaxed">
                      {s.focus}
                    </p>

                    <div className="text-[11px] bg-slate-50 border border-slate-200 rounded-lg px-3 py-1.5 flex items-center gap-2 text-slate-700">
                      <span className="inline-flex items-center gap-1 text-emerald-700 font-bold">
                        <Award className="w-3.5 h-3.5" />
                        <span>Capstone:</span>
                      </span>
                      <span className="font-semibold text-slate-900">{s.capstone}</span>
                    </div>
                  </div>
                ))}
              </div>

              <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
                <button
                  type="button"
                  onClick={() => setStep(3)}
                  className="px-5 py-2.5 border border-slate-200 text-slate-700 hover:bg-slate-50 rounded-xl font-medium text-sm transition-all inline-flex items-center gap-1.5"
                >
                  <ArrowLeft className="w-4 h-4" />
                  <span>Back</span>
                </button>
                <button
                  type="button"
                  onClick={handleNextFromStep4}
                  className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold text-sm shadow-sm transition-all flex items-center gap-2 group"
                >
                  <span>Review &amp; Benchmark</span>
                  <ArrowRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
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
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pb-3 border-b border-slate-200/80">
                <div>
                  <span className="text-slate-400 block font-medium">Student</span>
                  <span className="font-semibold text-slate-800 text-sm">{fullName}</span>
                </div>
                <div>
                  <span className="text-slate-400 block font-medium">College</span>
                  <span className="font-semibold text-slate-800 text-sm">{collegeName}</span>
                </div>
                <div>
                  <span className="text-slate-400 block font-medium">Degree &amp; Semester</span>
                  <span className="font-semibold text-slate-800 text-sm">
                    {course} ({degreeDurationYears}Y) &bull; Semester {currentSemester} of {maxSemesters}
                  </span>
                </div>
                <div>
                  <span className="text-slate-400 block font-medium">Remaining Semesters</span>
                  <span className="font-semibold text-slate-800 text-sm">
                    {remainingSemesters} {remainingSemesters === 1 ? "Semester" : "Semesters"}
                  </span>
                </div>
                <div>
                  <span className="text-slate-400 block font-medium">Study Capacity</span>
                  <span className="font-semibold text-slate-800 text-sm">
                    {hoursPerWeek} hrs/week &times; {usableWeeksPerSemester} wks = {availableHoursPerSemester} hrs/sem
                  </span>
                </div>
                <div>
                  <span className="text-slate-400 block font-medium">Starting Knowledge</span>
                  <span className="font-semibold text-indigo-700 text-sm inline-flex items-center gap-1">
                    <Layers className="w-3.5 h-3.5" />
                    <span>{startingKnowledge}</span>
                  </span>
                </div>
                <div className="sm:col-span-2">
                  <span className="text-slate-400 block font-medium">Chosen Track</span>
                  <span className="font-semibold text-indigo-700 text-sm">
                    {currentDomain?.name}
                  </span>
                </div>
              </div>

              <div>
                <span className="text-slate-400 block font-medium mb-1">
                  Multi-Semester Sets &amp; Curriculum Path
                </span>
                {(() => {
                  const pSets = getProgramSetsInfo(course, yearOfStudy, currentDomain?.name);
                  return (
                    <span className="inline-block px-3 py-1 rounded-full font-bold bg-indigo-100 text-indigo-900">
                      {pSets.setCount} Semester Sets ({pSets.tierLabel}) &bull; {hoursPerWeek} hrs/week ({availableHoursPerSemester} hrs/sem)
                    </span>
                  );
                })()}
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
                className="px-5 py-2.5 border border-slate-200 text-slate-700 hover:bg-slate-50 rounded-xl font-medium text-sm transition-all inline-flex items-center gap-1.5"
              >
                <ArrowLeft className="w-4 h-4" />
                <span>Back</span>
              </button>
              <button
                type="button"
                onClick={handleFinalSubmit}
                disabled={loading}
                className="px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl font-semibold text-sm shadow-md shadow-indigo-100 hover:shadow-lg transition-all flex items-center gap-2 disabled:opacity-60 group"
              >
                {loading ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    <span>Saving Profile...</span>
                  </>
                ) : (
                  <>
                    <span>Complete Onboarding &amp; Start Learning</span>
                    <ArrowRight className="w-4 h-4 group-hover:translate-x-0.5 transition-transform" />
                  </>
                )}
              </button>
            </div>
          </div>
        )}
      </Card>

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
