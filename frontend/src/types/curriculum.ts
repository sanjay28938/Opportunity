export interface PointsSubItem {
  text: string;
  subpoints?: string[];
}

export interface PointsBlock {
  type: "points";
  items: PointsSubItem[];
}

export interface ExampleBlock {
  type: "example";
  title: string;
  explanation: string;
  code?: string;
  output?: string;
}

export interface ProgramStep {
  line: number;
  explanation: string;
}

export interface ProgramBlock {
  type: "program";
  title: string;
  goal: string;
  code: string;
  expected_output: string;
  steps: ProgramStep[];
}

export interface VisualStep {
  caption: string;
  op?: string;
  value?: any;
}

export interface VisualBlock {
  type: "visual";
  visualizer: string;
  params?: Record<string, any>;
  steps?: VisualStep[];
  alt_text: string;
}

export interface WorkingExampleBlock {
  type: "working_example";
  kind: "playground" | "api_simulator" | "calculation";
  starter: string;
  checks?: any[];
  expected_result?: any;
}

export interface CommonMistakeItem {
  mistake: string;
  why: string;
  correction: string;
}

export interface CommonMistakesBlock {
  type: "common_mistakes";
  items: CommonMistakeItem[];
}

export interface KeyTermItem {
  term: string;
  definition: string;
}

export interface KeyTermsBlock {
  type: "key_terms";
  items: KeyTermItem[];
}

export interface SummaryBlock {
  type: "summary";
  items: string[];
}

export type ContentBlock =
  | PointsBlock
  | ExampleBlock
  | ProgramBlock
  | VisualBlock
  | WorkingExampleBlock
  | CommonMistakesBlock
  | KeyTermsBlock
  | SummaryBlock;

export interface QuickCheckQuestion {
  id: number;
  concept_id: string;
  question: string;
  options: string[];
  order_index: number;
}

export interface QuickCheckQuestionGradedResult {
  question_id: number;
  selected_option_index: number;
  correct_option_index: number;
  is_correct: boolean;
  explanation: string;
}

export interface ShortLessonExample {
  title: string;
  code: string;
  explanation?: string | null;
  expected_output?: string | null;
}

export interface ShortLessonVisualizer {
  visualizer: string;
  alt_text: string;
  params?: Record<string, any>;
  steps?: any[];
}

export interface ShortLesson {
  definition: string;
  mental_model?: string | null;
  working_example?: ShortLessonExample | null;
  visualizer?: ShortLessonVisualizer | null;
  takeaways: string[];
}

export interface CornerCaseItem {
  case_or_mistake: string;
  why_it_happens: string;
  defensive_solution: string;
}

export interface InterviewQAItem {
  question: string;
  answer: string;
}

export interface GoDeeper {
  runtime_internals: string[];
  memory_or_engine_layout?: string | null;
  corner_cases_and_mistakes: CornerCaseItem[];
  defensive_coding_rules: string[];
  architectural_problem_solved?: string | null;
  tradeoffs_matrix?: Record<string, any>;
  interview_qa: InterviewQAItem[];
  key_terms: { term: string; definition: string }[];
}

export interface Concept {
  id: string;
  day_id: number;
  order_index: number;
  title: string;
  estimated_minutes: number;
  is_core: boolean;
  difficulty: "basic" | "intermediate" | "advanced" | string;
  prerequisites: string[];
  visual_waived: boolean;
  visual_waived_reason?: string | null;
  content_blocks: ContentBlock[];
  quick_checks: QuickCheckQuestion[];
  user_status?: "not_started" | "in_progress" | "completed" | "needs_revision" | string;
  short_lesson?: ShortLesson | null;
  go_deeper?: GoDeeper | null;
}


export interface TaskHint {
  hint_level: number;
  content: string;
}

export type TaskType =
  | "predict_output"
  | "debug"
  | "write_code"
  | "sql_query"
  | "spreadsheet_analysis"
  | "data_analysis"
  | "dashboard_design"
  | "systems_integration"
  | "full_stack_build"
  | "short_explanation"
  | "notepad"
  | "written"
  | "mini_build";

export interface DayTask {
  id: number;
  task_key: string;
  task_type: TaskType;
  title: string;
  statement: string;
  requires_concepts: string[];
  verification_criteria: string;
  starter_code?: string | null;
  expected_output?: string | null;
  order_index: number;
  domain_id?: number | null;
  language?: "python" | "javascript" | "sql" | "java" | "spreadsheet" | null;
  unlocked_hints: TaskHint[];
  reference_solution?: string | null;
}

export interface TaskAttemptResponse {
  task_id: number;
  attempt_text: string;
  unlocked_hint_level: number;
  is_submitted: boolean;
  reference_solution?: string | null;
  auto_grade_score?: number | null;
  self_check_passed: boolean;
}

export interface CurriculumDay {
  id: number;
  week_id: number;
  day_number: number;
  title: string;
  goal: string;
  estimated_minutes: number;
  prepare_items: string[];
  recap_questions: { question: string; answer?: string; options?: string[] }[];
  concepts: Concept[];
  tasks: DayTask[];
  user_status: "locked" | "available" | "in_progress" | "completed";
}

export interface CurriculumWeek {
  id: number;
  domain_id: number;
  week_number: number;
  title: string;
  goal: string;
  status: "draft" | "published" | string;
  days: CurriculumDay[];
}

export interface StudentReflection {
  day_id: number;
  what_learned: string;
  what_confused: string;
  created_at: string;
}

export interface TodaysDrillResponse {
  has_active_plan: boolean;
  plan_id?: number | null;
  target_role?: string | null;
  week_number?: number | null;
  day_number?: number | null;
  day_title?: string | null;
  day_goal?: string | null;
  estimated_minutes?: number | null;
  status: "on_track" | "behind";
  days_behind: number;
  day_status: "locked" | "available" | "in_progress" | "completed";
  concepts_count: number;
  completed_concepts_count: number;
  tasks_count: number;
  completed_tasks_count: number;
}

export interface CodeRunResult {
  status: "success" | "error" | "timeout" | "security_violation" | "environment_unavailable";
  stdout: string;
  stderr: string;
  exit_code: number;
  execution_time_ms: number;
  error_detail?: string | null;
}

export interface TaskGradeResult {
  status: "passed" | "failed" | "error" | "timeout" | "security_violation" | "environment_unavailable";
  passed: boolean;
  score: number;
  stdout: string;
  stderr: string;
  expected_output?: string | null;
  actual_output?: string | null;
  feedback: string;
  execution_time_ms: number;
  reference_solution?: string | null;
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

export interface StudentPilotFeedbackPayload {
  lesson_clarity: number;
  topic_difficulty: number;
  practical_usefulness: number;
  task_difficulty: number;
  hints_quality: number;
  evaluation_feedback_quality: number;
  concept_confidence: number;
  technical_problems?: string | null;
  suggestions?: string | null;
}

export interface StudentPilotFeedbackItem extends StudentPilotFeedbackPayload {
  id: number;
  user_id: number;
  domain_id: number;
  day_id: number;
  created_at: string;
  updated_at: string;
}

export interface CollegeInfo {
  id: number;
  name: string;
  college_code: string;
  student_count: number;
}

export interface StudentPilotSummary {
  student_id: number;
  name: string;
  email: string;
  college_id?: number | null;
  college_name?: string | null;
  active_domain: string | null;
  domain_id: number | null;
  days_completed: number;
  tasks_passed: number;
  tasks_pending: number;
  total_attempts: number;
  last_active_at: string | null;
  is_stuck: boolean;
  stuck_reason: string | null;
  feedback_count: number;
}

export interface TechnicalProblemReport {
  student_name: string;
  student_email: string;
  domain_name: string | null;
  day_number: number | null;
  technical_problems: string;
  created_at: string;
}

export interface CohortOverviewResponse {
  cohort_summary: {
    total_students: number;
    active_students: number;
    stuck_students?: number;
    stuck_students_count?: number;
    selected_college_id?: number | null;
    selected_college_name?: string | null;
    selected_college_code?: string | null;
    selected_college_student_count?: number;
    average_feedback: {
      lesson_clarity: number;
      topic_difficulty: number;
      practical_usefulness: number;
      task_difficulty: number;
      hints_quality: number;
      evaluation_feedback_quality: number;
      concept_confidence: number;
      total_feedback_submissions: number;
    };
  };
  students: StudentPilotSummary[];
  recent_technical_problems: TechnicalProblemReport[];
  available_colleges?: CollegeInfo[];
  selected_college?: CollegeInfo | null;
}

export interface CurriculumUnitSummary {
  id: number;
  code: string;
  title: string;
  hours: number;
  tier: string;
  order_index: number;
  week_number: number;
  is_project: boolean;
  summary: string;
  visuals?: string | null;
}

export interface StudentPathSet {
  id: number;
  set_number: number;
  hours: number;
  weekly_hours: number;
  status: string;
  unit_ids: number[];
  units: CurriculumUnitSummary[];
}

export interface StudentPathResponse {
  id: number;
  student_id: number;
  domain_id: number;
  domain_name: string;
  program_code: string;
  year_at_start: number;
  set_count: number;
  tiers: string[];
  status: string;
  current_set_number: number;
  sets: StudentPathSet[];
  current_semester?: number | null;
  degree_duration_years?: number | null;
  total_semesters?: number | null;
  remaining_semesters?: number | null;
  weekly_study_hours?: number | null;
  usable_weeks_per_semester: number;
  available_study_hours_per_semester?: number | null;
  calendar_months_per_semester: number;
  calendar_weeks_per_semester: number;
  starting_knowledge?: string | null;
}




