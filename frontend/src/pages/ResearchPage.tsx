import { BookOpen, Database, ExternalLink, ShieldAlert } from 'lucide-react';
import { Badge, Card, PageHeader, StatusNotice } from '../components/UiPrimitives';
import { CLINICAL_SOURCES, DATASET_METADATA, VERIFIED_PAPERS } from '../data/verifiedResearch';

export function ResearchPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        title="Research & Dataset Information"
        subtitle="Verified peer-reviewed citations, Zenodo dataset licensing, and honest annotation scope."
      />

      {/* Primary Dataset */}
      <Card className="p-6">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Database className="h-5 w-5 text-sky-600" />
            <h2 className="text-base font-semibold text-slate-900">{DATASET_METADATA.title}</h2>
          </div>
          <Badge tone="sky">{DATASET_METADATA.license}</Badge>
        </div>

        <dl className="grid grid-cols-1 gap-4 text-sm sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <dt className="text-xs font-medium uppercase text-slate-500">Zenodo Record</dt>
            <dd className="mt-1 font-medium text-slate-900">{DATASET_METADATA.zenodoRecordId}</dd>
          </div>
          <div>
            <dt className="text-xs font-medium uppercase text-slate-500">Published</dt>
            <dd className="mt-1 font-medium text-slate-900">{DATASET_METADATA.publishedDate}</dd>
          </div>
          <div>
            <dt className="text-xs font-medium uppercase text-slate-500">Declared Size</dt>
            <dd className="mt-1 font-medium text-slate-900">{DATASET_METADATA.declaredImageCount}</dd>
          </div>
          <div>
            <dt className="text-xs font-medium uppercase text-slate-500">Primary Task</dt>
            <dd className="mt-1 font-medium text-slate-900">Object detection (boxes)</dd>
          </div>
        </dl>

        <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-2">
          <div className="rounded-xl border border-sky-200 bg-sky-50/50 p-4">
            <h3 className="text-xs font-semibold uppercase tracking-wide text-sky-900">
              Dataset Annotation Labels
            </h3>
            <ul className="mt-2 space-y-1.5 text-sm text-slate-800">
              {DATASET_METADATA.labels.map((l) => (
                <li key={l.code}>
                  <code className="rounded bg-white px-1.5 py-0.5 font-semibold text-sky-700 ring-1 ring-sky-200">
                    {l.code}
                  </code>{' '}
                  — {l.meaning}
                </li>
              ))}
            </ul>
          </div>

          <div className="rounded-xl border border-amber-200 bg-amber-50/60 p-4">
            <div className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide text-amber-900">
              <ShieldAlert className="h-4 w-4" />
              What These Labels Do NOT Provide
            </div>
            <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-amber-950">
              {DATASET_METADATA.doesNotProvide.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </div>

        <div className="mt-5 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2 pr-4">File</th>
                <th className="py-2 pr-4">Size</th>
                <th className="py-2 pr-4">MD5 Checksum</th>
                <th className="py-2">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {DATASET_METADATA.files.map((f) => (
                <tr key={f.name}>
                  <td className="py-2 pr-4 font-medium text-slate-800">{f.name}</td>
                  <td className="tabular-nums py-2 pr-4 text-slate-600">{f.size}</td>
                  <td className="py-2 pr-4 font-mono text-[11px] text-slate-500">{f.md5}</td>
                  <td className="py-2">
                    <Badge tone={f.status.includes('inspected') ? 'emerald' : 'amber'}>{f.status}</Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="mt-4 flex flex-wrap gap-4 text-xs font-medium text-sky-700">
          <a href={DATASET_METADATA.doiUrl} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 hover:underline">
            Zenodo DOI <ExternalLink className="h-3.5 w-3.5" />
          </a>
          <a href={DATASET_METADATA.apiUrl} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 hover:underline">
            Zenodo API JSON <ExternalLink className="h-3.5 w-3.5" />
          </a>
        </div>
      </Card>

      <StatusNotice tone="info" title="Separate Dataset Audit Required Before Training">
        The ~3.0 GiB ZIP archives are kept off the local system drive (<code>C:</code> has &lt; 5 GiB free). Use{' '}
        <code>ai_model/preprocessing/inspect_dataset.py</code> on an external drive or cloud notebook (documented
        in <code>docs/dataset_audit_workflow.md</code>) before starting model training.
      </StatusNotice>

      {/* Verified Papers */}
      <Card className="p-6">
        <div className="mb-4 flex items-center gap-2">
          <BookOpen className="h-5 w-5 text-sky-600" />
          <h2 className="text-base font-semibold text-slate-900">Verified Peer-Reviewed Literature</h2>
        </div>
        <div className="space-y-4">
          {VERIFIED_PAPERS.map((paper) => (
            <div key={paper.doiUrl} className="rounded-xl border border-slate-200 p-4">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <p className="text-sm font-semibold text-slate-900">{paper.title}</p>
                  <p className="mt-0.5 text-xs text-slate-600">
                    {paper.citation} • {paper.journal} ({paper.published})
                  </p>
                </div>
                {paper.isBasePaper ? <Badge tone="sky">Base Paper</Badge> : null}
              </div>
              <p className="mt-2 text-xs text-slate-700">{paper.relevance}</p>
              <div className="mt-2 flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-500">
                <span>License: {paper.license}</span>
                <a
                  href={paper.doiUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 font-medium text-sky-700 hover:underline"
                >
                  {paper.doiUrl} <ExternalLink className="h-3 w-3" />
                </a>
              </div>
            </div>
          ))}
        </div>
      </Card>

      {/* Clinical Sources */}
      <Card className="p-6">
        <h2 className="mb-3 text-base font-semibold text-slate-900">Verified Clinical Educational References</h2>
        <ul className="grid grid-cols-1 gap-2 sm:grid-cols-2">
          {CLINICAL_SOURCES.map((s) => (
            <li key={s.url}>
              <a
                href={s.url}
                target="_blank"
                rel="noreferrer"
                className="flex items-center justify-between rounded-lg border border-slate-200 px-3 py-2 text-xs font-medium text-slate-700 hover:border-sky-300 hover:bg-sky-50/40 hover:text-sky-800"
              >
                <span>{s.name}</span>
                <ExternalLink className="h-3.5 w-3.5 shrink-0" />
              </a>
            </li>
          ))}
        </ul>
      </Card>
    </div>
  );
}
