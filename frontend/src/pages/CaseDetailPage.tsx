import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, Download, FileText, Trash2 } from 'lucide-react';
import {
  Badge,
  Card,
  LoadingState,
  PageHeader,
  StatusNotice,
  formatBytes,
  formatDate,
  formatStatusLabel,
  statusTone,
} from '../components/UiPrimitives';
import { api } from '../services/api';
import type { CaseDetailRead, ReportRead } from '../types/api';

export function CaseDetailPage() {
  const { id } = useParams<{ id: string }>();
  const caseId = Number(id);
  const [detail, setDetail] = useState<CaseDetailRead | null>(null);
  const [reports, setReports] = useState<ReportRead[]>([]);
  const [noteAuthor, setNoteAuthor] = useState('Reviewer');
  const [noteText, setNoteText] = useState('');
  const [generating, setGenerating] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    if (!Number.isFinite(caseId)) return;
    setLoading(true);
    setError(null);
    try {
      const [c, r] = await Promise.all([api.getCase(caseId), api.listReports(caseId)]);
      setDetail(c);
      setReports(r);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Unable to load case.');
    } finally {
      setLoading(false);
    }
  }, [caseId]);

  useEffect(() => {
    load();
  }, [load]);

  const handleAddNote = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!noteText.trim()) return;
    setError(null);
    try {
      await api.addNote(caseId, { author_label: noteAuthor.trim() || 'Reviewer', note_text: noteText.trim() });
      setNoteText('');
      await load();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to add note.');
    }
  };

  const handleDeleteNote = async (noteId: number) => {
    try {
      await api.deleteNote(caseId, noteId);
      await load();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to delete note.');
    }
  };

  const handleGenerateReport = async () => {
    setGenerating(true);
    setStatusMessage(null);
    setError(null);
    try {
      const report = await api.createReport({
        case_id: caseId,
        include_original_image: true,
        condition_key: detail?.virtual_case?.condition_category || undefined,
      });
      setReports((prev) => [report, ...prev]);
      setStatusMessage(`PDF report generated: ${report.report_filename}`);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Report generation failed.');
    } finally {
      setGenerating(false);
    }
  };

  if (loading) return <LoadingState label="Loading case details..." />;
  if (error && !detail) {
    return (
      <div className="space-y-4">
        <Link to="/cases" className="inline-flex items-center gap-1.5 text-sm text-sky-700 hover:underline">
          <ArrowLeft className="h-4 w-4" /> Back to Case History
        </Link>
        <StatusNotice tone="error" title="Case could not be loaded">{error}</StatusNotice>
      </div>
    );
  }
  if (!detail) return null;

  return (
    <div className="space-y-6">
      <Link to="/cases" className="inline-flex items-center gap-1.5 text-xs font-medium text-sky-700 hover:underline">
        <ArrowLeft className="h-3.5 w-3.5" /> Back to Case History
      </Link>

      <PageHeader
        title={detail.title}
        subtitle={`Reference ID: ${detail.case_reference} • Created ${formatDate(detail.created_at)}`}
        action={
          <button
            type="button"
            disabled={generating}
            onClick={handleGenerateReport}
            className="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-sky-700 disabled:opacity-50"
          >
            <FileText className="h-4 w-4" />
            {generating ? 'Generating PDF...' : 'Generate PDF Report'}
          </button>
        }
      />

      {error ? <StatusNotice tone="error" title="Action error">{error}</StatusNotice> : null}
      {statusMessage ? <StatusNotice tone="success" title="Report ready">{statusMessage}</StatusNotice> : null}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="space-y-6 lg:col-span-2">
          <Card className="p-5">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-sm font-semibold text-slate-900">Case Summary</h2>
              <Badge tone={statusTone(detail.status)}>{formatStatusLabel(detail.status)}</Badge>
            </div>
            <p className="text-sm text-slate-700">{detail.description || 'No description provided.'}</p>
            {detail.virtual_case ? (
              <div className="mt-4 rounded-lg border border-amber-200 bg-amber-50/70 p-3 text-xs text-amber-900">
                <p className="font-semibold">
                  Linked Simulated Case: {detail.virtual_case.title} ({detail.virtual_case.code})
                </p>
                <p className="mt-1">{detail.virtual_case.educational_summary}</p>
              </div>
            ) : null}
          </Card>

          <Card className="p-5">
            <h2 className="mb-3 text-sm font-semibold text-slate-900">
              Uploaded Images ({detail.images.length})
            </h2>
            {detail.images.length === 0 ? (
              <p className="text-xs text-slate-500">No images attached yet.</p>
            ) : (
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                {detail.images.map((img) => (
                  <div key={img.id} className="overflow-hidden rounded-lg border border-slate-200">
                    <img
                      src={api.imageContentUrl(img.id)}
                      alt={img.original_filename}
                      className="h-44 w-full bg-slate-100 object-contain"
                    />
                    <div className="bg-slate-50 p-2.5 text-xs text-slate-600">
                      <p className="truncate font-medium text-slate-800">{img.original_filename}</p>
                      <p className="tabular-nums mt-0.5">{img.width_px}×{img.height_px} px • {formatBytes(img.file_size_bytes)}</p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </Card>

          <Card className="p-5">
            <h2 className="mb-3 text-sm font-semibold text-slate-900">
              Assessment Records ({detail.assessments.length})
            </h2>
            {detail.assessments.length === 0 ? (
              <p className="text-xs text-slate-500">No assessments recorded for this case.</p>
            ) : (
              <div className="space-y-3">
                {detail.assessments.map((a) => (
                  <div key={a.id} className="rounded-lg border border-slate-200 p-3 text-sm">
                    <div className="mb-1 flex items-center justify-between">
                      <span className="font-medium text-slate-900">Assessment #{a.id}</span>
                      <Badge tone={statusTone(a.status)}>{formatStatusLabel(a.status)}</Badge>
                    </div>
                    <p className="text-xs text-slate-700">{a.summary}</p>
                    <p className="mt-1 text-[11px] text-slate-500">{formatDate(a.created_at)}</p>
                  </div>
                ))}
              </div>
            )}
          </Card>
        </div>

        <div className="space-y-6">
          {/* Notes */}
          <Card className="p-5">
            <h2 className="mb-3 text-sm font-semibold text-slate-900">Notes ({detail.notes.length})</h2>
            <form onSubmit={handleAddNote} className="mb-4 space-y-2.5">
              <input
                type="text"
                value={noteAuthor}
                onChange={(e) => setNoteAuthor(e.target.value)}
                placeholder="Reviewer label"
                className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-xs"
              />
              <textarea
                rows={3}
                value={noteText}
                onChange={(e) => setNoteText(e.target.value)}
                placeholder="Add non-PII educational note..."
                className="w-full rounded-lg border border-slate-300 px-3 py-1.5 text-xs"
              />
              <button
                type="submit"
                disabled={!noteText.trim()}
                className="w-full rounded-lg bg-sky-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-sky-700 disabled:opacity-50"
              >
                Add Note
              </button>
            </form>
            <div className="space-y-2">
              {detail.notes.map((n) => (
                <div key={n.id} className="rounded-lg border border-slate-200 bg-slate-50 p-2.5 text-xs">
                  <div className="flex items-start justify-between gap-2">
                    <span className="font-semibold text-slate-800">{n.author_label}</span>
                    <button
                      type="button"
                      onClick={() => handleDeleteNote(n.id)}
                      aria-label="Delete note"
                      className="text-slate-400 hover:text-rose-600"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                  <p className="mt-1 text-slate-700">{n.note_text}</p>
                  <p className="mt-1 text-[10px] text-slate-400">{formatDate(n.created_at)}</p>
                </div>
              ))}
            </div>
          </Card>

          {/* Reports */}
          <Card className="p-5">
            <h2 className="mb-3 text-sm font-semibold text-slate-900">PDF Reports ({reports.length})</h2>
            {reports.length === 0 ? (
              <p className="text-xs text-slate-500">No reports generated yet for this case.</p>
            ) : (
              <ul className="space-y-2">
                {reports.map((r) => (
                  <li key={r.id} className="flex items-center justify-between gap-2 rounded-lg border border-slate-200 p-2.5 text-xs">
                    <div className="min-w-0">
                      <p className="truncate font-medium text-slate-800">{r.report_filename}</p>
                      <p className="tabular-nums text-[11px] text-slate-500">
                        {formatBytes(r.file_size_bytes)} • AI: {r.includes_ai_predictions ? 'Included' : 'Unavailable'}
                      </p>
                    </div>
                    <a
                      href={api.reportDownloadUrl(r.id)}
                      className="inline-flex shrink-0 items-center gap-1 rounded-md border border-sky-200 bg-sky-50 px-2.5 py-1 font-medium text-sky-700 hover:bg-sky-100"
                    >
                      <Download className="h-3.5 w-3.5" />
                      PDF
                    </a>
                  </li>
                ))}
              </ul>
            )}
          </Card>
        </div>
      </div>
    </div>
  );
}
