export interface ProjectMilestone {
  index: number;
  name: string;
  milestone_type: "feature_implementation" | "fault_repair";
  instructions: string;
  deliverables: string[];
  concept_ids: string[];
  public_test_criteria?: string;
  hidden_test_criteria?: string;
  fault_repair_spec?: string;
}

export interface DefenseQuestion {
  id: string;
  prompt: string;
  competency?: string;
}

export interface ProjectTemplate {
  id: number;
  slug: string;
  domain_id: number;
  title: string;
  difficulty_level: number;
  tier: string;
  summary: string;
  problem_statement: string;
  prerequisites: string[];
  milestones: ProjectMilestone[];
  rubrics: {
    functional_threshold: number;
    quality_threshold: number;
    axes?: string[];
  };
  defense_questions: DefenseQuestion[];
  version: number;
  test_suite_version: string;
}

export interface StudentProject {
  id: number;
  user_id: number;
  template_id: number;
  status: "in_progress" | "submitted" | "verified" | "archived";
  current_milestone_index: number;
  workspace_version: number;
  workspace_manifest: Record<string, { hash: string; size: number }>;
  rubric_scores: Record<string, any>;
  defense_submission: Record<string, any>;
  submitted_at: string | null;
  completed_at: string | null;
  created_at: string;
}

export interface MilestoneAttemptResult {
  id: number;
  student_project_id: number;
  milestone_index: number;
  milestone_version: number;
  test_suite_version: string;
  milestone_type: string;
  passed: boolean;
  functional_score: number;
  rubric_score: number;
  hint_level_unlocked: number;
  is_infrastructure_failure: boolean;
  hidden_tests_passed: number;
  hidden_tests_total: number;
  test_output: Record<string, any>;
}

export interface CredentialVerificationResult {
  credential_id: string;
  exists: boolean;
  historical_authenticity: boolean;
  is_valid: boolean;
  status: string;
  verification_tier?: string | null;
  issued_at?: string | null;
  expires_at?: string | null;
  latest_event_type?: string | null;
  latest_event_reason?: string | null;
}
