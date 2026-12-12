'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { DashboardLayout } from '@/components/layout/dashboard-layout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { api } from '@/lib/api';
import {
  ArrowLeft,
  Github,
  ExternalLink,
  CheckCircle2,
  AlertCircle,
  XCircle,
  FileText,
  Folder,
  Globe,
  Sparkles,
  Copy,
  Loader2,
  Download,
  Printer
} from 'lucide-react';
import { downloadTextReport, copyReportToClipboard } from '@/lib/report-generator';
import type { Project, DemoScriptResponse } from '@/lib/api';

export default function ProjectDetailPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.id as string;
  
  const [project, setProject] = useState<Project | null>(null);
  const [loading, setLoading] = useState(true);
  const [demoScript, setDemoScript] = useState<DemoScriptResponse | null>(null);
  const [generatingDemo, setGeneratingDemo] = useState(false);
  const [copied, setCopied] = useState(false);
  const [reportCopied, setReportCopied] = useState(false);

  useEffect(() => {
    if (projectId) {
      loadProject();
    }
  }, [projectId]);

  const loadProject = async () => {
    try {
      const data = await api.getProject(parseInt(projectId));
      setProject(data);
    } catch (error) {
      console.error('Failed to load project:', error);
      alert('Failed to load project');
      router.push('/projects');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateDemo = async () => {
    setGeneratingDemo(true);
    try {
      const script = await api.generateDemoScript(parseInt(projectId));
      setDemoScript(script);
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Failed to generate demo script';
      alert(errorMessage);
    } finally {
      setGeneratingDemo(false);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleCopyReport = async () => {
    if (!project) return;
    try {
      await copyReportToClipboard(project);
      setReportCopied(true);
      setTimeout(() => setReportCopied(false), 2000);
    } catch {
      alert('Failed to copy report to clipboard');
    }
  };

  const handleDownloadReport = () => {
    if (!project) return;
    downloadTextReport(project);
  };

  const handlePrint = () => {
    window.print();
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'High':
        return 'bg-red-500';
      case 'Medium':
        return 'bg-yellow-500';
      case 'Low':
        return 'bg-blue-500';
      default:
        return 'bg-gray-500';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'Good':
        return <CheckCircle2 className="h-5 w-5 text-green-600" />;
      case 'Needs Improvement':
        return <AlertCircle className="h-5 w-5 text-yellow-600" />;
      default:
        return <XCircle className="h-5 w-5 text-gray-400" />;
    }
  };

  if (loading) {
    return (
      <DashboardLayout>
        <div className="flex items-center justify-center h-64">
          <Loader2 className="h-8 w-8 animate-spin text-primary" />
        </div>
      </DashboardLayout>
    );
  }

  if (!project) {
    return (
      <DashboardLayout>
        <div className="text-center py-12">
          <p>Project not found</p>
        </div>
      </DashboardLayout>
    );
  }

  const analysis = project.analysis_result;

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <Button
            variant="ghost"
            onClick={() => router.push('/projects')}
            className="mb-4"
          >
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Projects
          </Button>
          
          <div className="flex items-start justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                {project.repository_owner}/{project.repository_name}
              </h1>
              <p className="text-gray-600 mt-1">
                {project.description || 'No description available'}
              </p>
              <div className="flex items-center space-x-3 mt-3">
                {project.primary_language && (
                  <Badge variant="outline">{project.primary_language}</Badge>
                )}
                <a
                  href={project.repository_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center text-sm text-primary hover:underline"
                >
                  <Github className="mr-1 h-4 w-4" />
                  View on GitHub
                </a>
                {project.deployment_url && (
                  <a
                    href={project.deployment_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center text-sm text-primary hover:underline"
                  >
                    <ExternalLink className="mr-1 h-4 w-4" />
                    View Deployment
                  </a>
                )}
              </div>
            </div>
            
            {/* Export Actions */}
            <div className="flex space-x-2">
              <Button
                variant="outline"
                size="sm"
                onClick={handleCopyReport}
                className="hidden sm:flex"
              >
                <Copy className="mr-2 h-4 w-4" />
                {reportCopied ? 'Copied!' : 'Copy Report'}
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={handleDownloadReport}
              >
                <Download className="mr-2 h-4 w-4" />
                Download
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={handlePrint}
                className="hidden sm:flex"
              >
                <Printer className="mr-2 h-4 w-4" />
                Print
              </Button>
            </div>
          </div>
        </div>

        {/* Overall Summary */}
        {analysis?.overall_summary && (
          <Card className="border-2">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  {getStatusIcon(analysis.overall_summary.status)}
                  <div>
                    <CardTitle>Project Readiness: {analysis.overall_summary.status}</CardTitle>
                    <CardDescription>Overall assessment of your project</CardDescription>
                  </div>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="grid md:grid-cols-3 gap-4 mb-6">
                <div className="flex items-center space-x-2">
                  <FileText className="h-5 w-5 text-gray-400" />
                  <div>
                    <p className="text-sm font-medium">README</p>
                    <p className="text-xs text-gray-600">{analysis.overall_summary.readme_status}</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <Folder className="h-5 w-5 text-gray-400" />
                  <div>
                    <p className="text-sm font-medium">Structure</p>
                    <p className="text-xs text-gray-600">{analysis.overall_summary.structure_status}</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <Globe className="h-5 w-5 text-gray-400" />
                  <div>
                    <p className="text-sm font-medium">Deployment</p>
                    <p className="text-xs text-gray-600">{analysis.overall_summary.deployment_status}</p>
                  </div>
                </div>
              </div>

              {analysis.overall_summary.priority_actions && analysis.overall_summary.priority_actions.length > 0 && (
                <div>
                  <h4 className="font-semibold text-sm mb-2">Priority Actions:</h4>
                  <ul className="space-y-2">
                    {analysis.overall_summary.priority_actions.map((action: string, index: number) => (
                      <li key={index} className="flex items-start text-sm">
                        <span className="text-primary mr-2">•</span>
                        <span>{action}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* README Analysis */}
        {analysis?.readme_analysis && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <FileText className="mr-2 h-5 w-5" />
                README Documentation
              </CardTitle>
              <CardDescription>
                {analysis.readme_analysis.exists
                  ? 'Analysis of your README file'
                  : 'README file not found'}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {analysis.readme_analysis.exists ? (
                <>
                  {analysis.readme_analysis.sections_found && analysis.readme_analysis.sections_found.length > 0 && (
                    <div>
                      <h4 className="font-semibold text-sm mb-2">Sections Found:</h4>
                      <div className="flex flex-wrap gap-2">
                        {analysis.readme_analysis.sections_found.map((section: string) => (
                          <Badge key={section} className="bg-green-500">
                            <CheckCircle2 className="mr-1 h-3 w-3" />
                            {section}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  )}

                  {analysis.readme_analysis.sections_missing && analysis.readme_analysis.sections_missing.length > 0 && (
                    <div>
                      <h4 className="font-semibold text-sm mb-2">Missing Sections:</h4>
                      <div className="flex flex-wrap gap-2">
                        {analysis.readme_analysis.sections_missing.map((section: string) => (
                          <Badge key={section} variant="outline" className="border-red-300 text-red-700">
                            <XCircle className="mr-1 h-3 w-3" />
                            {section}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  )}

                  {analysis.readme_analysis.suggestions && analysis.readme_analysis.suggestions.length > 0 && (
                    <div>
                      <h4 className="font-semibold text-sm mb-2">Suggestions:</h4>
                      <ul className="space-y-1">
                        {analysis.readme_analysis.suggestions.map((suggestion: string, index: number) => (
                          <li key={index} className="text-sm text-gray-700 flex items-start">
                            <span className="text-primary mr-2">→</span>
                            {suggestion}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </>
              ) : (
                <div className="text-sm text-gray-600">
                  <p>No README file detected. Consider adding one to document your project.</p>
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Structure Analysis */}
        {analysis?.structure_analysis && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Folder className="mr-2 h-5 w-5" />
                Repository Structure
              </CardTitle>
              <CardDescription>Issues found in your repository structure</CardDescription>
            </CardHeader>
            <CardContent>
              {analysis.structure_analysis.issues && analysis.structure_analysis.issues.length > 0 ? (
                <div className="space-y-3">
                  {analysis.structure_analysis.issues.map((issue, index: number) => (
                    <div key={index} className="border-l-4 pl-4 py-2" style={{ borderColor: issue.severity === 'High' ? '#ef4444' : issue.severity === 'Medium' ? '#f59e0b' : '#3b82f6' }}>
                      <div className="flex items-center justify-between mb-1">
                        <h4 className="font-semibold text-sm">{issue.title}</h4>
                        <Badge className={getSeverityColor(issue.severity)}>
                          {issue.severity}
                        </Badge>
                      </div>
                      <p className="text-sm text-gray-600 mb-1">{issue.description}</p>
                      <p className="text-sm text-primary">
                        <strong>Suggestion:</strong> {issue.suggestion}
                      </p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-gray-600">No structural issues detected. Great job!</p>
              )}
            </CardContent>
          </Card>
        )}

        {/* AI Review */}
        {analysis?.ai_review && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Sparkles className="mr-2 h-5 w-5" />
                AI Project Review
              </CardTitle>
              <CardDescription>Intelligent insights about your project</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <h4 className="font-semibold text-sm mb-1">Project Understanding</h4>
                <p className="text-sm text-gray-700">{analysis.ai_review.project_understanding}</p>
              </div>

              <div>
                <h4 className="font-semibold text-sm mb-1">Problem Statement</h4>
                <p className="text-sm text-gray-700">{analysis.ai_review.problem_statement}</p>
              </div>

              <div>
                <h4 className="font-semibold text-sm mb-1">Main Functionality</h4>
                <p className="text-sm text-gray-700">{analysis.ai_review.main_functionality}</p>
              </div>

              {analysis.ai_review.technical_strengths && analysis.ai_review.technical_strengths.length > 0 && (
                <div>
                  <h4 className="font-semibold text-sm mb-2">Technical Strengths</h4>
                  <ul className="space-y-1">
                    {analysis.ai_review.technical_strengths.map((strength: string, index: number) => (
                      <li key={index} className="text-sm text-gray-700 flex items-start">
                        <CheckCircle2 className="mr-2 h-4 w-4 text-green-600 flex-shrink-0 mt-0.5" />
                        {strength}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {analysis.ai_review.missing_information && analysis.ai_review.missing_information.length > 0 && (
                <div>
                  <h4 className="font-semibold text-sm mb-2">Missing Information</h4>
                  <ul className="space-y-1">
                    {analysis.ai_review.missing_information.map((info: string, index: number) => (
                      <li key={index} className="text-sm text-gray-700 flex items-start">
                        <AlertCircle className="mr-2 h-4 w-4 text-yellow-600 flex-shrink-0 mt-0.5" />
                        {info}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {analysis.ai_review.improvement_suggestions && analysis.ai_review.improvement_suggestions.length > 0 && (
                <div>
                  <h4 className="font-semibold text-sm mb-2">Improvement Suggestions</h4>
                  <ul className="space-y-1">
                    {analysis.ai_review.improvement_suggestions.map((suggestion: string, index: number) => (
                      <li key={index} className="text-sm text-gray-700 flex items-start">
                        <span className="text-primary mr-2">→</span>
                        {suggestion}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {analysis.ai_review.next_steps && analysis.ai_review.next_steps.length > 0 && (
                <div>
                  <h4 className="font-semibold text-sm mb-2">Next Steps</h4>
                  <ul className="space-y-1">
                    {analysis.ai_review.next_steps.map((step: string, index: number) => (
                      <li key={index} className="text-sm text-gray-700 flex items-start">
                        <span className="font-bold mr-2">{index + 1}.</span>
                        {step}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Deployment Check */}
        {analysis?.deployment_check && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Globe className="mr-2 h-5 w-5" />
                Deployment Status
              </CardTitle>
              <CardDescription>Verification of your deployed application</CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">URL</span>
                <a
                  href={analysis.deployment_check.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-sm text-primary hover:underline flex items-center"
                >
                  {analysis.deployment_check.url}
                  <ExternalLink className="ml-1 h-3 w-3" />
                </a>
              </div>

              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Reachable</span>
                <Badge className={analysis.deployment_check.reachable ? 'bg-green-500' : 'bg-red-500'}>
                  {analysis.deployment_check.reachable ? 'Yes' : 'No'}
                </Badge>
              </div>

              {analysis.deployment_check.status_code && (
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium">Status Code</span>
                  <Badge variant="outline">{analysis.deployment_check.status_code}</Badge>
                </div>
              )}

              {analysis.deployment_check.response_time && (
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium">Response Time</span>
                  <span className="text-sm text-gray-700">{analysis.deployment_check.response_time}ms</span>
                </div>
              )}

              {analysis.deployment_check.issues && analysis.deployment_check.issues.length > 0 && (
                <div>
                  <h4 className="font-semibold text-sm mb-2">Issues:</h4>
                  <ul className="space-y-1">
                    {analysis.deployment_check.issues.map((issue: string, index: number) => (
                      <li key={index} className="text-sm text-red-700 flex items-start">
                        <AlertCircle className="mr-2 h-4 w-4 flex-shrink-0 mt-0.5" />
                        {issue}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Demo Script Generator */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center">
              <Sparkles className="mr-2 h-5 w-5" />
              Demo Script Generator
            </CardTitle>
            <CardDescription>Generate a 2-minute project demonstration script</CardDescription>
          </CardHeader>
          <CardContent>
            {!demoScript ? (
              <Button onClick={handleGenerateDemo} disabled={generatingDemo}>
                {generatingDemo ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Generating...
                  </>
                ) : (
                  'Generate Demo Script'
                )}
              </Button>
            ) : (
              <div className="space-y-4">
                <div className="flex justify-end">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => copyToClipboard(demoScript.demo_script.full_script)}
                  >
                    <Copy className="mr-2 h-4 w-4" />
                    {copied ? 'Copied!' : 'Copy Script'}
                  </Button>
                </div>

                <div className="space-y-3 text-sm">
                  <div>
                    <h4 className="font-semibold mb-1">Introduction (15s)</h4>
                    <p className="text-gray-700">{demoScript.demo_script.introduction}</p>
                  </div>

                  <div>
                    <h4 className="font-semibold mb-1">Problem Statement (20s)</h4>
                    <p className="text-gray-700">{demoScript.demo_script.problem_statement}</p>
                  </div>

                  <div>
                    <h4 className="font-semibold mb-1">Solution Overview (25s)</h4>
                    <p className="text-gray-700">{demoScript.demo_script.solution_overview}</p>
                  </div>

                  <div>
                    <h4 className="font-semibold mb-1">Live Demonstration (40s)</h4>
                    <p className="text-gray-700">{demoScript.demo_script.live_demonstration}</p>
                  </div>

                  <div>
                    <h4 className="font-semibold mb-1">Technology & Implementation (10s)</h4>
                    <p className="text-gray-700">{demoScript.demo_script.technology_implementation}</p>
                  </div>

                  <div>
                    <h4 className="font-semibold mb-1">Conclusion (10s)</h4>
                    <p className="text-gray-700">{demoScript.demo_script.conclusion}</p>
                  </div>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
}
