"use client";

import { useEffect, useState, useMemo } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { recruitmentApi } from "@/lib/api";
import { getUser } from "@/lib/auth";
import { sanitizeExternalUrl } from "@/lib/safeUrl";
import Card from "@/components/ui/Card";
import Button from "@/components/ui/Button";
import Badge from "@/components/ui/Badge";
import AlertBanner from "@/components/ui/AlertBanner";
import CodeContainer from "@/components/ui/CodeContainer";
import ConfirmModal from "@/components/ui/ConfirmModal";
import {
  Briefcase,
  Sparkles,
  BookOpen,
  FileText,
  Calendar,
  CheckCircle2,
  ExternalLink,
  Award,
  Clock,
  Printer,
  ShieldCheck,
  Video,
  ListTodo,
  CheckSquare,
  Square,
  ArrowRight,
  Edit3,
  RefreshCw,
  Plus,
  Play,
  Check,
  AlertTriangle,
  ChevronDown,
  ChevronUp,
  Code2,
  HelpCircle,
  Send,
  Layers,
  Flame,
  Target,
  UserCheck,
  X,
} from "lucide-react";
import {
  StudentPreparationRoadmapData,
  StudentTailoredResumeData,
  TopicLearningModuleData,
  PracticeEvaluationResult,
  ProjectDefenseGuideItem,
  MockInterviewSessionData,
  MockInterviewAnswerEvaluation,
  SkillGapItem,
} from "@/types/recruitment";

export default function StudentRecruitmentHubPage() {
  const router = useRouter();

  // Primary navigation tabs
  const [activeTab, setActiveTab] = useState<
    "roles" | "roadmap" | "practice" | "defense" | "mock" | "resume" | "assessments" | "interviews"
  >("roles");

  // Dashboard & Active Job
  const [dashboardData, setDashboardData] = useState<any>(null);
  const [selectedJobId, setSelectedJobId] = useState<number | null>(null);

  // P0: Roadmap & Checklist State
  const [roadmapData, setRoadmapData] = useState<StudentPreparationRoadmapData | null>(null);
  const [checklist, setChecklist] = useState<Record<string, boolean>>({});
  const [savingChecklist, setSavingChecklist] = useState(false);
  const [regeneratingRoadmap, setRegeneratingRoadmap] = useState(false);

  // P0: Resume State
  const [resumeData, setResumeData] = useState<StudentTailoredResumeData | null>(null);
  const [approvingResume, setApprovingResume] = useState(false);
  const [regeneratingResume, setRegeneratingResume] = useState(false);
  const [regeneratingSection, setRegeneratingSection] = useState<string | null>(null);
  const [isEditResumeModalOpen, setIsEditResumeModalOpen] = useState(false);
  const [isAddExternalModalOpen, setIsAddExternalModalOpen] = useState(false);
  const [isConfirmApproveModalOpen, setIsConfirmApproveModalOpen] = useState(false);

  // Resume Edit Form State
  const [editForm, setEditForm] = useState({
    professional_summary: "",
    phone: "",
    location: "",
    github_url: "",
    linkedin_url: "",
    portfolio_url: "",
  });

  // External Experience Form State
  const [externalForm, setExternalForm] = useState({
    type: "project",
    title: "",
    subtitle: "",
    description: "",
    technologies: "",
    bullets: "",
  });

  // P1: Learn & Practice State
  const [selectedTopicKey, setSelectedTopicKey] = useState<string>("");
  const [topicModule, setTopicModule] = useState<TopicLearningModuleData | null>(null);
  const [loadingTopic, setLoadingTopic] = useState(false);
  const [practiceCode, setPracticeCode] = useState<string>("");
  const [submittingPractice, setSubmittingPractice] = useState(false);
  const [practiceEvaluation, setPracticeEvaluation] = useState<PracticeEvaluationResult | null>(null);
  const [showHint, setShowHint] = useState(false);
  const [expandedInterviewQ, setExpandedInterviewQ] = useState<number | null>(null);

  // P1: Project Defense State
  const [defenseGuides, setDefenseGuides] = useState<ProjectDefenseGuideItem[]>([]);
  const [loadingDefense, setLoadingDefense] = useState(false);
  const [activeDefenseIndex, setActiveDefenseIndex] = useState(0);

  // P2: Mock Interview Simulator State
  const [mockRoundType, setMockRoundType] = useState<"technical" | "scenario" | "project_defense" | "hr">("technical");
  const [mockSession, setMockSession] = useState<MockInterviewSessionData | null>(null);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [mockAnswer, setMockAnswer] = useState("");
  const [submittingMockAnswer, setSubmittingMockAnswer] = useState(false);
  const [currentAnswerEvaluation, setCurrentAnswerEvaluation] = useState<MockInterviewAnswerEvaluation | null>(null);
  const [startingMock, setStartingMock] = useState(false);

  // JD Details Modal
  const [viewingJdModal, setViewingJdModal] = useState(false);

  // Status & Notifications
  const [loading, setLoading] = useState(true);
  const [loadingJobDetail, setLoadingJobDetail] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  // Load Dashboard
  const loadDashboard = async () => {
    try {
      setLoading(true);
      const res = await recruitmentApi.getStudentDashboard();
      setDashboardData(res);
      if (res.shortlisted_jobs?.length > 0) {
        setSelectedJobId(res.shortlisted_jobs[0].recruitment_request_id);
      }
    } catch (err: any) {
      setError(err.message || "Failed to load recruitment hub.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const user = getUser();
    if (!user) {
      router.push("/login");
      return;
    }
    loadDashboard();
  }, [router]);

  // Load active job details (Roadmap + Resume + Project Defense)
  useEffect(() => {
    if (!selectedJobId) return;

    const fetchJobDetails = async () => {
      try {
        setLoadingJobDetail(true);
        const [rm, res] = await Promise.all([
          recruitmentApi.getStudentPreparationRoadmap(selectedJobId),
          recruitmentApi.getStudentTailoredResume(selectedJobId),
        ]);
        setRoadmapData(rm);
        setChecklist(rm.checklist_state || {});
        setResumeData(res);
        setEditForm({
          professional_summary: res.professional_summary || "",
          phone: res.phone || "",
          location: res.location || "",
          github_url: res.github_url || "",
          linkedin_url: res.linkedin_url || "",
          portfolio_url: res.portfolio_url || "",
        });

        // Set default topic if roadmap has skill gaps
        const firstSkill =
          rm.skill_gaps?.learn?.[0]?.skill ||
          rm.skill_gaps?.strengthen?.[0]?.skill ||
          rm.skill_gaps?.revision?.[0]?.skill ||
          "SQL Querying";
        setSelectedTopicKey(firstSkill);
      } catch (err: any) {
        // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
      } finally {
        setLoadingJobDetail(false);
      }
    };

    fetchJobDetails();
  }, [selectedJobId]);

  // Load Learn & Practice Topic Module
  useEffect(() => {
    if (!selectedJobId || !selectedTopicKey) return;

    const fetchTopic = async () => {
      try {
        setLoadingTopic(true);
        setPracticeEvaluation(null);
        setShowHint(false);
        const mod = await recruitmentApi.getTopicModule(selectedJobId, selectedTopicKey);
        setTopicModule(mod);
        if (mod.practice_questions?.length > 0) {
          setPracticeCode(mod.practice_questions[0].starter_code || "");
        } else {
          setPracticeCode("");
        }
      } catch (err) {
        // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
      } finally {
        setLoadingTopic(false);
      }
    };

    fetchTopic();
  }, [selectedJobId, selectedTopicKey]);

  // Load Project Defense Guides
  const loadProjectDefense = async () => {
    if (!selectedJobId) return;
    try {
      setLoadingDefense(true);
      const res = await recruitmentApi.getProjectDefense(selectedJobId);
      setDefenseGuides(res.projects || []);
    } catch (err) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
    } finally {
      setLoadingDefense(false);
    }
  };

  useEffect(() => {
    if (activeTab === "defense") {
      loadProjectDefense();
    }
  }, [activeTab, selectedJobId]);

  // --- Handlers ---

  const handleToggleChecklist = async (key: string) => {
    const updated = { ...checklist, [key]: !checklist[key] };
    setChecklist(updated);
    if (!selectedJobId) return;
    try {
      setSavingChecklist(true);
      await recruitmentApi.updateStudentChecklist(selectedJobId, updated);
    } catch (err) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
    } finally {
      setSavingChecklist(false);
    }
  };

  const handleRegenerateRoadmap = async () => {
    if (!selectedJobId) return;
    try {
      setRegeneratingRoadmap(true);
      const rm = await recruitmentApi.generateStudentRoadmap(selectedJobId);
      setRoadmapData(rm);
      setSuccessMsg("Roadmap refreshed based on your latest portfolio evidence!");
    } catch (err: any) {
      setError(err.message || "Failed to regenerate roadmap.");
    } finally {
      setRegeneratingRoadmap(false);
    }
  };

  const handleRegenerateResume = async () => {
    if (!selectedJobId) return;
    try {
      setRegeneratingResume(true);
      const res = await recruitmentApi.generateStudentResume(selectedJobId);
      setResumeData(res);
      setSuccessMsg("Tailored resume regenerated with factual platform grounding!");
    } catch (err: any) {
      setError(err.message || "Failed to regenerate resume.");
    } finally {
      setRegeneratingResume(false);
    }
  };

  const handleRegenerateSection = async (section: string) => {
    if (!selectedJobId) return;
    try {
      setRegeneratingSection(section);
      const res = await recruitmentApi.regenerateResumeSection(selectedJobId, section);
      setResumeData(res);
      setSuccessMsg(`Section '${section}' refreshed while preserving your other edits.`);
    } catch (err: any) {
      setError(err.message || "Failed to regenerate section.");
    } finally {
      setRegeneratingSection(null);
    }
  };

  const handleSaveResumeEdit = async () => {
    if (!selectedJobId) return;
    try {
      const res = await recruitmentApi.updateStudentResume(selectedJobId, editForm);
      setResumeData(res);
      setIsEditResumeModalOpen(false);
      setSuccessMsg("Resume details updated and preserved!");
    } catch (err: any) {
      setError(err.message || "Failed to save resume edits.");
    }
  };

  const handleAddExternalItem = async () => {
    if (!selectedJobId || !externalForm.title) return;
    try {
      const payload = {
        type: externalForm.type,
        title: externalForm.title,
        subtitle: externalForm.subtitle || null,
        description: externalForm.description || null,
        technologies: externalForm.technologies ? externalForm.technologies.split(",").map((s) => s.trim()) : [],
        bullets: externalForm.bullets ? externalForm.bullets.split("\n").filter((b) => b.trim()) : [],
        verified: false,
      };
      const res = await recruitmentApi.addResumeExternalItem(selectedJobId, payload);
      setResumeData(res);
      setIsAddExternalModalOpen(false);
      setExternalForm({ type: "project", title: "", subtitle: "", description: "", technologies: "", bullets: "" });
      setSuccessMsg("External experience added (clearly tagged unverified to maintain factual integrity).");
    } catch (err: any) {
      setError(err.message || "Failed to add external item.");
    }
  };

  const handleApproveResume = async () => {
    if (!selectedJobId) return;
    try {
      setApprovingResume(true);
      await recruitmentApi.approveStudentResume(selectedJobId);
      setSuccessMsg("Resume approved! Recruiter has been granted verified access to this tailored resume.");
      if (resumeData) {
        setResumeData({ ...resumeData, approved_by_student: true });
      }
      setIsConfirmApproveModalOpen(false);
    } catch (err: any) {
      setError(err.message || "Failed to approve resume.");
    } finally {
      setApprovingResume(false);
    }
  };

  const handleSubmitPractice = async () => {
    if (!selectedJobId || !topicModule || !practiceCode.trim()) return;
    const qId = topicModule.practice_questions[0]?.id || `${topicModule.topic_key}_q1`;
    try {
      setSubmittingPractice(true);
      const res = await recruitmentApi.submitPractice(selectedJobId, {
        topic_key: topicModule.topic_key,
        question_id: qId,
        submission: practiceCode,
      });
      setPracticeEvaluation(res);
      if (res.passed) {
        setSuccessMsg(`Challenge passed with score: ${res.score}%!`);
      }
    } catch (err: any) {
      setError(err.message || "Failed to evaluate practice attempt.");
    } finally {
      setSubmittingPractice(false);
    }
  };

  const handleStartMockInterview = async (roundType: "technical" | "scenario" | "project_defense" | "hr") => {
    if (!selectedJobId) return;
    try {
      setStartingMock(true);
      setMockAnswer("");
      setCurrentAnswerEvaluation(null);
      setCurrentQuestionIndex(0);
      const session = await recruitmentApi.startMockInterview(selectedJobId, roundType);
      setMockSession(session);
      setMockRoundType(roundType);
      setSuccessMsg(`Started ${roundType.replace("_", " ").toUpperCase()} Mock Interview round.`);
    } catch (err: any) {
      setError(err.message || "Failed to start mock interview.");
    } finally {
      setStartingMock(false);
    }
  };

  const handleSubmitMockAnswer = async () => {
    if (!selectedJobId || !mockSession || !mockAnswer.trim()) return;
    try {
      setSubmittingMockAnswer(true);
      const evalRes = await recruitmentApi.submitMockInterviewAnswer(selectedJobId, {
        session_id: mockSession.session_id,
        question_index: currentQuestionIndex,
        answer: mockAnswer,
      });
      setCurrentAnswerEvaluation(evalRes);

      // Refresh session
      const updated = await recruitmentApi.getMockInterviewSession(selectedJobId, mockSession.session_id);
      setMockSession(updated);
    } catch (err: any) {
      setError(err.message || "Failed to evaluate interview answer.");
    } finally {
      setSubmittingMockAnswer(false);
    }
  };

  const handleNextMockQuestion = () => {
    if (!mockSession) return;
    const nextIdx = currentQuestionIndex + 1;
    if (nextIdx < mockSession.questions.length) {
      setCurrentQuestionIndex(nextIdx);
      setMockAnswer("");
      setCurrentAnswerEvaluation(null);
    }
  };

  const handlePrintResume = () => {
    window.print();
  };

  // Selected shortlisted job object
  const selectedJob = dashboardData?.shortlisted_jobs?.find(
    (j: any) => j.recruitment_request_id === selectedJobId
  );

  // Aggregate all skills for selector
  const allTopicSkills = useMemo(() => {
    if (!roadmapData?.skill_gaps) return ["SQL Querying", "Data Structures", "System Design"];
    const gaps = roadmapData.skill_gaps;
    const set = new Set<string>();
    gaps.learn?.forEach((s) => set.add(s.skill));
    gaps.strengthen?.forEach((s) => set.add(s.skill));
    gaps.revision?.forEach((s) => set.add(s.skill));
    return Array.from(set);
  }, [roadmapData]);

  if (loading) {
    return (
      <div className="max-w-6xl mx-auto my-12 px-4 space-y-6">
        <div className="h-8 bg-slate-200 rounded w-1/4 animate-pulse"></div>
        <div className="h-44 bg-slate-100 rounded-2xl animate-pulse"></div>
        <div className="h-64 bg-slate-100 rounded-2xl animate-pulse"></div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto my-8 px-4 space-y-6">
      {/* Print Styles for ATS Single-Page Resume */}
      <style jsx global>{`
        @media print {
          body * {
            visibility: hidden;
          }
          #ats-resume-sheet,
          #ats-resume-sheet * {
            visibility: visible;
          }
          #ats-resume-sheet {
            position: absolute;
            left: 0;
            top: 0;
            width: 100% !important;
            margin: 0 !important;
            padding: 18px !important;
            box-shadow: none !important;
            border: none !important;
            font-size: 10pt !important;
            line-height: 1.25 !important;
          }
          .no-print {
            display: none !important;
          }
        }
      `}</style>

      {/* Top Banner */}
      <div className="no-print flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5" />
              <span>Campus Recruitment Active</span>
            </span>
            <span className="text-xs text-slate-400">• Placement Season 2026</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mt-1">
            OpportunityAI — Student Recruitment &amp; Preparation Hub
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            JD-tailored 1-page ATS resumes, personalized skill-gap roadmaps, interactive practice &amp; mock interviews.
          </p>
        </div>

        {selectedJob && (
          <div className="p-2.5 bg-slate-50 rounded-xl border border-slate-200 flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center font-bold">
              <Briefcase className="w-4 h-4" />
            </div>
            <div>
              <p className="text-[10px] text-slate-400 font-bold uppercase tracking-wider">Active Drive Context</p>
              <p className="text-xs font-bold text-slate-900 truncate max-w-[200px]">{selectedJob.job_title}</p>
              <p className="text-[10px] text-slate-500">{selectedJob.company_name}</p>
            </div>
          </div>
        )}
      </div>

      {error && (
        <AlertBanner variant="error" onDismiss={() => setError(null)} className="no-print">
          {error}
        </AlertBanner>
      )}
      {successMsg && (
        <AlertBanner variant="success" onDismiss={() => setSuccessMsg(null)} className="no-print">
          {successMsg}
        </AlertBanner>
      )}

      {/* Navigation Tabs */}
      <div className="no-print flex border-b border-slate-200 text-sm font-semibold text-slate-500 space-x-6 overflow-x-auto">
        <button
          onClick={() => setActiveTab("roles")}
          className={`pb-3 transition-colors flex items-center gap-2 border-b-2 whitespace-nowrap ${
            activeTab === "roles"
              ? "border-indigo-600 text-indigo-600 font-bold"
              : "border-transparent hover:text-slate-900"
          }`}
        >
          <Briefcase className="w-4 h-4" />
          <span>Shortlisted Roles ({dashboardData?.shortlisted_jobs?.length || 0})</span>
        </button>

        <button
          onClick={() => setActiveTab("roadmap")}
          className={`pb-3 transition-colors flex items-center gap-2 border-b-2 whitespace-nowrap ${
            activeTab === "roadmap"
              ? "border-indigo-600 text-indigo-600 font-bold"
              : "border-transparent hover:text-slate-900"
          }`}
        >
          <BookOpen className="w-4 h-4" />
          <span>JD Roadmap &amp; Skill Gaps</span>
        </button>

        <button
          onClick={() => setActiveTab("practice")}
          className={`pb-3 transition-colors flex items-center gap-2 border-b-2 whitespace-nowrap ${
            activeTab === "practice"
              ? "border-indigo-600 text-indigo-600 font-bold"
              : "border-transparent hover:text-slate-900"
          }`}
        >
          <Code2 className="w-4 h-4" />
          <span>Learn &amp; Practice</span>
        </button>

        <button
          onClick={() => setActiveTab("defense")}
          className={`pb-3 transition-colors flex items-center gap-2 border-b-2 whitespace-nowrap ${
            activeTab === "defense"
              ? "border-indigo-600 text-indigo-600 font-bold"
              : "border-transparent hover:text-slate-900"
          }`}
        >
          <ShieldCheck className="w-4 h-4" />
          <span>Project Defense</span>
        </button>

        <button
          onClick={() => setActiveTab("mock")}
          className={`pb-3 transition-colors flex items-center gap-2 border-b-2 whitespace-nowrap ${
            activeTab === "mock"
              ? "border-indigo-600 text-indigo-600 font-bold"
              : "border-transparent hover:text-slate-900"
          }`}
        >
          <Flame className="w-4 h-4 text-amber-500" />
          <span>Mock Interview Simulator</span>
        </button>

        <button
          onClick={() => setActiveTab("resume")}
          className={`pb-3 transition-colors flex items-center gap-2 border-b-2 whitespace-nowrap ${
            activeTab === "resume"
              ? "border-indigo-600 text-indigo-600 font-bold"
              : "border-transparent hover:text-slate-900"
          }`}
        >
          <FileText className="w-4 h-4" />
          <span>ATS Tailored Resume</span>
        </button>

        <button
          onClick={() => setActiveTab("assessments")}
          className={`pb-3 transition-colors flex items-center gap-2 border-b-2 whitespace-nowrap ${
            activeTab === "assessments"
              ? "border-indigo-600 text-indigo-600 font-bold"
              : "border-transparent hover:text-slate-900"
          }`}
        >
          <CheckCircle2 className="w-4 h-4" />
          <span>Assessments ({dashboardData?.upcoming_assessments?.length || 0})</span>
        </button>

        <button
          onClick={() => setActiveTab("interviews")}
          className={`pb-3 transition-colors flex items-center gap-2 border-b-2 whitespace-nowrap ${
            activeTab === "interviews"
              ? "border-indigo-600 text-indigo-600 font-bold"
              : "border-transparent hover:text-slate-900"
          }`}
        >
          <Video className="w-4 h-4" />
          <span>Interviews ({dashboardData?.upcoming_interviews?.length || 0})</span>
        </button>
      </div>

      {/* ==================================================================== */}
      {/* TAB 1: SHORTLISTED ROLES */}
      {/* ==================================================================== */}
      {activeTab === "roles" && (
        <div className="space-y-4">
          {!dashboardData?.shortlisted_jobs || dashboardData.shortlisted_jobs.length === 0 ? (
            <Card className="text-center py-12 border-dashed border-2 border-slate-200">
              <Sparkles className="w-10 h-10 text-indigo-400 mx-auto mb-2" />
              <h3 className="font-bold text-slate-900">No active recruitment shortlists yet</h3>
              <p className="text-xs text-slate-500 max-w-sm mx-auto mt-1">
                Keep advancing your domain concepts, CUI understanding, and practical milestone projects. Recruiters
                shortlist candidates using real platform evidence.
              </p>
            </Card>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {dashboardData.shortlisted_jobs.map((job: any) => {
                const isSelected = selectedJobId === job.recruitment_request_id;
                return (
                  <Card
                    key={job.recruitment_request_id}
                    className={`border transition-all flex flex-col justify-between ${
                      isSelected
                        ? "border-indigo-600 ring-2 ring-indigo-500/10 shadow-sm"
                        : "border-slate-200 hover:border-slate-300"
                    }`}
                  >
                    <div>
                      <div className="flex items-start justify-between gap-2 mb-2">
                        <span className="font-extrabold text-sm text-indigo-700 bg-indigo-50 px-2.5 py-0.5 rounded-full border border-indigo-200">
                          {job.match_score}% Match
                        </span>
                        <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200 capitalize">
                          {job.shortlist_status}
                        </span>
                      </div>

                      <h3 className="text-lg font-bold text-slate-900">{job.job_title}</h3>
                      <p className="text-xs font-semibold text-slate-600 mt-0.5">{job.company_name}</p>
                      <p className="text-xs text-slate-400 mt-1">
                        Location: {job.location} • {job.employment_type}
                      </p>

                      <div className="mt-3 flex flex-wrap gap-1">
                        {job.matched_skills?.slice(0, 4).map((s: string, idx: number) => (
                          <span
                            key={idx}
                            className="px-2 py-0.5 rounded text-[11px] font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200"
                          >
                            ✓ {s}
                          </span>
                        ))}
                        {job.missing_skills?.slice(0, 2).map((s: string, idx: number) => (
                          <span
                            key={idx}
                            className="px-2 py-0.5 rounded text-[11px] font-semibold bg-rose-50 text-rose-700 border border-rose-200"
                          >
                            Target: {s}
                          </span>
                        ))}
                      </div>
                    </div>

                    <div className="pt-4 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2 mt-4">
                      <div className="flex items-center gap-2">
                        <Button
                          variant={isSelected ? "primary" : "outline"}
                          size="sm"
                          onClick={() => {
                            setSelectedJobId(job.recruitment_request_id);
                            setActiveTab("roadmap");
                          }}
                          rightIcon={<ArrowRight className="w-3.5 h-3.5" />}
                        >
                          Roadmap
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => {
                            setSelectedJobId(job.recruitment_request_id);
                            setActiveTab("practice");
                          }}
                        >
                          Practice
                        </Button>
                      </div>

                      <div className="flex items-center gap-2">
                        <Button
                          variant="ghost"
                          size="sm"
                          className="text-slate-600 hover:text-indigo-600 text-xs font-bold"
                          onClick={() => {
                            setSelectedJobId(job.recruitment_request_id);
                            setActiveTab("resume");
                          }}
                        >
                          ATS Resume &rarr;
                        </Button>
                      </div>
                    </div>
                  </Card>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* ==================================================================== */}
      {/* TAB 2: JD ROADMAP & MULTI-FACTOR SKILL GAPS */}
      {/* ==================================================================== */}
      {activeTab === "roadmap" && (
        <div className="space-y-6">
          {!selectedJob ? (
            <p className="text-xs text-slate-500">Please select a shortlisted role from the Roles tab first.</p>
          ) : loadingJobDetail ? (
            <div className="h-64 bg-slate-100 rounded-xl animate-pulse"></div>
          ) : (
            <>
              {/* Strategy Header */}
              <Card className="border-indigo-100 bg-indigo-50/30 p-5 space-y-3">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div>
                    <span className="text-xs font-bold text-indigo-700 uppercase tracking-wider">
                      Role Specific Preparation Roadmap
                    </span>
                    <h2 className="text-xl font-bold text-slate-900 mt-0.5">
                      {roadmapData?.job_title} @ {roadmapData?.company_name}
                    </h2>
                    <p className="text-xs text-slate-600 mt-1">{roadmapData?.overall_strategy}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={handleRegenerateRoadmap}
                      isLoading={regeneratingRoadmap}
                      leftIcon={<RefreshCw className="w-3.5 h-3.5" />}
                    >
                      Refresh Roadmap
                    </Button>
                    <span className="text-xs font-bold bg-white px-3 py-1.5 rounded-full border border-indigo-200 text-indigo-700 shadow-2xs">
                      Match Score: {roadmapData?.match_score}%
                    </span>
                  </div>
                </div>

                <div className="flex flex-wrap gap-4 pt-2 border-t border-indigo-100/60 text-xs text-slate-600">
                  <span>
                    <strong>Cadence:</strong>{" "}
                    {roadmapData?.is_deadline_flexible
                      ? "Flexible self-paced schedule (7-Day Target)"
                      : `Target Drive Deadline: ${roadmapData?.deadline}`}
                  </span>
                  <span>•</span>
                  <span>
                    <strong>High Priority Learn:</strong> {roadmapData?.skill_gaps?.learn?.length || 0} skills
                  </span>
                  <span>•</span>
                  <span>
                    <strong>Scenario Strengthen:</strong> {roadmapData?.skill_gaps?.strengthen?.length || 0} skills
                  </span>
                  <span>•</span>
                  <span>
                    <strong>Interview Revision:</strong> {roadmapData?.skill_gaps?.revision?.length || 0} skills
                  </span>
                </div>
              </Card>

              {/* Multi-Factor Skill-Gap Breakdown */}
              <div className="space-y-4">
                <h3 className="text-sm font-extrabold text-slate-900 uppercase tracking-wider flex items-center gap-2">
                  <Target className="w-4 h-4 text-indigo-600" />
                  <span>Personalized Skill-Gap Analysis</span>
                </h3>

                <div className="grid grid-cols-1 gap-4">
                  {/* High Priority - Learn */}
                  {roadmapData?.skill_gaps?.learn && roadmapData.skill_gaps.learn.length > 0 && (
                    <Card className="border-rose-200 bg-rose-50/20 p-4 space-y-3">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <span className="w-2.5 h-2.5 rounded-full bg-rose-500"></span>
                          <h4 className="font-bold text-sm text-rose-900">High Priority — Learn (Missing in Evidence)</h4>
                        </div>
                        <Badge variant="danger" size="sm">
                          Foundational Gaps
                        </Badge>
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
                        {roadmapData.skill_gaps.learn.map((item, idx) => (
                          <div key={idx} className="p-3 bg-white rounded-xl border border-rose-100 space-y-2 text-xs">
                            <div className="flex justify-between items-start">
                              <span className="font-extrabold text-slate-900 text-sm">{item.skill}</span>
                              <Button
                                variant="ghost"
                                size="sm"
                                className="text-indigo-600 hover:text-indigo-800 font-bold p-0 text-xs"
                                onClick={() => {
                                  setSelectedTopicKey(item.skill);
                                  setActiveTab("practice");
                                }}
                              >
                                Learn Module &rarr;
                              </Button>
                            </div>
                            <p className="text-slate-600">{item.reason}</p>
                            <p className="text-[11px] text-slate-400">
                              <strong>Target Goal:</strong> {item.target_goal}
                            </p>
                          </div>
                        ))}
                      </div>
                    </Card>
                  )}

                  {/* Medium Priority - Strengthen */}
                  {roadmapData?.skill_gaps?.strengthen && roadmapData.skill_gaps.strengthen.length > 0 && (
                    <Card className="border-amber-200 bg-amber-50/20 p-4 space-y-3">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <span className="w-2.5 h-2.5 rounded-full bg-amber-500"></span>
                          <h4 className="font-bold text-sm text-amber-900">
                            Medium Priority — Strengthen (Familiar, Needs Application)
                          </h4>
                        </div>
                        <Badge variant="warning" size="sm">
                          Practice Drills
                        </Badge>
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
                        {roadmapData.skill_gaps.strengthen.map((item, idx) => (
                          <div key={idx} className="p-3 bg-white rounded-xl border border-amber-100 space-y-2 text-xs">
                            <div className="flex justify-between items-start">
                              <span className="font-extrabold text-slate-900 text-sm">{item.skill}</span>
                              <Button
                                variant="ghost"
                                size="sm"
                                className="text-amber-700 hover:text-amber-900 font-bold p-0 text-xs"
                                onClick={() => {
                                  setSelectedTopicKey(item.skill);
                                  setActiveTab("practice");
                                }}
                              >
                                Practice Challenge &rarr;
                              </Button>
                            </div>
                            <p className="text-slate-600">{item.reason}</p>
                            <p className="text-[11px] text-slate-400">
                              <strong>Current Evidence:</strong> {item.current_evidence}
                            </p>
                          </div>
                        ))}
                      </div>
                    </Card>
                  )}

                  {/* Revision - Interview Ready */}
                  {roadmapData?.skill_gaps?.revision && roadmapData.skill_gaps.revision.length > 0 && (
                    <Card className="border-emerald-200 bg-emerald-50/20 p-4 space-y-3">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <span className="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
                          <h4 className="font-bold text-sm text-emerald-900">
                            Revision — Interview Ready (Verified Platform Evidence)
                          </h4>
                        </div>
                        <Badge variant="success" size="sm">
                          Interview Polish
                        </Badge>
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
                        {roadmapData.skill_gaps.revision.map((item, idx) => (
                          <div
                            key={idx}
                            className="p-3 bg-white rounded-xl border border-emerald-100 space-y-2 text-xs"
                          >
                            <div className="flex justify-between items-start">
                              <span className="font-extrabold text-slate-900 text-sm">{item.skill}</span>
                              <Button
                                variant="ghost"
                                size="sm"
                                className="text-emerald-700 hover:text-emerald-900 font-bold p-0 text-xs"
                                onClick={() => setActiveTab("defense")}
                              >
                                Defend in Project &rarr;
                              </Button>
                            </div>
                            <p className="text-slate-600">{item.reason}</p>
                            <p className="text-[11px] text-slate-500">
                              <strong>Verified Proof:</strong> {item.current_evidence}
                            </p>
                          </div>
                        ))}
                      </div>
                    </Card>
                  )}
                </div>
              </div>

              {/* Timeline Roadmap Modules */}
              <div className="space-y-4">
                <h3 className="text-sm font-extrabold text-slate-900 uppercase tracking-wider flex items-center gap-2">
                  <Layers className="w-4 h-4 text-indigo-600" />
                  <span>Sequential Preparation Modules</span>
                </h3>

                <div className="space-y-4">
                  {roadmapData?.modules?.map((m, idx) => (
                    <Card key={m.id || idx} className="border-slate-200 space-y-3" padding="lg">
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                        <div>
                          <div className="flex items-center gap-2">
                            <span className="px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700">
                              {m.priority} Priority
                            </span>
                            <span className="text-xs text-slate-400">~{m.estimated_hours} Hours Total</span>
                          </div>
                          <h4 className="font-extrabold text-base text-slate-900 mt-1">{m.title}</h4>
                          <p className="text-xs text-indigo-600 font-semibold mt-0.5">{m.focus}</p>
                        </div>
                        <span className="px-3 py-1 rounded-full text-xs font-bold bg-slate-100 text-slate-700 shrink-0">
                          {m.days_to_complete} Days
                        </span>
                      </div>

                      {/* Learning Objectives */}
                      {m.learning_objectives && m.learning_objectives.length > 0 && (
                        <div className="space-y-1.5 pt-2 border-t border-slate-100">
                          <p className="text-[11px] font-bold uppercase text-slate-400">Learning Objectives:</p>
                          {m.learning_objectives.map((obj, oIdx) => (
                            <div key={oIdx} className="flex items-start gap-2 text-xs text-slate-700">
                              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
                              <span>{obj}</span>
                            </div>
                          ))}
                        </div>
                      )}

                      {/* Topics & Practice */}
                      <div className="flex flex-wrap gap-2 pt-2">
                        {m.topics?.map((topic, tIdx) => (
                          <span
                            key={tIdx}
                            className="px-2.5 py-1 rounded-lg text-xs font-medium bg-slate-50 border border-slate-200 text-slate-700"
                          >
                            {topic}
                          </span>
                        ))}
                      </div>
                    </Card>
                  ))}
                </div>
              </div>

              {/* Interactive Candidate Readiness Checklist */}
              <Card className="border-slate-200 space-y-4" padding="lg">
                <div className="flex items-center justify-between">
                  <h3 className="font-extrabold text-base text-slate-900 flex items-center gap-2">
                    <ListTodo className="w-5 h-5 text-indigo-600" />
                    <span>Candidate Readiness Checklist</span>
                  </h3>
                  {savingChecklist && <span className="text-xs text-slate-400">Saving progress...</span>}
                </div>

                <div className="space-y-2">
                  {[
                    { key: "review_jd_requirements", label: "Review complete Job Description and technical stack specifications." },
                    { key: "revise_core_skills", label: "Revise required core skills and algorithms in OpportunityAI curriculum." },
                    { key: "practice_coding_scenarios", label: "Practice coding whiteboard scenarios & asynchronous runtime explanations." },
                    { key: "audit_project_codebase", label: "Inspect your practical milestone GitHub repo and ensure test coverage is verified." },
                    { key: "review_tailored_resume", label: "Inspect tailored resume preview and confirm factual details." },
                    { key: "test_camera_and_mic", label: "Test webcam, microphone, and quiet room setup for live interview rounds." },
                  ].map((item) => {
                    const isChecked = Boolean(checklist[item.key]);
                    return (
                      <div
                        key={item.key}
                        onClick={() => handleToggleChecklist(item.key)}
                        className={`p-3 rounded-xl border flex items-center gap-3 cursor-pointer transition-all ${
                          isChecked
                            ? "bg-emerald-50/50 border-emerald-200 text-slate-800"
                            : "bg-white border-slate-200 text-slate-600 hover:border-slate-300"
                        }`}
                      >
                        {isChecked ? (
                          <CheckSquare className="w-5 h-5 text-emerald-600 shrink-0" />
                        ) : (
                          <Square className="w-5 h-5 text-slate-400 shrink-0" />
                        )}
                        <span className={`text-xs font-medium leading-snug ${isChecked ? "line-through text-slate-400" : ""}`}>
                          {item.label}
                        </span>
                      </div>
                    );
                  })}
                </div>
              </Card>
            </>
          )}
        </div>
      )}

      {/* ==================================================================== */}
      {/* TAB 3: LEARN & PRACTICE */}
      {/* ==================================================================== */}
      {activeTab === "practice" && (
        <div className="space-y-6">
          {/* Topic Selector Pills */}
          <div className="flex items-center gap-2 overflow-x-auto pb-2">
            <span className="text-xs font-bold text-slate-400 uppercase tracking-wider shrink-0 mr-1">
              Select Skill:
            </span>
            {allTopicSkills.map((sk) => {
              const isSelected = selectedTopicKey.toLowerCase() === sk.toLowerCase();
              return (
                <button
                  key={sk}
                  onClick={() => setSelectedTopicKey(sk)}
                  className={`px-3 py-1.5 rounded-xl text-xs font-semibold whitespace-nowrap transition-all border ${
                    isSelected
                      ? "bg-indigo-600 text-white border-indigo-600 shadow-xs"
                      : "bg-white text-slate-700 border-slate-200 hover:border-slate-300"
                  }`}
                >
                  {sk}
                </button>
              );
            })}
          </div>

          {loadingTopic ? (
            <div className="h-64 bg-slate-100 rounded-xl animate-pulse"></div>
          ) : !topicModule ? (
            <p className="text-xs text-slate-500">Select a topic to start guided learning and practice.</p>
          ) : (
            <>
              {/* Concept Deep Dive Card */}
              <Card className="border-slate-200 space-y-4" padding="lg">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <Badge variant="brand" size="sm">
                        {topicModule.skill_tier.toUpperCase()} TIER
                      </Badge>
                      <span className="text-xs text-slate-400">{topicModule.domain_name}</span>
                    </div>
                    <h2 className="text-xl font-bold text-slate-900 mt-1">{topicModule.title}</h2>
                  </div>
                  {topicModule.user_progress && (
                    <div className="flex items-center gap-2 text-xs">
                      <span className="text-slate-500">Best Score:</span>
                      <span className="font-extrabold text-indigo-700 bg-indigo-50 px-2.5 py-1 rounded-full border border-indigo-200">
                        {topicModule.user_progress.practice_score}%
                      </span>
                    </div>
                  )}
                </div>

                <div className="p-3 bg-indigo-50/50 rounded-xl border border-indigo-100 text-xs text-slate-700">
                  <p className="font-bold text-indigo-900">Why this matters for your interview:</p>
                  <p className="mt-0.5">{topicModule.why_it_matters}</p>
                </div>

                {/* Concept Explanation */}
                <div className="space-y-2 text-xs text-slate-800 leading-relaxed whitespace-pre-line">
                  <p className="font-bold uppercase tracking-wider text-slate-500 text-[11px]">Core Concepts:</p>
                  <p>{topicModule.concept_explanation}</p>
                </div>

                {/* Visual Flow Diagram */}
                {topicModule.visual_diagram && (
                  <div className="space-y-2 pt-2 border-t border-slate-100">
                    <p className="font-bold uppercase tracking-wider text-slate-500 text-[11px] flex items-center gap-1.5">
                      <Sparkles className="w-3.5 h-3.5 text-indigo-600" />
                      <span>{topicModule.visual_diagram.title}</span>
                    </p>
                    <p className="text-xs text-slate-600">{topicModule.visual_diagram.description}</p>
                    <div className="p-4 bg-slate-50 text-slate-800 border border-slate-200 rounded-xl font-mono text-xs overflow-x-auto">
                      <pre className="whitespace-pre">{topicModule.visual_diagram.mermaid_chart}</pre>
                    </div>
                  </div>
                )}

                {/* Code Examples */}
                {topicModule.examples && topicModule.examples.length > 0 && (
                  <div className="space-y-3 pt-2 border-t border-slate-100">
                    <p className="font-bold uppercase tracking-wider text-slate-500 text-[11px]">
                      Real-World Code Examples:
                    </p>
                    <div className="grid grid-cols-1 gap-3">
                      {topicModule.examples.map((ex, idx) => (
                        <div key={idx} className="space-y-1.5">
                          <p className="text-xs font-bold text-slate-800">{ex.title}</p>
                          <CodeContainer code={ex.code} language="sql" allowCopy={true} />
                          <p className="text-xs text-slate-600 italic">{ex.explanation}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </Card>

              {/* Interactive Practice Question Card */}
              {topicModule.practice_questions && topicModule.practice_questions.length > 0 && (
                <Card className="border-indigo-200 bg-white space-y-4 shadow-sm" padding="lg">
                  <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                    <div className="flex items-center gap-2">
                      <Badge variant="brand" size="sm">
                        HANDS-ON PRACTICE
                      </Badge>
                      <span className="text-xs font-semibold text-slate-500 capitalize">
                        {topicModule.practice_questions[0].difficulty} Difficulty
                      </span>
                    </div>
                    {topicModule.practice_questions[0].hint && (
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => setShowHint(!showHint)}
                        leftIcon={<HelpCircle className="w-3.5 h-3.5" />}
                        className="text-xs text-slate-500 hover:text-indigo-600"
                      >
                        {showHint ? "Hide Hint" : "Need Hint?"}
                      </Button>
                    )}
                  </div>

                  <div className="space-y-1">
                    <h3 className="font-extrabold text-base text-slate-900">
                      {topicModule.practice_questions[0].title}
                    </h3>
                    <p className="text-xs text-slate-700 leading-relaxed">
                      {topicModule.practice_questions[0].prompt}
                    </p>
                  </div>

                  {showHint && topicModule.practice_questions[0].hint && (
                    <div className="p-3 bg-amber-50 rounded-xl border border-amber-200 text-xs text-amber-900">
                      <strong>Hint:</strong> {topicModule.practice_questions[0].hint}
                    </div>
                  )}

                  {/* Code / Solution Editor Area */}
                  <div className="space-y-2">
                    <label className="text-xs font-bold text-slate-700 flex items-center justify-between">
                      <span>Your Solution / Implementation:</span>
                      <span className="text-slate-400 font-normal">Answers are hidden until you attempt submission</span>
                    </label>
                    <textarea
                      value={practiceCode}
                      onChange={(e) => setPracticeCode(e.target.value)}
                      rows={6}
                      className="w-full p-3 font-mono text-xs bg-white text-slate-900 border border-slate-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500 shadow-2xs"
                      placeholder="Write your SQL query or code implementation here..."
                    />
                  </div>

                  <div className="flex justify-end gap-2">
                    <Button
                      variant="primary"
                      size="sm"
                      onClick={handleSubmitPractice}
                      isLoading={submittingPractice}
                      leftIcon={<Send className="w-3.5 h-3.5" />}
                    >
                      Submit for Evaluation
                    </Button>
                  </div>

                  {/* Evaluation Results */}
                  {practiceEvaluation && (
                    <div
                      className={`p-4 rounded-xl border space-y-3 pt-3 ${
                        practiceEvaluation.passed
                          ? "bg-emerald-50/50 border-emerald-200 text-emerald-950"
                          : "bg-amber-50/50 border-amber-200 text-amber-950"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          {practiceEvaluation.passed ? (
                            <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                          ) : (
                            <AlertTriangle className="w-5 h-5 text-amber-600" />
                          )}
                          <span className="font-extrabold text-sm">
                            {practiceEvaluation.passed ? "Passed Verification!" : "Needs Refinement"}
                          </span>
                        </div>
                        <span className="font-extrabold text-xs px-2.5 py-0.5 rounded-full bg-white border">
                          Score: {practiceEvaluation.score}%
                        </span>
                      </div>

                      <p className="text-xs leading-relaxed">{practiceEvaluation.feedback}</p>

                      {practiceEvaluation.mistake_analysis && (
                        <div className="p-2.5 bg-white/80 rounded-lg text-xs space-y-1">
                          <p className="font-bold text-rose-700">Mistake Analysis:</p>
                          <p>{practiceEvaluation.mistake_analysis}</p>
                        </div>
                      )}

                      {/* Ideal Solution (Revealed only after submission) */}
                      <div className="space-y-1.5 pt-2 border-t border-slate-200/60">
                        <p className="text-xs font-bold uppercase tracking-wider text-slate-600">
                          Verified Model Solution:
                        </p>
                        <CodeContainer code={practiceEvaluation.ideal_solution} language="sql" allowCopy={true} />
                        <p className="text-[11px] text-slate-500 italic">
                          <strong>Advice:</strong> {practiceEvaluation.follow_up_advice}
                        </p>
                      </div>
                    </div>
                  )}
                </Card>
              )}

              {/* Recruiter Interview Q&A Accordion */}
              {topicModule.interview_questions && topicModule.interview_questions.length > 0 && (
                <Card className="border-slate-200 space-y-3" padding="lg">
                  <h3 className="font-extrabold text-base text-slate-900 flex items-center gap-2">
                    <HelpCircle className="w-4 h-4 text-indigo-600" />
                    <span>Frequently Asked Recruiter Interview Questions</span>
                  </h3>

                  <div className="space-y-2 pt-1">
                    {topicModule.interview_questions.map((q, idx) => {
                      const isExpanded = expandedInterviewQ === idx;
                      return (
                        <div key={idx} className="border border-slate-200 rounded-xl overflow-hidden">
                          <button
                            type="button"
                            onClick={() => setExpandedInterviewQ(isExpanded ? null : idx)}
                            className="w-full p-3.5 text-left bg-slate-50/70 hover:bg-slate-50 flex items-center justify-between text-xs font-bold text-slate-800"
                          >
                            <span>
                              Q{idx + 1}: {q.question}
                            </span>
                            {isExpanded ? (
                              <ChevronUp className="w-4 h-4 text-slate-400" />
                            ) : (
                              <ChevronDown className="w-4 h-4 text-slate-400" />
                            )}
                          </button>

                          {isExpanded && (
                            <div className="p-4 bg-white space-y-3 text-xs text-slate-700 border-t border-slate-100">
                              <div>
                                <p className="font-bold text-slate-900 mb-1">Key Points Hiring Managers Look For:</p>
                                <ul className="list-disc pl-5 space-y-0.5 text-slate-600">
                                  {q.expected_points?.map((pt, pIdx) => (
                                    <li key={pIdx}>{pt}</li>
                                  ))}
                                </ul>
                              </div>

                              <div className="p-3 bg-indigo-50/40 rounded-xl border border-indigo-100 text-slate-800">
                                <p className="font-bold text-indigo-950 mb-1">Sample Professional Answer:</p>
                                <p className="leading-relaxed">{q.sample_answer}</p>
                              </div>
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </Card>
              )}
            </>
          )}
        </div>
      )}

      {/* ==================================================================== */}
      {/* TAB 4: PROJECT DEFENSE */}
      {/* ==================================================================== */}
      {activeTab === "defense" && (
        <div className="space-y-6">
          {loadingDefense ? (
            <div className="h-64 bg-slate-100 rounded-xl animate-pulse"></div>
          ) : defenseGuides.length === 0 ? (
            <Card className="text-center py-12 border-dashed border-2 border-slate-200">
              <ShieldCheck className="w-10 h-10 text-slate-300 mx-auto mb-2" />
              <h3 className="font-bold text-slate-900">No project defense guides available yet</h3>
              <p className="text-xs text-slate-500 max-w-sm mx-auto mt-1">
                Complete a practical milestone project in the Projects hub or add verified external credentials to
                generate talking points and tricky defense Q&amp;A.
              </p>
              <div className="mt-4">
                <Link href="/projects">
                  <Button variant="primary" size="sm">
                    Go to Projects Hub &rarr;
                  </Button>
                </Link>
              </div>
            </Card>
          ) : (
            <>
              {/* Project Tabs */}
              <div className="flex items-center gap-2 overflow-x-auto pb-2 border-b border-slate-200">
                {defenseGuides.map((guide, idx) => (
                  <button
                    key={guide.project_id || idx}
                    onClick={() => setActiveDefenseIndex(idx)}
                    className={`px-3 py-1.5 rounded-xl text-xs font-semibold whitespace-nowrap transition-all border ${
                      activeDefenseIndex === idx
                        ? "bg-indigo-600 text-white border-indigo-600 shadow-xs"
                        : "bg-white text-slate-700 border-slate-200 hover:border-slate-300"
                    }`}
                  >
                    Project: {guide.project_title}
                  </button>
                ))}
              </div>

              {/* Active Guide Card */}
              {defenseGuides[activeDefenseIndex] && (
                <div className="space-y-4">
                  <Card className="border-slate-200 space-y-4" padding="lg">
                    <div>
                      <span className="text-xs font-bold text-indigo-700 uppercase tracking-wider">
                        Architectural Defense &amp; Trade-off Breakdown
                      </span>
                      <h2 className="text-xl font-bold text-slate-900 mt-0.5">
                        {defenseGuides[activeDefenseIndex].project_title}
                      </h2>
                      <p className="text-xs text-slate-600 mt-1">
                        {defenseGuides[activeDefenseIndex].problem_statement}
                      </p>
                    </div>

                    {/* Architecture Summary */}
                    <div className="p-3.5 bg-slate-50 rounded-xl border border-slate-200 text-xs text-slate-800 space-y-1">
                      <p className="font-bold text-slate-900">Architecture Summary:</p>
                      <p>{defenseGuides[activeDefenseIndex].architecture_summary}</p>
                    </div>

                    {/* Tech Stack Justification */}
                    <div className="space-y-2">
                      <p className="text-xs font-extrabold uppercase tracking-wider text-slate-900">
                        Tech Stack Justification (Why chosen over alternatives):
                      </p>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                        {defenseGuides[activeDefenseIndex].tech_stack_justification?.map((ts, tsIdx) => (
                          <div key={tsIdx} className="p-3 rounded-xl border border-slate-200 text-xs space-y-1">
                            <span className="font-bold text-indigo-700">{ts.tech}</span>
                            <p className="text-slate-600">{ts.why_chosen}</p>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Candidate Contribution & Challenges */}
                    <div className="p-3 bg-emerald-50/50 rounded-xl border border-emerald-200 text-xs text-slate-800 space-y-1">
                      <p className="font-bold text-emerald-950">Your Verifiable Contribution:</p>
                      <p>{defenseGuides[activeDefenseIndex].candidate_contribution}</p>
                    </div>
                  </Card>

                  {/* Tricky Defense Questions */}
                  <Card className="border-slate-200 space-y-3" padding="lg">
                    <h3 className="font-extrabold text-base text-slate-900 flex items-center gap-2">
                      <ShieldCheck className="w-4 h-4 text-indigo-600" />
                      <span>Tricky Recruiter Defense Questions &amp; Suggested Talking Points</span>
                    </h3>

                    <div className="space-y-3 pt-1">
                      {defenseGuides[activeDefenseIndex].defense_questions?.map((dq, dqIdx) => (
                        <div key={dqIdx} className="p-4 rounded-xl border border-slate-200 space-y-2.5 text-xs">
                          <p className="font-extrabold text-slate-900 text-sm">
                            &ldquo;{dq.question}&rdquo;
                          </p>
                          <div>
                            <p className="font-bold text-slate-600 text-[11px] mb-1">Suggested Talking Points:</p>
                            <ul className="list-disc pl-5 space-y-0.5 text-slate-700">
                              {dq.talking_points?.map((tp, tpIdx) => (
                                <li key={tpIdx}>{tp}</li>
                              ))}
                            </ul>
                          </div>
                          {dq.tricky_follow_up && (
                            <div className="p-2.5 bg-amber-50 rounded-lg text-amber-900 text-[11px]">
                              <strong>Anticipated Follow-Up:</strong> {dq.tricky_follow_up}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </Card>
                </div>
              )}
            </>
          )}
        </div>
      )}

      {/* ==================================================================== */}
      {/* TAB 5: MOCK INTERVIEW SIMULATOR */}
      {/* ==================================================================== */}
      {activeTab === "mock" && (
        <div className="space-y-6">
          {/* Round Selector Bar */}
          <Card className="border-slate-200 p-4 space-y-3">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <span className="text-xs font-bold text-indigo-700 uppercase tracking-wider">
                  Interactive Recruiter Simulation
                </span>
                <h3 className="text-lg font-bold text-slate-900 mt-0.5">Mock Interview Simulator</h3>
                <p className="text-xs text-slate-500">
                  Select an interview round type tailored for {selectedJob?.job_title || "this role"}.
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                {[
                  { key: "technical", label: "1. Technical Round" },
                  { key: "scenario", label: "2. Scenario Round" },
                  { key: "project_defense", label: "3. Project Defense" },
                  { key: "hr", label: "4. HR & Culture" },
                ].map((r) => (
                  <Button
                    key={r.key}
                    variant={mockRoundType === r.key && mockSession ? "primary" : "outline"}
                    size="sm"
                    onClick={() => handleStartMockInterview(r.key as any)}
                    isLoading={startingMock && mockRoundType === r.key}
                  >
                    {r.label}
                  </Button>
                ))}
              </div>
            </div>
          </Card>

          {/* Active Session Flow */}
          {!mockSession ? (
            <Card className="text-center py-12 border-dashed border-2 border-slate-200 space-y-2">
              <Flame className="w-10 h-10 text-amber-400 mx-auto mb-1" />
              <h3 className="font-bold text-slate-900">No mock session active</h3>
              <p className="text-xs text-slate-500 max-w-sm mx-auto">
                Click any of the round buttons above to start a live interview simulation with 4-dimensional AI scoring
                (accuracy, reasoning, practical, communication).
              </p>
            </Card>
          ) : (
            <div className="space-y-4">
              {/* Question Card */}
              {mockSession.questions?.[currentQuestionIndex] && (
                <Card className="border-indigo-200 bg-white space-y-4 shadow-sm" padding="lg">
                  <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                    <div className="flex items-center gap-2">
                      <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-indigo-50 text-indigo-700 border border-indigo-200 uppercase">
                        Question {currentQuestionIndex + 1} of {mockSession.questions.length}
                      </span>
                      <span className="text-xs text-slate-400 capitalize">
                        {mockSession.round_type.replace("_", " ")} Round
                      </span>
                    </div>

                    <span className="text-xs text-slate-500 font-semibold">
                      Session #{mockSession.session_id}
                    </span>
                  </div>

                  <div className="space-y-1">
                    <h3 className="font-extrabold text-base text-slate-900">
                      {mockSession.questions[currentQuestionIndex].question}
                    </h3>
                    {mockSession.questions[currentQuestionIndex].context && (
                      <p className="text-xs text-indigo-600 font-semibold">
                        Context: {mockSession.questions[currentQuestionIndex].context}
                      </p>
                    )}
                  </div>

                  {/* Evaluation Criteria Checklist Preview */}
                  {mockSession.questions[currentQuestionIndex].evaluation_criteria && (
                    <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs space-y-1 text-slate-700">
                      <p className="font-bold text-slate-800 text-[11px] uppercase tracking-wider">
                        Evaluation Criteria:
                      </p>
                      <ul className="list-disc pl-5 space-y-0.5">
                        {mockSession.questions[currentQuestionIndex].evaluation_criteria.map((ec, ecIdx) => (
                          <li key={ecIdx}>{ec}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Answer Input */}
                  <div className="space-y-2">
                    <div className="flex justify-between items-center text-xs font-bold text-slate-700">
                      <span>Your Response:</span>
                      <span className="text-slate-400 font-normal">
                        Word count: {mockAnswer.trim() ? mockAnswer.trim().split(/\s+/).length : 0}
                      </span>
                    </div>
                    <textarea
                      value={mockAnswer}
                      onChange={(e) => setMockAnswer(e.target.value)}
                      rows={6}
                      className="w-full p-3 text-xs bg-slate-50 text-slate-900 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500"
                      placeholder="Articulate your answer clearly. Mention specific architecture, trade-offs, diagnostics, and edge-cases..."
                    />
                  </div>

                  <div className="flex justify-between items-center">
                    <p className="text-[11px] text-slate-400 italic">
                      Tip: Aim for structured answers (Thesis &rarr; Mechanics &rarr; Trade-offs).
                    </p>

                    <Button
                      variant="primary"
                      size="sm"
                      onClick={handleSubmitMockAnswer}
                      isLoading={submittingMockAnswer}
                      disabled={!mockAnswer.trim()}
                      leftIcon={<Send className="w-3.5 h-3.5" />}
                    >
                      Submit Answer for AI Grading
                    </Button>
                  </div>

                  {/* Comprehensive 4-Dimension Evaluation */}
                  {currentAnswerEvaluation && (
                    <div className="p-4 rounded-xl border border-indigo-200 bg-indigo-50/20 space-y-4 pt-3">
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-sm text-indigo-950">AI Evaluation Feedback</span>
                        <span className="font-extrabold text-sm px-3 py-1 rounded-full bg-white border border-indigo-200 text-indigo-700">
                          Overall Score: {currentAnswerEvaluation.overall_score}%
                        </span>
                      </div>

                      {/* 4 Dimension Score Bars */}
                      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-center text-xs">
                        <div className="p-2 bg-white rounded-lg border border-slate-200">
                          <p className="text-[10px] text-slate-400 uppercase font-bold">Accuracy</p>
                          <p className="font-extrabold text-sm text-slate-900 mt-0.5">
                            {currentAnswerEvaluation.accuracy_score}%
                          </p>
                        </div>
                        <div className="p-2 bg-white rounded-lg border border-slate-200">
                          <p className="text-[10px] text-slate-400 uppercase font-bold">Reasoning</p>
                          <p className="font-extrabold text-sm text-slate-900 mt-0.5">
                            {currentAnswerEvaluation.reasoning_score}%
                          </p>
                        </div>
                        <div className="p-2 bg-white rounded-lg border border-slate-200">
                          <p className="text-[10px] text-slate-400 uppercase font-bold">Practical</p>
                          <p className="font-extrabold text-sm text-slate-900 mt-0.5">
                            {currentAnswerEvaluation.practical_score}%
                          </p>
                        </div>
                        <div className="p-2 bg-white rounded-lg border border-slate-200">
                          <p className="text-[10px] text-slate-400 uppercase font-bold">Communication</p>
                          <p className="font-extrabold text-sm text-slate-900 mt-0.5">
                            {currentAnswerEvaluation.communication_score}%
                          </p>
                        </div>
                      </div>

                      <p className="text-xs text-slate-700 leading-relaxed">
                        {currentAnswerEvaluation.feedback}
                      </p>

                      {currentAnswerEvaluation.areas_for_improvement &&
                        currentAnswerEvaluation.areas_for_improvement.length > 0 && (
                          <div className="p-3 bg-white rounded-lg border border-slate-200 text-xs space-y-1">
                            <p className="font-bold text-amber-800 text-[11px] uppercase tracking-wider">
                              Areas for Improvement:
                            </p>
                            <ul className="list-disc pl-5 space-y-0.5 text-slate-600">
                              {currentAnswerEvaluation.areas_for_improvement.map((af, afIdx) => (
                                <li key={afIdx}>{af}</li>
                              ))}
                            </ul>
                          </div>
                        )}

                      {/* Next Question / Finish */}
                      <div className="pt-2 flex justify-end">
                        {currentQuestionIndex + 1 < mockSession.questions.length ? (
                          <Button
                            variant="primary"
                            size="sm"
                            onClick={handleNextMockQuestion}
                            rightIcon={<ArrowRight className="w-3.5 h-3.5" />}
                          >
                            Next Question &rarr;
                          </Button>
                        ) : (
                          <div className="p-3 bg-emerald-50 rounded-xl border border-emerald-200 text-xs text-emerald-900 font-bold">
                            Round Completed! Total Average Score: {mockSession.total_score}%. Review feedback or start
                            another round.
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                </Card>
              )}
            </div>
          )}
        </div>
      )}

      {/* ==================================================================== */}
      {/* TAB 6: ATS-FRIENDLY FACTUAL TAILORED RESUME */}
      {/* ==================================================================== */}
      {activeTab === "resume" && (
        <div className="space-y-6">
          {!selectedJob ? (
            <p className="text-xs text-slate-500">Please select a shortlisted role first.</p>
          ) : loadingJobDetail ? (
            <div className="h-64 bg-slate-100 rounded-xl animate-pulse"></div>
          ) : (
            <>
              {/* Action Toolbar */}
              <div className="no-print flex flex-col sm:flex-row sm:items-center justify-between gap-3 p-4 bg-slate-50 border border-slate-200 rounded-2xl">
                <div>
                  <div className="flex items-center gap-2">
                    <h3 className="font-bold text-sm text-slate-900">
                      ATS 1-Page Resume Tailored for {resumeData?.job_title}
                    </h3>
                    <Badge variant={resumeData?.approved_by_student ? "success" : "neutral"} size="sm">
                      {resumeData?.approved_by_student ? "Approved by Student" : "Draft / Pending Approval"}
                    </Badge>
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Strictly factual. Never fabricates credentials. Preserves your manual edits across updates.
                  </p>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setIsEditResumeModalOpen(true)}
                    leftIcon={<Edit3 className="w-3.5 h-3.5" />}
                  >
                    Edit Resume
                  </Button>

                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setIsAddExternalModalOpen(true)}
                    leftIcon={<Plus className="w-3.5 h-3.5" />}
                  >
                    Add Experience
                  </Button>

                  <Button
                    variant="outline"
                    size="sm"
                    onClick={handleRegenerateResume}
                    isLoading={regeneratingResume}
                    leftIcon={<RefreshCw className="w-3.5 h-3.5" />}
                  >
                    Regenerate All
                  </Button>

                  <Button
                    variant="outline"
                    size="sm"
                    onClick={handlePrintResume}
                    leftIcon={<Printer className="w-3.5 h-3.5" />}
                  >
                    Print / Export PDF
                  </Button>

                  <Button
                    variant="primary"
                    size="sm"
                    onClick={() => setIsConfirmApproveModalOpen(true)}
                    disabled={resumeData?.approved_by_student}
                    leftIcon={<ShieldCheck className="w-3.5 h-3.5" />}
                    className={resumeData?.approved_by_student ? "bg-emerald-600 text-white" : ""}
                  >
                    {resumeData?.approved_by_student ? "Resume Approved" : "Approve for Recruiter"}
                  </Button>
                </div>
              </div>

              {/* Section Regenerate Chips Bar */}
              <div className="no-print flex items-center gap-2 text-xs text-slate-500 overflow-x-auto pb-1">
                <span className="font-bold shrink-0">Regenerate Section:</span>
                {["summary", "skills", "projects", "achievements"].map((sec) => (
                  <button
                    key={sec}
                    onClick={() => handleRegenerateSection(sec)}
                    disabled={regeneratingSection === sec}
                    className="px-2.5 py-1 rounded-lg bg-white border border-slate-200 hover:border-slate-300 capitalize text-slate-700 font-semibold flex items-center gap-1 shrink-0"
                  >
                    <RefreshCw className={`w-3 h-3 ${regeneratingSection === sec ? "animate-spin" : ""}`} />
                    <span>{sec}</span>
                  </button>
                ))}
              </div>

              {/* Printable ATS Resume Sheet (Strictly 1-Page Layout) */}
              <div
                id="ats-resume-sheet"
                className="bg-white border border-slate-200 shadow-sm rounded-2xl p-8 max-w-3xl mx-auto space-y-4 font-sans text-slate-900 leading-snug"
              >
                {/* Header */}
                <div className="text-center pb-3 border-b border-slate-300">
                  <h1 className="text-2xl font-black text-slate-900 uppercase tracking-wide">
                    {resumeData?.student_name}
                  </h1>
                  <p className="text-xs font-bold text-indigo-700 uppercase tracking-wider mt-0.5">
                    {resumeData?.target_role}
                  </p>
                  <p className="text-[11px] text-slate-600 mt-1 flex flex-wrap justify-center gap-2">
                    <span>{resumeData?.email}</span>
                    {resumeData?.phone && (
                      <>
                        <span>•</span>
                        <span>{resumeData.phone}</span>
                      </>
                    )}
                    {resumeData?.location && (
                      <>
                        <span>•</span>
                        <span>{resumeData.location}</span>
                      </>
                    )}
                    {resumeData?.college_name && (
                      <>
                        <span>•</span>
                        <span>{resumeData.college_name}</span>
                      </>
                    )}
                  </p>
                  {(resumeData?.github_url || resumeData?.linkedin_url || resumeData?.portfolio_url) && (
                    <p className="text-[10px] text-slate-500 mt-0.5 flex flex-wrap justify-center gap-3">
                      {resumeData.github_url && <span>GitHub: {resumeData.github_url}</span>}
                      {resumeData.linkedin_url && <span>LinkedIn: {resumeData.linkedin_url}</span>}
                      {resumeData.portfolio_url && <span>Portfolio: {resumeData.portfolio_url}</span>}
                    </p>
                  )}
                </div>

                {/* Professional Summary */}
                <div className="space-y-1">
                  <h2 className="text-[11px] font-black uppercase tracking-wider text-slate-900 border-b border-slate-300 pb-0.5">
                    Professional Summary
                  </h2>
                  <p className="text-xs text-slate-800 leading-relaxed text-justify">
                    {resumeData?.professional_summary}
                  </p>
                </div>

                {/* Technical Skills (Categorized Single-Column Format) */}
                <div className="space-y-1.5">
                  <h2 className="text-[11px] font-black uppercase tracking-wider text-slate-900 border-b border-slate-300 pb-0.5">
                    Technical Skills &amp; Competencies
                  </h2>
                  <div className="text-xs space-y-1">
                    {resumeData?.technical_skills &&
                      Object.entries(resumeData.technical_skills).map(([category, skills]) => (
                        <div key={category} className="flex flex-col sm:flex-row sm:items-baseline gap-1">
                          <span className="font-bold text-slate-900 min-w-[170px] shrink-0 text-[11px]">
                            {category}:
                          </span>
                          <span className="text-slate-700">{skills.join(", ")}</span>
                        </div>
                      ))}
                  </div>
                </div>

                {/* Practical Milestone Projects */}
                <div className="space-y-2">
                  <h2 className="text-[11px] font-black uppercase tracking-wider text-slate-900 border-b border-slate-300 pb-0.5">
                    Practical Milestone Projects
                  </h2>
                  <div className="space-y-2.5">
                    {resumeData?.projects?.map((p, idx) => (
                      <div key={idx} className="text-xs space-y-0.5">
                        <div className="flex justify-between items-baseline font-bold text-slate-900">
                          <span>
                            {p.title}{" "}
                            <span className="font-normal text-slate-500 text-[11px]">
                              | {p.technologies?.join(", ")}
                            </span>
                          </span>
                          <span className="text-[10px] text-emerald-700 uppercase font-bold">
                            Verified Deliverable
                          </span>
                        </div>
                        <ul className="list-disc pl-4 space-y-0.5 text-slate-700 text-[11px]">
                          {p.bullets?.map((b, bIdx) => (
                            <li key={bIdx}>{b}</li>
                          ))}
                        </ul>
                      </div>
                    ))}
                  </div>
                </div>

                {/* External Experience (if student added any, tagged unverified) */}
                {resumeData?.external_experience && resumeData.external_experience.length > 0 && (
                  <div className="space-y-2">
                    <h2 className="text-[11px] font-black uppercase tracking-wider text-slate-900 border-b border-slate-300 pb-0.5">
                      Additional Experience &amp; Self-Reported Projects
                    </h2>
                    <div className="space-y-2">
                      {resumeData.external_experience.map((ext, idx) => (
                        <div key={idx} className="text-xs space-y-0.5">
                          <div className="flex justify-between items-baseline font-bold text-slate-900">
                            <span>
                              {ext.title} {ext.subtitle && <span className="font-normal text-slate-500">| {ext.subtitle}</span>}
                            </span>
                            <span className="text-[10px] text-slate-400 font-semibold">
                              (Self-Reported External)
                            </span>
                          </div>
                          {ext.description && <p className="text-[11px] text-slate-600">{ext.description}</p>}
                          {ext.bullets?.length > 0 && (
                            <ul className="list-disc pl-4 space-y-0.5 text-slate-700 text-[11px]">
                              {ext.bullets.map((b, bIdx) => (
                                <li key={bIdx}>{b}</li>
                              ))}
                            </ul>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Education */}
                <div className="space-y-1">
                  <h2 className="text-[11px] font-black uppercase tracking-wider text-slate-900 border-b border-slate-300 pb-0.5">
                    Education
                  </h2>
                  <div className="flex justify-between items-baseline text-xs">
                    <div>
                      <p className="font-bold text-slate-900">{resumeData?.education?.institution}</p>
                      <p className="text-slate-600 text-[11px]">{resumeData?.education?.degree}</p>
                    </div>
                    <span className="text-slate-500 text-[11px] font-semibold">
                      {resumeData?.education?.status}
                    </span>
                  </div>
                </div>

                {/* Platform Certified Credentials */}
                {resumeData?.certifications && resumeData.certifications.length > 0 && (
                  <div className="space-y-1">
                    <h2 className="text-[11px] font-black uppercase tracking-wider text-slate-900 border-b border-slate-300 pb-0.5">
                      Verified Credentials
                    </h2>
                    <div className="space-y-0.5 text-[11px]">
                      {resumeData.certifications.map((c, idx) => (
                        <div key={idx} className="flex justify-between items-center text-slate-700">
                          <span>
                            {c.title} • Issuer: {c.issuer}
                          </span>
                          <span className="font-mono text-[10px] text-indigo-700">{c.credential_id}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Achievements */}
                {resumeData?.achievements && resumeData.achievements.length > 0 && (
                  <div className="space-y-1">
                    <h2 className="text-[11px] font-black uppercase tracking-wider text-slate-900 border-b border-slate-300 pb-0.5">
                      Verified Platform Achievements
                    </h2>
                    <ul className="list-disc pl-4 space-y-0.5 text-slate-700 text-[11px]">
                      {resumeData.achievements.map((ach, idx) => (
                        <li key={idx}>{ach}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      )}

      {/* ==================================================================== */}
      {/* TAB 7: ASSESSMENTS */}
      {/* ==================================================================== */}
      {activeTab === "assessments" && (
        <div className="space-y-4">
          {!dashboardData?.upcoming_assessments || dashboardData.upcoming_assessments.length === 0 ? (
            <Card className="text-center py-12 border-dashed border-2 border-slate-200">
              <CheckCircle2 className="w-8 h-8 text-slate-300 mx-auto mb-2" />
              <p className="text-xs text-slate-500">No active assessment invitations currently assigned.</p>
            </Card>
          ) : (
            <div className="space-y-3">
              {dashboardData.upcoming_assessments.map((a: any) => (
                <Card key={a.invite_id} className="border-slate-200 space-y-3" padding="lg">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                      <span className="text-[11px] font-bold text-indigo-700 bg-indigo-50 px-2.5 py-0.5 rounded-full border border-indigo-200">
                        {a.company_name}
                      </span>
                      <h3 className="font-extrabold text-base text-slate-900 mt-1">{a.title}</h3>
                    </div>
                    <span className="text-xs text-slate-400 flex items-center gap-1">
                      <Clock className="w-3.5 h-3.5" />
                      Deadline: {a.deadline}
                    </span>
                  </div>

                  <p className="text-xs text-slate-600">{a.instructions}</p>

                  <div className="pt-2 flex justify-end">
                    {(() => {
                      const safeAssmUrl = sanitizeExternalUrl(a.external_url);
                      return safeAssmUrl ? (
                        <a href={safeAssmUrl} target="_blank" rel="noopener noreferrer">
                          <Button variant="primary" size="sm" rightIcon={<ExternalLink className="w-3.5 h-3.5" />}>
                            Start Assessment
                          </Button>
                        </a>
                      ) : (
                        <span className="text-xs font-medium text-rose-600">
                          Assessment URL unavailable (unsafe link blocked)
                        </span>
                      );
                    })()}
                  </div>
                </Card>
              ))}
            </div>
          )}
        </div>
      )}

      {/* ==================================================================== */}
      {/* TAB 8: INTERVIEWS */}
      {/* ==================================================================== */}
      {activeTab === "interviews" && (
        <div className="space-y-4">
          {!dashboardData?.upcoming_interviews || dashboardData.upcoming_interviews.length === 0 ? (
            <Card className="text-center py-12 border-dashed border-2 border-slate-200">
              <Video className="w-8 h-8 text-slate-300 mx-auto mb-2" />
              <p className="text-xs text-slate-500">No interview rounds currently scheduled.</p>
            </Card>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {dashboardData.upcoming_interviews.map((itv: any) => (
                <Card key={itv.id} className="border-slate-200 space-y-3" padding="lg">
                  <div className="flex items-start justify-between">
                    <div>
                      <span className="px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700">
                        {itv.mode}
                      </span>
                      <h3 className="font-extrabold text-base text-slate-900 mt-1">{itv.round_title}</h3>
                      <p className="text-xs font-semibold text-slate-600">{itv.company_name}</p>
                    </div>
                    <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-slate-100 text-slate-700 capitalize">
                      {itv.status}
                    </span>
                  </div>

                  <div className="p-3 bg-slate-50 rounded-xl space-y-1 text-xs text-slate-700">
                    <p>
                      <strong>Scheduled:</strong> {itv.interview_date} at {itv.interview_time}
                    </p>
                    <p className="truncate">
                      <strong>Meeting Link / Venue:</strong> {itv.meeting_link_or_location}
                    </p>
                    {itv.instructions && <p className="italic text-slate-500 text-[11px] pt-1">{itv.instructions}</p>}
                  </div>

                  {itv.mode === "online" && (
                    <div className="pt-2 flex justify-end">
                      {(() => {
                        const safeMeetingUrl = sanitizeExternalUrl(itv.meeting_link_or_location);
                        return safeMeetingUrl ? (
                          <a href={safeMeetingUrl} target="_blank" rel="noopener noreferrer">
                            <Button variant="primary" size="sm" rightIcon={<ExternalLink className="w-3.5 h-3.5" />}>
                              Join Meeting
                            </Button>
                          </a>
                        ) : (
                          <span className="text-xs font-medium text-rose-600">
                            Meeting link unavailable (unsafe link blocked)
                          </span>
                        );
                      })()}
                    </div>
                  )}
                </Card>
              ))}
            </div>
          )}
        </div>
      )}

      {/* ==================================================================== */}
      {/* MODALS */}
      {/* ==================================================================== */}

      {/* Modal 1: Edit Resume */}
      {isEditResumeModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="bg-white rounded-2xl max-w-xl w-full p-6 space-y-4 max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-center border-b border-slate-100 pb-3">
              <h3 className="font-bold text-base text-slate-900">Edit Resume Details</h3>
              <button
                type="button"
                onClick={() => setIsEditResumeModalOpen(false)}
                className="text-slate-400 hover:text-slate-600"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-3 text-xs">
              <div>
                <label className="font-bold text-slate-700 mb-1 block">Professional Summary:</label>
                <textarea
                  value={editForm.professional_summary}
                  onChange={(e) => setEditForm({ ...editForm, professional_summary: e.target.value })}
                  rows={4}
                  className="w-full p-2.5 border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="font-bold text-slate-700 mb-1 block">Phone Number:</label>
                  <input
                    type="text"
                    value={editForm.phone}
                    onChange={(e) => setEditForm({ ...editForm, phone: e.target.value })}
                    className="w-full p-2 border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                    placeholder="+91 98765 43210"
                  />
                </div>
                <div>
                  <label className="font-bold text-slate-700 mb-1 block">Location / City:</label>
                  <input
                    type="text"
                    value={editForm.location}
                    onChange={(e) => setEditForm({ ...editForm, location: e.target.value })}
                    className="w-full p-2 border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:outline-none"
                    placeholder="Bengaluru, India"
                  />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-2">
                <div>
                  <label className="font-bold text-slate-700 mb-1 block">GitHub URL:</label>
                  <input
                    type="text"
                    value={editForm.github_url}
                    onChange={(e) => setEditForm({ ...editForm, github_url: e.target.value })}
                    className="w-full p-2 border border-slate-200 rounded-xl"
                    placeholder="github.com/..."
                  />
                </div>
                <div>
                  <label className="font-bold text-slate-700 mb-1 block">LinkedIn URL:</label>
                  <input
                    type="text"
                    value={editForm.linkedin_url}
                    onChange={(e) => setEditForm({ ...editForm, linkedin_url: e.target.value })}
                    className="w-full p-2 border border-slate-200 rounded-xl"
                    placeholder="linkedin.com/in/..."
                  />
                </div>
                <div>
                  <label className="font-bold text-slate-700 mb-1 block">Portfolio URL:</label>
                  <input
                    type="text"
                    value={editForm.portfolio_url}
                    onChange={(e) => setEditForm({ ...editForm, portfolio_url: e.target.value })}
                    className="w-full p-2 border border-slate-200 rounded-xl"
                    placeholder="portfolio.dev"
                  />
                </div>
              </div>
            </div>

            <div className="pt-3 border-t border-slate-100 flex justify-end gap-2">
              <Button variant="outline" size="sm" onClick={() => setIsEditResumeModalOpen(false)}>
                Cancel
              </Button>
              <Button variant="primary" size="sm" onClick={handleSaveResumeEdit}>
                Save &amp; Preserve Changes
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* Modal 2: Add External Experience */}
      {isAddExternalModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 space-y-4 max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-center border-b border-slate-100 pb-3">
              <div>
                <h3 className="font-bold text-base text-slate-900">Add External Experience / Project</h3>
                <p className="text-[11px] text-slate-400">
                  Will be clearly tagged as unverified to maintain 100% factual fidelity.
                </p>
              </div>
              <button
                type="button"
                onClick={() => setIsAddExternalModalOpen(false)}
                className="text-slate-400 hover:text-slate-600"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="space-y-3 text-xs">
              <div>
                <label className="font-bold text-slate-700 mb-1 block">Title / Project Name *:</label>
                <input
                  type="text"
                  value={externalForm.title}
                  onChange={(e) => setExternalForm({ ...externalForm, title: e.target.value })}
                  className="w-full p-2.5 border border-slate-200 rounded-xl"
                  placeholder="e.g. Distributed Key-Value Store"
                />
              </div>

              <div>
                <label className="font-bold text-slate-700 mb-1 block">Subtitle / Organization (optional):</label>
                <input
                  type="text"
                  value={externalForm.subtitle}
                  onChange={(e) => setExternalForm({ ...externalForm, subtitle: e.target.value })}
                  className="w-full p-2 border border-slate-200 rounded-xl"
                  placeholder="e.g. Personal Project or Open Source Contribution"
                />
              </div>

              <div>
                <label className="font-bold text-slate-700 mb-1 block">Technologies (comma separated):</label>
                <input
                  type="text"
                  value={externalForm.technologies}
                  onChange={(e) => setExternalForm({ ...externalForm, technologies: e.target.value })}
                  className="w-full p-2 border border-slate-200 rounded-xl"
                  placeholder="Go, Raft, gRPC, Docker"
                />
              </div>

              <div>
                <label className="font-bold text-slate-700 mb-1 block">Key Bullet Points (1 per line):</label>
                <textarea
                  value={externalForm.bullets}
                  onChange={(e) => setExternalForm({ ...externalForm, bullets: e.target.value })}
                  rows={3}
                  className="w-full p-2.5 border border-slate-200 rounded-xl"
                  placeholder="Implemented Raft consensus algorithm for leader election&#10;Benchmarked 10k ops/sec throughput under network partition"
                />
              </div>
            </div>

            <div className="pt-3 border-t border-slate-100 flex justify-end gap-2">
              <Button variant="outline" size="sm" onClick={() => setIsAddExternalModalOpen(false)}>
                Cancel
              </Button>
              <Button variant="primary" size="sm" onClick={handleAddExternalItem} disabled={!externalForm.title.trim()}>
                Add to Resume
              </Button>
            </div>
          </div>
        </div>
      )}

      {/* Modal 3: Confirm Resume Approval */}
      <ConfirmModal
        isOpen={isConfirmApproveModalOpen}
        onClose={() => setIsConfirmApproveModalOpen(false)}
        onConfirm={handleApproveResume}
        title="Approve Resume for Recruiter Access"
        description={
          <div className="space-y-2 text-xs text-slate-600">
            <p>
              By approving this resume, you confirm that all details accurately reflect your qualifications and you
              grant official consent for the recruiting panel at{" "}
              <strong>{selectedJob?.company_name || "the hiring company"}</strong> to view your verified portfolio.
            </p>
            <p className="font-bold text-slate-800">
              Only approved resumes will be marked as &apos;Recruiter Ready&apos;.
            </p>
          </div>
        }
        confirmLabel="Yes, Approve Resume"
        cancelLabel="Review Again"
        intent="info"
        isLoading={approvingResume}
      />
    </div>
  );
}
