import { BookOpen, Database, ExternalLink, ShieldAlert } from 'lucide-react';
import { Badge, Card, PageHeader } from '../components/UiPrimitives';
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

      {/* Trained YOLOv8s Baseline Model (Phase 7) */}
      <Card className="p-6">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Database className="h-5 w-5 text-sky-600" />
            <h2 className="text-base font-semibold text-slate-900">
              Trained YOLOv8s Baseline Model (baseline_phase7)
            </h2>
          </div>
          <Badge tone="emerald">Trained — Academic Prototype</Badge>
        </div>

        <p className="text-sm text-slate-700">
          This application integrates a <strong>trained YOLOv8s object-detection baseline</strong> initialized
          from pretrained YOLOv8s weights and fine-tuned on the cleaned Zenodo dental caries dataset in Phase 7.
          It is an academic research prototype and is <strong>not</strong> clinically validated.
        </p>

        <dl className="mt-4 grid grid-cols-2 gap-4 text-sm sm:grid-cols-3 lg:grid-cols-6">
          <div>
            <dt className="text-xs font-medium text-slate-500">Architecture</dt>
            <dd className="mt-1 font-semibold text-slate-900">YOLOv8s</dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-slate-500">Epochs</dt>
            <dd className="tabular-nums mt-1 font-semibold text-slate-900">69 (best: 49)</dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-slate-500">Image Size</dt>
            <dd className="tabular-nums mt-1 font-semibold text-slate-900">640 px</dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-slate-500">Class Mapping</dt>
            <dd className="mt-1 font-mono text-xs font-semibold text-slate-900">0 = D, 1 = d</dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-slate-500">Threshold</dt>
            <dd className="tabular-nums mt-1 font-semibold text-slate-900">0.25</dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-slate-500">Framework License</dt>
            <dd className="mt-1 text-xs font-semibold text-slate-900">AGPL-3.0 (Ultralytics)</dd>
          </div>
        </dl>

        <div className="mt-5 grid grid-cols-1 gap-4 lg:grid-cols-2">
          <div className="rounded-xl border border-slate-200 bg-slate-50/60 p-4">
            <h3 className="text-xs font-semibold text-slate-900">
              Phase 7 Test-Split Results (Held-Out — Never Used for Tuning)
            </h3>
            <table className="mt-2 w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-200 text-slate-500">
                  <th className="py-1.5 pr-2">Subset</th>
                  <th className="py-1.5 pr-2">Precision</th>
                  <th className="py-1.5 pr-2">Recall</th>
                  <th className="py-1.5 pr-2">mAP / AP@0.5</th>
                  <th className="py-1.5">0.5:0.95</th>
                </tr>
              </thead>
              <tbody className="tabular-nums divide-y divide-slate-100">
                <tr>
                  <td className="py-1.5 pr-2 font-medium text-slate-800">Overall</td>
                  <td className="py-1.5 pr-2">0.7790</td>
                  <td className="py-1.5 pr-2">0.7681</td>
                  <td className="py-1.5 pr-2">0.8066</td>
                  <td className="py-1.5">0.6416</td>
                </tr>
                <tr>
                  <td className="py-1.5 pr-2 font-medium text-sky-800">Class D (Perm.)</td>
                  <td className="py-1.5 pr-2">0.8424</td>
                  <td className="py-1.5 pr-2">0.8695</td>
                  <td className="py-1.5 pr-2">0.9137</td>
                  <td className="py-1.5">0.7223</td>
                </tr>
                <tr>
                  <td className="py-1.5 pr-2 font-medium text-amber-800">Class d (Prim.)</td>
                  <td className="py-1.5 pr-2">0.7157</td>
                  <td className="py-1.5 pr-2">0.6667</td>
                  <td className="py-1.5 pr-2">0.6994</td>
                  <td className="py-1.5">0.5608</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div className="rounded-xl border border-sky-200 bg-sky-50/50 p-4">
            <h3 className="text-xs font-semibold text-sky-900">
              Phase 8.4 Validation-Split Threshold Analysis (Separate from Test)
            </h3>
            <p className="mt-1.5 text-xs text-slate-700">
              Reported validation analysis (201 images) compared candidate confidence thresholds without
              touching the test split:
            </p>
            <ul className="mt-2 space-y-1 text-xs text-slate-800">
              <li>
                <strong>0.25 (kept for production):</strong> F1 <code>0.8632</code>, Precision{' '}
                <code>0.7785</code>, Recall <code>0.9685</code>, <code>20</code> misses.
              </li>
              <li>
                <strong>0.65 (not selected):</strong> F1 <code>0.8934</code>, <code>69</code> misses
                (including <code>11</code> of <code>36</code> <code>d</code> cases).
              </li>
            </ul>
            <p className="mt-2 text-[11px] text-slate-600">
              Threshold <code>0.25</code> is retained to reduce missed <code>d</code>/<code>D</code> regions
              in this research prototype.
            </p>
          </div>
        </div>
      </Card>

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
