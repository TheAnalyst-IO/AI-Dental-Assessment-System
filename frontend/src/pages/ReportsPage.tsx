import { useCallback, useEffect, useState } from 'react';
import { Download, FileText, Plus } from 'lucide-react';
import {
  Badge,
  Card,
  EmptyState,
  LoadingState,
  PageHeader,
  StatusNotice,
  formatBytes,
  formatDate,
} from '../components/UiPrimitives';
import { api } from '../services/api';
import type { CaseRead, ReportRead } from '../types/api';

export function ReportsPage() {
  const [reports, setReports] = useState<ReportRead[]>([]);
  const [cases, setCases] = useState<CaseRead[]>([]);
  const [selectedCaseId, setSelectedCaseId] = useState('');
  const [includeImage, setIncludeImage] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [r, c] = await Promise.all([api.listReports(), api.listCases()]);
      setReports(r);
      setCases(c);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Unable to load reports.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedCaseId) return;
    setGenerating(true);
    setError(null);
    setNotice(null);
    try {
      const created = await api.createReport({
        case_id: Number(selectedCaseId),
        include_original_image: includeImage,
      });
      setReports((prev) => [created, ...prev]);
      setNotice(`Report generated: ${created.report_filename}`);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Report generation failed.');
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Reports"
        subtitle="Generate and download academic PDF reports via ReportLab — never includes fabricated AI output."
      />

      <Card className="p-5">
        <h2 className="mb-3 text-sm font-semibold text-slate-900">Generate New PDF Report</h2>
        <form onSubmit={handleGenerate} className="flex flex-col gap-3 md:flex-row md:items-end">
          <label className="flex-1 text-xs font-medium text-slate-700">
            Select case
            <select
              value={selectedCaseId}
              onChange={(e) => setSelectedCaseId(e.target.value)}
              required
              className="mt-1 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="">Choose a saved case...</option>
              {cases.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.case_reference} — {c.title}
                </option>
              ))}
            </select>
          </label>
          <label className="inline-flex items-center gap-2 pb-2 text-xs font-medium text-slate-700">
            <input
              type="checkbox"
              checked={includeImage}
              onChange={(e) => setIncludeImage(e.target.checked)}
              className="h-4 w-4 rounded border-slate-300 accent-sky-600"
            />
            Include original image
          </label>
          <button
            type="submit"
            disabled={!selectedCaseId || generating}
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white hover:bg-sky-700 disabled:opacity-50"
          >
            <Plus className="h-4 w-4" />
            {generating ? 'Generating...' : 'Generate PDF'}
          </button>
        </form>
      </Card>

      {error ? <StatusNotice tone="error" title="Report error">{error}</StatusNotice> : null}
      {notice ? <StatusNotice tone="success" title="PDF generated">{notice}</StatusNotice> : null}

      {loading ? (
        <LoadingState label="Loading generated reports..." />
      ) : reports.length === 0 ? (
        <EmptyState
          icon={<FileText className="h-5 w-5" />}
          title="No PDF reports generated yet"
          description="Select a saved case above to create a structured academic PDF report with model details (when available) and non-diagnostic disclaimers."
        />
      ) : (
        <Card className="overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50">
                <tr className="border-b border-slate-200 text-xs font-medium uppercase tracking-wide text-slate-500">
                  <th className="px-4 py-3">Report File</th>
                  <th className="px-4 py-3">Case ID</th>
                  <th className="px-4 py-3">AI Predictions</th>
                  <th className="px-4 py-3">Size</th>
                  <th className="px-4 py-3">Generated</th>
                  <th className="px-4 py-3 text-right">Download</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {reports.map((r) => (
                  <tr key={r.id} className="hover:bg-slate-50/70">
                    <td className="px-4 py-3 font-mono text-xs text-slate-800">{r.report_filename}</td>
                    <td className="tabular-nums px-4 py-3 text-xs text-slate-600">#{r.case_id}</td>
                    <td className="px-4 py-3">
                      <Badge tone={r.includes_ai_predictions ? 'emerald' : 'amber'}>
                        {r.includes_ai_predictions ? 'Included' : 'Unavailable'}
                      </Badge>
                    </td>
                    <td className="tabular-nums px-4 py-3 text-xs text-slate-600">{formatBytes(r.file_size_bytes)}</td>
                    <td className="px-4 py-3 text-xs text-slate-500">{formatDate(r.generated_at)}</td>
                    <td className="px-4 py-3 text-right">
                      <a
                        href={api.reportDownloadUrl(r.id)}
                        className="inline-flex items-center gap-1 rounded-md border border-sky-200 bg-sky-50 px-3 py-1 text-xs font-medium text-sky-700 hover:bg-sky-100"
                      >
                        <Download className="h-3.5 w-3.5" />
                        Download
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}
    </div>
  );
}
