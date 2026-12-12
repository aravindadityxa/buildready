'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { DashboardLayout } from '@/components/layout/dashboard-layout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { api, Project } from '@/lib/api';
import { FolderGit2, AlertCircle, CheckCircle2, Clock } from 'lucide-react';

export default function DashboardPage() {
  const router = useRouter();
  const [projects, setProjects] = useState<Project[]>([]);
  const [stats, setStats] = useState({
    total: 0,
    needsImprovement: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = async () => {
    try {
      const data = await api.getProjects();
      setProjects(data.projects.slice(0, 5)); // Show only recent 5
      
      // Calculate stats
      const needsImprovement = data.projects.filter((p: Project) => 
        p.analysis_result?.overall_summary?.status === 'Needs Improvement'
      ).length;
      
      setStats({
        total: data.total,
        needsImprovement,
      });
    } catch (error) {
      console.error('Failed to load projects:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'Good':
        return <Badge className="bg-green-500">Good</Badge>;
      case 'Needs Improvement':
        return <Badge className="bg-yellow-500">Needs Improvement</Badge>;
      default:
        return <Badge variant="outline">Not Verified</Badge>;
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600 mt-1">
            Welcome to BuildReady. Analyze your projects and ensure they're ready to ship.
          </p>
        </div>

        {/* Quick Action */}
        <Card className="border-primary/20 bg-primary/5">
          <CardHeader>
            <CardTitle>Analyze a New Project</CardTitle>
            <CardDescription>
              Enter a GitHub repository URL to get started with AI-powered analysis
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button onClick={() => router.push('/analyze')} size="lg">
              Analyze Project
            </Button>
          </CardContent>
        </Card>

        {/* Stats */}
        <div className="grid gap-4 md:grid-cols-3">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Total Projects</CardTitle>
              <FolderGit2 className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.total}</div>
              <p className="text-xs text-muted-foreground">
                Analyzed repositories
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Needs Improvement</CardTitle>
              <AlertCircle className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.needsImprovement}</div>
              <p className="text-xs text-muted-foreground">
                Projects requiring attention
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Ready to Ship</CardTitle>
              <CheckCircle2 className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats.total - stats.needsImprovement}</div>
              <p className="text-xs text-muted-foreground">
                Projects in good shape
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Recent Projects */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>Recent Projects</CardTitle>
                <CardDescription>Your recently analyzed repositories</CardDescription>
              </div>
              <Button variant="outline" onClick={() => router.push('/projects')}>
                View All
              </Button>
            </div>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="text-center py-8 text-gray-500">
                <Clock className="h-8 w-8 animate-spin mx-auto mb-2" />
                Loading projects...
              </div>
            ) : projects.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                <FolderGit2 className="h-12 w-12 mx-auto mb-3 text-gray-400" />
                <p className="font-medium">No projects analyzed yet</p>
                <p className="text-sm mt-1">Start by analyzing your first repository</p>
                <Button className="mt-4" onClick={() => router.push('/analyze')}>
                  Analyze Project
                </Button>
              </div>
            ) : (
              <div className="space-y-4">
                {projects.map((project) => (
                  <div
                    key={project.id}
                    className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50 cursor-pointer transition-colors"
                    onClick={() => router.push(`/projects/${project.id}`)}
                  >
                    <div className="flex-1">
                      <div className="flex items-center space-x-2">
                        <h3 className="font-medium text-gray-900">
                          {project.repository_owner}/{project.repository_name}
                        </h3>
                        {project.primary_language && (
                          <Badge variant="outline" className="text-xs">
                            {project.primary_language}
                          </Badge>
                        )}
                      </div>
                      <p className="text-sm text-gray-600 mt-1 line-clamp-1">
                        {project.description || 'No description available'}
                      </p>
                    </div>
                    <div className="ml-4">
                      {project.analysis_result?.overall_summary?.status &&
                        getStatusBadge(project.analysis_result.overall_summary.status)}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        {/* What is BuildReady */}
        <Card>
          <CardHeader>
            <CardTitle>About BuildReady</CardTitle>
          </CardHeader>
          <CardContent className="prose prose-sm max-w-none">
            <p className="text-gray-600">
              BuildReady is an AI-powered project readiness assistant that helps developers ensure 
              their projects are production-ready before publishing. We analyze your GitHub repositories 
              to identify missing documentation, structural issues, and provide actionable recommendations.
            </p>
            <ul className="text-gray-600 mt-3 space-y-1">
              <li>✓ Automated README quality assessment</li>
              <li>✓ Repository structure validation</li>
              <li>✓ AI-powered project insights</li>
              <li>✓ Deployment verification</li>
              <li>✓ Demo script generation</li>
            </ul>
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
}