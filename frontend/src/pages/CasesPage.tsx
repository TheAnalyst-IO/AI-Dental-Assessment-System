import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FolderOpen, Plus, Search, Trash2 } from 'lucide-react';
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
import type { CaseRead, VirtualDentalCaseRead } from '../types/api';

export function CasesPage() {
  const [cases, setCases] = useState<CaseRead[]>([]);
  const [virtualCases, setVirtualCases] = useState<VirtualDentalCaseRead[]>([]);
  const [query, setQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('all');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Create form
  const [showCreate, setShowCreate] = useState(false);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [virtualCaseId, setVirtualCaseId] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const loadCases = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.listCases({ q: query, status: statusFilter });
      setCases(data);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Unable to load cases.');
    } finally {
      setLoading(false);
    }
  }, [query, statusFilter]);

  useEffect(() => {
    loadCases();
  }, [loadCases]);

  useEffect(() => {
    api.listVirtualCases().then(setVirtualCases).catch(() => null);
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title.trim()) return;
    setSubmitting(true);
    setError(null);
    try {
      await api.createCase({
        title: title.trim(),
        description: description.trim() || undefined,
        virtual_case_id: virtualCaseId ? Number(virtualCaseId) : null,
      });
      setTitle('');
      setDescription('');
      setVirtualCaseId('');
      setShowCreate(false);
      await loadCases();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to create case.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id: number) => {
    setError(null);
    try {
      await api.deleteCase(id);
      await loadCases();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to delete case.');
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Case History"
        subtitle="Manage fictional academic case records, search, filter, and review linked images and notes."
        action={
          <button
            type="button"
            onClick={() => setShowCreate((prev) => !prev)}
            className="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-sky-700"
          >
            <Plus className="h-4 w-4" />
            New Case
          </button>
        }
      />

      {showCreate ? (
        <Card className="p-5">
          <h2 className="mb-3 text-sm font-semibold text-slate-900">Create Academic Case (No PII)</h2>
          <form onSubmit={handleCreate} className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <label className="block text-xs font-medium text-slate-700">
              Case title
              <input
                type="text"
                required
                minLength={2}
                placeholder="e.g., Lower Molar Demonstration Case"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </label>
            <label className="block text-xs font-medium text-slate-700">
              Optional simulated virtual case
              <select
                value={virtualCaseId}
                onChange={(e) => setVirtualCaseId(e.target.value)}
                className="mt-1 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
              >
                <option value="">None</option>
                {virtualCases.map((vc) => (
                  <option key={vc.id} value={vc.id}>
                    {vc.code} — {vc.title}
                  </option>
                ))}
              </select>
            </label>
            <label className="block text-xs font-medium text-slate-700 md:col-span-2">
              Description
              <textarea
                rows={2}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Brief non-identifying academic description..."
                className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </label>
            <div className="flex gap-2 md:col-span-2">
              <button
                type="submit"
                disabled={submitting}
                className="rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white hover:bg-sky-700 disabled:opacity-50"
              >
                {submitting ? 'Creating...' : 'Create Case'}
              </button>
              <button
                type="button"
                onClick={() => setShowCreate(false)}
                className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
              >
                Cancel
              </button>
            </div>
          </form>
        </Card>
      ) : null}

      {/* Search & Filters */}
      <Card className="p-4">
        <div className="flex flex-col gap-3 sm:flex-row">
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="search"
              placeholder="Search by title, description, or reference ID..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              className="w-full rounded-lg border border-slate-300 py-2 pl-9 pr-3 text-sm focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
            />
          </div>
          <select
            aria-label="Filter by status"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700"
          >
            <option value="all">All statuses</option>
            <option value="draft">Draft</option>
            <option value="assessed">Assessed</option>
            <option value="reviewed">Reviewed</option>
            <option value="archived">Archived</option>
          </select>
        </div>
      </Card>

      {error ? (
        <StatusNotice tone="error" title="Error loading cases">{error}</StatusNotice>
      ) : null}

      {loading ? (
        <LoadingState label="Loading saved cases..." />
      ) : cases.length === 0 ? (
        <EmptyState
          icon={<FolderOpen className="h-5 w-5" />}
          title="No matching cases found"
          description="Create a new academic case or adjust your search/status filter."
        />
      ) : (
        <Card className="overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50">
                <tr className="border-b border-slate-200 text-xs font-medium uppercase tracking-wide text-slate-500">
                  <th className="px-4 py-3">Reference</th>
                  <th className="px-4 py-3">Title</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Updated</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {cases.map((c) => (
                  <tr key={c.id} className="hover:bg-slate-50/70">
                    <td className="tabular-nums px-4 py-3 font-mono text-xs text-sky-700">
                      <Link to={`/cases/${c.id}`} className="font-semibold hover:underline">
                        {c.case_reference}
                      </Link>
                    </td>
                    <td className="px-4 py-3">
                      <Link to={`/cases/${c.id}`} className="font-medium text-slate-900 hover:text-sky-700">
                        {c.title}
                      </Link>
                      {c.description ? (
                        <p className="mt-0.5 line-clamp-1 text-xs text-slate-500">{c.description}</p>
                      ) : null}
                    </td>
                    <td className="px-4 py-3">
                      <Badge tone={statusTone(c.status)}>{c.status}</Badge>
                    </td>
                    <td className="px-4 py-3 text-xs text-slate-500">{formatDate(c.updated_at)}</td>
                    <td className="px-4 py-3 text-right">
                      <div className="inline-flex items-center gap-2">
                        <Link
                          to={`/cases/${c.id}`}
                          className="rounded-md border border-sky-200 bg-sky-50 px-2.5 py-1 text-xs font-medium text-sky-700 hover:bg-sky-100"
                        >
                          Open
                        </Link>
                        <button
                          type="button"
                          onClick={() => handleDelete(c.id)}
                          aria-label={`Delete case ${c.case_reference}`}
                          className="rounded-md p-1.5 text-slate-400 hover:bg-rose-50 hover:text-rose-600"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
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
