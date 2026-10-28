export type TargetRole = "Web Developer" | "Data/AI Beginner";
export type StepType = "learn" | "practice" | "project";
export type FitLevel = "low" | "medium" | "high";
export type PriorityLevel = "high" | "medium" | "low";

export interface User {
  id: number;
  email: string;
  full_name: string;
  created_at: string;
}

export interface Profile {
  id: number;
  user_id: number;
  college_name: string;
  course: string;
  year_of_study: number;
  skills: string[];
  interests: string[];
  target_role: TargetRole;
  hours_per_week: number;
  short_goal: string | null;
  created_at: string;
  updated_at: string;
}

export interface SignupPayload {
  email: string;
  password: string;
  full_name: string;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface ProfilePayload {
  college_name: string;
  course: string;
  year_of_study: number;
  skills: string[];
  interests: string[];
  target_role: TargetRole;
  hours_per_week: number;
  short_goal?: string | null;
}

// --- Plan & AI Generation Types ---

export interface RoleFit {
  role_name: TargetRole;
  fit_level: FitLevel;
  reasons: string[];
  strengths: string[];
}

export interface RolesAnalysis {
  roles: RoleFit[];
}

export interface SkillItem {
  skill: string;
  priority: PriorityLevel;
  reason: string;
}

export interface SkillGapsAnalysis {
  existing_strengths: SkillItem[];
  missing_skills: SkillItem[];
  partial_skills: SkillItem[];
}

export interface RoadmapStep {
  title: string;
  description: string;
  estimated_hours: number;
  type: StepType;
  key_topics?: string[];
  practice_tasks?: string[];
  verification_check?: string | null;
}

export interface RoadmapPhase {
  name: string;
  goal: string;
  weeks: number[];
  steps: RoadmapStep[];
}

export interface Roadmap {
  summary: string;
  total_weeks: number;
  phases: RoadmapPhase[];
}

export interface ProjectIdea {
  title: string;
  problem_statement: string;
  real_world_use_case: string;
  required_skills: string[];
  suggested_stack: string[];
  key_features: string[];
  milestones: string[];
  why_resume_worthy: string;
}

export interface ProjectSuggestions {
  projects: ProjectIdea[];
}

export interface PlanResult {
  roles_analysis: RolesAnalysis;
  skill_gaps: SkillGapsAnalysis;
  roadmap: Roadmap;
  projects: ProjectSuggestions;
}

export interface PlanStepResponse {
  id: number;
  plan_id: number;
  phase_name: string;
  title: string;
  description: string;
  estimated_hours: number;
  step_type: StepType | string;
  order_index: number;
  is_done: boolean;
  completed_at: string | null;
  key_topics?: string[];
  practice_tasks?: string[];
  verification_check?: string | null;
}

export interface PlanResponse {
  id: number;
  user_id: number;
  target_role: TargetRole;
  result_json: PlanResult;
  prompt_version: string;
  source: "ai" | "template";
  created_at: string;
  steps: PlanStepResponse[];
}

export interface PlanSummaryResponse {
  id: number;
  user_id: number;
  target_role: TargetRole;
  prompt_version: string;
  source: "ai" | "template";
  created_at: string;
  total_steps: number;
  completed_steps: number;
}

export interface PlanQuotaResponse {
  used_today: number;
  max_per_day: number;
  remaining: number;
}

