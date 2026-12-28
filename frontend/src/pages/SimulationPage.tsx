import { useEffect, useState } from 'react';
import { Info, Sparkles } from 'lucide-react';
import { DENTAL_ARCH_TEETH, DentalArchSvg } from '../components/DentalArchSvg';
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
import type { VirtualDentalCaseRead } from '../types/api';

export function SimulationPage() {
  const [cases, setCases] = useState<VirtualDentalCaseRead[]>([]);
  const [activeCaseId, setActiveCaseId] = useState<number | null>(null);
  const [selectedToothCode, setSelectedToothCode] = useState<string>('36');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .listVirtualCases()
      .then((data) => {
        setCases(data);
        if (data.length > 0) {
          setActiveCaseId(data[0].id);
          setSelectedToothCode(data[0].tooth_code);
        }
      })
      .catch((err: unknown) => setError(err instanceof Error ? err.message : 'Unable to load virtual cases.'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingState label="Loading simulated educational cases..." />;
  if (error) {
    return (
      <div className="space-y-4">
        <PageHeader title="Virtual Dental Simulation" subtitle="Interactive 2D educational dental arch." />
        <StatusNotice tone="error" title="Failed to load virtual cases">{error}</StatusNotice>
      </div>
    );
  }

  const activeCase = cases.find((c) => c.id === activeCaseId) || null;
  const selectedTooth =
    DENTAL_ARCH_TEETH.find((t) => t.code === selectedToothCode) || DENTAL_ARCH_TEETH[0];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Virtual Dental Simulation"
        subtitle="Interactive 2D educational diagram illustrating tooth anatomy and simulated caries stages."
        action={<Badge tone="amber">Simulated / Educational Examples Only</Badge>}
      />

      <StatusNotice tone="info" title="Important Educational Distinction">
        All demonstration cases below are <strong>synthetic educational examples</strong>, not real patient
        records or clinical evidence. The candidate AI dataset (<code>d</code> / <code>D</code> labels) does{' '}
        <strong>not</strong> provide disease severity labels, exact lesion segmentation, or FDI tooth numbers.
      </StatusNotice>

      {/* Case Switcher */}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {cases.map((vc) => {
          const isActive = vc.id === activeCaseId;
          return (
            <button
              key={vc.id}
              type="button"
              onClick={() => {
                setActiveCaseId(vc.id);
                setSelectedToothCode(vc.tooth_code);
              }}
              className={`rounded-xl border p-4 text-left transition ${
                isActive
                  ? 'border-sky-500 bg-sky-50/70 shadow-sm ring-1 ring-sky-200'
                  : 'border-clinical-border bg-white hover:border-sky-300'
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <Badge tone={statusTone(vc.condition_category)}>
                  {formatStatusLabel(vc.condition_category)}
                </Badge>
                <span className="text-[11px] font-medium text-amber-700">Simulated</span>
              </div>
              <p className="mt-2 text-sm font-semibold text-slate-900">{vc.title.replace(' (Simulated)', '')}</p>
              <p className="mt-1 text-xs text-slate-500">
                Tooth {vc.tooth_code} • {vc.affected_surface}
              </p>
            </button>
          );
        })}
      </div>

      {/* Arch + Inspector */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card className="p-5 lg:col-span-2">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-sm font-semibold text-slate-900">Interactive 2D Dental Arch</h2>
              <p className="text-xs text-slate-500">Click or press Enter on any tooth to inspect anatomy info</p>
            </div>
            <div className="flex flex-wrap gap-2 text-[11px] text-slate-600">
              <span className="inline-flex items-center gap-1"><span className="h-2.5 w-2.5 rounded-full bg-emerald-500" />Healthy</span>
              <span className="inline-flex items-center gap-1"><span className="h-2.5 w-2.5 rounded-full bg-amber-500" />Early example</span>
              <span className="inline-flex items-center gap-1"><span className="h-2.5 w-2.5 rounded-full bg-orange-500" />Suspected localized</span>
              <span className="inline-flex items-center gap-1"><span className="h-2.5 w-2.5 rounded-full bg-rose-600" />Advanced example</span>
            </div>
          </div>
          <DentalArchSvg
            selectedToothCode={selectedToothCode}
            highlightedToothCode={activeCase?.tooth_code}
            highlightedCondition={activeCase?.condition_category}
            onSelectTooth={setSelectedToothCode}
          />
        </Card>

        <div className="space-y-4">
          <Card className="p-5">
            <div className="mb-3 flex items-center gap-2">
              <Info className="h-4 w-4 text-sky-600" />
              <h2 className="text-sm font-semibold text-slate-900">Selected Tooth Anatomy</h2>
            </div>
            <p className="text-lg font-semibold text-slate-900">
              Tooth {selectedTooth.code} — {selectedTooth.name}
            </p>
            <div className="mt-2 flex gap-2">
              <Badge tone="sky">{selectedTooth.arch === 'upper' ? 'Maxillary' : 'Mandibular'}</Badge>
              <Badge tone="slate">{selectedTooth.group}</Badge>
            </div>
            <p className="mt-3 text-sm leading-relaxed text-slate-600">{selectedTooth.anatomyNote}</p>
          </Card>

          {activeCase ? (
            <Card className="p-5">
              <div className="mb-2 flex items-center justify-between gap-2">
                <div className="flex items-center gap-1.5">
                  <Sparkles className="h-4 w-4 text-amber-600" />
                  <h2 className="text-sm font-semibold text-slate-900">Active Simulated Case</h2>
                </div>
                <Badge tone="amber">Simulated</Badge>
              </div>
              <p className="text-sm font-semibold text-slate-900">{activeCase.title}</p>
              <p className="mt-1 text-xs font-medium text-sky-700">{activeCase.severity_label}</p>
              <p className="mt-3 text-sm leading-relaxed text-slate-600">{activeCase.educational_summary}</p>
              <div className="mt-3 space-y-1 border-t border-slate-100 pt-3 text-xs text-slate-500">
                <p>Case code: <code className="text-slate-700">{activeCase.code}</code></p>
                <p>Surface: {activeCase.affected_surface}</p>
                <p>Reference: {activeCase.reference_source}</p>
              </div>
            </Card>
          ) : null}
        </div>
      </div>
    </div>
  );
}
