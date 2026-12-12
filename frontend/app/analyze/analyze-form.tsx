'use client';

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Github, Loader2 } from 'lucide-react';
import { useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { api } from '@/lib/api';

export function AnalyzeForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [repoUrl, setRepoUrl] = useState(searchParams.get('repo') || '');
  const [deploymentUrl, setDeploymentUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleAnalyze = async () => {
    if (!repoUrl.trim()) {
      setError('Please enter a repository URL');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const result = await api.analyzeRepository({
        repository_url: repoUrl,
        deployment_url: deploymentUrl || undefined,
      });

      // Navigate to the project details page
      router.push(`/projects/${result.id}`);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to analyze repository';
      setError(errorMessage);
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Analyze Project</h1>
        <p className="text-gray-600 mt-1">
          Enter a public GitHub repository URL to get a comprehensive readiness analysis
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Repository Information</CardTitle>
          <CardDescription>
            Provide your GitHub repository URL and optional deployment URL
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <label className="text-sm font-medium text-gray-700">
              GitHub Repository URL *
            </label>
            <div className="relative">
              <Github className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
              <Input
                type="text"
                placeholder="https://github.com/username/repository"
                value={repoUrl}
                onChange={(e) => setRepoUrl(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && !loading && handleAnalyze()}
                className="pl-10"
                disabled={loading}
              />
            </div>
          </div>

          <div className="space-y-2">
            <label className="text-sm font-medium text-gray-700">
              Deployment URL (Optional)
            </label>
            <Input
              type="text"
              placeholder="https://your-app.vercel.app"
              value={deploymentUrl}
              onChange={(e) => setDeploymentUrl(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && !loading && handleAnalyze()}
              disabled={loading}
            />
            <p className="text-xs text-gray-500">
              If your project is deployed, we'll check its availability
            </p>
          </div>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded-md text-sm">
              {error}
            </div>
          )}

          <Button
            onClick={handleAnalyze}
            disabled={loading || !repoUrl.trim()}
            className="w-full"
            size="lg"
          >
            {loading ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Analyzing...
              </>
            ) : (
              'Analyze Repository'
            )}
          </Button>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>What We Check</CardTitle>
        </CardHeader>
        <CardContent>
          <ul className="space-y-2 text-sm text-gray-600">
            <li className="flex items-start">
              <span className="text-primary mr-2">•</span>
              <span>README documentation quality and completeness</span>
            </li>
            <li className="flex items-start">
              <span className="text-primary mr-2">•</span>
              <span>Repository structure and essential files</span>
            </li>
            <li className="flex items-start">
              <span className="text-primary mr-2">•</span>
              <span>Language-specific configuration files</span>
            </li>
            <li className="flex items-start">
              <span className="text-primary mr-2">•</span>
              <span>AI-powered project understanding and recommendations</span>
            </li>
            <li className="flex items-start">
              <span className="text-primary mr-2">•</span>
              <span>Deployment URL availability (if provided)</span>
            </li>
          </ul>
        </CardContent>
      </Card>
    </div>
  );
}
