import {
  clearSession,
} from "./auth";
import {
  AssistantAgentsResponse,
  AssistantApprovalListResponse,
  AssistantConversation,
  AssistantConversationDetail,
  AssistantConversationListResponse,
  AssistantHealth,
  AssistantTurnResult,
} from "@/types/assistant";
import {
  AgentCatalogItem,
  AgentChatResponse,
  AgentConversationDetail,
  AgentConversationSummary,
  AgentHealthResponse,
  AgentId,
  AgentMode,
  ApprovalDecisionResponse,
  ToolExecutionSummary,
} from "@/types/agents";
import type {
  StudentAdmissionStatusResponse,
  PaginatedStudentApplicationsResponse,
  StudentApplicationItem,
  CollegeAccessOverviewResponse,
  CollegeDomainAccessItem,
  CollegeLearningSetItem,
  StudentCollegeAccessResponse,
  StudentRankingsResponse,
  CrossCollegeRankingsResponse,
} from "@/types";
import {
  StudentPreparationRoadmapData,
  StudentTailoredResumeData,
  TopicLearningModuleData,
  PracticeEvaluationResult,
  ProjectDefenseGuideItem,
  MockInterviewSessionData,
  MockInterviewAnswerEvaluation,
  StudentRecruitmentDashboardData,
} from "@/types/recruitment";
import {
  User,
  Profile,
  SignupPayload,
  LoginPayload,
  TokenResponse,
  ChangePasswordPayload,
  ProfilePayload,
  PlanResponse,
  PlanSummaryResponse,
  PlanStepResponse,
  PlanQuotaResponse,
  HintRequestPayload,
  HintResponse,
  PracticeAttemptItem,
  Domain,
  College,
  CollegeAdmin,
  CollegeCreatePayload,
  CollegeAdminCreatePayload,
  CollegeDashboardResponse,
  DiagnosticStartResponse,
  CurrentTestSessionResponse,
  BeginnerStartResponse,
  BeginnerAdaptiveStartResponse,
  AnswerSubmitRequest,
  AnswerSubmitResponse,
  DiagnosticResult,
  TestSetAdmin,
  TestSetDetailAdmin,
  CheckpointExamResponse,
  CheckpointResultResponse,
  CheckpointSummaryResponse,
  TaskSubmissionPayload,
  TaskSubmissionResponse,
  StreakResponse,
  PortfolioResponse,
  CollegeAnalyticsResponse,
  CommunityProblemItem,
  CommunityProblemDetailItem,
  CommunityProblemPayload,
  ProblemSolutionItem,
  ProblemSolutionPayload,
  CohortGroupingItem,
  CohortGroupingsResponse,
  CohortRequestItem,
  CohortCheckpointItem,
  NotificationItem,
  NotificationListResponse,
  CollegeWeakConceptsResponse,
  StudentEnrichedDetailResponse,
  HeadAdminOverviewResponse,
  HeadAdminHealthResponse,
  CollegeProgramSetting,
  CollegeProgramSettingUpdatePayload,
  SemesterRolloverResult,
  DomainProgress,
  BlueprintPreviewResult,
  BlueprintImportResult,
  BatchGenerationEstimate,
  BatchJobStatus,
  ConceptQualityCheckResult,
  PublishBlockingError,
  PublishValidationResult,
  PublishResult,
  ConceptInlineUpdatePayload,
  CheckpointLockStatusResponse,
  PendingCheckpointApprovalItem,
  MilestoneQuestionItem,
  MilestoneExamCreateUpdate,
  MilestoneExamSummaryItem,
  MilestoneExamResponse,
  BoardIdeaItem,
  BoardIdeaDetailItem,
  BoardIdeaPayload,
  BoardIdeaUpdatePayload,
  BoardReactionType,
  BoardReactionSummary,
  BoardCommentItem,
  BoardCommentPayload,
  BoardJoinRequestItem,
  BoardJoinRequestPayload,
  BoardUpdateItem,
  BoardProgressUpdatePayload,
  BoardTeamSpaceItem,
  BoardTeamSpacePayload,
  BoardReportPayload,
  BoardReportReviewPayload,
  BoardReportItem,
  CollegeIdeasStats,
  AdaptiveLearningPathResponse,
  RemediationQueueResponse,
  PrerequisiteDiagnosisResponse,
  TierAdjustmentResponse,
  BadgeItem,
  UserBadgeItem,
  StudentCompetencyProfileResponse,
  CohortHealthSummaryResponse,
  ConceptBottlenecksResponse,
  AtRiskStudentsResponse,
  PlacementReadinessResponse,
  CompanyItem,
  JobPostingItem,
  CandidateSearchResponse,
  JobApplicationItem,
  CandidateInvitationItem,
  SubscriptionTierItem,
  UserSubscriptionStatusResponse,
  CollegePackageResponse,
  StudentPilotFeedbackPayload,
  StudentPilotFeedbackItem,
  CohortOverviewResponse,
} from "@/types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// SECURITY REMEDIATION (M-SEC-13): in production, refuse to send bearer
// credentials over plaintext to a non-loopback API origin (fail fast instead
// of silently using the localhost fallback).
function assertSafeApiBaseUrl(): void {
  if (process.env.NODE_ENV !== "production") return;
  const isLoopback = /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?(\/|$)/.test(API_BASE_URL);
  if (!API_BASE_URL.startsWith("https://") && !isLoopback) {
    throw new Error("Refusing to use a plaintext non-loopback API URL in production. Configure NEXT_PUBLIC_API_URL with an https origin.");
  }
}

interface ApiErrorResponse {
  detail?: string | Array<{ msg: string; loc: string[] }>;
}

export async function apiFetch<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  assertSafeApiBaseUrl();
  const normalizedEndpoint = endpoint.startsWith("/") ? endpoint : `/${endpoint}`;
  // SECURITY REMEDIATION (D5): Browser requests always route through the
  // same-origin Next.js BFF proxy (/api/backend/...) using HttpOnly cookies
  // and custom CSRF headers — raw access/refresh tokens never enter browser JS.
  const isBrowser = typeof window !== "undefined";
  const url = isBrowser
    ? `/api/backend${normalizedEndpoint}`
    : `${API_BASE_URL}${normalizedEndpoint}`;
  const headers = new Headers(options.headers || {});

  if (!headers.has("Content-Type") && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (isBrowser) {
    headers.set("x-requested-with", "opportunityai-bff");
  }

  const response = await fetch(url, {
    ...options,
    headers,
    ...(isBrowser ? { credentials: "same-origin" as RequestCredentials } : {}),
  });

  if (!response.ok) {
    if (response.status === 401 && isBrowser) {
      // BFF proxy already attempted server-side refresh if a refresh cookie existed.
      clearSession();
    }

    let errorMessage = `Request failed with status ${response.status}`;
    try {
      const errorData: ApiErrorResponse = await response.json();
      if (typeof errorData.detail === "string") {
        errorMessage = errorData.detail;
      } else if (Array.isArray(errorData.detail)) {
        errorMessage = errorData.detail.map((err) => err.msg).join(", ");
      }
    } catch {
      // Fallback to status text
      errorMessage = response.statusText || errorMessage;
    }

    const error = new Error(errorMessage) as Error & { status?: number };
    error.status = response.status;
    throw error;
  }

  if (response.status === 204) {
    return {} as T;
  }

  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("text/csv") || contentType.includes("text/plain")) {
    return (await response.text()) as unknown as T;
  }

  return response.json() as Promise<T>;
}

export const authApi = {
  signup: async (payload: SignupPayload): Promise<User> => {
    return apiFetch<User>("/auth/signup", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  login: async (payload: LoginPayload): Promise<TokenResponse> => {
    return apiFetch<TokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getMe: async (): Promise<User> => {
    return apiFetch<User>("/auth/me");
  },

  deleteMe: async (): Promise<void> => {
    return apiFetch<void>("/auth/me", {
      method: "DELETE",
    });
  },

  changePassword: async (
    payload: ChangePasswordPayload
  ): Promise<{
    status: string;
    message: string;
    access_token?: string;
    token_type?: string;
    refresh_token?: string | null;
  }> => {
    return apiFetch<{
      status: string;
      message: string;
      access_token?: string;
      token_type?: string;
      refresh_token?: string | null;
    }>(
      "/auth/change-password",
      {
        method: "POST",
        body: JSON.stringify(payload),
      }
    );
  },

  logout: async (allSessions = false): Promise<{ status: string; message: string }> => {
    return apiFetch<{ status: string; message: string }>("/auth/logout", {
      method: "POST",
      body: JSON.stringify({ all_sessions: allSessions }),
    });
  },

  requestPasswordReset: async (
    email: string
  ): Promise<{ detail: string; reset_token?: string | null }> => {
    return apiFetch<{ detail: string; reset_token?: string | null }>(
      "/auth/password-reset/request",
      {
        method: "POST",
        body: JSON.stringify({ email }),
      }
    );
  },

  confirmPasswordReset: async (
    token: string,
    newPassword: string
  ): Promise<{ status: string; message: string }> => {
    return apiFetch<{ status: string; message: string }>(
      "/auth/password-reset/confirm",
      {
        method: "POST",
        body: JSON.stringify({ token, new_password: newPassword }),
      }
    );
  },
};

export const domainApi = {
  list: async (): Promise<Domain[]> => {
    return apiFetch<Domain[]>("/domains");
  },

  listRegistryAll: async (): Promise<Domain[]> => {
    return apiFetch<Domain[]>("/domains/registry/all");
  },

  get: async (id: number): Promise<Domain> => {
    return apiFetch<Domain>(`/domains/${id}`);
  },
};

export const adminApi = {
  getPilotCohortOverview: async (
    domainId?: number,
    collegeId?: number | null,
  ): Promise<CohortOverviewResponse> => {
    const params = new URLSearchParams();
    if (domainId) params.append("domain_id", domainId.toString());
    if (collegeId) params.append("college_id", collegeId.toString());
    const qs = params.toString() ? `?${params.toString()}` : "";
    return apiFetch<CohortOverviewResponse>(`/admin/pilot/cohort-overview${qs}`);
  },

  listColleges: async (): Promise<College[]> => {
    return apiFetch<College[]>("/admin/colleges");
  },

  listCollegesPaginated: async (params?: {
    page?: number;
    page_size?: number;
    search?: string;
    status?: string;
  }): Promise<{ items: College[]; total: number; page: number; page_size: number }> => {
    const query = new URLSearchParams();
    query.set("page", (params?.page || 1).toString());
    query.set("page_size", (params?.page_size || 20).toString());
    if (params?.search) query.set("search", params.search);
    if (params?.status) query.set("status", params.status);
    return apiFetch<{ items: College[]; total: number; page: number; page_size: number }>(
      `/admin/colleges?${query.toString()}`
    );
  },

  createCollege: async (payload: CollegeCreatePayload): Promise<College> => {
    return apiFetch<College>("/admin/colleges", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  editCollege: async (
    collegeId: number,
    payload: { name?: string; city?: string }
  ): Promise<College> => {
    return apiFetch<College>(`/admin/colleges/${collegeId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  toggleCollegeStatus: async (
    collegeId: number,
    status: "active" | "inactive"
  ): Promise<College> => {
    return apiFetch<College>(`/admin/colleges/${collegeId}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
  },

  regenerateCollegeCode: async (
    collegeId: number
  ): Promise<{ college_id: number; college_code: string; message: string }> => {
    return apiFetch<{ college_id: number; college_code: string; message: string }>(
      `/admin/colleges/${collegeId}/regenerate-code`,
      { method: "POST" }
    );
  },

  createCollegeAdmin: async (
    collegeId: number,
    payload: CollegeAdminCreatePayload
  ): Promise<CollegeAdmin> => {
    return apiFetch<CollegeAdmin>(`/admin/colleges/${collegeId}/admins`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  listCollegeAdmins: async (collegeId: number): Promise<CollegeAdmin[]> => {
    return apiFetch<CollegeAdmin[]>(`/admin/colleges/${collegeId}/admins`);
  },

  getCollegeProgramSettings: async (
    collegeId: number
  ): Promise<CollegeProgramSetting[]> => {
    return apiFetch<CollegeProgramSetting[]>(`/admin/colleges/${collegeId}/programs`);
  },

  updateCollegeProgramSettings: async (
    collegeId: number,
    programCode: string,
    payload: CollegeProgramSettingUpdatePayload
  ): Promise<CollegeProgramSetting> => {
    return apiFetch<CollegeProgramSetting>(`/admin/colleges/${collegeId}/programs/${programCode}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  listAllAdmins: async (params?: {
    page?: number;
    page_size?: number;
    college_id?: number;
    search?: string;
  }): Promise<{ items: any[]; total: number; page: number; page_size: number }> => {
    const query = new URLSearchParams();
    query.set("page", (params?.page || 1).toString());
    query.set("page_size", (params?.page_size || 20).toString());
    if (params?.college_id) query.set("college_id", params.college_id.toString());
    if (params?.search) query.set("search", params.search);
    return apiFetch<{ items: any[]; total: number; page: number; page_size: number }>(
      `/admin/colleges/admins?${query.toString()}`
    );
  },

  resetAdminPassword: async (
    adminId: number
  ): Promise<{ admin_id: number; email: string; temporary_password: string; message: string }> => {
    return apiFetch<{ admin_id: number; email: string; temporary_password: string; message: string }>(
      `/admin/colleges/admins/${adminId}/reset-password`,
      { method: "POST" }
    );
  },

  toggleAdminStatus: async (
    adminId: number,
    isActive: boolean
  ): Promise<any> => {
    return apiFetch<any>(`/admin/colleges/admins/${adminId}/status`, {
      method: "PATCH",
      body: JSON.stringify({ is_active: isActive }),
    });
  },

  getAuditLogs: async (params?: {
    page?: number;
    page_size?: number;
    action?: string;
    college_id?: number;
    search?: string;
  }): Promise<{ items: any[]; total: number; page: number; page_size: number }> => {
    const query = new URLSearchParams();
    query.set("page", (params?.page || 1).toString());
    query.set("page_size", (params?.page_size || 25).toString());
    if (params?.action) query.set("action", params.action);
    if (params?.college_id) query.set("college_id", params.college_id.toString());
    if (params?.search) query.set("search", params.search);
    return apiFetch<{ items: any[]; total: number; page: number; page_size: number }>(
      `/admin/audit-logs?${query.toString()}`
    );
  },

  getStudentDetail: async (studentId: number): Promise<StudentEnrichedDetailResponse> => {
    return apiFetch<StudentEnrichedDetailResponse>(`/college-admin/students/${studentId}`);
  },

  getMyCollege: async (): Promise<CollegeDashboardResponse> => {
    return apiFetch<CollegeDashboardResponse>("/college-admin/my-college");
  },

  getCollegeAnalytics: async (): Promise<CollegeAnalyticsResponse> => {
    return apiFetch<CollegeAnalyticsResponse>("/college-admin/analytics");
  },

  getCollegeWeakConcepts: async (): Promise<CollegeWeakConceptsResponse> => {
    return apiFetch<CollegeWeakConceptsResponse>("/college-admin/analytics/weak-concepts");
  },

  downloadCollegeStudentsCsv: async (): Promise<void> => {
    const csvData = await apiFetch<string>("/college-admin/export/students.csv", {
      headers: { Accept: "text/csv" },
    });
    const blob = new Blob([csvData], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", "college_students_roster.csv");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  },

  getHeadAdminOverview: async (): Promise<HeadAdminOverviewResponse> => {
    return apiFetch<HeadAdminOverviewResponse>("/admin/dashboard/overview");
  },

  getHeadAdminHealth: async (): Promise<HeadAdminHealthResponse> => {
    return apiFetch<HeadAdminHealthResponse>("/admin/dashboard/health");
  },

  inspectCollegeDashboard: async (collegeId: number): Promise<CollegeAnalyticsResponse> => {
    return apiFetch<CollegeAnalyticsResponse>(`/admin/colleges/${collegeId}/dashboard-view`);
  },

  downloadAllCollegesCsv: async (): Promise<void> => {
    const csvData = await apiFetch<string>("/admin/export/all-colleges.csv", {
      headers: { Accept: "text/csv" },
    });
    const blob = new Blob([csvData], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", "all_colleges_students_roster.csv");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  },
};

export const profileApi = {
  getProfile: async (): Promise<Profile | null> => {
    try {
      // Probe onboarding-status first (always 200) so users without a profile
      // don't trigger a noisy GET /profile 404 in the browser console.
      const status = await apiFetch<{
        onboarding_completed: boolean;
        domain_id: number | null;
        target_role: string | null;
      }>("/profile/onboarding-status");
      if (!status.onboarding_completed && status.domain_id == null && !status.target_role) {
        return null;
      }
      return await apiFetch<Profile>("/profile");
    } catch (err: any) {
      if (err.status === 404) {
        return null;
      }
      throw err;
    }
  },

  upsertProfile: async (payload: ProfilePayload): Promise<Profile> => {
    return apiFetch<Profile>("/profile", {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  getOnboardingStatus: async (): Promise<{
    onboarding_completed: boolean;
    domain_id: number | null;
    target_role: string | null;
    duration_months: number | null;
    current_semester?: number | null;
    degree_duration_years?: number | null;
    hours_per_week?: number | null;
    usable_weeks_per_semester?: number;
    remaining_semesters?: number | null;
    starting_knowledge?: string | null;
  }> => {
    return apiFetch<{
      onboarding_completed: boolean;
      domain_id: number | null;
      target_role: string | null;
      duration_months: number | null;
      current_semester?: number | null;
      degree_duration_years?: number | null;
      hours_per_week?: number | null;
      usable_weeks_per_semester?: number;
      remaining_semesters?: number | null;
      starting_knowledge?: string | null;
    }>("/profile/onboarding-status");
  },

  changeDomain: async (domainId: number): Promise<Profile> => {
    return apiFetch<Profile>("/profile/change-domain", {
      method: "POST",
      body: JSON.stringify({ domain_id: domainId }),
    });
  },
};

export const planApi = {
  generatePlan: async (): Promise<PlanResponse> => {
    return apiFetch<PlanResponse>("/plans/generate", {
      method: "POST",
    });
  },

  listPlans: async (): Promise<PlanSummaryResponse[]> => {
    return apiFetch<PlanSummaryResponse[]>("/plans");
  },

  getPlan: async (planId: number): Promise<PlanResponse> => {
    return apiFetch<PlanResponse>(`/plans/${planId}`);
  },

  getQuota: async (): Promise<PlanQuotaResponse> => {
    return apiFetch<PlanQuotaResponse>("/plans/quota");
  },

  toggleStep: async (stepId: number): Promise<PlanStepResponse> => {
    return apiFetch<PlanStepResponse>(`/plan-steps/${stepId}`, {
      method: "PATCH",
    });
  },
};

export const hintApi = {
  requestHint: async (
    stepId: number,
    payload: HintRequestPayload
  ): Promise<HintResponse> => {
    return apiFetch<HintResponse>(`/plan-steps/${stepId}/hint`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getStepHints: async (stepId: number): Promise<PracticeAttemptItem[]> => {
    return apiFetch<PracticeAttemptItem[]>(`/plan-steps/${stepId}/hints`);
  },
};

export const diagnosticApi = {
  start: async (): Promise<DiagnosticStartResponse> => {
    return apiFetch<DiagnosticStartResponse>("/diagnostic/start", {
      method: "POST",
    });
  },

  startAsBeginner: async (domainId?: number | null): Promise<BeginnerStartResponse> => {
    return apiFetch<BeginnerStartResponse>("/diagnostic/start-as-beginner", {
      method: "POST",
      body: JSON.stringify({ domain_id: domainId ?? null }),
    });
  },

  startBeginnerCheck: async (domainId?: number | null): Promise<BeginnerAdaptiveStartResponse> => {
    return apiFetch<BeginnerAdaptiveStartResponse>("/diagnostic/start-beginner-check", {
      method: "POST",
      body: JSON.stringify({ domain_id: domainId ?? null }),
    });
  },

  submitAdaptiveAnswer: async (payload: {
    test_id: number;
    question_id: number;
    selected_answer?: string | null;
    is_skipped?: boolean;
    time_spent_seconds?: number;
  }): Promise<AnswerSubmitResponse> => {
    return apiFetch<AnswerSubmitResponse>("/diagnostic/adaptive-answer", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getCurrent: async (): Promise<CurrentTestSessionResponse> => {
    return apiFetch<CurrentTestSessionResponse>("/diagnostic/current");
  },

  submitAnswer: async (
    testId: number,
    payload: AnswerSubmitRequest
  ): Promise<AnswerSubmitResponse> => {
    return apiFetch<AnswerSubmitResponse>(`/diagnostic/${testId}/answer`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  recordTabSwitch: async (
    testId: number,
    count: number = 1
  ): Promise<{ tab_switch_count: number }> => {
    return apiFetch<{ tab_switch_count: number }>(`/diagnostic/${testId}/tab-switch`, {
      method: "POST",
      body: JSON.stringify({ count }),
    });
  },

  getResult: async (testId: number): Promise<DiagnosticResult> => {
    return apiFetch<DiagnosticResult>(`/diagnostic/${testId}/result`);
  },
};

export const testSetAdminApi = {
  listSets: async (domainId?: number): Promise<TestSetAdmin[]> => {
    const url = domainId ? `/admin/test-sets?domain_id=${domainId}` : "/admin/test-sets";
    return apiFetch<TestSetAdmin[]>(url);
  },

  getSet: async (testSetId: number): Promise<TestSetDetailAdmin> => {
    return apiFetch<TestSetDetailAdmin>(`/admin/test-sets/${testSetId}`);
  },

  activateSet: async (testSetId: number): Promise<TestSetAdmin> => {
    return apiFetch<TestSetAdmin>(`/admin/test-sets/${testSetId}/activate`, {
      method: "POST",
    });
  },

  approveQuestion: async (
    questionId: number,
    reviewerNote?: string
  ): Promise<{ id: number; status: string; reviewer_note: string }> => {
    return apiFetch<{ id: number; status: string; reviewer_note: string }>(
      `/admin/questions/${questionId}/approve`,
      {
        method: "POST",
        body: JSON.stringify({ reviewer_note: reviewerNote || "Approved by SME reviewer" }),
      }
    );
  },

  rejectQuestion: async (
    questionId: number,
    reviewerNote?: string
  ): Promise<{ id: number; status: string; reviewer_note: string }> => {
    return apiFetch<{ id: number; status: string; reviewer_note: string }>(
      `/admin/questions/${questionId}/reject`,
      {
        method: "POST",
        body: JSON.stringify({ reviewer_note: reviewerNote || "Needs SME revision" }),
      }
    );
  },
};

export const checkpointApi = {
  getExam: async (
    planId: number,
    checkpointIndex: number,
    sessionCode?: string
  ): Promise<CheckpointExamResponse> => {
    const qs = sessionCode ? `?session_code=${encodeURIComponent(sessionCode)}` : "";
    return apiFetch<CheckpointExamResponse>(
      `/plans/${planId}/checkpoints/${checkpointIndex}/exam${qs}`
    );
  },

  submitExam: async (
    planId: number,
    checkpointIndex: number,
    answers: Record<string, string>,
    sessionCode?: string
  ): Promise<CheckpointResultResponse> => {
    return apiFetch<CheckpointResultResponse>(
      `/plans/${planId}/checkpoints/${checkpointIndex}/submit`,
      {
        method: "POST",
        body: JSON.stringify({ answers, session_code: sessionCode }),
      }
    );
  },

  getSummary: async (planId: number): Promise<CheckpointSummaryResponse> => {
    return apiFetch<CheckpointSummaryResponse>(
      `/plans/${planId}/checkpoints/summary`
    );
  },

  getStatus: async (
    planId: number,
    checkpointIndex: number
  ): Promise<CheckpointLockStatusResponse> => {
    return apiFetch<CheckpointLockStatusResponse>(
      `/plans/${planId}/checkpoints/${checkpointIndex}/status`
    );
  },
};

export const activityApi = {
  submitTask: async (
    stepId: number,
    payload: TaskSubmissionPayload
  ): Promise<TaskSubmissionResponse> => {
    return apiFetch<TaskSubmissionResponse>(`/plan-steps/${stepId}/submit-task`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getStreak: async (): Promise<StreakResponse> => {
    return apiFetch<StreakResponse>("/activities/streak");
  },
};

export const portfolioApi = {
  getPortfolio: async (planId: number): Promise<PortfolioResponse> => {
    return apiFetch<PortfolioResponse>(`/plans/${planId}/portfolio`);
  },

  getMyPortfolio: async (): Promise<any> => {
    return apiFetch<any>("/portfolio/me");
  },

  issueCredential: async (projectId: number): Promise<any> => {
    return apiFetch<any>(`/portfolio/credentials/issue/${projectId}`, {
      method: "POST",
    });
  },

  verifyCredential: async (credentialId: string): Promise<any> => {
    return apiFetch<any>(`/portfolio/verify/${credentialId}`);
  },
};

export const communityApi = {
  listProblems: async (params?: {
    domain?: string;
    status?: string;
    college_id?: number;
  }): Promise<CommunityProblemItem[]> => {
    const query = new URLSearchParams();
    if (params?.domain) query.set("domain", params.domain);
    if (params?.status) query.set("status", params.status);
    if (params?.college_id) query.set("college_id", params.college_id.toString());
    const qs = query.toString();
    return apiFetch<CommunityProblemItem[]>(`/community/problems${qs ? `?${qs}` : ""}`);
  },

  createProblem: async (payload: CommunityProblemPayload): Promise<CommunityProblemItem> => {
    return apiFetch<CommunityProblemItem>("/community/problems", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getProblem: async (problemId: number): Promise<CommunityProblemDetailItem> => {
    return apiFetch<CommunityProblemDetailItem>(`/community/problems/${problemId}`);
  },

  createSolution: async (
    problemId: number,
    payload: ProblemSolutionPayload
  ): Promise<ProblemSolutionItem> => {
    return apiFetch<ProblemSolutionItem>(`/community/problems/${problemId}/solutions`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  acceptSolution: async (solutionId: number): Promise<ProblemSolutionItem> => {
    return apiFetch<ProblemSolutionItem>(`/community/solutions/${solutionId}/accept`, {
      method: "POST",
    });
  },
};

export const notificationApi = {
  getNotifications: async (unreadOnly: boolean = false): Promise<NotificationListResponse> => {
    return apiFetch<NotificationListResponse>(`/notifications${unreadOnly ? "?unread_only=true" : ""}`);
  },

  markRead: async (notificationId: number): Promise<{ status: string; id: number; is_read: boolean }> => {
    return apiFetch<{ status: string; id: number; is_read: boolean }>(`/notifications/${notificationId}/read`, {
      method: "PATCH",
    });
  },

  markAllRead: async (): Promise<{ status: string; marked_read_count: number }> => {
    return apiFetch<{ status: string; marked_read_count: number }>("/notifications/read-all", {
      method: "POST",
    });
  },
};

export const cohortApi = {
  getCollegeCohortGroupings: async (): Promise<CohortGroupingsResponse> => {
    return apiFetch<CohortGroupingsResponse>("/college-admin/cohorts");
  },

  requestProgramStart: async (payload: {
    domain_id: number;
    duration_months: number;
    proposed_start_date: string;
    note?: string;
  }): Promise<CohortRequestItem> => {
    return apiFetch<CohortRequestItem>("/college-admin/cohorts/request", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getMyCohortRequests: async (): Promise<CohortRequestItem[]> => {
    return apiFetch<CohortRequestItem[]>("/college-admin/cohorts/requests");
  },

  rescheduleCheckpoint: async (
    checkpointId: number,
    payload: { new_scheduled_date: string; reason: string }
  ): Promise<CohortCheckpointItem> => {
    return apiFetch<CohortCheckpointItem>(`/college-admin/cohorts/checkpoints/${checkpointId}/reschedule`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  setCheckpointMode: async (
    checkpointId: number,
    mode: "open_window" | "supervised"
  ): Promise<CohortCheckpointItem> => {
    return apiFetch<CohortCheckpointItem>(`/college-admin/cohorts/checkpoints/${checkpointId}/mode`, {
      method: "PATCH",
      body: JSON.stringify({ mode }),
    });
  },

  openCheckpointEarly: async (checkpointId: number): Promise<CohortCheckpointItem> => {
    return apiFetch<CohortCheckpointItem>(`/college-admin/cohorts/checkpoints/${checkpointId}/open-early`, {
      method: "POST",
    });
  },

  listAllApprovalRequests: async (statusFilter?: string): Promise<CohortRequestItem[]> => {
    const qs = statusFilter ? `?status=${encodeURIComponent(statusFilter)}` : "";
    return apiFetch<CohortRequestItem[]>(`/admin/cohorts/requests${qs}`);
  },

  approveRequest: async (
    requestId: number,
    payload: { approved_start_date?: string; note?: string }
  ): Promise<CohortRequestItem> => {
    return apiFetch<CohortRequestItem>(`/admin/cohorts/requests/${requestId}/approve`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  rejectRequest: async (
    requestId: number,
    reasonNote: string
  ): Promise<CohortRequestItem> => {
    return apiFetch<CohortRequestItem>(`/admin/cohorts/requests/${requestId}/reject`, {
      method: "POST",
      body: JSON.stringify({ reason_note: reasonNote }),
    });
  },

  getStudentActiveCheckpoints: async (): Promise<Array<{
    id: number;
    checkpoint_index: number;
    day_number: number;
    status: string;
    mode: string;
    scheduled_date: string;
    opened_at?: string | null;
  }>> => {
    return apiFetch("/student/active-checkpoints");
  },

  verifySessionCode: async (
    checkpointIndex: number,
    sessionCode: string
  ): Promise<{ status: string; valid: boolean; checkpoint_index: number }> => {
    return apiFetch("/cohorts/checkpoints/verify-session-code", {
      method: "POST",
      body: JSON.stringify({ checkpoint_index: checkpointIndex, session_code: sessionCode }),
    });
  },

  requestCheckpointApproval: async (
    checkpointId: number,
    requestNote?: string
  ): Promise<CohortCheckpointItem> => {
    return apiFetch<CohortCheckpointItem>(`/college-admin/cohorts/checkpoints/${checkpointId}/request`, {
      method: "POST",
      body: JSON.stringify({ request_note: requestNote }),
    });
  },

  scheduleCheckpoint: async (
    checkpointId: number,
    payload: { scheduled_date: string; mode?: string; window_duration_hours?: number }
  ): Promise<CohortCheckpointItem> => {
    return apiFetch<CohortCheckpointItem>(`/college-admin/cohorts/checkpoints/${checkpointId}/schedule`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  listPendingCheckpointApprovals: async (): Promise<PendingCheckpointApprovalItem[]> => {
    return apiFetch<PendingCheckpointApprovalItem[]>("/admin/approvals/checkpoints");
  },

  approveCheckpoint: async (
    checkpointId: number,
    approvalNote?: string
  ): Promise<CohortCheckpointItem> => {
    return apiFetch<CohortCheckpointItem>(`/admin/approvals/checkpoints/${checkpointId}/approve`, {
      method: "POST",
      body: JSON.stringify({ approval_note: approvalNote }),
    });
  },

  rejectCheckpoint: async (
    checkpointId: number,
    rejectionNote: string
  ): Promise<CohortCheckpointItem> => {
    return apiFetch<CohortCheckpointItem>(`/admin/approvals/checkpoints/${checkpointId}/reject`, {
      method: "POST",
      body: JSON.stringify({ rejection_note: rejectionNote }),
    });
  },
};

export const curriculumApi = {
  getStudentPath: async (): Promise<any> => {
    return apiFetch<any>("/curriculum/path");
  },

  getWeeks: async (domainId?: number): Promise<any[]> => {
    const url = domainId ? `/curriculum/weeks?domain_id=${domainId}` : "/curriculum/weeks";
    return apiFetch<any[]>(url);
  },

  getDay: async (weekNumber: number, dayNumber: number, domainId?: number): Promise<any> => {
    const url = domainId
      ? `/curriculum/days/${weekNumber}/${dayNumber}?domain_id=${domainId}`
      : `/curriculum/days/${weekNumber}/${dayNumber}`;
    return apiFetch<any>(url);
  },

  getTodayDrill: async (): Promise<any> => {
    return apiFetch<any>("/curriculum/today");
  },

  completeConcept: async (conceptId: string): Promise<{ concept_id: string; status: string }> => {
    return apiFetch<{ concept_id: string; status: string }>(`/curriculum/concepts/${conceptId}/complete`, {
      method: "POST",
    });
  },

  gradeQuickCheck: async (
    questionId: number,
    selectedOptionIndex: number
  ): Promise<any> => {
    return apiFetch<any>(`/curriculum/quick-checks/${questionId}/answer`, {
      method: "POST",
      body: JSON.stringify({ question_id: questionId, selected_option_index: selectedOptionIndex }),
    });
  },

  unlockHint: async (
    taskId: number,
    hintLevel: number,
    attemptText?: string
  ): Promise<any> => {
    return apiFetch<any>(`/curriculum/tasks/${taskId}/hints/${hintLevel}`, {
      method: "POST",
      body: JSON.stringify({ target_hint_level: hintLevel, attempt_text: attemptText }),
    });
  },

  submitTaskAttempt: async (
    taskId: number,
    attemptText: string
  ): Promise<any> => {
    return apiFetch<any>(`/curriculum/tasks/${taskId}/attempt`, {
      method: "POST",
      body: JSON.stringify({ attempt_text: attemptText }),
    });
  },

  runCode: async (
    taskId: number,
    code: string,
    language: string = "python",
    stdinInput?: string
  ): Promise<any> => {
    return apiFetch<any>(`/curriculum/tasks/${taskId}/run`, {
      method: "POST",
      body: JSON.stringify({ code, language, stdin_input: stdinInput }),
    });
  },

  gradeTask: async (
    taskId: number,
    code: string,
    language: string = "python"
  ): Promise<any> => {
    return apiFetch<any>(`/curriculum/tasks/${taskId}/grade`, {
      method: "POST",
      body: JSON.stringify({ code, language }),
    });
  },

  submitReflection: async (
    dayId: number,
    whatLearned: string,
    whatConfused: string
  ): Promise<any> => {
    return apiFetch<any>(`/curriculum/days/${dayId}/reflection`, {
      method: "POST",
      body: JSON.stringify({ what_learned: whatLearned, what_confused: whatConfused }),
    });
  },

  submitPilotFeedback: async (
    dayId: number,
    payload: StudentPilotFeedbackPayload
  ): Promise<StudentPilotFeedbackItem> => {
    return apiFetch<StudentPilotFeedbackItem>(`/curriculum/days/${dayId}/pilot-feedback`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getPilotFeedback: async (dayId: number): Promise<StudentPilotFeedbackItem | null> => {
    try {
      return await apiFetch<StudentPilotFeedbackItem>(`/curriculum/days/${dayId}/pilot-feedback`);
    } catch (err: any) {
      if (err.status === 404 || err.message?.includes("404")) {
        return null;
      }
      throw err;
    }
  },

  triggerSemesterRollover: async (): Promise<SemesterRolloverResult> => {
    return apiFetch<SemesterRolloverResult>("/curriculum/path/rollover", {
      method: "POST",
    });
  },

  getPedagogy: async (
    conceptId: string,
    tier?: string
  ): Promise<any> => {
    const url = tier
      ? `/curriculum/understanding/pedagogy/${encodeURIComponent(conceptId)}?tier=${tier}`
      : `/curriculum/understanding/pedagogy/${encodeURIComponent(conceptId)}`;
    return apiFetch<any>(url);
  },

  getUnderstandingRecord: async (conceptId: string): Promise<any> => {
    return apiFetch<any>(`/curriculum/understanding/record/${encodeURIComponent(conceptId)}`);
  },

  submitUnderstandingEvidence: async (payload: {
    concept_id: string;
    attempt_type: "transfer" | "debug" | "prediction" | "retention";
    score: number;
    passed: boolean;
    submission_payload?: Record<string, any>;
    feedback_details?: Record<string, any>;
  }): Promise<any> => {
    return apiFetch<any>("/curriculum/understanding/evidence", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  submitUnderstandingFeedback: async (payload: {
    concept_id: string;
    clarity_rating: number;
    feedback_choice?: string;
    preferred_tier?: string;
    comment?: string;
  }): Promise<any> => {
    return apiFetch<any>("/curriculum/understanding/feedback", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  checkMisconceptions: async (payload: {
    concept_id: string;
    code_snippet: string;
    language?: string;
  }): Promise<any> => {
    return apiFetch<any>("/curriculum/understanding/misconceptions/check", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getSpacedReviewsDue: async (): Promise<any[]> => {
    return apiFetch<any[]>("/curriculum/understanding/review/due");
  },

  getSpacedReviewChallenge: async (reviewId: number): Promise<{
    review_id: number;
    concept_id: string;
    can_take: boolean;
    challenge_token?: string | null;
    expires_at?: string | null;
    reason?: string | null;
    message?: string | null;
    questions: Array<{
      id: number;
      question: string;
      options: string[];
      order_index: number;
    }>;
  }> => {
    return apiFetch<any>(`/curriculum/understanding/review/${reviewId}/challenge`);
  },

  submitSpacedReview: async (
    reviewId: number,
    payload:
      | {
          challenge_token?: string;
          answers?: Array<{ question_id: number; selected_option_index: number }>;
          confidence_rating?: number;
          score?: number;
          submission_payload?: Record<string, any>;
          feedback_notes?: string;
        }
      | number,
    submissionPayload?: Record<string, any>,
    feedbackNotes?: string
  ): Promise<any> => {
    const body =
      typeof payload === "number"
        ? {
            score: payload,
            submission_payload: submissionPayload,
            feedback_notes: feedbackNotes,
          }
        : payload;

    return apiFetch<any>(`/curriculum/understanding/review/${reviewId}/submit`, {
      method: "POST",
      body: JSON.stringify(body),
    });
  },
};

export interface DomainSyllabusSummary {
  id: number;
  name: string;
  description: string;
  skills?: string[];
  total_weeks: number;
  total_days: number;
  total_concepts: number;
  total_tasks: number;
  total_questions: number;
  enrolled_students: number;
  version_tag?: string | null;
  progress?: DomainProgress | null;
}

export const syllabusAdminApi = {
  listDomains: async (): Promise<DomainSyllabusSummary[]> => {
    return apiFetch<DomainSyllabusSummary[]>("/admin/syllabus/domains");
  },

  createDomain: async (payload: {
    name: string;
    description: string;
    skills?: string[];
  }): Promise<DomainSyllabusSummary> => {
    return apiFetch<DomainSyllabusSummary>("/admin/syllabus/domains", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  updateDomain: async (
    domainId: number,
    payload: { name?: string; description?: string }
  ): Promise<DomainSyllabusSummary> => {
    return apiFetch<DomainSyllabusSummary>(`/admin/syllabus/domains/${domainId}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  deleteDomain: async (
    domainId: number,
    force: boolean = false
  ): Promise<{ ok: boolean; message: string }> => {
    return apiFetch<{ ok: boolean; message: string }>(
      `/admin/syllabus/domains/${domainId}?force=${force}`,
      {
        method: "DELETE",
      }
    );
  },

  getWeeksTree: async (domainId: number): Promise<any[]> => {
    return apiFetch<any[]>(`/admin/syllabus/domains/${domainId}/weeks`);
  },

  createWeek: async (
    domainId: number,
    payload: { week_number?: number; title: string; goal: string; status?: string }
  ): Promise<any> => {
    return apiFetch<any>(`/admin/syllabus/domains/${domainId}/weeks`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  updateWeek: async (weekId: number, payload: { title: string; goal: string }): Promise<any> => {
    return apiFetch<any>(`/admin/syllabus/weeks/${weekId}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  toggleWeekStatus: async (weekId: number, status: string): Promise<any> => {
    return apiFetch<any>(`/admin/syllabus/weeks/${weekId}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
  },

  deleteWeek: async (weekId: number): Promise<{ ok: boolean; message: string }> => {
    return apiFetch<{ ok: boolean; message: string }>(`/admin/syllabus/weeks/${weekId}`, {
      method: "DELETE",
    });
  },

  createDay: async (
    weekId: number,
    payload: { day_number?: number; title: string; goal: string; estimated_minutes?: number }
  ): Promise<any> => {
    return apiFetch<any>(`/admin/syllabus/weeks/${weekId}/days`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  updateDay: async (
    dayId: number,
    payload: { title: string; goal: string; estimated_minutes?: number }
  ): Promise<any> => {
    return apiFetch<any>(`/admin/syllabus/days/${dayId}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  deleteDay: async (dayId: number): Promise<{ ok: boolean; message: string }> => {
    return apiFetch<{ ok: boolean; message: string }>(`/admin/syllabus/days/${dayId}`, {
      method: "DELETE",
    });
  },

  createConcept: async (
    dayId: number,
    payload: {
      id?: string;
      title: string;
      estimated_minutes?: number;
      difficulty?: string;
      is_core?: boolean;
      content_blocks?: any[];
    }
  ): Promise<any> => {
    return apiFetch<any>(`/admin/syllabus/days/${dayId}/concepts`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  updateConcept: async (
    conceptId: string,
    payload: {
      title: string;
      estimated_minutes?: number;
      difficulty?: string;
      is_core?: boolean;
      content_blocks?: any[];
    }
  ): Promise<any> => {
    return apiFetch<any>(`/admin/syllabus/concepts/${conceptId}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  deleteConcept: async (conceptId: string): Promise<{ ok: boolean; message: string }> => {
    return apiFetch<{ ok: boolean; message: string }>(`/admin/syllabus/concepts/${conceptId}`, {
      method: "DELETE",
    });
  },

  createTask: async (
    dayId: number,
    payload: {
      title: string;
      statement: string;
      task_type?: string;
      starter_code?: string;
      expected_output?: string;
      verification_criteria?: string;
      reference_solution?: string;
    }
  ): Promise<any> => {
    return apiFetch<any>(`/admin/syllabus/days/${dayId}/tasks`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  updateTask: async (
    taskId: number,
    payload: {
      title: string;
      statement: string;
      task_type?: string;
      starter_code?: string;
      expected_output?: string;
      verification_criteria?: string;
    }
  ): Promise<any> => {
    return apiFetch<any>(`/admin/syllabus/tasks/${taskId}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  deleteTask: async (taskId: number): Promise<{ ok: boolean; message: string }> => {
    return apiFetch<{ ok: boolean; message: string }>(`/admin/syllabus/tasks/${taskId}`, {
      method: "DELETE",
    });
  },

  previewBlueprintText: async (
    domainId: number,
    csvText: string
  ): Promise<BlueprintPreviewResult> => {
    return apiFetch<BlueprintPreviewResult>(`/admin/syllabus/domains/${domainId}/blueprint/preview`, {
      method: "POST",
      body: JSON.stringify({ csv_text: csvText }),
    });
  },

  previewBlueprintFile: async (
    domainId: number,
    file: File
  ): Promise<BlueprintPreviewResult> => {
    // SECURITY REMEDIATION (M-SEC-14): reject oversized/non-CSV files before
    // reading them into browser memory.
    if (!/\.csv$/i.test(file.name)) {
      throw new Error("Blueprint file must be a .csv file.");
    }
    if (file.size > 2 * 1024 * 1024) {
      throw new Error("Blueprint file exceeds the 2 MB limit.");
    }
    const text = await file.text();
    return syllabusAdminApi.previewBlueprintText(domainId, text);
  },

  importBlueprint: async (
    domainId: number,
    payload: { rows?: any[]; csv_text?: string }
  ): Promise<BlueprintImportResult> => {
    return apiFetch<BlueprintImportResult>(`/admin/syllabus/domains/${domainId}/blueprint/import`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  cloneDomain: async (
    sourceDomainId: number,
    payload: { new_name: string; new_description?: string; skills?: string[] }
  ): Promise<DomainSyllabusSummary> => {
    return apiFetch<DomainSyllabusSummary>(`/admin/syllabus/domains/${sourceDomainId}/clone`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  linkSharedConcept: async (
    conceptId: string,
    sourceConceptId: string
  ): Promise<{ id: string; title: string; shared_from_concept_id: string; shared_from_title?: string | null; status: string; message: string }> => {
    return apiFetch<{ id: string; title: string; shared_from_concept_id: string; shared_from_title?: string | null; status: string; message: string }>(
      `/admin/syllabus/concepts/${conceptId}/link-shared`,
      {
        method: "POST",
        body: JSON.stringify({ source_concept_id: sourceConceptId }),
      }
    );
  },

  unlinkSharedConcept: async (
    conceptId: string
  ): Promise<{ id: string; title: string; shared_from_concept_id: null; status: string; message: string }> => {
    return apiFetch<{ id: string; title: string; shared_from_concept_id: null; status: string; message: string }>(
      `/admin/syllabus/concepts/${conceptId}/link-shared`,
      {
        method: "DELETE",
      }
    );
  },

  getDomainProgress: async (domainId: number): Promise<DomainProgress> => {
    return apiFetch<DomainProgress>(`/admin/syllabus/domains/${domainId}/progress`);
  },

  estimateBatchGeneration: async (
    domainId: number,
    payload: { scope?: string; week_id?: number | null; concept_ids?: string[] }
  ): Promise<BatchGenerationEstimate> => {
    return apiFetch<BatchGenerationEstimate>(`/admin/syllabus/domains/${domainId}/generate/estimate`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  startBatchGeneration: async (
    domainId: number,
    payload: { scope?: string; week_id?: number | null; concept_ids?: string[]; confirmed_multi_week?: boolean }
  ): Promise<BatchJobStatus> => {
    return apiFetch<BatchJobStatus>(`/admin/syllabus/domains/${domainId}/generate/start`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  pauseBatchGeneration: async (domainId: number): Promise<BatchJobStatus> => {
    return apiFetch<BatchJobStatus>(`/admin/syllabus/domains/${domainId}/generate/pause`, {
      method: "POST",
    });
  },

  resumeBatchGeneration: async (domainId: number): Promise<BatchJobStatus> => {
    return apiFetch<BatchJobStatus>(`/admin/syllabus/domains/${domainId}/generate/resume`, {
      method: "POST",
    });
  },

  cancelBatchGeneration: async (domainId: number): Promise<BatchJobStatus> => {
    return apiFetch<BatchJobStatus>(`/admin/syllabus/domains/${domainId}/generate/cancel`, {
      method: "POST",
    });
  },

  getBatchGenerationStatus: async (domainId: number): Promise<BatchJobStatus> => {
    return apiFetch<BatchJobStatus>(`/admin/syllabus/domains/${domainId}/generate/status`);
  },

  getConceptQualityChecks: async (conceptId: string): Promise<ConceptQualityCheckResult> => {
    return apiFetch<ConceptQualityCheckResult>(`/admin/syllabus/concepts/${conceptId}/checks`);
  },

  regenerateConcept: async (conceptId: string): Promise<ConceptQualityCheckResult> => {
    return apiFetch<ConceptQualityCheckResult>(`/admin/syllabus/concepts/${conceptId}/regenerate`, {
      method: "POST",
    });
  },

  approveConcept: async (
    conceptId: string,
    note?: string
  ): Promise<{ id: string; title: string; status: string; reviewer_note?: string; message: string }> => {
    return apiFetch<{ id: string; title: string; status: string; reviewer_note?: string; message: string }>(
      `/admin/syllabus/concepts/${conceptId}/approve`,
      {
        method: "POST",
        body: JSON.stringify({ note }),
      }
    );
  },

  rejectConcept: async (
    conceptId: string,
    note: string
  ): Promise<{ id: string; title: string; status: string; reviewer_note: string; message: string }> => {
    return apiFetch<{ id: string; title: string; status: string; reviewer_note: string; message: string }>(
      `/admin/syllabus/concepts/${conceptId}/reject`,
      {
        method: "POST",
        body: JSON.stringify({ note }),
      }
    );
  },

  updateConceptContent: async (
    conceptId: string,
    payload: ConceptInlineUpdatePayload
  ): Promise<{ concept: any; quality_report: any; message: string }> => {
    return apiFetch<{ concept: any; quality_report: any; message: string }>(
      `/admin/syllabus/concepts/${conceptId}/content`,
      {
        method: "PUT",
        body: JSON.stringify(payload),
      }
    );
  },

  validateWeekPublish: async (weekId: number): Promise<PublishValidationResult> => {
    return apiFetch<PublishValidationResult>(`/admin/syllabus/weeks/${weekId}/publish/validate`);
  },

  publishWeek: async (weekId: number): Promise<PublishResult> => {
    return apiFetch<PublishResult>(`/admin/syllabus/weeks/${weekId}/publish`, {
      method: "POST",
    });
  },

  validateDomainPublish: async (domainId: number): Promise<PublishValidationResult> => {
    return apiFetch<PublishValidationResult>(`/admin/syllabus/domains/${domainId}/publish/validate`);
  },

  publishDomain: async (domainId: number, versionTag?: string): Promise<PublishResult> => {
    return apiFetch<PublishResult>(`/admin/syllabus/domains/${domainId}/publish`, {
      method: "POST",
      body: JSON.stringify({ version_tag: versionTag }),
    });
  },
};

export const milestoneAdminApi = {
  listExams: async (domainId: number): Promise<MilestoneExamSummaryItem[]> => {
    return apiFetch<MilestoneExamSummaryItem[]>(`/admin/milestones?domain_id=${domainId}`);
  },

  getExam: async (examId: number): Promise<MilestoneExamResponse> => {
    return apiFetch<MilestoneExamResponse>(`/admin/milestones/${examId}`);
  },

  seedExam: async (domainId: number, checkpointIndex: number): Promise<MilestoneExamResponse> => {
    return apiFetch<MilestoneExamResponse>(
      `/admin/milestones/seed?domain_id=${domainId}&checkpoint_index=${checkpointIndex}`,
      { method: "POST" }
    );
  },

  upsertExam: async (
    domainId: number,
    checkpointIndex: number,
    payload: MilestoneExamCreateUpdate
  ): Promise<MilestoneExamResponse> => {
    return apiFetch<MilestoneExamResponse>(
      `/admin/milestones?domain_id=${domainId}&checkpoint_index=${checkpointIndex}`,
      {
        method: "POST",
        body: JSON.stringify(payload),
      }
    );
  },

  updateExam: async (
    examId: number,
    payload: MilestoneExamCreateUpdate
  ): Promise<MilestoneExamResponse> => {
    return apiFetch<MilestoneExamResponse>(`/admin/milestones/${examId}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  deleteExam: async (examId: number): Promise<{ ok: boolean; message: string }> => {
    return apiFetch<{ ok: boolean; message: string }>(`/admin/milestones/${examId}`, {
      method: "DELETE",
    });
  },
};

export const ideaBoardApi = {
  listIdeas: async (params?: {
    stage?: string;
    tag?: string;
    search?: string;
    featured_only?: boolean;
    status?: string;
    college_id?: number;
  }): Promise<BoardIdeaItem[]> => {
    const query = new URLSearchParams();
    if (params?.stage && params.stage !== "all") query.set("stage", params.stage);
    if (params?.tag) query.set("tag", params.tag);
    if (params?.search) query.set("search", params.search);
    if (params?.featured_only) query.set("featured_only", "true");
    if (params?.status && params.status !== "all") query.set("status", params.status);
    if (params?.college_id) query.set("college_id", params.college_id.toString());
    const qs = query.toString();
    return apiFetch<BoardIdeaItem[]>(`/ideas${qs ? `?${qs}` : ""}`);
  },

  createIdea: async (payload: BoardIdeaPayload): Promise<BoardIdeaItem> => {
    return apiFetch<BoardIdeaItem>("/ideas", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getIdea: async (ideaId: number): Promise<BoardIdeaDetailItem> => {
    return apiFetch<BoardIdeaDetailItem>(`/ideas/${ideaId}`);
  },

  updateIdea: async (ideaId: number, payload: BoardIdeaUpdatePayload): Promise<BoardIdeaItem> => {
    return apiFetch<BoardIdeaItem>(`/ideas/${ideaId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  toggleReaction: async (ideaId: number, type: BoardReactionType): Promise<BoardReactionSummary> => {
    return apiFetch<BoardReactionSummary>(`/ideas/${ideaId}/react`, {
      method: "POST",
      body: JSON.stringify({ type }),
    });
  },

  createComment: async (ideaId: number, payload: BoardCommentPayload): Promise<BoardCommentItem> => {
    return apiFetch<BoardCommentItem>(`/ideas/${ideaId}/comments`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  createJoinRequest: async (ideaId: number, payload: BoardJoinRequestPayload): Promise<BoardJoinRequestItem> => {
    return apiFetch<BoardJoinRequestItem>(`/ideas/${ideaId}/join-requests`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  reviewJoinRequest: async (
    ideaId: number,
    requestId: number,
    status: "accepted" | "declined"
  ): Promise<BoardJoinRequestItem> => {
    return apiFetch<BoardJoinRequestItem>(`/ideas/${ideaId}/join-requests/${requestId}/review`, {
      method: "POST",
      body: JSON.stringify({ status }),
    });
  },

  getTeamSpace: async (ideaId: number): Promise<BoardTeamSpaceItem> => {
    return apiFetch<BoardTeamSpaceItem>(`/ideas/${ideaId}/team-space`);
  },

  updateTeamSpace: async (ideaId: number, payload: BoardTeamSpacePayload): Promise<BoardTeamSpaceItem> => {
    return apiFetch<BoardTeamSpaceItem>(`/ideas/${ideaId}/team-space`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  createProgressUpdate: async (ideaId: number, payload: BoardProgressUpdatePayload): Promise<BoardUpdateItem> => {
    return apiFetch<BoardUpdateItem>(`/ideas/${ideaId}/updates`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  submitReport: async (ideaId: number, payload: BoardReportPayload): Promise<BoardReportItem> => {
    return apiFetch<BoardReportItem>(`/ideas/${ideaId}/report`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  // College Admin APIs
  getCollegeStats: async (collegeId?: number): Promise<CollegeIdeasStats> => {
    return apiFetch<CollegeIdeasStats>(`/college/ideas/stats${collegeId ? `?college_id=${collegeId}` : ""}`);
  },

  listReports: async (statusFilter?: string): Promise<BoardReportItem[]> => {
    return apiFetch<BoardReportItem[]>(`/college/ideas/reports${statusFilter ? `?status=${statusFilter}` : ""}`);
  },

  reviewReport: async (reportId: number, payload: BoardReportReviewPayload): Promise<BoardReportItem> => {
    return apiFetch<BoardReportItem>(`/college/ideas/reports/${reportId}/review`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  featureIdea: async (ideaId: number, isFeatured: boolean): Promise<BoardIdeaItem> => {
    return apiFetch<BoardIdeaItem>(`/college/ideas/${ideaId}/feature`, {
      method: "POST",
      body: JSON.stringify({ is_featured: isFeatured }),
    });
  },

  moderateIdea: async (ideaId: number, action: "hide" | "open" | "remove"): Promise<BoardIdeaItem> => {
    return apiFetch<BoardIdeaItem>(`/college/ideas/${ideaId}/moderate`, {
      method: "POST",
      body: JSON.stringify({ action }),
    });
  },
};

export const projectApi = {
  getCatalog: async (domainId?: number): Promise<any[]> => {
    const query = domainId ? `?domain_id=${domainId}` : "";
    return apiFetch<any[]>(`/projects/catalog${query}`);
  },

  getTemplate: async (slug: string): Promise<any> => {
    return apiFetch<any>(`/projects/catalog/${slug}`);
  },

  enroll: async (slug: string): Promise<any> => {
    return apiFetch<any>(`/projects/enroll/${slug}`, {
      method: "POST",
    });
  },

  getMyProjects: async (): Promise<any[]> => {
    return apiFetch<any[]>("/projects/my-projects");
  },

  getProject: async (id: number): Promise<any> => {
    return apiFetch<any>(`/projects/${id}`);
  },

  autosaveFile: async (id: number, payload: { path: string; content: string; expected_workspace_version: number }): Promise<any> => {
    return apiFetch<any>(`/projects/${id}/files`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  getFileContent: async (id: number, path: string): Promise<{ path: string; content: string; hash: string }> => {
    return apiFetch<{ path: string; content: string; hash: string }>(`/projects/${id}/files/${path}`);
  },

  testMilestone: async (id: number, index: number): Promise<any> => {
    return apiFetch<any>(`/projects/${id}/milestones/${index}/test`, {
      method: "POST",
    });
  },

  submitMilestone: async (id: number, index: number, attemptId: number): Promise<any> => {
    return apiFetch<any>(`/projects/${id}/milestones/${index}/submit?attempt_id=${attemptId}`, {
      method: "POST",
    });
  },

  submitDefense: async (id: number, answers: Record<string, string>): Promise<any> => {
    return apiFetch<any>(`/projects/${id}/defense`, {
      method: "POST",
      body: JSON.stringify({ answers }),
    });
  },

  reviewProject: async (id: number, payload: { review_type: string; rubric_evaluation: Record<string, number>; comments: string; decision: string }): Promise<any> => {
    return apiFetch<any>(`/projects/${id}/review`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
};

export function isDomainInAuthoring(d?: { status?: string; is_enrollable?: boolean } | null): boolean {
  if (!d) return false;
  return d.status === "AUTHORING_ONLY" || (d.is_enrollable === false && d.status === "AUTHORING_ONLY");
}

export const adaptiveApi = {
  getLearningPath: (domainId: number) =>
    apiFetch<AdaptiveLearningPathResponse>(`/api/adaptive/learning-path?domain_id=${domainId}`),
  getRemediationQueue: () =>
    apiFetch<RemediationQueueResponse>("/api/adaptive/remediation-queue"),
  diagnosePrerequisites: (conceptId: string) =>
    apiFetch<PrerequisiteDiagnosisResponse>(`/api/adaptive/diagnose-prerequisites?concept_id=${conceptId}`, { method: "POST" }),
  evaluateTier: (payload: { user_id: number; concept_id: string; latest_score: number; detected_misconceptions?: string[] }) =>
    apiFetch<TierAdjustmentResponse>("/api/adaptive/evaluate-tier", { method: "POST", body: JSON.stringify(payload) }),
};

export const badgeApi = {
  getCatalog: () =>
    apiFetch<BadgeItem[]>("/api/badges/catalog"),
  getMyBadges: () =>
    apiFetch<UserBadgeItem[]>("/api/badges/my-badges"),
  getMyCompetencyProfile: () =>
    apiFetch<StudentCompetencyProfileResponse>("/api/badges/competency-profile"),
  getStudentCompetencyProfile: (userId: number) =>
    apiFetch<StudentCompetencyProfileResponse>(`/api/badges/competency-profile/${userId}`),
};

export const collegeIntelligenceApi = {
  getHealthSummary: (collegeId: number) =>
    apiFetch<CohortHealthSummaryResponse>(`/api/college-intelligence/${collegeId}/health`),
  getBottlenecks: (collegeId: number) =>
    apiFetch<ConceptBottlenecksResponse>(`/api/college-intelligence/${collegeId}/bottlenecks`),
  getAtRiskStudents: (collegeId: number) =>
    apiFetch<AtRiskStudentsResponse>(`/api/college-intelligence/${collegeId}/at-risk`),
  getPlacementReadiness: (collegeId: number) =>
    apiFetch<PlacementReadinessResponse>(`/api/college-intelligence/${collegeId}/placement-readiness`),
};

export const talentApi = {
  searchCandidates: (params: { domainId?: number; minCui?: number; minProjects?: number; requiresCredentials?: boolean; minReadiness?: number }) => {
    const q = new URLSearchParams();
    if (params.domainId) q.set("domain_id", String(params.domainId));
    if (params.minCui !== undefined) q.set("min_cui", String(params.minCui));
    if (params.minProjects !== undefined) q.set("min_projects", String(params.minProjects));
    if (params.requiresCredentials) q.set("requires_credentials", "true");
    if (params.minReadiness !== undefined) q.set("min_readiness", String(params.minReadiness));
    return apiFetch<CandidateSearchResponse>(`/api/talent/search?${q.toString()}`);
  },
  listJobs: (domainId?: number) =>
    apiFetch<JobPostingItem[]>(domainId ? `/api/talent/jobs?domain_id=${domainId}` : "/api/talent/jobs"),
  getJob: (jobId: number) =>
    apiFetch<JobPostingItem>(`/api/talent/jobs/${jobId}`),
  applyToJob: (jobId: number, coverNote?: string) =>
    apiFetch<JobApplicationItem>(`/api/talent/jobs/${jobId}/apply`, {
      method: "POST",
      body: JSON.stringify({ cover_note: coverNote }),
    }),
};

export const subscriptionApi = {
  getTiers: () =>
    apiFetch<SubscriptionTierItem[]>("/api/subscriptions/tiers"),
  getMyStatus: () =>
    apiFetch<UserSubscriptionStatusResponse>("/api/subscriptions/my-status"),
  claimCollegeSeat: (packageCode: string) =>
    apiFetch<UserSubscriptionStatusResponse>("/api/subscriptions/claim-college-seat", {
      method: "POST",
      body: JSON.stringify({ package_code: packageCode }),
    }),
};

export const recruitmentApi = {
  hrSignup: (payload: any) =>
    apiFetch<any>("/recruitment/hr-signup", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getColleges: () =>
    apiFetch<Array<{ id: number; name: string; city: string; college_code?: string }>>("/recruitment/colleges"),


  getHRRequests: (status?: string) =>
    apiFetch<any[]>(status ? `/recruitment/admin/hr-requests?status=${status}` : "/recruitment/admin/hr-requests"),

  approveHRRequest: (requestId: number, notes?: string) =>
    apiFetch<any>(`/recruitment/admin/hr-requests/${requestId}/approve`, {
      method: "POST",
      body: JSON.stringify({ admin_notes: notes }),
    }),

  rejectHRRequest: (requestId: number, notes?: string) =>
    apiFetch<any>(`/recruitment/admin/hr-requests/${requestId}/reject`, {
      method: "POST",
      body: JSON.stringify({ admin_notes: notes }),
    }),

  getAdminShortlists: (status?: string) =>
    apiFetch<any[]>(status ? `/recruitment/admin/shortlists?status=${status}` : "/recruitment/admin/shortlists"),

  reviewAdminShortlist: (shortlistId: number, action: "approve" | "reject", notes?: string) =>
    apiFetch<any>(`/recruitment/admin/shortlists/${shortlistId}/review`, {
      method: "POST",
      body: JSON.stringify({ action, admin_notes: notes }),
    }),

  adminModifyCandidate: (shortlistId: number, studentId: number, action: "add" | "remove") =>
    apiFetch<{ success: boolean; student_id: number; status: string; action: string }>(
      `/recruitment/admin/shortlists/${shortlistId}/candidates/${studentId}?action=${action}`,
      { method: "POST" }
    ),

  getHRDashboard: () =>
    apiFetch<any>("/recruitment/hr/dashboard"),

  analyzeJD: (payload: { job_title?: string; jd_text: string }) =>
    apiFetch<any>("/recruitment/analyze-jd", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  createRequest: (payload: any) =>
    apiFetch<any>("/recruitment/requests", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getRequests: () =>
    apiFetch<any[]>("/recruitment/requests"),

  getRequestDetail: (requestId: number) =>
    apiFetch<any>(`/recruitment/requests/${requestId}`),

  matchCandidates: (requestId: number, threshold?: number) =>
    apiFetch<any[]>(
      threshold !== undefined
        ? `/recruitment/requests/${requestId}/candidates?threshold=${threshold}`
        : `/recruitment/requests/${requestId}/candidates`
    ),

  submitShortlist: (requestId: number, studentIds: number[], notes?: string) =>
    apiFetch<any>(`/recruitment/requests/${requestId}/shortlist`, {
      method: "POST",
      body: JSON.stringify({ student_ids: studentIds, notes }),
    }),

  getRequestShortlist: (requestId: number) =>
    apiFetch<any | null>(`/recruitment/requests/${requestId}/shortlist`),

  getCandidatePortfolio: (studentId: number, requestId?: number) =>
    apiFetch<any>(
      requestId
        ? `/recruitment/candidates/${studentId}/portfolio?request_id=${requestId}`
        : `/recruitment/candidates/${studentId}/portfolio`
    ),

  createAssessment: (requestId: number, payload: any) =>
    apiFetch<any>(`/recruitment/requests/${requestId}/assessments`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getAssessments: (requestId: number) =>
    apiFetch<any[]>(`/recruitment/requests/${requestId}/assessments`),

  scheduleInterview: (requestId: number, payload: any) =>
    apiFetch<any>(`/recruitment/requests/${requestId}/interviews`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  updateInterview: (interviewId: number, payload: any) =>
    apiFetch<any>(`/recruitment/interviews/${interviewId}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  getInterviews: (requestId: number) =>
    apiFetch<any[]>(`/recruitment/requests/${requestId}/interviews`),

  getStudentDashboard: () =>
    apiFetch<StudentRecruitmentDashboardData>("/recruitment/student/dashboard"),

  getStudentPreparationRoadmap: (requestId: number) =>
    apiFetch<StudentPreparationRoadmapData>(`/recruitment/student/jobs/${requestId}/preparation-roadmap`),

  generateStudentRoadmap: (requestId: number) =>
    apiFetch<StudentPreparationRoadmapData>(`/recruitment/student/jobs/${requestId}/roadmap/generate`, {
      method: "POST",
    }),

  updateStudentChecklist: (requestId: number, checklistState: Record<string, boolean>) =>
    apiFetch<{ success: boolean; checklist_state: Record<string, boolean> }>(`/recruitment/student/jobs/${requestId}/checklist`, {
      method: "PUT",
      body: JSON.stringify({ checklist_state: checklistState }),
    }),

  getStudentTailoredResume: (requestId: number) =>
    apiFetch<StudentTailoredResumeData>(`/recruitment/student/jobs/${requestId}/tailored-resume`),

  generateStudentResume: (requestId: number) =>
    apiFetch<StudentTailoredResumeData>(`/recruitment/student/jobs/${requestId}/resume/generate`, {
      method: "POST",
    }),

  updateStudentResume: (requestId: number, payload: any) =>
    apiFetch<StudentTailoredResumeData>(`/recruitment/student/jobs/${requestId}/resume`, {
      method: "PUT",
      body: JSON.stringify(payload),
    }),

  regenerateResumeSection: (requestId: number, section: string, customInstruction?: string) =>
    apiFetch<StudentTailoredResumeData>(`/recruitment/student/jobs/${requestId}/resume/regenerate-section`, {
      method: "POST",
      body: JSON.stringify({ section, custom_instruction: customInstruction }),
    }),

  addResumeExternalItem: (requestId: number, item: any) =>
    apiFetch<StudentTailoredResumeData>(`/recruitment/student/jobs/${requestId}/resume/external-item`, {
      method: "POST",
      body: JSON.stringify(item),
    }),

  approveStudentResume: (requestId: number) =>
    apiFetch<{ success: boolean; approved: boolean }>(`/recruitment/student/jobs/${requestId}/approve-resume`, {
      method: "POST",
    }),

  getTopicModule: (requestId: number, topicKey: string) =>
    apiFetch<TopicLearningModuleData>(`/recruitment/student/jobs/${requestId}/topics/${encodeURIComponent(topicKey)}`),

  submitPractice: (requestId: number, payload: { topic_key: string; question_id: string; submission: string }) =>
    apiFetch<PracticeEvaluationResult>(`/recruitment/student/jobs/${requestId}/practice/submit`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getProjectDefense: (requestId: number) =>
    apiFetch<{ projects: ProjectDefenseGuideItem[] }>(`/recruitment/student/jobs/${requestId}/project-defense`),

  startMockInterview: (requestId: number, roundType: string = "technical") =>
    apiFetch<MockInterviewSessionData>(`/recruitment/student/jobs/${requestId}/mock-interview/start?round_type=${roundType}`, {
      method: "POST",
    }),

  submitMockInterviewAnswer: (requestId: number, payload: { session_id: number; question_index: number; answer: string }) =>
    apiFetch<MockInterviewAnswerEvaluation>(`/recruitment/student/jobs/${requestId}/mock-interview/submit`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getMockInterviewSession: (requestId: number, sessionId: number) =>
    apiFetch<MockInterviewSessionData>(`/recruitment/student/jobs/${requestId}/mock-interview/${sessionId}`),
};

export const assistantApi = {
  getHealth: () => apiFetch<AssistantHealth>("/assistant/health"),

  getAgents: () => apiFetch<AssistantAgentsResponse>("/assistant/agents"),

  listConversations: (limit: number = 30) =>
    apiFetch<AssistantConversationListResponse>(`/assistant/conversations?limit=${limit}`),

  createConversation: (payload: { title?: string; mode?: "explain" | "execute"; agent_id?: string | null }) =>
    apiFetch<AssistantConversation>("/assistant/conversations", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getConversation: (conversationId: number) =>
    apiFetch<AssistantConversationDetail>(`/assistant/conversations/${conversationId}`),

  deleteConversation: (conversationId: number) =>
    apiFetch<{ status: string; id: number }>(`/assistant/conversations/${conversationId}`, {
      method: "DELETE",
    }),

  sendMessage: (
    conversationId: number,
    payload: { content: string; agent_id?: string | null; mode?: "explain" | "execute" }
  ) =>
    apiFetch<AssistantTurnResult>(`/assistant/conversations/${conversationId}/messages`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getApprovals: (statusFilter?: string) =>
    apiFetch<AssistantApprovalListResponse>(
      `/assistant/approvals${statusFilter ? `?status_filter=${statusFilter}` : ""}`
    ),

  approve: (approvalId: number) =>
    apiFetch<{ id: number; tool: string; status: string; result: Record<string, unknown> }>(
      `/assistant/approvals/${approvalId}/approve`,
      { method: "POST" }
    ),

  reject: (approvalId: number) =>
    apiFetch<{ id: number; tool: string; status: string }>(`/assistant/approvals/${approvalId}/reject`, {
      method: "POST",
    }),

  getKnowledgeStatus: () =>
    apiFetch<{ documents: number; chunks: number; by_visibility: Record<string, number> }>(
      "/assistant/knowledge/status"
    ),

  reindexKnowledge: () =>
    apiFetch<{ status: string; documents: number; created: number; updated: number; unchanged: number }>(
      "/assistant/knowledge/reindex",
      { method: "POST" }
    ),
};

export const agentApi = {
  getHealth: () => apiFetch<AgentHealthResponse>("/api/agents/health"),

  getCatalog: () => apiFetch<AgentCatalogItem[]>("/api/agents/catalog"),

  chat: (payload: {
    message: string;
    conversation_id?: string | null;
    selected_agent?: AgentId;
    mode?: AgentMode;
    current_route?: string | null;
    context?: Record<string, unknown>;
  }) =>
    apiFetch<AgentChatResponse>("/api/agents/chat", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  listConversations: (limit: number = 20) =>
    apiFetch<AgentConversationSummary[]>(`/api/agents/conversations?limit=${limit}`),

  getConversation: (conversationId: string, limit: number = 30) =>
    apiFetch<AgentConversationDetail>(
      `/api/agents/conversations/${encodeURIComponent(conversationId)}?limit=${limit}`
    ),

  deleteConversation: (conversationId: string) =>
    apiFetch<{ status: string; id: string }>(
      `/api/agents/conversations/${encodeURIComponent(conversationId)}`,
      { method: "DELETE" }
    ),

  confirmApproval: (approvalId: string, note?: string) =>
    apiFetch<ApprovalDecisionResponse>(
      `/api/agents/approvals/${encodeURIComponent(approvalId)}/confirm`,
      { method: "POST", body: JSON.stringify({ note: note || null }) }
    ),

  cancelApproval: (approvalId: string, note?: string) =>
    apiFetch<ApprovalDecisionResponse>(
      `/api/agents/approvals/${encodeURIComponent(approvalId)}/cancel`,
      { method: "POST", body: JSON.stringify({ note: note || null }) }
    ),

  listExecutions: (limit: number = 25) =>
    apiFetch<ToolExecutionSummary[]>(`/api/agents/executions?limit=${limit}`),

  reindexKnowledge: (computeEmbeddings: boolean = false) =>
    apiFetch<{ status: string; total: number; added: number; updated: number; removed: number; embedded: number }>(
      `/api/agents/knowledge/reindex?compute_embeddings=${computeEmbeddings}`,
      { method: "POST" }
    ),
};

export const admissionApi = {
  getMyStatus: () => apiFetch<StudentAdmissionStatusResponse>("/admission/status"),

  getMyCollegeAccess: () => apiFetch<StudentCollegeAccessResponse>("/admission/college-access"),

  listApplications: (params?: { status?: string; search?: string; page?: number; page_size?: number }) => {
    const qs = new URLSearchParams();
    if (params?.status && params.status !== "ALL") qs.set("status", params.status);
    if (params?.search) qs.set("search", params.search);
    if (params?.page) qs.set("page", String(params.page));
    if (params?.page_size) qs.set("page_size", String(params.page_size));
    const q = qs.toString();
    return apiFetch<PaginatedStudentApplicationsResponse>(`/admin/admissions${q ? `?${q}` : ""}`);
  },

  approveApplication: (applicationId: number, note?: string) =>
    apiFetch<StudentApplicationItem>(`/admin/admissions/${applicationId}/approve`, {
      method: "POST",
      body: JSON.stringify({ note: note || null }),
    }),

  rejectApplication: (applicationId: number, reason?: string) =>
    apiFetch<StudentApplicationItem>(`/admin/admissions/${applicationId}/reject`, {
      method: "POST",
      body: JSON.stringify({ reason: reason || null }),
    }),

  suspendApplication: (applicationId: number, reason?: string) =>
    apiFetch<StudentApplicationItem>(`/admin/admissions/${applicationId}/suspend`, {
      method: "POST",
      body: JSON.stringify({ reason: reason || null }),
    }),

  reactivateApplication: (applicationId: number, note?: string) =>
    apiFetch<StudentApplicationItem>(`/admin/admissions/${applicationId}/reactivate`, {
      method: "POST",
      body: JSON.stringify({ note: note || null }),
    }),

  transferStudentCollege: (
    studentId: number,
    payload: { target_college_id?: number; college_code?: string; reason: string }
  ) =>
    apiFetch<{ user_id: number; previous_college_id: number | null; college_id: number; college_name: string; message: string }>(
      `/admin/students/${studentId}/transfer-college`,
      { method: "POST", body: JSON.stringify(payload) }
    ),

  getCollegeAccessOverview: (collegeId: number) =>
    apiFetch<CollegeAccessOverviewResponse>(`/admin/colleges/${collegeId}/access`),

  toggleCollegeDomain: (collegeId: number, domainId: number, isEnabled: boolean) =>
    apiFetch<CollegeDomainAccessItem>(`/admin/colleges/${collegeId}/domains/${domainId}`, {
      method: "PUT",
      body: JSON.stringify({ is_enabled: isEnabled }),
    }),

  updateCollegeSetRelease: (
    collegeId: number,
    domainId: number,
    setNumber: number,
    payload: { status: "unlocked" | "locked" | "scheduled"; scheduled_release_at?: string | null }
  ) =>
    apiFetch<CollegeLearningSetItem>(
      `/admin/colleges/${collegeId}/domains/${domainId}/sets/${setNumber}`,
      { method: "PUT", body: JSON.stringify(payload) }
    ),

  releaseNextSetForCollege: (collegeId: number, domainId: number) =>
    apiFetch<CollegeLearningSetItem>(
      `/admin/colleges/${collegeId}/domains/${domainId}/release-next-set`,
      { method: "POST" }
    ),
};

export const rankingsApi = {
  getCollegeRankings: (params?: { domain_id?: number | null; search?: string }) => {
    const qs = new URLSearchParams();
    if (params?.domain_id) qs.set("domain_id", String(params.domain_id));
    if (params?.search) qs.set("search", params.search);
    const q = qs.toString();
    return apiFetch<StudentRankingsResponse>(`/college-admin/rankings${q ? `?${q}` : ""}`);
  },

  getHeadAdminRankings: (params?: {
    college_id?: number | null;
    domain_id?: number | null;
    search?: string;
  }) => {
    const qs = new URLSearchParams();
    if (params?.college_id) qs.set("college_id", String(params.college_id));
    if (params?.domain_id) qs.set("domain_id", String(params.domain_id));
    if (params?.search) qs.set("search", params.search);
    const q = qs.toString();
    return apiFetch<CrossCollegeRankingsResponse>(`/admin/rankings${q ? `?${q}` : ""}`);
  },
};




