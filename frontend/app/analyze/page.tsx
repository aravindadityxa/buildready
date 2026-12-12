import { Suspense } from 'react';
import { DashboardLayout } from '@/components/layout/dashboard-layout';
import { AnalyzeForm } from './analyze-form';
import { Loader2 } from 'lucide-react';

function AnalyzeFormFallback() {
  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div className="flex items-center justify-center py-12">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    </div>
  );
}

export default function AnalyzePage() {
  return (
    <DashboardLayout>
      <Suspense fallback={<AnalyzeFormFallback />}>
        <AnalyzeForm />
      </Suspense>
    </DashboardLayout>
  );
}
