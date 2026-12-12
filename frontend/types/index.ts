export interface Project {
  id: number;
  repository_url: string;
  repository_owner: string;
  repository_name: string;
  description: string | null;
  primary_language: string | null;
  deployment_url: string | null;
  deployment_status: string | null;
  analysis_result: AnalysisResult | null;
  created_at: string;
  updated_at: string;
}

export interface AnalysisResult {
  readme_analysis: ReadmeAnalysis;
  structure_analysis: StructureAnalysis;
  ai_review: AIReview | null;
  deployment_check: DeploymentCheck | null;
  overall_summary: OverallSummary;
}

export interface ReadmeAnalysis {
  exists: boolean;
  sections_found: string[];
  sections_missing: string[];
  suggestions: string[];
}

export interface StructureAnalysis {
  issues: StructureIssue[];
}

export interface StructureIssue {
  title: string;
  description: string;
  severity: 'High' | 'Medium' | 'Low';
  suggestion: string;
}

export interface AIReview {
  project_understanding: string;
  problem_statement: string;
  main_functionality: string;
  technical_strengths: string[];
  missing_information: string[];
  improvement_suggestions: string[];
  next_steps: string[];
}

export interface DeploymentCheck {
  url: string;
  reachable: boolean;
  status_code: number | null;
  response_time: number | null;
  issues: string[];
}

export interface OverallSummary {
  status: 'Good' | 'Needs Improvement' | 'Not Verified';
  readme_status: 'Good' | 'Needs Improvement' | 'Not Verified';
  structure_status: 'Good' | 'Needs Improvement' | 'Not Verified';
  deployment_status: 'Good' | 'Needs Improvement' | 'Not Verified';
  priority_actions: string[];
}

export interface DemoScript {
  introduction: string;
  problem_statement: string;
  solution_overview: string;
  live_demonstration: string;
  technology_implementation: string;
  conclusion: string;
  full_script: string;
}
