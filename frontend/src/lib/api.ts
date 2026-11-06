import { getToken, clearSession } from "./auth";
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
} from "@/types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface ApiErrorResponse {
  detail?: string | Array<{ msg: string; loc: string[] }>;
}

export async function apiFetch<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const url = `${API_BASE_URL}${endpoint.startsWith("/") ? endpoint : `/${endpoint}`}`;
  const headers = new Headers(options.headers || {});

  if (!headers.has("Content-Type") && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const token = getToken();
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(url, {
    ...options,
    headers,
  });

  if (!response.ok) {
    if (response.status === 401 && typeof window !== "undefined") {
      // Token expired or invalid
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
  ): Promise<{ status: string; message: string }> => {
    return apiFetch<{ status: string; message: string }>("/auth/change-password", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
};

export const domainApi = {
  list: async (): Promise<Domain[]> => {
    return apiFetch<Domain[]>("/domains");
  },

  get: async (id: number): Promise<Domain> => {
    return apiFetch<Domain>(`/domains/${id}`);
  },
};

export const adminApi = {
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
  }> => {
    return apiFetch<{
      onboarding_completed: boolean;
      domain_id: number | null;
      target_role: string | null;
      duration_months: number | null;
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
};





