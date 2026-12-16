export type UserRole = "student" | "hr_pending" | "hr" | "college_admin" | "head_admin";
export type TargetRole = string;
export type StepType = "learn" | "practice" | "project";
export type FitLevel = "low" | "medium" | "high";
export type PriorityLevel = "high" | "medium" | "low";
export type SkillLevel = "Basic" | "Intermediate" | "Advanced";
export type StartingKnowledgeLevel = "Beginner" | "Intermediate" | "Advanced" | "Master";

export interface SelfRatedSkill {
  skill: string;
  level: SkillLevel;
}

export type AdmissionStatus = "PENDING_APPROVAL" | "APPROVED" | "REJECTED" | "SUSPENDED";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  university_registration_number?: string | null;
  admission_status?: AdmissionStatus;
  college_id: number | null;
  college_name?: string | null;
  consent_given: boolean;
  must_change_password: boolean;
  created_at: string;
}

export interface Profile {
  id: number;
  user_id: number;
  college_name: string;
  course: string;
  year_of_study: number;
  degree_duration_years?: number | null;
  current_semester?: number | null;
  skills: string[];
  self_rated_skills?: SelfRatedSkill[];
  duration_months?: number;
  onboarding_completed?: boolean;
  interests: string[];
  target_role: TargetRole;
  domain_id?: number | null;
  hours_per_week: number;
  usable_weeks_per_semester?: number;
  starting_knowledge?: StartingKnowledgeLevel | null;
  total_semesters?: number | null;
  remaining_semesters?: number | null;
  available_study_hours_per_semester?: number | null;
  total_available_study_hours?: number | null;
  calendar_months_per_semester?: number;
  calendar_weeks_per_semester?: number;
  short_goal: string | null;
  created_at: string;
  updated_at: string;
}

export interface SignupPayload {
  email: string;
  password: string;
  full_name: string;
  university_registration_number: string;
  college_code: string;
  consent_given: boolean;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token?: string;
  token_type: string;
  role: UserRole;
  must_change_password: boolean;
  college_id: number | null;
  admission_status?: AdmissionStatus;
  university_registration_number?: string | null;
  refresh_token?: string | null;
  expires_in?: number;
  authenticated?: boolean;
}

export interface ChangePasswordPayload {
  current_password: string;
  new_password: string;
}

export interface ProfilePayload {
  college_name: string;
  course: string;
  year_of_study: number;
  degree_duration_years?: number | null;
  current_semester?: number | null;
  skills?: string[];
  self_rated_skills?: SelfRatedSkill[];
  duration_months?: number;
  onboarding_completed?: boolean;
  interests?: string[];
  target_role: TargetRole;
  domain_id?: number | null;
  hours_per_week?: number;
  usable_weeks_per_semester?: number | null;
  starting_knowledge?: StartingKnowledgeLevel | null;
  short_goal?: string | null;
}

export interface Skill {
  id: number;
  name: string;
  domain_id: number;
  is_core: boolean;
}

export interface Domain {
  id: number;
  name: string;
  description: string;
  skills?: Skill[];
  status?: "ACTIVE" | "COMING_SOON" | "AUTHORING_ONLY" | string;
  category?: string;
  is_enrollable?: boolean;
  curriculum_ready?: boolean;
  suggested_competencies?: string[];
}

export interface College {
  id: number;
  name: string;
  city: string;
  college_code: string;
  status: string;
  student_count?: number;
  admin_count?: number;
  created_at: string;
}

export interface CollegeAdmin {
  id: number;
  email: string;
  full_name: string;
  college_id: number;
  role: UserRole;
  temporary_password?: string | null;
  must_change_password: boolean;
  created_at: string;
}

export interface CollegeCreatePayload {
  name: string;
  city: string;
  college_code: string;
}

export interface CollegeAdminCreatePayload {
  email: string;
  full_name: string;
  temp_password?: string;
}

export interface CollegeDashboardResponse {
  college: College;
  student_count: number;
  students: Array<{
    id: number;
    email: string;
    full_name: string;
    created_at: string;
  }>;
}

export interface AuditLogItem {
  id: number;
  actor_user_id?: number | null;
  actor_email?: string | null;
  actor_role: string;
  action: string;
  target_user_id?: number | null;
  target_college_id?: number | null;
  details_json: Record<string, any>;
  created_at: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

export interface CollegeAdminDetail {
  id: number;
  email: string;
  full_name: string;
  college_id?: number | null;
  college_name?: string | null;
  role: string;
  is_active: boolean;
  must_change_password: boolean;
  created_at: string;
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
  theory_question?: string | null;
  theory_answer?: string | null;
  coding_problem?: string | null;
}

export interface CheckpointScheduleItem {
  checkpoint_index: number;
  day_number: number;
  scheduled_date: string;
  phase_name: string;
  target_concepts: string[];
}

export interface RoadmapPhase {
  name: string;
  goal: string;
  weeks: number[];
  checkpoint_index?: number | null;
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
  duration_months?: number;
  roadmap_pattern?: "pattern_1" | "pattern_2" | string;
  starting_level?: string;
  checkpoint_schedule?: CheckpointScheduleItem[];
}

export interface PlanStepResponse {
  id: number;
  plan_id: number;
  phase_name: string;
  checkpoint_index?: number | null;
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
  theory_question?: string | null;
  theory_answer?: string | null;
  coding_problem?: string | null;
}

export interface PlanResponse {
  id: number;
  user_id: number;
  target_role: TargetRole;
  duration_months?: number;
  roadmap_pattern?: "pattern_1" | "pattern_2" | string;
  starting_level?: string;
  checkpoint_schedule?: CheckpointScheduleItem[];
  next_checkpoint?: CheckpointScheduleItem | null;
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
  duration_months?: number;
  roadmap_pattern?: "pattern_1" | "pattern_2" | string;
  starting_level?: string;
  next_checkpoint?: CheckpointScheduleItem | null;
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

export interface HintRequestPayload {
  problem_index: number;
  attempt_text: string;
  level: number;
  problem_text?: string;
}

export interface HintResponse {
  id: number;
  plan_step_id: number;
  problem_index: number;
  hint_level_used: number;
  hint_text: string;
  hints_used_today: number;
  remaining_today: number;
  created_at: string;
}

export interface PracticeAttemptItem {
  id: number;
  plan_step_id: number;
  problem_index: number;
  attempt_text: string;
  hint_level_used: number;
  hint_text: string | null;
  created_at: string;
}

// -------------------------------------------------------------
// Phase 3: Diagnostic Assessment & Question Bank Types
// -------------------------------------------------------------
export type QuestionPattern =
  | "concept_mcq"
  | "output_prediction"
  | "spot_the_error"
  | "complete_the_code";

export type DifficultyLevel = "basic" | "intermediate" | "advanced";

export type StartingLevel =
  | "beginner"
  | "beginner_plus"
  | "intermediate"
  | "advanced";

export interface QuestionPublic {
  id: number;
  question_text: string;
  pattern: QuestionPattern;
  difficulty: DifficultyLevel;
  options: string[];
  position: number;
  total_questions: number;
}

export interface DiagnosticStartResponse {
  test_id: number;
  domain_id: number;
  domain_name: string;
  current_question_index: number;
  total_questions: number;
  time_limit_minutes: number;
  time_remaining_seconds: number;
  question: QuestionPublic;
}

export interface CurrentTestSessionResponse {
  active: boolean;
  completed?: boolean;
  reason?: string;
  test_id?: number;
  domain_id?: number;
  domain_name?: string;
  current_question_index?: number;
  total_questions?: number;
  time_limit_minutes?: number;
  time_remaining_seconds?: number;
  is_adaptive?: boolean;
  question?: QuestionPublic;
}

export interface BeginnerStartResponse {
  test_id: number;
  domain_id: number;
  domain_name: string;
  starting_level: StartingLevel;
  evaluation_mode: "not_assessed";
  is_assessed: boolean;
  message: string;
  dashboard_url: string;
  curriculum_url: string;
}

export interface BeginnerAdaptiveStartResponse {
  test_id: number;
  domain_id: number;
  domain_name: string;
  current_question_index: number;
  total_questions: number;
  time_limit_minutes: number;
  time_remaining_seconds: number;
  is_adaptive: boolean;
  question: QuestionPublic;
}

export interface AnswerSubmitRequest {
  question_id: number;
  selected_answer: string | null;
  time_spent_seconds: number;
}

export interface AnswerSubmitResponse {
  completed: boolean;
  test_id: number;
  next_question_index: number | null;
  question: QuestionPublic | null;
  time_remaining_seconds: number;
}

export interface SkillScoreItem {
  skill_name: string;
  total_questions: number;
  correct_count: number;
  percentage: number;
  label: "strong" | "mixed" | "weak" | null;
}

export interface DiagnosticResult {
  test_id: number;
  domain_id: number;
  domain_name: string;
  score: number;
  total_questions: number;
  percentage: number | null;
  evaluation_mode?: "scored" | "not_assessed" | "inconclusive" | string;
  is_assessed?: boolean;
  inconclusive_reason?: string | null;
  score_basic: number;
  score_intermediate: number;
  score_advanced: number;
  starting_level: StartingLevel;
  self_rated_level: string | null;
  conflict_note: string | null;
  tab_switch_count: number;
  skill_scores: SkillScoreItem[];
  strengths: string[];
  weak_areas: string[];
  advisory_note: string;
  completed_at: string | null;
}

export interface TestSetAdmin {
  id: number;
  domain_id: number;
  domain_name: string;
  name: string;
  version: number;
  status: "draft" | "active" | "archived";
  total_questions: number;
  is_valid_composition: boolean;
  all_approved: boolean;
  can_activate: boolean;
  created_at: string;
}

export interface TestSetQuestionAdmin {
  id: number;
  position: number;
  question_id: number;
  pattern: QuestionPattern;
  difficulty: DifficultyLevel;
  question_text: string;
  options: string[];
  correct_answer: string;
  explanation: string | null;
  status: "draft" | "approved";
  reviewer_note: string | null;
}

export interface TestSetDetailAdmin extends TestSetAdmin {
  questions: TestSetQuestionAdmin[];
  composition_grid: Record<string, Record<string, number>>;
}

// ==========================================
// Checkpoint Milestone Assessment Types
// ==========================================

export interface CheckpointQuestion {
  id: string;
  question_text: string;
  options: string[];
  concept: string;
}

export interface CheckpointExamResponse {
  checkpoint_index: number;
  phase_name: string;
  day_number: number;
  target_concepts: string[];
  total_questions: number;
  time_limit_minutes: number;
  questions: CheckpointQuestion[];
}

export interface CheckpointResultResponse {
  checkpoint_index: number;
  phase_name: string;
  score: number;
  total_questions: number;
  percentage: number;
  passed: boolean;
  weak_concepts: string[];
  badge_unlocked: string | null;
  remediation_advice: string[];
  completed_at: string;
}

export interface CheckpointStatusItem {
  checkpoint_index: number;
  phase_name: string;
  day_number: number;
  scheduled_date: string;
  target_concepts: string[];
  status: "passed" | "failed" | "ready" | "locked";
  last_score: number | null;
  passed_at: string | null;
  badge: string | null;
}

export interface CheckpointSummaryResponse {
  plan_id: number;
  total_checkpoints: number;
  total_passed: number;
  overall_milestone_badge: string | null;
  checkpoints: CheckpointStatusItem[];
}

// ==========================================
// Day Task Runner & Streak Heatmap Types
// ==========================================

export interface TaskSubmissionPayload {
  submission_content: string;
  activity_type: "theory_drill" | "coding_problem";
}

export interface TaskSubmissionResponse {
  id: number;
  plan_step_id: number;
  activity_type: string;
  submission_content: string;
  activity_date: string;
  created_at: string;
  step_is_done: boolean;
  current_streak: number;
}

export interface ActivityDayItem {
  date: string;
  count: number;
}

export interface StreakResponse {
  current_streak: number;
  longest_streak: number;
  total_activities: number;
  last_active_date: string | null;
  activity_calendar: ActivityDayItem[];
}

// ==========================================
// Project Portfolio & Resume Builder Types
// ==========================================

export interface ProjectPortfolioItem {
  title: string;
  problem_statement: string;
  real_world_use_case: string;
  required_skills: string[];
  suggested_stack: string[];
  key_features: string[];
  milestones: string[];
  why_resume_worthy: string;
  readme_markdown: string;
  resume_bullet_points: string[];
}

export interface SkillCategoryGroup {
  category: string;
  skills: string[];
}

export interface PortfolioResponse {
  plan_id: number;
  target_role: string;
  summary_pitch: string;
  projects: ProjectPortfolioItem[];
  skill_matrix: SkillCategoryGroup[];
}

// ==========================================
// College TPO Batch Analytics Types
// ==========================================

export interface StudentPlacementItem {
  id: number;
  full_name: string;
  email: string;
  course: string | null;
  year_of_study: number | null;
  target_role: string | null;
  duration_months?: number;
  starting_level?: string;
  latest_checkpoint_score?: number | null;
  status?: "on_track" | "behind" | "needs_support" | string;
  roadmap_progress: number;
  completed_steps: number;
  total_steps: number;
  diagnostic_score: number | null;
  checkpoints_passed: number;
  total_checkpoints: number;
  placement_readiness_index: number;
  readiness_tier: "Campus Ready" | "In Progress" | "Needs Guidance" | string;
  last_active: string | null;
  current_week?: number | null;
  current_day?: number | null;
  days_completed?: number;
  on_track_status?: "on_track" | "behind" | string;
}

export interface DomainBreakdownItem {
  domain_name: string;
  count: number;
  percentage: number;
}

export interface StartingLevelBreakdownItem {
  level: string;
  count: number;
  percentage: number;
}

export interface CheckpointFunnelItem {
  checkpoint_index: number;
  label: string;
  passed_count: number;
  pass_rate_percentage: number;
}

export interface CollegeAnalyticsResponse {
  college_id: number;
  college_name: string;
  college_code: string;
  total_students: number;
  profiles_completed_count?: number;
  starting_tests_taken_count?: number;
  active_cohorts_count?: number;
  campus_ready_count: number;
  in_progress_count: number;
  needs_guidance_count: number;
  average_pri: number;
  average_progress: number;
  domain_breakdown: DomainBreakdownItem[];
  level_breakdown?: StartingLevelBreakdownItem[];
  checkpoint_funnel: CheckpointFunnelItem[];
  students: StudentPlacementItem[];
}

export interface WeakConceptItem {
  domain_name: string;
  concept: string;
  struggling_students_count: number;
  failure_rate: number;
}

export interface CollegeWeakConceptsResponse {
  college_id: number;
  college_name: string;
  weak_concepts: WeakConceptItem[];
}

export interface StudentScoreHistoryItem {
  assessment_type: "diagnostic" | "checkpoint" | string;
  title: string;
  score: number;
  total_questions: number;
  percentage: number;
  passed?: boolean | null;
  completed_at?: string | null;
}

export interface StudentRoadmapProgress {
  plan_id: number | null;
  target_role: string | null;
  completed_steps: number;
  total_steps: number;
  progress_percentage: number;
}

export interface StudentNotificationHistoryItem {
  id: number;
  title: string;
  message: string;
  type: string;
  created_at: string;
}

export interface StudentEnrichedDetailResponse {
  student: {
    id: number;
    email: string;
    full_name: string;
    college_id: number | null;
    college_name?: string | null;
    created_at: string;
  };
  profile?: {
    target_role: string | null;
    duration_months: number;
    starting_level: string;
    course: string | null;
    year_of_study: number | null;
    hours_per_week: number | null;
  } | null;
  status: "on_track" | "behind" | "needs_support" | string;
  latest_checkpoint_score?: number | null;
  score_history: StudentScoreHistoryItem[];
  roadmap_progress?: StudentRoadmapProgress | null;
  notification_history: StudentNotificationHistoryItem[];
}

export interface HeadAdminOverviewCollegeItem {
  id: number;
  name: string;
  city: string;
  college_code: string;
  status: string;
  student_count: number;
  active_cohorts_count: number;
  average_score: number;
  pending_requests_count: number;
}

export interface HeadAdminOverviewResponse {
  total_colleges: number;
  total_students: number;
  total_active_cohorts: number;
  total_pending_requests: number;
  colleges: HeadAdminOverviewCollegeItem[];
}

export interface QuestionBankHealthItem {
  domain_id: number;
  domain_name: string;
  beginner_count: number;
  intermediate_count: number;
  advanced_count: number;
  total_approved: number;
  active_test_sets_count: number;
}

export interface AITelemetryHealth {
  total_plans_generated: number;
  gemini_generated_count: number;
  template_fallback_count: number;
  fallback_percentage: number;
}

export interface HeadAdminHealthResponse {
  pending_requests_count: number;
  question_bank_health: QuestionBankHealthItem[];
  ai_telemetry: AITelemetryHealth;
  recent_audit_logs: AuditLogItem[];
}

// ==========================================
// Campus Community Problem Solving Types
// ==========================================

export interface CommunityAuthor {
  id: number;
  full_name: string;
  email: string;
  role: string;
}

export interface ProblemSolutionItem {
  id: number;
  problem_id: number;
  user_id: number;
  author: CommunityAuthor;
  solution_text: string;
  code_snippet: string | null;
  is_accepted: boolean;
  created_at: string;
}

export interface ProblemSolutionPayload {
  solution_text: string;
  code_snippet?: string;
}

export interface CommunityProblemItem {
  id: number;
  college_id: number;
  user_id: number;
  author: CommunityAuthor;
  title: string;
  description: string;
  code_snippet: string | null;
  domain: string;
  status: "open" | "resolved" | string;
  solution_count: number;
  has_accepted_solution: boolean;
  created_at: string;
}

export interface CommunityProblemDetailItem extends CommunityProblemItem {
  solutions: ProblemSolutionItem[];
}

export interface CommunityProblemPayload {
  title: string;
  description: string;
  code_snippet?: string;
  domain?: string;
}

// ==========================================
// Part B: Cohorts, Test Calendar & Notifications
// ==========================================

export interface CohortGroupingItem {
  domain_id: number;
  domain_name: string;
  duration_months: number;
  student_count: number;
  is_eligible: boolean;
  min_cohort_size: number;
  level_distribution: {
    beginner: number;
    intermediate: number;
    advanced: number;
  };
  active_request_id: number | null;
  active_request_status: string | null;
}

export interface CohortGroupingsResponse {
  items: CohortGroupingItem[];
  min_cohort_size: number;
  total_students: number;
}

export interface CohortCheckpointItem {
  id: number;
  cohort_request_id: number;
  checkpoint_index: number;
  day_number: number;
  scheduled_date: string;
  status: "scheduled" | "open" | "closed" | string;
  mode: "open_window" | "supervised" | string;
  supervised_session_code?: string | null;
  reschedule_reason?: string | null;
  approval_status?: "not_requested" | "requested" | "approved" | "rejected" | string;
  requested_at?: string | null;
  request_note?: string | null;
  head_admin_approval_note?: string | null;
  approved_at?: string | null;
  window_duration_hours?: number;
  opened_at?: string | null;
  closed_at?: string | null;
  created_at: string;
}

export interface CheckpointLockStatusResponse {
  checkpoint_index: number;
  phase_name: string;
  approval_status: "not_requested" | "requested" | "approved" | "rejected" | string;
  is_approved: boolean;
  is_scheduled: boolean;
  scheduled_date?: string | null;
  can_start: boolean;
  mode: "open_window" | "supervised" | string;
  time_limit_minutes: number;
  total_questions: number;
  reason_locked?: string | null;
}

export interface PendingCheckpointApprovalItem {
  id: number;
  cohort_request_id: number;
  college_id: number;
  college_name?: string | null;
  domain_id?: number | null;
  domain_name?: string | null;
  duration_months?: number | null;
  student_count: number;
  checkpoint_index: number;
  day_number: number;
  scheduled_date: string;
  approval_status: string;
  requested_at?: string | null;
  request_note?: string | null;
  mode: string;
}

export interface MilestoneQuestionItem {
  id: string;
  question_text: string;
  options: string[];
  correct_index: number;
  explanation: string;
  concept: string;
}

export interface MilestoneExamCreateUpdate {
  title: string;
  description?: string | null;
  time_limit_minutes: number;
  passing_percentage: number;
  questions: MilestoneQuestionItem[];
  is_active?: boolean;
}

export interface MilestoneExamSummaryItem {
  id: number;
  domain_id: number;
  checkpoint_index: number;
  title: string;
  time_limit_minutes: number;
  passing_percentage: number;
  total_questions: number;
  is_active: boolean;
}

export interface MilestoneExamResponse {
  id: number;
  domain_id: number;
  domain_name?: string | null;
  checkpoint_index: number;
  title: string;
  description?: string | null;
  time_limit_minutes: number;
  passing_percentage: number;
  questions: MilestoneQuestionItem[];
  total_questions: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface CohortRequestItem {
  id: number;
  college_id: number;
  college_name?: string | null;
  domain_id: number;
  domain_name?: string | null;
  duration_months: number;
  student_count: number;
  starting_level_distribution: {
    beginner: number;
    intermediate: number;
    advanced: number;
  };
  proposed_start_date: string;
  approved_start_date?: string | null;
  note?: string | null;
  status: "requested" | "approved" | "active" | "completed" | "rejected" | string;
  head_admin_note?: string | null;
  checkpoints: CohortCheckpointItem[];
  created_at: string;
}

export interface NotificationItem {
  id: number;
  user_id: number;
  college_id?: number | null;
  title: string;
  message: string;
  type: string;
  link?: string | null;
  is_read: boolean;
  created_at: string;
}

export interface NotificationListResponse {
  items: NotificationItem[];
  unread_count: number;
}

export interface CollegeProgramSetting {
  id?: number | null;
  college_id: number;
  program_id: number;
  program_code: string;
  program_name: string;
  total_years: number;
  years_to_sets: Record<string, number>;
  tiers_by_year: Record<string, string[]>;
  created_at?: string | null;
  updated_at?: string | null;
}

export interface CollegeProgramSettingUpdatePayload {
  years_to_sets: Record<string, number>;
  tiers_by_year: Record<string, string[]>;
}

export interface SemesterRolloverResult {
  path_id?: number | null;
  rolled_over: boolean;
  current_set_number?: number | null;
  completed_set_number?: number | null;
  unlocked_set_number?: number | null;
  completed_units_count?: number | null;
  total_set_units_count?: number | null;
  pending_units_count?: number | null;
  path_completed: boolean;
  message: string;
}

export interface DomainProgress {
  domain_id: number;
  domain_name: string;
  total_concepts: number;
  needs_content: number;
  drafted: number;
  reviewed: number;
  published: number;
  pct_needs_content?: number;
  pct_drafted?: number;
  pct_reviewed?: number;
  pct_published: number;
  pct_ready?: number;
}

export interface BlueprintRowError {
  row: number;
  column: string;
  value: string;
  message: string;
}

export interface BlueprintPreviewRow {
  row_number: number;
  week: number;
  week_title: string;
  day: number;
  day_title: string;
  day_type: "learn" | "project" | "revision" | string;
  concept_title: string;
  tier: "essential" | "standard" | "deep" | string;
  visual_needed: boolean;
}

export interface BlueprintPreviewResult {
  valid: boolean;
  total_rows: number;
  valid_rows_count: number;
  error_count: number;
  errors: BlueprintRowError[];
  rows: BlueprintPreviewRow[];
  summary: {
    weeks_count: number;
    days_count: number;
    concepts_count: number;
  };
}

export interface BlueprintImportResult {
  ok: boolean;
  domain_id: number;
  weeks_created: number;
  days_created: number;
  concepts_created: number;
  message: string;
}

export interface ConceptPreviewItem {
  id: string;
  title: string;
  tier: string;
  visual_needed: boolean;
  status: string;
}

export interface BatchGenerationEstimate {
  domain_id: number;
  domain_name: string;
  scope: string;
  week_id: number | null;
  concept_count: number;
  weeks_count: number;
  distinct_week_numbers: number[];
  requires_multi_week_confirmation: boolean;
  estimated_input_tokens: number;
  estimated_output_tokens: number;
  total_estimated_tokens: number;
  estimated_duration_seconds: number;
  is_mock_mode: boolean;
  concepts_preview: ConceptPreviewItem[];
}

export interface BatchJobConceptResult {
  passed: boolean;
  errors?: string[];
  warnings?: string[];
  reading_time_minutes?: number;
  word_count?: number;
  has_code_execution_flags?: boolean;
}

export interface BatchJobStatus {
  job_id: string;
  domain_id: number;
  domain_name?: string;
  scope: string;
  week_id: number | null;
  status: "idle" | "running" | "paused" | "completed" | "cancelled" | "error";
  total_items: number;
  completed_items: number;
  failed_items: number;
  current_concept_id: string | null;
  current_concept_title: string | null;
  progress_pct: number;
  estimated_remaining_seconds: number;
  started_at?: string;
  updated_at?: string;
  completed_at?: string | null;
  error?: string | null;
  concept_results?: Record<string, BatchJobConceptResult>;
}

export interface ConceptQualityChecksDetail {
  required_fields: boolean;
  no_urls: boolean;
  reading_time_ok: boolean;
  visual_appropriate?: boolean;
  visual_unique: boolean;
  code_execution_flagged: boolean;
}

export interface ConceptQualityCheckResult {
  concept_id: string;
  title: string;
  status: string;
  tier: string;
  visual_needed: boolean;
  passed: boolean;
  errors: string[];
  warnings: string[];
  reading_time_minutes: number;
  word_count: number;
  urls_found: string[];
  visual_hash: string | null;
  has_code_execution_flags: boolean;
  checks: ConceptQualityChecksDetail;
}

export interface PublishBlockingError {
  code: string;
  message: string;
  week_id?: number;
  week_number?: number;
  concept_id?: string;
  concept_title?: string;
}

export interface PublishValidationResult {
  can_publish: boolean;
  domain_id?: number;
  domain_name?: string;
  week_id?: number;
  week_number?: number;
  title?: string;
  version_tag?: string;
  total_weeks?: number;
  total_concepts?: number;
  reviewed_concepts?: number;
  blocking_errors: PublishBlockingError[];
}

export interface PublishResult {
  ok: boolean;
  domain_id?: number;
  domain_name?: string;
  week_id?: number;
  week_number?: number;
  version_tag?: string;
  published_weeks_count?: number;
  published_concepts_count?: number;
  message: string;
}

export interface ConceptInlineUpdatePayload {
  title?: string;
  estimated_minutes?: number;
  tier?: string;
  visual_needed?: boolean;
  content_blocks?: any[];
  quick_checks?: any[];
  drills?: any[];
}

// ==========================================
// Idea Board Student Collaboration Types
// ==========================================

export type BoardReactionType = "great_idea" | "i_can_help" | "needs_a_closer_look";
export type BoardIdeaStage = "concept" | "prototyping" | "mvp" | "scaling";
export type BoardIdeaStatus = "open" | "closed" | "archived" | "hidden";

export interface AuthorDisplayInfo {
  id: number;
  display_name: string;
  display_nickname: string;
  real_name?: string | null;
  real_email?: string | null;
  is_name_revealed: boolean;
  is_author: boolean;
}

export interface BoardReactionSummary {
  great_idea_count: number;
  i_can_help_count: number;
  needs_a_closer_look_count: number;
  user_reactions: BoardReactionType[];
}

export interface BoardIdeaItem {
  id: number;
  college_id: number;
  title: string;
  problem: string;
  help_needed: {
    skills: string[];
    roles: string[];
  };
  stage: BoardIdeaStage;
  tags: string[];
  author: AuthorDisplayInfo;
  status: BoardIdeaStatus;
  is_featured: boolean;
  consent_featured: boolean;
  reactions_summary: BoardReactionSummary;
  comment_count: number;
  team_size: number;
  created_at: string;
}

export interface BoardTeamMemberItem {
  id: number;
  user_id: number;
  full_name: string;
  role: "owner" | "member" | string;
  joined_at: string;
}

export interface BoardCommentItem {
  id: number;
  idea_id: number;
  author_id: number;
  author_name: string;
  content: string;
  is_helpful: boolean;
  status: "visible" | "hidden";
  created_at: string;
}

export interface BoardJoinRequestItem {
  id: number;
  idea_id: number;
  requester_id: number;
  requester_name: string;
  requester_email?: string | null;
  skill_offered: string;
  message: string;
  status: "pending" | "accepted" | "declined" | "cancelled";
  created_at: string;
}

export interface BoardUpdateItem {
  id: number;
  idea_id: number;
  author_id: number;
  author_name: string;
  title: string;
  content: string;
  created_at: string;
}

export interface TeamSpaceLinkItem {
  title: string;
  url: string;
}

export interface BoardTeamSpaceItem {
  idea_id: number;
  notes: string;
  links: TeamSpaceLinkItem[];
  updated_at: string;
  updated_by_name?: string | null;
}

export interface BoardIdeaDetailItem extends BoardIdeaItem {
  updated_at: string;
  comments: BoardCommentItem[];
  team_members: BoardTeamMemberItem[];
  updates: BoardUpdateItem[];
  user_team_role?: "owner" | "member" | null;
  user_join_request_status?: "pending" | "accepted" | "declined" | null;
  join_requests?: BoardJoinRequestItem[];
  team_space?: BoardTeamSpaceItem | null;
}

export interface BoardIdeaPayload {
  title: string;
  problem: string;
  help_needed: {
    skills: string[];
    roles: string[];
  };
  stage: BoardIdeaStage;
  tags: string[];
  display_nickname: string;
  reveal_name: boolean;
  consent_featured: boolean;
  accept_code_of_conduct: boolean;
}

export interface BoardIdeaUpdatePayload {
  title?: string;
  problem?: string;
  help_needed?: {
    skills: string[];
    roles: string[];
  };
  stage?: BoardIdeaStage;
  tags?: string[];
  display_nickname?: string;
  reveal_name?: boolean;
  status?: BoardIdeaStatus;
  consent_featured?: boolean;
}

export interface BoardCommentPayload {
  content: string;
}

export interface BoardJoinRequestPayload {
  skill_offered: string;
  message: string;
}

export interface BoardProgressUpdatePayload {
  title: string;
  content: string;
}

export interface BoardTeamSpacePayload {
  notes: string;
  links: TeamSpaceLinkItem[];
}

export interface BoardReportPayload {
  target_type: "idea" | "comment" | "update";
  target_id: number;
  reason: string;
  details?: string;
}

export interface BoardReportReviewPayload {
  status: "actioned" | "dismissed";
  action_taken?: string;
  hide_target?: boolean;
  remove_target?: boolean;
}

export interface BoardReportItem {
  id: number;
  reporter_id: number;
  reporter_name: string;
  college_id: number;
  target_type: "idea" | "comment" | "update";
  target_id: number;
  target_snippet?: string | null;
  reason: string;
  details?: string | null;
  status: "pending" | "actioned" | "dismissed";
  action_taken?: string | null;
  created_at: string;
  reviewed_at?: string | null;
}

export interface CollegeIdeasStats {
  total_ideas: number;
  teams_formed: number;
  active_teams: number;
  pending_reports_count: number;
}

// =============================================================================
// PHASE 3E: ADAPTIVE LEARNING & REMEDIATION
// =============================================================================

export interface AdaptiveConceptNode {
  concept_id: string;
  title: string;
  order_index: number;
  day_number: number;
  week_number: number;
  status: "mastered" | "proficient" | "in_progress" | "struggling" | "ready_to_learn" | "locked";
  cui: number | null;
  mastery_status: "NOT_STARTED" | "STRUGGLING" | "PROVISIONAL_COMPETENT" | "VERIFIED_MASTERED";
  active_tier: "beginner" | "intermediate" | "advanced" | "master";
  prerequisites_met: boolean;
}

export interface AdaptiveLearningPathResponse {
  user_id: number;
  domain_id: number;
  domain_name: string;
  total_concepts: number;
  mastered_count: number;
  in_progress_count: number;
  struggling_count: number;
  ready_count: number;
  locked_count: number;
  progress_percentage: number;
  next_recommended_concept: string | null;
  nodes: AdaptiveConceptNode[];
}

export interface RemediationTaskItem {
  task_id: string;
  task_type: "misconception_repair" | "weak_vector_drill" | "spaced_retrieval" | "prerequisite_refresher";
  concept_id: string;
  concept_title: string;
  priority: "urgent" | "high" | "medium";
  headline: string;
  action_instructions: string;
  pedagogy_tier: string;
}

export interface RemediationQueueResponse {
  user_id: number;
  total_remediations: number;
  urgent_count: number;
  items: RemediationTaskItem[];
}

export interface PrerequisiteGapItem {
  prerequisite_concept_id: string;
  prerequisite_title: string;
  current_status: string;
  current_cui: number | null;
  gap_severity: "critical" | "moderate" | "minor";
  gap_reason: string;
  refresher_action: string;
}

export interface PrerequisiteDiagnosisResponse {
  target_concept_id: string;
  target_concept_title: string;
  has_unresolved_gaps: boolean;
  critical_gap_count: number;
  gaps: PrerequisiteGapItem[];
  readiness_status: "ready" | "caution" | "blocked";
  recommended_learning_order: string[];
}

export interface TierAdjustmentResponse {
  concept_id: string;
  user_id: number;
  previous_tier: string;
  active_tier: string;
  direction: "promoted" | "demoted" | "maintained";
  reason: string;
  scaffolding_needed: boolean;
  recommended_action: string;
}

// =============================================================================
// PHASE 4: BADGES & COMPETENCY PROFILES
// =============================================================================

export interface BadgeItem {
  id: number;
  slug: string;
  name: string;
  description: string;
  category: string;
  tier: string;
  icon: string;
  is_cryptographic: boolean;
  criteria_type: string;
  criteria_threshold: number;
  created_at: string;
}

export interface UserBadgeItem {
  id: number;
  badge: BadgeItem;
  awarded_at: string;
  award_reason: string | null;
  extra_metadata: Record<string, any>;
}

export interface DomainCompetencySummary {
  domain_id: number;
  domain_name: string;
  average_cui: number | null;
  mastered_count: number;
  provisional_count: number;
  struggling_count: number;
}

export interface VectorAverageScores {
  transfer: number | null;
  debug: number | null;
  prediction: number | null;
  retention: number | null;
}

export interface StudentCompetencyProfileResponse {
  user_id: number;
  full_name: string;
  email: string;
  college_name: string | null;
  overall_cui: number | null;
  vector_averages: VectorAverageScores;
  domains: DomainCompetencySummary[];
  badges: UserBadgeItem[];
  verified_credentials_count: number;
  completed_projects_count: number;
  credentials: Array<{
    credential_id: string;
    project_id: number;
    tier: string;
    issued_at: string | null;
    verification_url: string;
    is_cryptographic: boolean;
  }>;
}

// =============================================================================
// PHASE 5: ACADEMIC INTELLIGENCE
// =============================================================================

export interface CohortHealthSummaryResponse {
  college_id: number;
  college_name: string;
  total_students: number;
  active_students_7d: number;
  average_cui: number | null;
  mastery_rate_pct: number;
  completed_projects_count: number;
  credentials_issued_count: number;
}

export interface ConceptBottleneckItem {
  concept_id: string;
  concept_title: string;
  domain_name: string;
  struggling_students_count: number;
  struggling_percentage: number;
  top_misconceptions: string[];
  recommended_pedagogical_action: string;
}

export interface ConceptBottlenecksResponse {
  college_id: number;
  total_bottlenecks: number;
  items: ConceptBottleneckItem[];
}

export interface AtRiskStudentItem {
  user_id: number;
  full_name: string;
  email: string;
  risk_level: "HIGH" | "MEDIUM" | "LOW";
  overall_cui: number | null;
  struggling_concepts_count: number;
  unresolved_misconceptions_count: number;
  days_inactive: number;
  primary_risk_factor: string;
  recommended_intervention: string;
}

export interface AtRiskStudentsResponse {
  college_id: number;
  high_risk_count: number;
  medium_risk_count: number;
  low_risk_count: number;
  students: AtRiskStudentItem[];
}

export interface PlacementCandidateItem {
  user_id: number;
  full_name: string;
  email: string;
  readiness_score: number;
  overall_cui: number | null;
  projects_completed: number;
  credentials_issued: number;
  verified_mastered_concepts: number;
}

export interface PlacementReadinessResponse {
  college_id: number;
  average_readiness_score: number;
  ready_count: number;
  progressing_count: number;
  needs_support_count: number;
  candidates: PlacementCandidateItem[];
}

// =============================================================================
// PHASE 6: TALENT DISCOVERY & HIRING
// =============================================================================

export interface CompanyItem {
  id: number;
  name: string;
  slug: string;
  website: string;
  industry: string;
  description: string;
  logo_url?: string | null;
  is_verified: boolean;
  created_at: string;
}

export interface JobPostingItem {
  id: number;
  company_id: number;
  title: string;
  slug: string;
  domain_id?: number | null;
  description: string;
  required_skills: string[];
  minimum_cui: number;
  minimum_completed_projects: number;
  requires_verified_credentials: boolean;
  status: string;
  location: string;
  employment_type: string;
  created_at: string;
}

export interface DiscoveredCandidateItem {
  user_id: number;
  full_name: string;
  email: string;
  college_name?: string | null;
  overall_cui?: number | null;
  completed_projects_count: number;
  credentials_count: number;
  verified_mastered_concepts_count: number;
  readiness_score: number;
  top_domain_name?: string | null;
  badges_count: number;
}

export interface CandidateSearchResponse {
  total_matches: number;
  candidates: DiscoveredCandidateItem[];
}

export interface JobApplicationItem {
  id: number;
  job_posting_id: number;
  user_id: number;
  status: string;
  cover_note?: string | null;
  student_cui_snapshot?: number | null;
  verified_credentials_count_snapshot: number;
  applied_at: string;
}

export interface CandidateInvitationItem {
  id: number;
  company_id: number;
  company_name: string;
  job_posting_id?: number | null;
  job_title?: string | null;
  student_id: number;
  status: string;
  invitation_message: string;
  created_at: string;
}

// =============================================================================
// PHASE 7: SUBSCRIPTIONS & LICENSES
// =============================================================================

export interface SubscriptionTierItem {
  id: number;
  code: string;
  name: string;
  description: string;
  price_inr: number;
  billing_cycle: string;
  accessible_domains: number[];
  can_run_practical_projects: boolean;
  can_issue_credentials: boolean;
  monthly_runner_hours: number;
}

export interface UserSubscriptionStatusResponse {
  user_id: number;
  tier_code: string;
  tier_name: string;
  status: string;
  is_active: boolean;
  accessible_domains: number[];
  can_run_practical_projects: boolean;
  can_issue_credentials: boolean;
  monthly_runner_hours: number;
  expires_at?: string | null;
  institutional_package_name?: string | null;
}

export interface CollegePackageResponse {
  id: number;
  college_id: number;
  package_code: string;
  name: string;
  max_student_seats: number;
  used_student_seats: number;
  available_student_seats: number;
  status: string;
  valid_from: string;
  valid_until: string;
}

export interface StudentAdmissionStatusResponse {
  user_id: number;
  email: string;
  full_name: string;
  university_registration_number?: string | null;
  submitted_college_code?: string | null;
  admission_status: AdmissionStatus;
  college_id?: number | null;
  college_name?: string | null;
  decision_reason?: string | null;
  reviewed_at?: string | null;
  created_at?: string | null;
  message: string;
}

export interface StudentApplicationItem {
  id: number;
  user_id: number;
  full_name: string;
  email: string;
  university_registration_number: string;
  submitted_college_code: string;
  status: AdmissionStatus;
  campus_code_status: "matched_active" | "inactive_college" | "unmapped" | "ambiguous";
  matched_college_id?: number | null;
  matched_college_name?: string | null;
  validation_message: string;
  assigned_college_id?: number | null;
  assigned_college_name?: string | null;
  reviewed_by_user_id?: number | null;
  reviewed_by_email?: string | null;
  reviewed_at?: string | null;
  decision_reason?: string | null;
  created_at: string;
  updated_at: string;
}

export interface PaginatedStudentApplicationsResponse {
  items: StudentApplicationItem[];
  total: number;
  page: number;
  page_size: number;
  pending_count: number;
  approved_count: number;
  rejected_count: number;
  suspended_count: number;
}

export interface CollegeDomainAccessItem {
  domain_id: number;
  domain_name: string;
  description: string;
  registry_status: string;
  is_enrollable: boolean;
  college_enabled: boolean;
  has_override: boolean;
  updated_at?: string | null;
}

export interface CollegeLearningSetItem {
  domain_id: number;
  domain_name: string;
  set_number: number;
  status: "unlocked" | "locked" | "scheduled";
  effective_unlocked: boolean;
  scheduled_release_at?: string | null;
  released_at?: string | null;
  has_explicit_override: boolean;
}

export interface CollegeAccessAuditItem {
  id: number;
  action: string;
  actor_email?: string | null;
  target_user_id?: number | null;
  details_json: Record<string, any>;
  created_at: string;
}

export interface CollegeAccessOverviewResponse {
  college_id: number;
  college_name: string;
  college_code: string;
  college_status: string;
  domains: CollegeDomainAccessItem[];
  sets: CollegeLearningSetItem[];
  history: CollegeAccessAuditItem[];
}

export interface StudentAllowedDomainItem {
  domain_id: number;
  domain_name: string;
  description: string;
  is_enabled_for_college: boolean;
  unlocked_sets: number[];
  locked_sets: number[];
}

export interface StudentCollegeAccessResponse {
  college_id?: number | null;
  college_name?: string | null;
  admission_status: AdmissionStatus;
  domains: StudentAllowedDomainItem[];
}

export interface RankingMethodologyInfo {
  principle: string;
  cui_weights: Record<string, number>;
  provisional_policy: string;
  tie_breaking: string;
}

export interface RankingStudentRow {
  rank: number;
  is_tied: boolean;
  user_id: number;
  full_name: string;
  university_registration_number?: string | null;
  college_id: number;
  college_name: string;
  domain_id?: number | null;
  domain_name?: string | null;
  evidence_status: "ESTABLISHED" | "PROVISIONAL" | "INSUFFICIENT_EVIDENCE";
  is_provisional: boolean;
  avg_cui?: number | null;
  cui_percentage?: number | null;
  transfer_avg?: number | null;
  debug_avg?: number | null;
  prediction_avg?: number | null;
  retention_avg?: number | null;
  evaluated_concepts_count: number;
  verified_mastered_count: number;
  provisional_competent_count: number;
  struggling_count: number;
  diagnostic_score?: number | null;
  checkpoint_avg_score?: number | null;
  completed_days_count: number;
  completed_concepts_count: number;
  progress_percentage: number;
  assessment_scope: string;
}

export interface CollegeComparisonRow {
  rank: number;
  college_id: number;
  college_name: string;
  college_code: string;
  approved_students_count: number;
  evidenced_students_count: number;
  insufficient_evidence_students_count: number;
  avg_cui?: number | null;
  cui_percentage?: number | null;
  verified_mastered_concepts_total: number;
  avg_diagnostic_score?: number | null;
  avg_progress_percentage: number;
}

export interface StudentRankingsResponse {
  scope: string;
  college_id?: number | null;
  college_name?: string | null;
  domain_id?: number | null;
  domain_name?: string | null;
  total_students: number;
  evidenced_students: number;
  provisional_students: number;
  insufficient_evidence_students: number;
  methodology: RankingMethodologyInfo;
  rankings: RankingStudentRow[];
}

export interface CrossCollegeRankingsResponse {
  domain_id?: number | null;
  domain_name?: string | null;
  total_colleges: number;
  methodology: RankingMethodologyInfo;
  college_comparisons: CollegeComparisonRow[];
  student_rankings: RankingStudentRow[];
}

export * from "./recruitment";
export * from "./curriculum";
export * from "./assistant";
