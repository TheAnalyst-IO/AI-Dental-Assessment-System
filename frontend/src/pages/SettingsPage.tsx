import { useEffect, useState } from 'react';
import { RefreshCw, Server } from 'lucide-react';
import { Badge, Card, LoadingState, PageHeader, StatusNotice } from '../components/UiPrimitives';
import { api } from '../services/api';
import type { HealthRead, ModelStatusRead } from '../types/api';

export function SettingsPage() {
  const [health, setHealth] = useState<HealthRead | null>(null);
  const [model, setModel] = useState<ModelStatusRead | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const checkStatus = async () => {
    setLoading(true);
    setError(null);
    try {
      const [h, m] = await Promise.all([api.getHealth(), api.getModelStatus()]);
      setHealth(h);
      setModel(m);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Could not reach backend.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    checkStatus();
  }, []);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Settings & System Status"
        subtitle="Read-only local runtime diagnostics and API configuration overview."
        action={
          <button
            type="button"
            onClick={checkStatus}
            className="inline-flex items-center gap-2 rounded-lg border border-clinical-border bg-white px-3.5 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            <RefreshCw className="h-4 w-4" />
            Refresh Status
          </button>
        }
      />

      {loading ? (
        <LoadingState label="Checking backend connectivity..." />
      ) : error ? (
        <StatusNotice tone="error" title="Backend unreachable">
          {error}
        </StatusNotice>
      ) : (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <Card className="p-6">
            <div className="mb-4 flex items-center gap-2">
              <Server className="h-5 w-5 text-sky-600" />
              <h2 className="text-base font-semibold text-slate-900">Backend API Health</h2>
            </div>
            <dl className="space-y-3 text-sm">
              <div className="flex justify-between border-b border-slate-100 pb-2">
                <dt className="text-slate-500">API Base Path</dt>
                <dd className="font-mono text-xs text-slate-800">{api.apiBase}</dd>
              </div>
              <div className="flex justify-between border-b border-slate-100 pb-2">
                <dt className="text-slate-500">Service Status</dt>
                <dd>
                  <Badge tone={health?.status === 'ok' ? 'emerald' : 'rose'}>
                    {health?.status || 'unknown'}
                  </Badge>
                </dd>
              </div>
              <div className="flex justify-between border-b border-slate-100 pb-2">
                <dt className="text-slate-500">Database Connected</dt>
                <dd>
                  <Badge tone={health?.database_connected ? 'emerald' : 'rose'}>
                    {health?.database_connected ? 'Connected' : 'Disconnected'}
                  </Badge>
                </dd>
              </div>
              <div className="flex justify-between border-b border-slate-100 pb-2">
                <dt className="text-slate-500">Environment</dt>
                <dd className="font-medium text-slate-800">{health?.environment}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">Application Version</dt>
                <dd className="tabular-nums font-medium text-slate-800">{health?.version}</dd>
              </div>
            </dl>
          </Card>

          <Card className="p-6">
            <h2 className="mb-4 text-base font-semibold text-slate-900">AI Inference Configuration</h2>
            <dl className="space-y-3 text-sm">
              <div className="flex justify-between border-b border-slate-100 pb-2">
                <dt className="text-slate-500">Model Available</dt>
                <dd>
                  <Badge tone={model?.available ? 'emerald' : 'amber'}>
                    {model?.available ? 'Yes' : 'No (Unavailable)'}
                  </Badge>
                </dd>
              </div>
              <div className="flex justify-between border-b border-slate-100 pb-2">
                <dt className="text-slate-500">Registry Status</dt>
                <dd className="font-mono text-xs text-slate-800">{model?.status}</dd>
              </div>
              <div className="flex justify-between border-b border-slate-100 pb-2">
                <dt className="text-slate-500">Active Version</dt>
                <dd className="font-medium text-slate-800">{model?.active_model_version || 'None'}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">Evaluation Metrics</dt>
                <dd className="text-xs text-slate-500">
                  {model?.evaluation_metrics ? 'Verified Phase 7 metrics loaded' : 'Not loaded (model unavailable)'}
                </dd>
              </div>
            </dl>
            <p className="mt-4 text-xs text-slate-500">{model?.message}</p>
          </Card>
        </div>
      )}

      <StatusNotice tone="info" title="Privacy & Security Defaults">
        Uploaded photographs and generated PDF reports are stored outside publicly served frontend folders,
        referenced using UUID filenames, and accessed only through validated API endpoints. No patient PII is
        collected.
      </StatusNotice>
    </div>
  );
}
