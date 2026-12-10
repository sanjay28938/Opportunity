export interface HRRegisterPayload {
  name: string;
  email: string;
  password: string;
  company_name: string;
  contact_phone?: string;
  company_website?: string;
  industry?: string;
}

export interface HRAccessRequestItem {
  id: number;
  user_id: number;
  company_name: string;
  hr_name: string;
  official_email: string;
  contact_phone?: string | null;
  company_website?: string | null;
  industry?: string | null;
  status: "pending" | "approved" | "rejected";
  admin_notes?: string | null;
  created_at: string;
  reviewed_at?: string | null;
  reviewed_by_admin_id?: number | null;
}

export interface JDAnalysisPayload {
  job_title?: string;
  jd_text: string;
}

export interface JDAnalysisResult {
  title: string;
  required_skills: string[];
  optional_skills: string[];
  tools_technologies: string[];
  responsibilities: string[];
  experience_requirements: string;
  education_requirements: string;
  keywords: string[];
  suggested_domain_id?: number | null;
}

export interface RecruitmentRequestPayload {
  title: string;
  description: string;
  location: string;
  employment_type: string;
  deadline?: string | null;
  college_scope: "specific" | "all";
  target_college_id?: number | null;
  domain_id?: number | null;
  required_skills: string[];
  optional_skills: string[];
  tools_technologies: string[];
  responsibilities: string[];
  experience_requirements: string;
  education_requirements: string;
  keywords: string[];
  matching_threshold: number;
}

export interface RecruitmentRequestItem {
  id: number;
  company_id: number;
  company_name: string;
  company_website?: string | null;
  hr_user_id: number;
  hr_name: string;
  title: string;
  description: string;
  location: string;
  employment_type: string;
  deadline?: string | null;
  college_scope: "specific" | "all";
  target_college_id?: number | null;
  target_college_name?: string | null;
  domain_id?: number | null;
  domain_name?: string | null;
  required_skills: string[];
  optional_skills: string[];
  tools_technologies: string[];
  responsibilities: string[];
  experience_requirements: string;
  education_requirements: string;
  keywords: string[];
  matching_threshold: number;
  status: string;
  created_at: string;
  updated_at: string;
  candidate_matches_count?: number;
  shortlists_count?: number;
}

export interface CandidateMatchItem {
  student_id: number;
  student_name: string;
  student_email: string;
  college_id?: number | null;
  college_name?: string | null;
  college_code?: string | null;
  domain_id?: number | null;
  domain_name?: string | null;
  target_role?: string | null;
  match_score: number;
  overall_cui: number;
  matched_skills: string[];
  missing_skills: string[];
  curriculum_progress_pct: number;
  completed_topics_count: number;
  relevant_projects: Array<{
    id: number;
    status: string;
    completed_at?: string | null;
    has_credential: boolean;
  }>;
  verified_credentials_count: number;
  match_reasons: string[];
  already_shortlisted: boolean;
  shortlist_status?: string | null;
}

export interface ShortlistCandidateItem {
  id: number;
  shortlist_id: number;
  student_id: number;
  student_name: string;
  student_email: string;
  college_name?: string | null;
  domain_name?: string | null;
  match_score: number;
  matched_skills: string[];
  missing_skills: string[];
  relevant_projects: any[];
  match_reasons: string[];
  added_by: string;
  status: string;
  student_consent: string;
  created_at: string;
}

export interface RecruitmentShortlistDetail {
  id: number;
  recruitment_request_id: number;
  job_title: string;
  company_id: number;
  company_name: string;
  college_scope: string;
  target_college_name?: string | null;
  submitted_by_hr_id: number;
  submitted_by_hr_name: string;
  status: "pending_admin_approval" | "approved" | "rejected";
  admin_notes?: string | null;
  submitted_at: string;
  reviewed_at?: string | null;
  reviewed_by_admin_id?: number | null;
  candidates: ShortlistCandidateItem[];
}

export interface AssessmentPayload {
  title: string;
  description?: string;
  external_url: string;
  instructions: string;
  deadline: string;
  candidate_ids: number[];
}

export interface AssessmentItem {
  id: number;
  recruitment_request_id: number;
  job_title: string;
  company_name: string;
  title: string;
  description?: string | null;
  external_url: string;
  instructions: string;
  deadline: string;
  created_at: string;
  invites: Array<{
    id: number;
    student_id: number;
    student_name: string;
    student_email: string;
    status: string;
    invited_at: string;
    completed_at?: string | null;
  }>;
}

export interface InterviewPayload {
  student_id: number;
  round_title: string;
  interview_date: string;
  interview_time: string;
  mode: "online" | "offline";
  meeting_link_or_location: string;
  instructions?: string;
}

export interface InterviewItem {
  id: number;
  recruitment_request_id: number;
  job_title: string;
  company_id: number;
  company_name: string;
  student_id: number;
  student_name: string;
  student_email: string;
  scheduled_by_hr_id: number;
  round_title: string;
  interview_date: string;
  interview_time: string;
  mode: "online" | "offline";
  meeting_link_or_location: string;
  instructions?: string | null;
  status: "scheduled" | "rescheduled" | "cancelled" | "completed";
  created_at: string;
  updated_at: string;
}

export interface CandidatePortfolioData {
  student_id: number;
  full_name: string;
  email: string;
  college_name?: string | null;
  college_code?: string | null;
  domain_name?: string | null;
  target_role?: string | null;
  cui_score: number;
  curriculum_progress: {
    completed_concepts_count: number;
    total_active_concepts: number;
    progress_percentage: number;
    avg_cui_score: number;
  };
  skills: Array<{
    name: string;
    proficiency: string;
    verified: boolean;
  }>;
  verified_credentials: Array<{
    credential_id: string;
    verification_tier: string;
    issued_at?: string | null;
    expires_at?: string | null;
    hmac_signature: string;
  }>;
  projects: Array<{
    id: number;
    status: string;
    rubric_scores: any;
    completed_at?: string | null;
    has_credential: boolean;
  }>;
  diagnostic_summary?: any;
}

export interface HRDashboardData {
  active_requests_count: number;
  total_shortlisted_candidates: number;
  assessments_conducted: number;
  interviews_scheduled: number;
  recent_requests: RecruitmentRequestItem[];
  pending_shortlists: RecruitmentShortlistDetail[];
}

export interface StudentShortlistedJobCard {
  recruitment_request_id: number;
  shortlist_id: number;
  job_title: string;
  company_name: string;
  company_website?: string | null;
  location: string;
  employment_type: string;
  shortlist_status: string;
  match_score: number;
  matched_skills: string[];
  missing_skills: string[];
  assessments_count: number;
  interviews_count: number;
  resume_approved: boolean;
  created_at: string;
}

export interface StudentRecruitmentDashboardData {
  shortlisted_jobs: StudentShortlistedJobCard[];
  upcoming_assessments: Array<{
    invite_id: number;
    assessment_id: number;
    title: string;
    company_name: string;
    external_url: string;
    instructions: string;
    deadline: string;
    status: string;
  }>;
  upcoming_interviews: InterviewItem[];
}

export interface SkillGapItem {
  skill: string;
  tier: "learn" | "strengthen" | "revision";
  priority: string;
  reason: string;
  current_evidence: string;
  target_goal: string;
  suggested_resources: string[];
}

export interface PreparationModuleItem {
  id: string;
  title: string;
  focus: string;
  priority: string;
  estimated_hours: number;
  days_to_complete: number;
  topics: string[];
  skills: string[];
  learning_objectives: string[];
  practice_types: string[];
  milestones: string[];
}

export interface StudentPreparationRoadmapData {
  recruitment_request_id: number;
  job_title: string;
  company_name: string;
  match_score: number;
  deadline?: string | null;
  is_deadline_flexible: boolean;
  overall_strategy: string;
  skill_gaps: {
    learn: SkillGapItem[];
    strengthen: SkillGapItem[];
    revision: SkillGapItem[];
  };
  modules: PreparationModuleItem[];
  checklist_state: Record<string, boolean>;
  resume_approved_by_student: boolean;
}

export interface ResumeExternalItem {
  type: string;
  title: string;
  subtitle?: string | null;
  description?: string | null;
  technologies: string[];
  bullets: string[];
  start_date?: string | null;
  end_date?: string | null;
  verified: boolean;
}

export interface ResumeEducationItem {
  institution: string;
  degree: string;
  status: string;
  year_of_study?: number | null;
  grade_or_cgpa?: string | null;
}

export interface ResumeProjectItem {
  id?: number | null;
  title: string;
  description: string;
  technologies: string[];
  bullets: string[];
  verified: boolean;
  has_credential: boolean;
  credential_id?: string | null;
  github_url?: string | null;
}

export interface ResumeSkillItem {
  name: string;
  level?: string | null;
  verified: boolean;
  relevance: string;
}

export interface StudentTailoredResumeData {
  student_id: number;
  recruitment_request_id: number;
  student_name: string;
  email: string;
  phone?: string | null;
  college_name?: string | null;
  location?: string | null;
  github_url?: string | null;
  linkedin_url?: string | null;
  portfolio_url?: string | null;
  target_role: string;
  job_title: string;
  company_name: string;
  match_score: number;
  professional_summary: string;
  technical_skills: Record<string, string[]>;
  skills_breakdown: ResumeSkillItem[];
  projects: ResumeProjectItem[];
  education: ResumeEducationItem;
  certifications: Array<{
    credential_id: string;
    title: string;
    issuer: string;
    tier: string;
    issued_at: string;
    verified: boolean;
  }>;
  achievements: string[];
  external_experience: ResumeExternalItem[];
  approved_by_student: boolean;
  last_edited_at?: string | null;
  version: number;
  is_fallback: boolean;
}

export interface TopicPracticeQuestion {
  id: string;
  type: "coding" | "sql" | "scenario" | "analytical";
  title: string;
  prompt: string;
  difficulty: string;
  starter_code?: string | null;
  hint?: string | null;
}

export interface TopicInterviewQuestion {
  question: string;
  difficulty: string;
  expected_points: string[];
  sample_answer: string;
  follow_up?: string | null;
}

export interface TopicLearningModuleData {
  topic_key: string;
  title: string;
  domain_name: string;
  skill_tier: string;
  why_it_matters: string;
  concept_explanation: string;
  examples: Array<{
    title: string;
    code: string;
    explanation: string;
  }>;
  visual_diagram?: {
    mermaid_chart: string;
    title: string;
    description: string;
  } | null;
  practice_questions: TopicPracticeQuestion[];
  interview_questions: TopicInterviewQuestion[];
  user_progress?: {
    status: string;
    practice_score: number;
    attempts_count: number;
    last_attempted_at?: string | null;
  } | null;
}

export interface PracticeEvaluationResult {
  passed: boolean;
  score: number;
  feedback: string;
  explanation: string;
  mistake_analysis?: string | null;
  ideal_solution: string;
  follow_up_advice: string;
}

export interface ProjectDefenseGuideItem {
  project_id: number;
  project_title: string;
  problem_statement: string;
  architecture_summary: string;
  tech_stack_justification: Array<{ tech: string; why_chosen: string }>;
  candidate_contribution: string;
  implementation_challenges: Array<{ challenge: string; solution: string }>;
  limitations_and_future_improvements: string[];
  defense_questions: Array<{
    question: string;
    talking_points: string[];
    tricky_follow_up: string;
  }>;
}

export interface MockInterviewQuestionItem {
  index: number;
  round_type: string;
  question: string;
  context?: string | null;
  evaluation_criteria: string[];
}

export interface MockInterviewAnswerEvaluation {
  question_index: number;
  accuracy_score: number;
  reasoning_score: number;
  practical_score: number;
  communication_score: number;
  overall_score: number;
  feedback: string;
  correct_explanation: string;
  areas_for_improvement: string[];
  follow_up_recommendation?: string | null;
}

export interface MockInterviewSessionData {
  session_id: number;
  recruitment_request_id: number;
  round_type: string;
  status: "in_progress" | "completed";
  questions: MockInterviewQuestionItem[];
  answers: Array<{
    question_index: number;
    answer: string;
    submitted_at: string;
  }>;
  evaluations: MockInterviewAnswerEvaluation[];
  total_score: number;
  overall_feedback?: string | null;
  created_at: string;
}
