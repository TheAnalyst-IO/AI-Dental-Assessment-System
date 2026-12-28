import { useEffect, useState } from 'react';
import { ExternalLink, MessageSquarePlus, ShieldCheck, Stethoscope } from 'lucide-react';
import {
  Badge,
  Card,
  LoadingState,
  PageHeader,
  StatusNotice,
  formatStatusLabel,
  statusTone,
} from '../components/UiPrimitives';
import { api } from '../services/api';
import type { CaseRead, TreatmentInformationRead } from '../types/api';

export function TreatmentPlanningPage() {
  const [items, setItems] = useState<TreatmentInformationRead[]>([]);
  const [selectedKey, setSelectedKey] = useState<string>('early_caries');
  const [cases, setCases] = useState<CaseRead[]>([]);
  const [noteCaseId, setNoteCaseId] = useState<string>('');
  const [authorLabel, setAuthorLabel] = useState('Reviewer');
  const [noteText, setNoteText] = useState('');
  const [noteStatus, setNoteStatus] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([api.listTreatmentInfo(), api.listCases()])
      .then(([info, caseList]) => {
        setItems(info);
        setCases(caseList);
        if (info.length > 0 && !info.some((i) => i.condition_key === 'early_caries')) {
          setSelectedKey(info[0].condition_key);
        }
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : 'Unable to load educational content.'))
      .finally(() => setLoading(false));
  }, []);

  const handleSaveNote = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!noteCaseId || !noteText.trim()) return;
    setNoteStatus(null);
    try {
      await api.addNote(Number(noteCaseId), {
        author_label: authorLabel.trim() || 'Reviewer',
        note_text: noteText.trim(),
      });
      setNoteText('');
      setNoteStatus('Educational note saved to selected case.');
    } catch (err: unknown) {
      setNoteStatus(err instanceof Error ? `Error: ${err.message}` : 'Failed to save note.');
    }
  };

  if (loading) return <LoadingState label="Loading sourced educational pathways..." />;
  if (error) {
    return (
      <div className="space-y-4">
        <PageHeader title="Treatment Planning Support" subtitle="Educational dental care pathways." />
        <StatusNotice tone="error" title="Could not load educational references">{error}</StatusNotice>
      </div>
    );
  }

  const active = items.find((i) => i.condition_key === selectedKey) || items[0];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Treatment Planning Support"
        subtitle="General, source-attributed educational information — no prescriptions or autonomous clinical decisions."
      />

      <StatusNotice tone="warning" title="Professional Dental Assessment Required">
        Information on this page is strictly educational. It does <strong>not</strong> confirm a cavity, prescribe
        medications or dosages, or replace diagnosis and treatment planning by a licensed dentist.
      </StatusNotice>

      <div className="flex flex-wrap gap-2">
        {items.map((info) => {
          const isActive = info.condition_key === active?.condition_key;
          return (
            <button
              key={info.condition_key}
              type="button"
              onClick={() => setSelectedKey(info.condition_key)}
              className={`rounded-full border px-4 py-1.5 text-sm font-medium transition ${
                isActive
                  ? 'border-sky-600 bg-sky-600 text-white shadow-sm'
                  : 'border-clinical-border bg-white text-slate-700 hover:border-sky-300'
              }`}
            >
              {formatStatusLabel(info.condition_key)}
            </button>
          );
        })}
      </div>

      {active ? (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          <div className="space-y-6 lg:col-span-2">
            <Card className="p-6">
              <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <Stethoscope className="h-5 w-5 text-sky-600" />
                  <h2 className="text-lg font-semibold text-slate-900">{active.title}</h2>
                </div>
                <Badge tone={statusTone(active.condition_key)}>Educational Information</Badge>
              </div>
              <p className="text-sm leading-relaxed text-slate-700">{active.overview}</p>

              <div className="mt-6 grid grid-cols-1 gap-5 md:grid-cols-2">
                <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4">
                  <h3 className="text-sm font-semibold text-slate-900">General Care Considerations</h3>
                  <ul className="mt-2.5 list-disc space-y-1.5 pl-4 text-sm text-slate-700">
                    {active.general_care_options.map((opt, idx) => (
                      <li key={idx}>{opt}</li>
                    ))}
                  </ul>
                </div>

                <div className="rounded-xl border border-sky-200 bg-sky-50/50 p-4">
                  <h3 className="text-sm font-semibold text-slate-900">Pathway for Professional Evaluation</h3>
                  <ul className="mt-2.5 list-disc space-y-1.5 pl-4 text-sm text-slate-700">
                    {active.professional_pathway.map((step, idx) => (
                      <li key={idx}>{step}</li>
                    ))}
                  </ul>
                </div>
              </div>

              <div className="mt-5 rounded-xl border border-emerald-200 bg-emerald-50/40 p-4">
                <div className="flex items-center gap-1.5 text-sm font-semibold text-emerald-900">
                  <ShieldCheck className="h-4 w-4" />
                  Preventive Education Highlights
                </div>
                <ul className="mt-2 list-disc space-y-1 pl-4 text-sm text-slate-700">
                  {active.prevention_tips.map((tip, idx) => (
                    <li key={idx}>{tip}</li>
                  ))}
                </ul>
              </div>

              <div className="mt-5 flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-4 text-xs text-slate-600">
                <span>Source: <strong className="text-slate-800">{active.source_name}</strong></span>
                <a
                  href={active.source_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 font-medium text-sky-700 hover:underline"
                >
                  Open verified source
                  <ExternalLink className="h-3.5 w-3.5" />
                </a>
              </div>
            </Card>
          </div>

          {/* Record Case Note */}
          <Card className="h-fit p-5">
            <div className="mb-3 flex items-center gap-2">
              <MessageSquarePlus className="h-4 w-4 text-sky-600" />
              <h3 className="text-sm font-semibold text-slate-900">Record Note for a Case</h3>
            </div>
            <form onSubmit={handleSaveNote} className="space-y-3">
              <label className="block text-xs font-medium text-slate-700">
                Select saved case
                <select
                  value={noteCaseId}
                  onChange={(e) => setNoteCaseId(e.target.value)}
                  required
                  className="mt-1 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  <option value="">Choose a case...</option>
                  {cases.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.case_reference} — {c.title}
                    </option>
                  ))}
                </select>
              </label>
              <label className="block text-xs font-medium text-slate-700">
                Reviewer label (non-PII)
                <input
                  type="text"
                  value={authorLabel}
                  onChange={(e) => setAuthorLabel(e.target.value)}
                  className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
              <label className="block text-xs font-medium text-slate-700">
                Educational note
                <textarea
                  rows={4}
                  value={noteText}
                  onChange={(e) => setNoteText(e.target.value)}
                  required
                  placeholder="Record questions for professional dental review..."
                  className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </label>
              <button
                type="submit"
                disabled={!noteCaseId || !noteText.trim()}
                className="w-full rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white hover:bg-sky-700 disabled:opacity-50"
              >
                Save Note
              </button>
              {noteStatus ? <p className="text-xs font-medium text-sky-700">{noteStatus}</p> : null}
            </form>
          </Card>
        </div>
      ) : null}
    </div>
  );
}
