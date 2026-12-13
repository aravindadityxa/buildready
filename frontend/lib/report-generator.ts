import type { Project } from './api';

/**
 * Generate a formatted text report for a project analysis
 */
export function generateTextReport(project: Project): string {
  const analysis = project.analysis_result;
  
  let report = `BuildReady Project Analysis Report
${'='.repeat(50)}

Project: ${project.repository_owner}/${project.repository_name}
Repository: ${project.repository_url}
Language: ${project.primary_language || 'Not specified'}
Description: ${project.description || 'No description'}
Analyzed: ${new Date(project.created_at).toLocaleString()}

${'='.repeat(50)}

OVERALL SUMMARY
${'-'.repeat(50)}
Status: ${analysis?.overall_summary?.status || 'Not Available'}
README Status: ${analysis?.overall_summary?.readme_status || 'Not Verified'}
Structure Status: ${analysis?.overall_summary?.structure_status || 'Not Verified'}
Deployment Status: ${analysis?.overall_summary?.deployment_status || 'Not Verified'}

`;

  // Priority Actions
  if (analysis?.overall_summary?.priority_actions && analysis.overall_summary.priority_actions.length > 0) {
    report += `\nPRIORITY ACTIONS:\n`;
    analysis.overall_summary.priority_actions.forEach((action: string, index: number) => {
      report += `${index + 1}. ${action}\n`;
    });
  }

  report += `\n${'='.repeat(50)}\n\n`;

  // README Analysis
  if (analysis?.readme_analysis) {
    report += `README DOCUMENTATION\n${'-'.repeat(50)}\n`;
    report += `Exists: ${analysis.readme_analysis.exists ? 'Yes' : 'No'}\n\n`;
    
    if (analysis.readme_analysis.exists) {
      if (analysis.readme_analysis.sections_found && analysis.readme_analysis.sections_found.length > 0) {
        report += `Sections Found:\n`;
        analysis.readme_analysis.sections_found.forEach((section: string) => {
          report += `  ✓ ${section}\n`;
        });
        report += `\n`;
      }
      
      if (analysis.readme_analysis.sections_missing && analysis.readme_analysis.sections_missing.length > 0) {
        report += `Missing Sections:\n`;
        analysis.readme_analysis.sections_missing.forEach((section: string) => {
          report += `  ✗ ${section}\n`;
        });
        report += `\n`;
      }
      
      if (analysis.readme_analysis.suggestions && analysis.readme_analysis.suggestions.length > 0) {
        report += `Suggestions:\n`;
        analysis.readme_analysis.suggestions.forEach((suggestion: string) => {
          report += `  → ${suggestion}\n`;
        });
      }
    }
    
    report += `\n${'='.repeat(50)}\n\n`;
  }

  // Structure Analysis
  if (analysis?.structure_analysis) {
    report += `REPOSITORY STRUCTURE\n${'-'.repeat(50)}\n`;
    
    if (analysis.structure_analysis.issues && analysis.structure_analysis.issues.length > 0) {
      report += `Issues Found: ${analysis.structure_analysis.issues.length}\n\n`;
      analysis.structure_analysis.issues.forEach((issue, index: number) => {
        report += `${index + 1}. ${issue.title} [${issue.severity}]\n`;
        report += `   ${issue.description}\n`;
        report += `   Suggestion: ${issue.suggestion}\n\n`;
      });
    } else {
      report += `No structural issues detected.\n`;
    }
    
    report += `\n${'='.repeat(50)}\n\n`;
  }

  // AI Review
  if (analysis?.ai_review) {
    report += `AI PROJECT REVIEW\n${'-'.repeat(50)}\n\n`;
    
    report += `Project Understanding:\n${analysis.ai_review.project_understanding}\n\n`;
    report += `Problem Statement:\n${analysis.ai_review.problem_statement}\n\n`;
    report += `Main Functionality:\n${analysis.ai_review.main_functionality}\n\n`;
    
    if (analysis.ai_review.technical_strengths && analysis.ai_review.technical_strengths.length > 0) {
      report += `Technical Strengths:\n`;
      analysis.ai_review.technical_strengths.forEach((strength: string) => {
        report += `  ✓ ${strength}\n`;
      });
      report += `\n`;
    }
    
    if (analysis.ai_review.missing_information && analysis.ai_review.missing_information.length > 0) {
      report += `Missing Information:\n`;
      analysis.ai_review.missing_information.forEach((info: string) => {
        report += `  ! ${info}\n`;
      });
      report += `\n`;
    }
    
    if (analysis.ai_review.improvement_suggestions && analysis.ai_review.improvement_suggestions.length > 0) {
      report += `Improvement Suggestions:\n`;
      analysis.ai_review.improvement_suggestions.forEach((suggestion: string) => {
        report += `  → ${suggestion}\n`;
      });
      report += `\n`;
    }
    
    if (analysis.ai_review.next_steps && analysis.ai_review.next_steps.length > 0) {
      report += `Next Steps:\n`;
      analysis.ai_review.next_steps.forEach((step: string, index: number) => {
        report += `  ${index + 1}. ${step}\n`;
      });
    }
    
    report += `\n${'='.repeat(50)}\n\n`;
  }

  // Deployment Check
  if (analysis?.deployment_check) {
    report += `DEPLOYMENT STATUS\n${'-'.repeat(50)}\n`;
    report += `URL: ${analysis.deployment_check.url}\n`;
    report += `Reachable: ${analysis.deployment_check.reachable ? 'Yes' : 'No'}\n`;
    
    if (analysis.deployment_check.status_code) {
      report += `Status Code: ${analysis.deployment_check.status_code}\n`;
    }
    
    if (analysis.deployment_check.response_time) {
      report += `Response Time: ${analysis.deployment_check.response_time}ms\n`;
    }
    
    if (analysis.deployment_check.issues && analysis.deployment_check.issues.length > 0) {
      report += `\nIssues:\n`;
      analysis.deployment_check.issues.forEach((issue: string) => {
        report += `  ! ${issue}\n`;
      });
    }
    
    report += `\n${'='.repeat(50)}\n\n`;
  }

  report += `\n${'='.repeat(50)}\n`;
  report += `Report generated by BuildReady\n`;
  report += `https://buildready.app\n`;
  report += `Build. Validate. Ship.\n`;
  report += `${'='.repeat(50)}\n`;

  return report;
}

/**
 * Download a text report as a file
 */
export function downloadTextReport(project: Project): void {
  const report = generateTextReport(project);
  const blob = new Blob([report], { type: 'text/plain' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `buildready-${project.repository_owner}-${project.repository_name}-report.txt`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

/**
 * Copy report to clipboard
 */
export function copyReportToClipboard(project: Project): Promise<void> {
  const report = generateTextReport(project);
  return navigator.clipboard.writeText(report);
}
