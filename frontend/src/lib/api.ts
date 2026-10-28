import { getToken, clearSession } from "./auth";
import {
  User,
  Profile,
  SignupPayload,
  LoginPayload,
  TokenResponse,
  ProfilePayload,
  PlanResponse,
  PlanSummaryResponse,
  PlanStepResponse,
  PlanQuotaResponse,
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


