const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface AnalyzeRequest {
  repository_url: string;
  deployment_url?: string;
}

export interface ReadmeAnalysis {
  exists: boolean;
  sections_found: string[];
  sections_missing: string[];
  suggestions: string[];
}

export interface StructureIssue {
  title: string;
  description: string;
  severity: "High" | "Medium" | "Low";
  suggestion: string;
}

export interface StructureAnalysis {
  issues: StructureIssue[];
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
  status_code?: number;
  response_time?: number;
  issues: string[];
}

export interface OverallSummary {
  status: "Good" | "Needs Improvement" | "Not Verified";
  readme_status: "Good" | "Needs Improvement" | "Not Verified";
  structure_status: "Good" | "Needs Improvement" | "Not Verified";
  deployment_status: "Good" | "Needs Improvement" | "Not Verified";
  priority_actions: string[];
}

export interface AnalysisResult {
  readme_analysis: ReadmeAnalysis;
  structure_analysis: StructureAnalysis;
  ai_review?: AIReview;
  deployment_check?: DeploymentCheck;
  overall_summary: OverallSummary;
}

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

export interface DemoScript {
  introduction: string;
  problem_statement: string;
  solution_overview: string;
  live_demonstration: string;
  technology_implementation: string;
  conclusion: string;
  full_script: string;
}

export interface DemoScriptResponse {
  demo_script: DemoScript;
}

export interface DeploymentCheckResponse {
  url: string;
  reachable: boolean;
  status_code?: number;
  response_time?: number;
  issues: string[];
}

export interface HealthCheckResponse {
  status: string;
}

export const api = {
  async analyzeRepository(data: AnalyzeRequest): Promise<Project> {
    const response = await fetch(`${API_URL}/api/analyze`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || 'Failed to analyze repository');
    }

    return response.json();
  },

  async getProjects(): Promise<{ projects: Project[]; total: number }> {
    const response = await fetch(`${API_URL}/api/projects`);

    if (!response.ok) {
      throw new Error('Failed to fetch projects');
    }

    return response.json();
  },

  async getProject(id: number): Promise<Project> {
    const response = await fetch(`${API_URL}/api/projects/${id}`);

    if (!response.ok) {
      throw new Error('Failed to fetch project');
    }

    return response.json();
  },

  async deleteProject(id: number): Promise<void> {
    const response = await fetch(`${API_URL}/api/projects/${id}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      throw new Error('Failed to delete project');
    }
  },

  async generateDemoScript(projectId: number): Promise<DemoScriptResponse> {
    const response = await fetch(`${API_URL}/api/generate-demo`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ project_id: projectId }),
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || 'Failed to generate demo script');
    }

    return response.json();
  },

  async checkDeployment(url: string): Promise<DeploymentCheckResponse> {
    const response = await fetch(`${API_URL}/api/check-deployment`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ url }),
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || 'Failed to check deployment');
    }

    return response.json();
  },

  async healthCheck(): Promise<HealthCheckResponse> {
    const response = await fetch(`${API_URL}/api/health`);
    
    if (!response.ok) {
      throw new Error('API health check failed');
    }

    return response.json();
  },
};
