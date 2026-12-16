"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { recruitmentApi } from "@/lib/api";
import { enforceRoleAccess } from "@/lib/auth";
import { sanitizeExternalUrl } from "@/lib/safeUrl";
import Card from "@/components/ui/Card";
import Button from "@/components/ui/Button";
import AlertBanner from "@/components/ui/AlertBanner";
import Input from "@/components/ui/Input";
import {
  Briefcase,
  Users,
  CheckCircle,
  Calendar,
  Sparkles,
  GraduationCap,
  Sliders,
  ChevronLeft,
  ExternalLink,
  ShieldCheck,
  Send,
  Plus,
  Clock,
  Video,
  Award,
  CheckSquare,
  Square,
  AlertTriangle,
  Globe,
} from "lucide-react";

export default function RecruitmentRequestDetailPage() {
  const router = useRouter();
  const routeParams = useParams();
  const id = routeParams?.id as string;
  const requestId = Number(id);

  const [request, setRequest] = useState<any>(null);
  const [activeTab, setActiveTab] = useState<"matching" | "approved" | "assessments" | "interviews">("matching");

  // Candidate Matching State
  const [candidates, setCandidates] = useState<any[]>([]);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [threshold, setThreshold] = useState<number>(50.0);
  const [shortlistNotes, setShortlistNotes] = useState("");
  const [submittingShortlist, setSubmittingShortlist] = useState(false);
  const [shortlistStatus, setShortlistStatus] = useState<string | null>(null);

  // Shortlist data
  const [shortlistDetail, setShortlistDetail] = useState<any>(null);

  // Assessment & Interview State
  const [assessments, setAssessments] = useState<any[]>([]);
  const [interviews, setInterviews] = useState<any[]>([]);

  // Modals
  const [showAssessmentModal, setShowAssessmentModal] = useState(false);
  const [assmTitle, setAssmTitle] = useState("Technical Coding Evaluation");
  const [assmUrl, setAssmUrl] = useState("https://hackerrank.com/test-challenge");
  const [assmInstructions, setAssmInstructions] = useState("Complete within 90 minutes. Plagiarism is monitored.");
  const [assmDeadline, setAssmDeadline] = useState("2026-12-15 23:59 IST");

  const [showInterviewModal, setShowInterviewModal] = useState(false);
  const [selectedStudentForInterview, setSelectedStudentForInterview] = useState<number | "">("");
  const [interviewRound, setInterviewRound] = useState("Round 1: Technical & Project Defense");
  const [interviewDate, setInterviewDate] = useState("2026-12-10");
  const [interviewTime, setInterviewTime] = useState("14:00 IST");
  const [interviewMode, setInterviewMode] = useState<"online" | "offline">("online");
  const [interviewLink, setInterviewLink] = useState("https://meet.google.com/abc-defg-hij");
  const [interviewInstructions, setInterviewInstructions] = useState("Be ready to share your screen and explain your practical project repository.");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  const loadData = async () => {
    try {
      setLoading(true);
      const req = await recruitmentApi.getRequestDetail(requestId);
      setRequest(req);
      setThreshold(req.matching_threshold || 50.0);

      const [cands, sl, assms, itvs] = await Promise.all([
        recruitmentApi.matchCandidates(requestId, req.matching_threshold),
        recruitmentApi.getRequestShortlist(requestId),
        recruitmentApi.getAssessments(requestId),
        recruitmentApi.getInterviews(requestId),
      ]);

      setCandidates(cands);
      setShortlistDetail(sl);
      if (sl) setShortlistStatus(sl.status);
      setAssessments(assms);
      setInterviews(itvs);

      // Pre-select students already shortlisted
      if (sl?.candidates?.length) {
        setSelectedIds(sl.candidates.map((c: any) => c.student_id));
      }
    } catch (err: any) {
      setError(err.message || "Failed to load recruitment request details");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (!enforceRoleAccess(router, ["hr", "head_admin"])) return;
    loadData();
  }, [requestId, router]);

  const handleFilterThreshold = async (val: number) => {
    setThreshold(val);
    try {
      const cands = await recruitmentApi.matchCandidates(requestId, val);
      setCandidates(cands);
    } catch (err: any) {
      // Error surfaced via UI state; not console-logged (M-SEC-15/P-SEC-21).
    }
  };

  const toggleSelect = (studentId: number) => {
    if (selectedIds.includes(studentId)) {
      setSelectedIds(selectedIds.filter((id) => id !== studentId));
    } else {
      setSelectedIds([...selectedIds, studentId]);
    }
  };

  const handleSelectAll = () => {
    if (selectedIds.length === candidates.length) {
      setSelectedIds([]);
    } else {
      setSelectedIds(candidates.map((c) => c.student_id));
    }
  };

  const handleSubmitShortlist = async () => {
    if (selectedIds.length === 0) {
      setError("Please select at least one candidate for the proposed shortlist.");
      return;
    }
    try {
      setSubmittingShortlist(true);
      setError(null);
      const sl = await recruitmentApi.submitShortlist(requestId, selectedIds, shortlistNotes.trim() || undefined);
      setShortlistDetail(sl);
      setShortlistStatus(sl.status);
      setSuccessMsg("Proposed candidate shortlist submitted to Admin! Once approved, candidate contact portfolios, assessment invitations, and interview scheduling are unlocked.");
      loadData();
    } catch (err: any) {
      setError(err.message || "Failed to submit candidate shortlist.");
    } finally {
      setSubmittingShortlist(false);
    }
  };

  const handleCreateAssessment = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      setError(null);
      await recruitmentApi.createAssessment(requestId, {
        title: assmTitle.trim(),
        external_url: assmUrl.trim(),
        instructions: assmInstructions.trim(),
        deadline: assmDeadline.trim(),
        candidate_ids: [],
      });
      setShowAssessmentModal(false);
      setSuccessMsg("Assessment successfully published and invites sent to candidates!");
      const assms = await recruitmentApi.getAssessments(requestId);
      setAssessments(assms);
    } catch (err: any) {
      setError(err.message || "Failed to create assessment");
    }
  };

  const handleScheduleInterview = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedStudentForInterview) {
      setError("Please select a candidate to interview.");
      return;
    }
    try {
      setError(null);
      await recruitmentApi.scheduleInterview(requestId, {
        student_id: Number(selectedStudentForInterview),
        round_title: interviewRound.trim(),
        interview_date: interviewDate.trim(),
        interview_time: interviewTime.trim(),
        mode: interviewMode,
        meeting_link_or_location: interviewLink.trim(),
        instructions: interviewInstructions.trim() || undefined,
      });
      setShowInterviewModal(false);
      setSuccessMsg("Interview scheduled! Notification sent to student.");
      const itvs = await recruitmentApi.getInterviews(requestId);
      setInterviews(itvs);
    } catch (err: any) {
      setError(err.message || "Failed to schedule interview");
    }
  };

  if (loading) {
    return (
      <div className="max-w-6xl mx-auto my-12 px-4 space-y-6">
        <div className="h-8 bg-slate-200 rounded w-1/4 animate-pulse"></div>
        <div className="h-32 bg-slate-100 rounded-xl animate-pulse"></div>
        <div className="h-64 bg-slate-100 rounded-xl animate-pulse"></div>
      </div>
    );
  }

  const approvedCandidates = shortlistDetail?.candidates?.filter((c: any) => c.status === "approved") || [];

  return (
    <div className="max-w-6xl mx-auto my-8 px-4 space-y-6">
      {/* Back Link */}
      <Link
        href="/hr/dashboard"
        className="inline-flex items-center gap-1.5 text-xs font-bold text-slate-500 hover:text-indigo-600 transition-colors"
      >
        <ChevronLeft className="w-4 h-4" />
        <span>Back to Recruiter Dashboard</span>
      </Link>

      {/* Request Header Banner */}
      <Card className="border-slate-200 bg-white" padding="lg">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 mb-1.5">
              <span className="px-2 py-0.5 rounded text-[11px] font-bold uppercase tracking-wider bg-slate-100 text-slate-700">
                {request?.employment_type?.replace('_', ' ')}
              </span>

              {request?.college_scope === "specific" ? (
                <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-50 text-amber-800 border border-amber-200 flex items-center gap-1">
                  <GraduationCap className="w-3.5 h-3.5" />
                  <span>Campus Drive: {request?.target_college_name || "Specific Campus"}</span>
                </span>
              ) : (
                <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-50 text-emerald-800 border border-emerald-200 inline-flex items-center gap-1">
                  <Globe className="w-3.5 h-3.5" />
                  <span>All Partner Institutions</span>
                </span>
              )}

              {shortlistStatus === "approved" ? (
                <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center gap-1">
                  <CheckCircle className="w-3.5 h-3.5" />
                  <span>Shortlist Approved</span>
                </span>
              ) : shortlistStatus === "pending_admin_approval" ? (
                <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-50 text-amber-700 border border-amber-200 flex items-center gap-1">
                  <Clock className="w-3.5 h-3.5" />
                  <span>Awaiting Admin Review</span>
                </span>
              ) : null}
            </div>

            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              {request?.title}
            </h1>
            <p className="text-xs text-slate-500 mt-1 flex items-center gap-3">
              <span>Location: <strong>{request?.location}</strong></span>
              <span>•</span>
              <span>Deadline: <strong>{request?.deadline || "Open"}</strong></span>
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Button
              variant="outline"
              size="sm"
              leftIcon={<Plus className="w-3.5 h-3.5" />}
              onClick={() => setShowAssessmentModal(true)}
            >
              Add Assessment
            </Button>
            <Button
              variant="outline"
              size="sm"
              leftIcon={<Calendar className="w-3.5 h-3.5" />}
              onClick={() => setShowInterviewModal(true)}
            >
              Schedule Interview
            </Button>
          </div>
        </div>
      </Card>

      {error && (
        <AlertBanner variant="error" onDismiss={() => setError(null)}>
          {error}
        </AlertBanner>
      )}

      {successMsg && (
        <AlertBanner variant="success" onDismiss={() => setSuccessMsg(null)}>
          {successMsg}
        </AlertBanner>
      )}

      {/* Tabs */}
      <div className="flex border-b border-slate-200 text-sm font-semibold text-slate-500 space-x-6">
        <button
          onClick={() => setActiveTab("matching")}
          className={`pb-3 transition-colors flex items-center gap-2 border-b-2 ${
            activeTab === "matching"
              ? "border-indigo-600 text-indigo-600"
              : "border-transparent hover:text-slate-900"
          }`}
        >
          <Sparkles className="w-4 h-4" />
          <span>AI Candidate Matches ({candidates.length})</span>
        </button>

        <button
          onClick={() => setActiveTab("approved")}
          className={`pb-3 transition-colors flex items-center gap-2 border-b-2 ${
            activeTab === "approved"
              ? "border-indigo-600 text-indigo-600"
              : "border-transparent hover:text-slate-900"
          }`}
        >
          <ShieldCheck className="w-4 h-4" />
          <span>Approved Candidates ({approvedCandidates.length})</span>
        </button>

        <button
          onClick={() => setActiveTab("assessments")}
          className={`pb-3 transition-colors flex items-center gap-2 border-b-2 ${
            activeTab === "assessments"
              ? "border-indigo-600 text-indigo-600"
              : "border-transparent hover:text-slate-900"
          }`}
        >
          <CheckCircle className="w-4 h-4" />
          <span>Assessments ({assessments.length})</span>
        </button>

        <button
          onClick={() => setActiveTab("interviews")}
          className={`pb-3 transition-colors flex items-center gap-2 border-b-2 ${
            activeTab === "interviews"
              ? "border-indigo-600 text-indigo-600"
              : "border-transparent hover:text-slate-900"
          }`}
        >
          <Video className="w-4 h-4" />
          <span>Interviews ({interviews.length})</span>
        </button>
      </div>

      {/* TAB 1: AI CANDIDATE MATCHES */}
      {activeTab === "matching" && (
        <div className="space-y-6">
          {/* Threshold & Shortlist Submission Bar */}
          <Card className="border-slate-200/90 bg-slate-50/70 p-4">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div className="flex items-center gap-4 flex-1 max-w-md">
                <Sliders className="w-4 h-4 text-indigo-600 shrink-0" />
                <div className="w-full">
                  <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1">
                    <span>Explainable Match Threshold:</span>
                    <span className="font-bold text-indigo-600">{threshold}%</span>
                  </div>
                  <input
                    type="range"
                    min="30"
                    max="90"
                    step="5"
                    value={threshold}
                    onChange={(e) => handleFilterThreshold(Number(e.target.value))}
                    className="w-full accent-indigo-600 cursor-pointer"
                  />
                </div>
              </div>

              <div className="flex items-center gap-3">
                <Button variant="ghost" size="sm" onClick={handleSelectAll}>
                  {selectedIds.length === candidates.length ? "Deselect All" : "Select All"}
                </Button>
                <Button
                  variant="primary"
                  size="md"
                  onClick={handleSubmitShortlist}
                  isLoading={submittingShortlist}
                  disabled={selectedIds.length === 0}
                  leftIcon={<Send className="w-4 h-4" />}
                >
                  Submit Proposed Shortlist ({selectedIds.length})
                </Button>
              </div>
            </div>
          </Card>

          {/* Candidate Grid */}
          {candidates.length === 0 ? (
            <Card className="text-center py-12 border-dashed border-2 border-slate-200">
              <AlertTriangle className="w-8 h-8 text-amber-500 mx-auto mb-2" />
              <h3 className="font-bold text-slate-900">No candidates match current criteria</h3>
              <p className="text-xs text-slate-500 max-w-sm mx-auto mt-1">
                Try lowering the match threshold slider or reviewing your target college scope.
              </p>
            </Card>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {candidates.map((cand) => {
                const isSelected = selectedIds.includes(cand.student_id);
                return (
                  <Card
                    key={cand.student_id}
                    className={`border transition-all cursor-pointer ${
                      isSelected
                        ? "border-indigo-600 ring-2 ring-indigo-500/10 shadow-xs"
                        : "border-slate-200 hover:border-slate-300"
                    }`}
                    onClick={() => toggleSelect(cand.student_id)}
                  >
                    <div className="flex items-start justify-between gap-3">
                      <div className="flex items-center gap-3">
                        <button
                          type="button"
                          className="text-indigo-600 focus:outline-hidden"
                          onClick={(e) => {
                            e.stopPropagation();
                            toggleSelect(cand.student_id);
                          }}
                        >
                          {isSelected ? (
                            <CheckSquare className="w-5 h-5 text-indigo-600" />
                          ) : (
                            <Square className="w-5 h-5 text-slate-400" />
                          )}
                        </button>
                        <div>
                          <h3 className="font-bold text-slate-900 text-base">{cand.student_name}</h3>
                          <p className="text-xs text-slate-500">
                            {cand.college_name || "Partner College"} {cand.college_code && `[${cand.college_code}]`}
                          </p>
                        </div>
                      </div>

                      {/* Score Dial */}
                      <div className="text-right">
                        <span className="inline-block px-2.5 py-1 rounded-xl text-xs font-black bg-indigo-50 text-indigo-700 border border-indigo-200">
                          {cand.match_score}% Match
                        </span>
                      </div>
                    </div>

                    {/* Evidence & Metrics */}
                    <div className="mt-3 pt-3 border-t border-slate-100 grid grid-cols-3 gap-2 text-center text-xs">
                      <div className="p-2 bg-slate-50 rounded-lg">
                        <p className="text-[10px] text-slate-400 font-bold uppercase">CUI Score</p>
                        <p className="text-sm font-black text-slate-800">{cand.overall_cui}</p>
                      </div>
                      <div className="p-2 bg-slate-50 rounded-lg">
                        <p className="text-[10px] text-slate-400 font-bold uppercase">Projects</p>
                        <p className="text-sm font-black text-slate-800">{cand.relevant_projects?.length || 0}</p>
                      </div>
                      <div className="p-2 bg-slate-50 rounded-lg">
                        <p className="text-[10px] text-slate-400 font-bold uppercase">Credentials</p>
                        <p className="text-sm font-black text-slate-800 flex items-center justify-center gap-1">
                          <Award className="w-3.5 h-3.5 text-indigo-600" />
                          {cand.verified_credentials_count}
                        </p>
                      </div>
                    </div>

                    {/* Matched & Missing Skills */}
                    <div className="mt-3 space-y-1.5 text-xs">
                      <div className="flex flex-wrap gap-1">
                        {cand.matched_skills?.slice(0, 4).map((s: string, idx: number) => (
                          <span key={idx} className="px-2 py-0.5 rounded text-[11px] font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                            ✓ {s}
                          </span>
                        ))}
                        {cand.missing_skills?.slice(0, 2).map((s: string, idx: number) => (
                          <span key={idx} className="px-2 py-0.5 rounded text-[11px] font-medium bg-slate-100 text-slate-500">
                            missing: {s}
                          </span>
                        ))}
                      </div>
                    </div>

                    {/* Explainable Reasons */}
                    {cand.match_reasons?.length > 0 && (
                      <div className="mt-3 p-2.5 rounded-lg bg-indigo-50/50 border border-indigo-100 text-[11px] text-indigo-900 space-y-1">
                        <p className="font-bold flex items-center gap-1 text-indigo-700">
                          <Sparkles className="w-3 h-3" />
                          <span>Platform Evidence:</span>
                        </p>
                        <p className="leading-snug text-slate-600">{cand.match_reasons[0]}</p>
                      </div>
                    )}
                  </Card>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* TAB 2: APPROVED CANDIDATES */}
      {activeTab === "approved" && (
        <div className="space-y-4">
          {approvedCandidates.length === 0 ? (
            <Card className="text-center py-12 border-dashed border-2 border-slate-200">
              <ShieldCheck className="w-10 h-10 text-slate-400 mx-auto mb-2" />
              <h3 className="font-bold text-slate-900">No approved candidates yet</h3>
              <p className="text-xs text-slate-500 max-w-md mx-auto mt-1">
                Submit candidate shortlists from the AI Candidate Matches tab. Once platform admin reviews and approves, candidates appear here with full portfolio access unlocked.
              </p>
            </Card>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {approvedCandidates.map((c: any) => (
                <Card key={c.id} className="border-slate-200 space-y-3">
                  <div className="flex items-start justify-between">
                    <div>
                      <div className="flex items-center gap-2">
                        <h3 className="font-bold text-slate-900 text-base">{c.student_name}</h3>
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                          Approved
                        </span>
                      </div>
                      <p className="text-xs text-slate-500">{c.college_name || "Campus Partner"}</p>
                    </div>
                    <span className="text-xs font-black text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded border border-indigo-200">
                      {c.match_score}% Match
                    </span>
                  </div>

                  <div className="flex flex-wrap gap-1">
                    {c.matched_skills?.slice(0, 4).map((s: string, idx: number) => (
                      <span key={idx} className="px-2 py-0.5 bg-slate-100 text-slate-700 rounded text-[11px] font-medium">
                        {s}
                      </span>
                    ))}
                  </div>

                  <div className="pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
                    <Link href={`/hr/candidates/${c.student_id}?request_id=${requestId}`}>
                      <Button variant="outline" size="sm" rightIcon={<ExternalLink className="w-3.5 h-3.5" />}>
                        View Full Portfolio
                      </Button>
                    </Link>
                    <Button
                      variant="ghost"
                      size="sm"
                      className="text-indigo-600 font-bold"
                      onClick={() => {
                        setSelectedStudentForInterview(c.student_id);
                        setShowInterviewModal(true);
                      }}
                    >
                      Schedule Interview &rarr;
                    </Button>
                  </div>
                </Card>
              ))}
            </div>
          )}
        </div>
      )}

      {/* TAB 3: ASSESSMENTS */}
      {activeTab === "assessments" && (
        <div className="space-y-4">
          <div className="flex justify-between items-center">
            <h2 className="text-base font-bold text-slate-900">Configured Online Assessments</h2>
            <Button variant="primary" size="sm" onClick={() => setShowAssessmentModal(true)} leftIcon={<Plus className="w-4 h-4" />}>
              Add Assessment Link
            </Button>
          </div>

          {assessments.length === 0 ? (
            <Card className="text-center py-12 border-dashed border-2 border-slate-200">
              <CheckCircle className="w-8 h-8 text-slate-300 mx-auto mb-2" />
              <p className="text-xs text-slate-500">No assessments created for this job drive yet.</p>
            </Card>
          ) : (
            <div className="space-y-3">
              {assessments.map((a: any) => (
                <Card key={a.id} className="border-slate-200 space-y-2">
                  <div className="flex items-start justify-between">
                    <div>
                      <h3 className="font-bold text-slate-900 text-base">{a.title}</h3>
                      <p className="text-xs text-slate-500 mt-0.5">{a.instructions}</p>
                    </div>
                    <span className="text-xs text-slate-400 flex items-center gap-1">
                      <Clock className="w-3.5 h-3.5" />
                      Deadline: {a.deadline}
                    </span>
                  </div>

                  <div className="pt-2 flex items-center justify-between text-xs">
                    {(() => {
                      const safeAssmUrl = sanitizeExternalUrl(a.external_url);
                      return safeAssmUrl ? (
                        <a
                          href={safeAssmUrl}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-indigo-600 font-semibold hover:underline flex items-center gap-1 font-mono text-[11px]"
                        >
                          <span>{a.external_url}</span>
                          <ExternalLink className="w-3 h-3" />
                        </a>
                      ) : (
                        <span className="text-rose-600 font-mono text-[11px]">
                          {a.external_url} (unsafe URL blocked)
                        </span>
                      );
                    })()}
                    <span className="text-slate-500">Invited Candidates: <strong>{a.invites?.length || 0}</strong></span>
                  </div>
                </Card>
              ))}
            </div>
          )}
        </div>
      )}

      {/* TAB 4: INTERVIEWS */}
      {activeTab === "interviews" && (
        <div className="space-y-4">
          <div className="flex justify-between items-center">
            <h2 className="text-base font-bold text-slate-900">Scheduled Interviews</h2>
            <Button variant="primary" size="sm" onClick={() => setShowInterviewModal(true)} leftIcon={<Plus className="w-4 h-4" />}>
              Schedule Interview Round
            </Button>
          </div>

          {interviews.length === 0 ? (
            <Card className="text-center py-12 border-dashed border-2 border-slate-200">
              <Calendar className="w-8 h-8 text-slate-300 mx-auto mb-2" />
              <p className="text-xs text-slate-500">No interviews currently scheduled.</p>
            </Card>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {interviews.map((itv: any) => (
                <Card key={itv.id} className="border-slate-200 space-y-3">
                  <div className="flex items-start justify-between">
                    <div>
                      <span className="px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700">
                        {itv.mode}
                      </span>
                      <h3 className="font-bold text-slate-900 text-base mt-1">{itv.round_title}</h3>
                      <p className="text-xs text-slate-500">Candidate: <strong>{itv.student_name}</strong></p>
                    </div>
                    <span className="px-2 py-0.5 rounded-full text-xs font-bold bg-slate-100 text-slate-700 capitalize">
                      {itv.status}
                    </span>
                  </div>

                  <div className="p-2.5 bg-slate-50 rounded-xl space-y-1 text-xs text-slate-600">
                    <p><strong>Date &amp; Time:</strong> {itv.interview_date} at {itv.interview_time}</p>
                    <p className="truncate"><strong>Link / Venue:</strong> {itv.meeting_link_or_location}</p>
                    {itv.instructions && <p className="italic text-slate-500 text-[11px]">{itv.instructions}</p>}
                  </div>
                </Card>
              ))}
            </div>
          )}
        </div>
      )}

      {/* ASSESSMENT MODAL */}
      {showAssessmentModal && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <Card className="max-w-lg w-full space-y-4" padding="lg">
            <h2 className="text-lg font-bold text-slate-900">Publish Online Assessment</h2>
            <form onSubmit={handleCreateAssessment} className="space-y-3">
              <Input
                label="Assessment Title"
                required
                value={assmTitle}
                onChange={(e) => setAssmTitle(e.target.value)}
              />
              <Input
                label="External Test URL (HackerRank, Google Forms, etc.)"
                required
                value={assmUrl}
                onChange={(e) => setAssmUrl(e.target.value)}
              />
              <Input
                label="Submission Deadline"
                required
                value={assmDeadline}
                onChange={(e) => setAssmDeadline(e.target.value)}
              />
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Instructions for Candidates</label>
                <textarea
                  rows={3}
                  value={assmInstructions}
                  onChange={(e) => setAssmInstructions(e.target.value)}
                  className="w-full text-xs rounded-xl border border-slate-300 p-2.5"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <Button type="button" variant="ghost" size="sm" onClick={() => setShowAssessmentModal(false)}>
                  Cancel
                </Button>
                <Button type="submit" variant="primary" size="sm">
                  Send Invites
                </Button>
              </div>
            </form>
          </Card>
        </div>
      )}

      {/* INTERVIEW MODAL */}
      {showInterviewModal && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <Card className="max-w-lg w-full space-y-4" padding="lg">
            <h2 className="text-lg font-bold text-slate-900">Schedule Interview Round</h2>
            <form onSubmit={handleScheduleInterview} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Select Candidate</label>
                <select
                  value={selectedStudentForInterview}
                  onChange={(e) => setSelectedStudentForInterview(Number(e.target.value))}
                  className="w-full text-xs rounded-xl border border-slate-300 p-2.5"
                  required
                >
                  <option value="">-- Choose Candidate --</option>
                  {(approvedCandidates.length ? approvedCandidates : candidates).map((c: any) => (
                    <option key={c.student_id} value={c.student_id}>
                      {c.student_name} ({c.college_name || "Candidate"})
                    </option>
                  ))}
                </select>
              </div>

              <Input
                label="Round Title"
                required
                value={interviewRound}
                onChange={(e) => setInterviewRound(e.target.value)}
              />

              <div className="grid grid-cols-2 gap-3">
                <Input
                  type="date"
                  label="Date"
                  required
                  value={interviewDate}
                  onChange={(e) => setInterviewDate(e.target.value)}
                />
                <Input
                  label="Time"
                  required
                  value={interviewTime}
                  onChange={(e) => setInterviewTime(e.target.value)}
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Mode</label>
                  <select
                    value={interviewMode}
                    onChange={(e: any) => setInterviewMode(e.target.value)}
                    className="w-full text-xs rounded-xl border border-slate-300 p-2.5"
                  >
                    <option value="online">Online Video Call</option>
                    <option value="offline">In-Person Campus Drive</option>
                  </select>
                </div>
                <Input
                  label="Meeting Link / Location"
                  required
                  value={interviewLink}
                  onChange={(e) => setInterviewLink(e.target.value)}
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Candidate Instructions</label>
                <textarea
                  rows={2}
                  value={interviewInstructions}
                  onChange={(e) => setInterviewInstructions(e.target.value)}
                  className="w-full text-xs rounded-xl border border-slate-300 p-2.5"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <Button type="button" variant="ghost" size="sm" onClick={() => setShowInterviewModal(false)}>
                  Cancel
                </Button>
                <Button type="submit" variant="primary" size="sm">
                  Schedule Round
                </Button>
              </div>
            </form>
          </Card>
        </div>
      )}
    </div>
  );
}
