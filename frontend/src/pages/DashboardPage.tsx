import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Activity,
  ArrowRight,
  Cpu,
  FileText,
  FolderOpen,
  ScanSearch,
  Sparkles,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  Badge,
  Card,
  EmptyState,
  LoadingState,
  PageHeader,
  StatusNotice,
  formatDate,
  statusTone,
} from '../components/UiPrimitives';
import { api } from '../services/api';
import type { DashboardSummaryRead } from '../types/api';

export function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummaryRead | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    api
      .getDashboardSummary()
      .then((data) => {
        if (active) setSummary(data);
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : 'Unable to load dashboard summary.');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  if (loading) return <LoadingState label="Loading live dashboard metrics..." />;

  if (error || !summary) {
    return (
      <div className="space-y-4">
        <PageHeader title="Dashboard" subtitle="System overview powered directly by backend records." />
        <StatusNotice tone="error" title="Backend connection unavailable">
          {error || 'No summary returned.'} Make sure FastAPI is running on{' '}
          <code className="rounded bg-rose-100 px-1 py-0.5 text-xs">http://127.0.0.1:8000</code>.
        </StatusNotice>
      </div>
    );
  }

  const metrics = [
    { label: 'Saved Cases', value: summary.total_cases, icon: FolderOpen, hint: 'Persisted in database' },
    { label: 'Image Assessments', value: summary.total_assessments, icon: ScanSearch, hint: 'Honest run records' },
    { label: 'Virtual Cases', value: summary.total_virtual_cases, icon: Sparkles, hint: 'Simulated educational' },
    { label: 'Generated Reports', value: summary.total_reports, icon: FileText, hint: 'Downloadable PDFs' },
  ];

  const chartData = [
    { name: 'Cases', count: summary.total_cases },
    { name: 'Images', count: summary.total_images },
    { name: 'Assess.', count: summary.total_assessments },
    { name: 'Virtual', count: summary.total_virtual_cases },
    { name: 'Reports', count: summary.total_reports },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Dashboard"
        subtitle="Live academic workspace metrics — all counts reflect real database records."
        action={
          <Link
            to="/assessment"
            className="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-sm font-medium text-white shadow-sm transition hover:bg-sky-700"
          >
            <ScanSearch className="h-4 w-4" />
            New Image Assessment
          </Link>
        }
      />

      {/* AI Model Availability Banner */}
      <StatusNotice
        tone={summary.ai_model.available ? 'success' : 'warning'}
        title={
          summary.ai_model.available
            ? `AI Model Ready: ${summary.ai_model.active_model_name} (${summary.ai_model.active_model_version})`
            : 'AI Model Not Yet Available'
        }
      >
        <p>{summary.ai_model.message}</p>
        {!summary.ai_model.available ? (
          <p className="mt-1 text-xs">
            Evaluation metrics are intentionally withheld until a model is trained and verified on an audited split of Zenodo{' '}
            <code className="rounded bg-amber-100 px-1">10.5281/zenodo.14827784</code>.
          </p>
        ) : null}
      </StatusNotice>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {metrics.map(({ label, value, icon: Icon, hint }) => (
          <Card key={label} className="p-5">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
                <p className="tabular-nums mt-2 text-3xl font-semibold text-slate-900">{value}</p>
                <p className="mt-1 text-xs text-slate-500">{hint}</p>
              </div>
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-sky-50 text-sky-600">
                <Icon className="h-5 w-5" />
              </div>
            </div>
          </Card>
        ))}
      </div>

      {/* Main Grid */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card className="p-5 lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold text-slate-900">Workspace Record Counts</h2>
              <p className="text-xs text-slate-500">Live totals directly from SQLAlchemy database tables</p>
            </div>
            <Activity className="h-4 w-4 text-sky-600" />
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis
                  dataKey="name"
                  interval={0}
                  tick={{ fontSize: 11, fill: '#475569' }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis allowDecimals={false} tick={{ fontSize: 12, fill: '#475569' }} axisLine={false} tickLine={false} />
                <Tooltip
                  cursor={{ fill: '#f0f7ff' }}
                  contentStyle={{ borderRadius: 10, border: '1px solid #dbe7f3', fontSize: 12 }}
                />
                <Bar dataKey="count" fill="#0284c7" radius={[6, 6, 0, 0]} maxBarSize={52} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className="p-5">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-900">AI Model Registry</h2>
            <Cpu className="h-4 w-4 text-sky-600" />
          </div>
          <dl className="space-y-3 text-sm">
            <div className="flex items-center justify-between border-b border-slate-100 pb-2">
              <dt className="text-slate-500">Status</dt>
              <dd>
                <Badge tone={summary.ai_model.available ? 'emerald' : 'amber'}>
                  {summary.ai_model.available ? 'Ready' : 'Not Available'}
                </Badge>
              </dd>
            </div>
            <div className="flex items-center justify-between border-b border-slate-100 pb-2">
              <dt className="text-slate-500">Version</dt>
              <dd className="font-medium text-slate-800">{summary.ai_model.active_model_version || 'None'}</dd>
            </div>
            <div className="flex items-center justify-between border-b border-slate-100 pb-2">
              <dt className="text-slate-500">Target Task</dt>
              <dd className="font-medium text-slate-800">Object Detection (D / d)</dd>
            </div>
            <div className="flex items-center justify-between">
              <dt className="text-slate-500">Evaluation Metrics</dt>
              <dd className="text-xs text-slate-500">
                {summary.ai_model.evaluation_metrics
                  ? 'Verified Phase 7 metrics loaded'
                  : 'Checkpoint not loaded locally'}
              </dd>
            </div>
          </dl>
          <div className="mt-5">
            <Link
              to="/research"
              className="inline-flex items-center gap-1.5 text-xs font-medium text-sky-700 hover:text-sky-800"
            >
              View verified dataset &amp; research details
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>
        </Card>
      </div>

      {/* Recent Case Activity */}
      <Card className="p-5">
        <div className="mb-4 flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-slate-900">Recent Case Activity</h2>
            <p className="text-xs text-slate-500">Fictional academic case IDs only — no patient PII stored</p>
          </div>
          <Link to="/cases" className="text-xs font-medium text-sky-700 hover:underline">
            View all cases
          </Link>
        </div>

        {summary.recent_cases.length === 0 ? (
          <EmptyState
            icon={<FolderOpen className="h-5 w-5" />}
            title="No saved cases yet"
            description="Create an academic case or upload an intraoral image on the Assessment page to populate case history."
            action={
              <Link
                to="/cases"
                className="rounded-lg border border-sky-200 bg-sky-50 px-3 py-1.5 text-xs font-medium text-sky-700 hover:bg-sky-100"
              >
                Create First Case
              </Link>
            }
          />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-100 text-xs font-medium uppercase tracking-wide text-slate-500">
                  <th className="py-2.5 pr-4">Reference ID</th>
                  <th className="py-2.5 pr-4">Title</th>
                  <th className="py-2.5 pr-4">Status</th>
                  <th className="py-2.5">Updated</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {summary.recent_cases.map((c) => (
                  <tr key={c.id} className="hover:bg-slate-50/70">
                    <td className="tabular-nums py-2.5 pr-4 font-mono text-xs text-sky-700">
                      <Link to={`/cases/${c.id}`} className="hover:underline">
                        {c.case_reference}
                      </Link>
                    </td>
                    <td className="py-2.5 pr-4 font-medium text-slate-900">{c.title}</td>
                    <td className="py-2.5 pr-4">
                      <Badge tone={statusTone(c.status)}>{c.status}</Badge>
                    </td>
                    <td className="py-2.5 text-xs text-slate-500">{formatDate(c.updated_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}
