'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { DashboardLayout } from '@/components/layout/dashboard-layout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { api, Project } from '@/lib/api';
import { FolderGit2, Trash2, ExternalLink, Clock } from 'lucide-react';

export default function ProjectsPage() {
  const router = useRouter();
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadProjects();
  }, []);

  const loadProjects = async () => {
    try {
      const data = await api.getProjects();
      setProjects(data.projects);
    } catch (error) {
      console.error('Failed to load projects:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number, e: React.MouseEvent) => {
    e.stopPropagation();
    
    if (!confirm('Are you sure you want to delete this project?')) {
      return;
    }

    try {
      await api.deleteProject(id);
      setProjects(projects.filter(p => p.id !== id));
    } catch (error) {
      console.error('Failed to delete project:', error);
      alert('Failed to delete project');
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
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">My Projects</h1>
            <p className="text-gray-600 mt-1">
              View and manage all your analyzed repositories
            </p>
          </div>
          <Button onClick={() => router.push('/analyze')}>
            Analyze New Project
          </Button>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>All Projects ({projects.length})</CardTitle>
            <CardDescription>
              Click on a project to view detailed analysis
            </CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="text-center py-12 text-gray-500">
                <Clock className="h-8 w-8 animate-spin mx-auto mb-2" />
                Loading projects...
              </div>
            ) : projects.length === 0 ? (
              <div className="text-center py-12 text-gray-500">
                <FolderGit2 className="h-16 w-16 mx-auto mb-4 text-gray-400" />
                <p className="text-lg font-medium">No projects yet</p>
                <p className="text-sm mt-1">Start by analyzing your first repository</p>
                <Button className="mt-4" onClick={() => router.push('/analyze')}>
                  Analyze Project
                </Button>
              </div>
            ) : (
              <div className="space-y-3">
                {projects.map((project) => (
                  <div
                    key={project.id}
                    className="flex items-center justify-between p-4 border rounded-lg hover:bg-gray-50 cursor-pointer transition-colors group"
                    onClick={() => router.push(`/projects/${project.id}`)}
                  >
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center space-x-2">
                        <FolderGit2 className="h-5 w-5 text-gray-400 flex-shrink-0" />
                        <h3 className="font-medium text-gray-900 truncate">
                          {project.repository_owner}/{project.repository_name}
                        </h3>
                        {project.primary_language && (
                          <Badge variant="outline" className="text-xs">
                            {project.primary_language}
                          </Badge>
                        )}
                      </div>
                      <p className="text-sm text-gray-600 mt-1 line-clamp-1 ml-7">
                        {project.description || 'No description available'}
                      </p>
                      <p className="text-xs text-gray-400 mt-1 ml-7">
                        Analyzed {new Date(project.created_at).toLocaleDateString()}
                      </p>
                    </div>
                    
                    <div className="flex items-center space-x-3 ml-4">
                      {project.deployment_url && (
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={(e) => {
                            e.stopPropagation();
                            if (project.deployment_url) {
                              window.open(project.deployment_url, '_blank');
                            }
                          }}
                          title="View deployment"
                        >
                          <ExternalLink className="h-4 w-4" />
                        </Button>
                      )}
                      
                      <div className="w-32">
                        {project.analysis_result?.overall_summary?.status &&
                          getStatusBadge(project.analysis_result.overall_summary.status)}
                      </div>
                      
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={(e) => handleDelete(project.id, e)}
                        className="opacity-0 group-hover:opacity-100 transition-opacity"
                      >
                        <Trash2 className="h-4 w-4 text-red-500" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </DashboardLayout>
  );
}