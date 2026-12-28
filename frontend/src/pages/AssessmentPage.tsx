import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  CheckCircle2,
  Download,
  FileText,
  ImagePlus,
  Play,
  Save,
  ShieldAlert,
  UploadCloud,
} from 'lucide-react';
import {
  Badge,
  Card,
  PageHeader,
  StatusNotice,
  formatBytes,
  formatStatusLabel,
  statusTone,
} from '../components/UiPrimitives';
import { api, uploadImageWithProgress } from '../services/api';
import type {
  AssessmentRead,
  CaseRead,
  ModelStatusRead,
  ReportRead,
  UploadedImageRead,
} from '../types/api';

const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp'];
const MAX_SIZE_BYTES = 10 * 1024 * 1024;
const PHASE8_DISCLAIMER =
  'This application is an academic research prototype for dental image assessment. ' +
  'AI predictions identify image regions resembling annotated dental examples. ' +
  'They do not constitute a confirmed diagnosis, disease severity assessment or ' +
  'treatment recommendation. All findings require independent review by a qualified ' +
  'dental professional.';

export function AssessmentPage() {
  const [modelStatus, setModelStatus] = useState<ModelStatusRead | null>(null);
  const [cases, setCases] = useState<CaseRead[]>([]);
  const [selectedCaseId, setSelectedCaseId] = useState<string>('');
  const [newCaseTitle, setNewCaseTitle] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [validationError, setValidationError] = useState<string | null>(null);
  const [uploadProgress, setUploadProgress] = useState<number>(0);
  const [uploading, setUploading] = useState(false);
  const [running, setRunning] = useState(false);
  const [uploadedImage, setUploadedImage] = useState<UploadedImageRead | null>(null);
  const [assessment, setAssessment] = useState<AssessmentRead | null>(null);
  const [generatedReport, setGeneratedReport] = useState<ReportRead | null>(null);
  const [generatingPdf, setGeneratingPdf] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);
  const [savedNotice, setSavedNotice] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    api.getModelStatus().then(setModelStatus).catch(() => null);
    api.listCases().then(setCases).catch(() => null);
  }, []);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const handleFileChange = (nextFile: File | null) => {
    setValidationError(null);
    setActionError(null);
    setSavedNotice(null);
    setUploadedImage(null);
    setAssessment(null);
    setGeneratedReport(null);
    setUploadProgress(0);
    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
      setPreviewUrl(null);
    }

    if (!nextFile) {
      setFile(null);
      return;
    }
    if (!ALLOWED_TYPES.includes(nextFile.type)) {
      setFile(null);
      setValidationError('Unsupported image format. Please choose a JPEG, PNG, or WEBP photograph.');
      return;
    }
    if (nextFile.size === 0) {
      setFile(null);
      setValidationError('Selected file is empty.');
      return;
    }
    if (nextFile.size > MAX_SIZE_BYTES) {
      setFile(null);
      setValidationError('Selected file exceeds the 10 MB upload limit.');
      return;
    }

    setFile(nextFile);
    setPreviewUrl(URL.createObjectURL(nextFile));
  };

  const handleUploadAndAssess = async () => {
    if (!file) {
      setValidationError('Please select a valid intraoral image before submitting.');
      return;
    }
    setActionError(null);
    setSavedNotice(null);
    setGeneratedReport(null);
    setUploading(true);
    setUploadProgress(0);

    try {
      let targetCaseId: number | null = selectedCaseId ? Number(selectedCaseId) : null;
      if (!targetCaseId && newCaseTitle.trim()) {
        const created = await api.createCase({
          title: newCaseTitle.trim(),
          description: 'Created from Dental Image Assessment workflow.',
        });
        targetCaseId = created.id;
        setCases((prev) => [created, ...prev]);
        setSelectedCaseId(String(created.id));
        setNewCaseTitle('');
      }

      const uploaded = await uploadImageWithProgress(file, targetCaseId, setUploadProgress);
      setUploadedImage(uploaded);
      setUploading(false);

      setRunning(true);
      // Uses approved server-configured confidence threshold (never exposed as clinical toggle).
      const result = await api.runAssessment({
        image_id: uploaded.id,
        case_id: targetCaseId,
      });
      setAssessment(result);
      if (targetCaseId) {
        setSavedNotice(`Image and assessment record saved to case #${targetCaseId}.`);
      }
    } catch (err: unknown) {
      setActionError(err instanceof Error ? err.message : 'Upload or assessment failed.');
    } finally {
      setUploading(false);
      setRunning(false);
    }
  };

  const handleGenerateReport = async () => {
    if (!assessment?.case_id) return;
    setGeneratingPdf(true);
    setActionError(null);
    try {
      const report = await api.createReport({
        case_id: assessment.case_id,
        assessment_id: assessment.id,
        include_original_image: true,
      });
      setGeneratedReport(report);
    } catch (err: unknown) {
      setActionError(err instanceof Error ? err.message : 'PDF report generation failed.');
    } finally {
      setGeneratingPdf(false);
    }
  };

  const predPayload = assessment?.status === 'completed' ? assessment.predictions : null;
  const detections = Array.isArray(predPayload?.detections) ? predPayload.detections : [];
  const countUpperD =
    typeof predPayload?.count_D === 'number'
      ? predPayload.count_D
      : detections.filter((d) => d.class_name === 'D').length;
  const countLowerD =
    typeof predPayload?.count_d === 'number'
      ? predPayload.count_d
      : detections.filter((d) => d.class_name === 'd').length;
  const showVisualization = Boolean(
    assessment && assessment.status === 'completed' && (assessment.has_visualization || assessment.annotated_image_path),
  );

  return (
    <div className="space-y-6">
      <PageHeader
        title="Dental Image Assessment"
        subtitle="Upload an intraoral photograph for validated storage and YOLOv8s object-detection review."
        action={
          <div className="flex flex-wrap items-center gap-2">
            <Badge tone={modelStatus?.available ? 'emerald' : 'amber'}>
              {modelStatus?.available ? 'Model Ready' : 'Model Unavailable'}
            </Badge>
            {modelStatus?.active_model_version ? (
              <Badge tone="sky">{modelStatus.active_model_version}</Badge>
            ) : null}
          </div>
        }
      />

      {/* Model Status Banner */}
      <StatusNotice
        tone={modelStatus?.available ? 'success' : 'warning'}
        title={
          modelStatus?.available
            ? `YOLOv8s Ready — ${modelStatus.active_model_version} (${modelStatus.device || 'cpu'})`
            : 'AI Model Not Yet Available — Honest Unavailable State Active'
        }
      >
        <p>
          {modelStatus?.message ||
            'Checking backend AI model status. Predictions are never fabricated when no trained model is configured.'}
        </p>
        <div className="mt-2 flex flex-wrap gap-x-5 gap-y-1 text-xs">
          <span>
            <strong>D</strong> — Permanent-tooth category (possible affected-tooth region)
          </span>
          <span>
            <strong>d</strong> — Primary-tooth category (possible affected-tooth region)
          </span>
          <span>
            Server threshold:{' '}
            <code className="rounded bg-white/70 px-1 py-0.5 font-semibold">
              {(modelStatus?.default_confidence_threshold ?? 0.25).toFixed(2)}
            </code>
          </span>
        </div>
      </StatusNotice>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Upload Panel */}
        <Card className="space-y-5 p-6 lg:col-span-5">
          <h2 className="text-base font-semibold text-slate-900">1. Upload Intraoral Photograph</h2>

          <div
            className="flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-sky-200 bg-sky-50/40 px-4 py-8 text-center transition hover:border-sky-400 hover:bg-sky-50"
            onClick={() => inputRef.current?.click()}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') inputRef.current?.click();
            }}
          >
            <UploadCloud className="mb-2 h-8 w-8 text-sky-600" />
            <p className="text-sm font-medium text-slate-800">
              {file ? file.name : 'Click to select JPEG, PNG, or WEBP image'}
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Max 10 MB • Server-validated • Stored outside public web root
            </p>
            <input
              ref={inputRef}
              type="file"
              accept="image/jpeg,image/png,image/webp"
              className="hidden"
              data-testid="image-file-input"
              onChange={(e) => handleFileChange(e.target.files?.[0] || null)}
            />
          </div>

          {validationError ? (
            <div className="flex items-start gap-2 rounded-lg border border-rose-200 bg-rose-50 p-3 text-xs text-rose-800" role="alert">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{validationError}</span>
            </div>
          ) : null}

          {file ? (
            <div className="flex items-center justify-between rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-700">
              <span className="truncate font-medium">{file.name}</span>
              <span className="tabular-nums ml-2 shrink-0 text-slate-500">{formatBytes(file.size)}</span>
            </div>
          ) : null}

          <div className="space-y-3 border-t border-slate-100 pt-4">
            <h3 className="text-sm font-semibold text-slate-900">2. Save to Case (Optional)</h3>
            <label className="block text-xs font-medium text-slate-700">
              Attach to existing case
              <select
                value={selectedCaseId}
                onChange={(e) => setSelectedCaseId(e.target.value)}
                className="mt-1 block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
              >
                <option value="">Create new or leave unattached</option>
                {cases.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.case_reference} — {c.title}
                  </option>
                ))}
              </select>
            </label>
            {!selectedCaseId ? (
              <label className="block text-xs font-medium text-slate-700">
                Or create a new academic case automatically
                <input
                  type="text"
                  placeholder="e.g., Molar occlusal photograph review"
                  value={newCaseTitle}
                  onChange={(e) => setNewCaseTitle(e.target.value)}
                  className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                />
              </label>
            ) : null}
          </div>

          {uploading || uploadProgress > 0 ? (
            <div className="space-y-1">
              <div className="flex justify-between text-xs text-slate-600">
                <span>Upload progress</span>
                <span className="tabular-nums font-medium">{uploadProgress}%</span>
              </div>
              <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
                <div
                  className="h-full rounded-full bg-sky-600 transition-all"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>
            </div>
          ) : null}

          {actionError ? (
            <StatusNotice tone="error" title="Assessment request failed">
              {actionError}
            </StatusNotice>
          ) : null}

          {savedNotice ? (
            <div className="flex items-center justify-between rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-xs text-emerald-900">
              <span className="flex items-center gap-1.5">
                <Save className="h-3.5 w-3.5" />
                {savedNotice}
              </span>
              {selectedCaseId ? (
                <Link to={`/cases/${selectedCaseId}`} className="font-semibold underline">
                  Open case
                </Link>
              ) : null}
            </div>
          ) : null}

          <button
            type="button"
            disabled={!file || uploading || running}
            onClick={handleUploadAndAssess}
            className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-sky-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Play className="h-4 w-4" />
            {uploading
              ? 'Uploading image...'
              : running
                ? 'Running inference...'
                : 'Upload & Run Assessment'}
          </button>
        </Card>

        {/* Results & Visualization Panel */}
        <Card className="space-y-5 p-6 lg:col-span-7">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-base font-semibold text-slate-900">Preview &amp; Assessment Output</h2>
            {assessment ? (
              <Badge tone={statusTone(assessment.status)}>{formatStatusLabel(assessment.status)}</Badge>
            ) : null}
          </div>

          {/* Side-by-side Original and Annotated Visualization */}
          {previewUrl ? (
            <div className={`grid grid-cols-1 gap-4 ${showVisualization ? 'md:grid-cols-2' : ''}`}>
              <div>
                <p className="mb-1.5 text-xs font-medium text-slate-600">Original Photograph</p>
                <div className="overflow-hidden rounded-xl border border-slate-200 bg-slate-950/5">
                  <img
                    src={previewUrl}
                    alt="Original uploaded dental photograph"
                    className="max-h-72 w-full object-contain"
                  />
                </div>
              </div>
              {showVisualization && assessment ? (
                <div>
                  <p className="mb-1.5 text-xs font-medium text-slate-600">
                    Annotated AI Output (Possible Regions)
                  </p>
                  <div className="overflow-hidden rounded-xl border border-sky-200 bg-slate-950/5">
                    <img
                      src={api.assessmentVisualizationUrl(assessment.id)}
                      alt="Annotated AI prediction visualization"
                      className="max-h-72 w-full object-contain"
                    />
                  </div>
                </div>
              ) : null}
            </div>
          ) : (
            <div className="flex h-60 flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-slate-50 text-slate-400">
              <ImagePlus className="mb-2 h-8 w-8" />
              <p className="text-xs font-medium text-slate-500">Original photograph preview will appear here</p>
            </div>
          )}

          {uploadedImage ? (
            <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs text-slate-700">
              <div className="mb-1 flex items-center gap-1.5 font-semibold text-emerald-700">
                <CheckCircle2 className="h-4 w-4" />
                Stored safely outside public directory (original unaltered)
              </div>
              <p>
                Dimensions: <span className="tabular-nums font-medium">{uploadedImage.width_px}×{uploadedImage.height_px} px</span>{' '}
                • Size: <span className="tabular-nums font-medium">{formatBytes(uploadedImage.file_size_bytes)}</span>{' '}
                • SHA-256: <code className="text-[11px]">{uploadedImage.sha256_checksum.slice(0, 16)}…</code>
              </p>
            </div>
          ) : null}

          {/* Assessment Output States */}
          {assessment ? (
            assessment.status === 'model_unavailable' ? (
              <StatusNotice tone="warning" title="No AI Prediction Generated (Model Unavailable)">
                <p>{assessment.summary}</p>
                <p className="mt-2 text-xs font-medium">
                  Assessment ID #{assessment.id} • Predictions: <code>null</code>
                </p>
              </StatusNotice>
            ) : assessment.status === 'failed' ? (
              <StatusNotice tone="error" title="Inference Failure">
                <p>{assessment.summary}</p>
              </StatusNotice>
            ) : (
              <div className="space-y-4">
                {/* Summary KPI row */}
                <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                  <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                    <p className="text-[11px] font-semibold tracking-wide text-slate-500">Total Regions</p>
                    <p className="tabular-nums mt-1 text-xl font-semibold text-slate-900">{detections.length}</p>
                  </div>
                  <div className="rounded-lg border border-sky-200 bg-sky-50/70 p-3">
                    <p className="text-[11px] font-semibold tracking-wide text-sky-700">Class D (Perm.)</p>
                    <p className="tabular-nums mt-1 text-xl font-semibold text-sky-900">{countUpperD}</p>
                  </div>
                  <div className="rounded-lg border border-amber-200 bg-amber-50/70 p-3">
                    <p className="text-[11px] font-semibold tracking-wide text-amber-800">Class d (Prim.)</p>
                    <p className="tabular-nums mt-1 text-xl font-semibold text-amber-950">{countLowerD}</p>
                  </div>
                  <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                    <p className="text-[11px] font-semibold tracking-wide text-slate-500">Latency</p>
                    <p className="tabular-nums mt-1 text-xl font-semibold text-slate-900">
                      {typeof predPayload?.inference_time_ms === 'number'
                        ? `${predPayload.inference_time_ms.toFixed(1)} ms`
                        : 'N/A'}
                    </p>
                  </div>
                </div>

                {detections.length === 0 ? (
                  <StatusNotice tone="info" title="No Regions Passed the Model Threshold">
                    <p>{assessment.summary}</p>
                  </StatusNotice>
                ) : (
                  <div className="overflow-hidden rounded-lg border border-slate-200">
                    <div className="border-b border-slate-200 bg-slate-50 px-3 py-2 text-xs font-semibold text-slate-700">
                      AI-Predicted Regions (Requires Professional Review)
                    </div>
                    <ul className="divide-y divide-slate-100 text-xs">
                      {detections.map((d, idx) => (
                        <li key={idx} className="flex flex-wrap items-center justify-between gap-2 px-3 py-2.5">
                          <div className="flex items-center gap-2">
                            <Badge tone={d.class_name === 'D' ? 'sky' : 'amber'}>{d.class_name}</Badge>
                            <span className="font-medium text-slate-800">
                              {d.class_name === 'D'
                                ? 'Possible affected-tooth region (permanent-tooth category)'
                                : 'Possible affected-tooth region (primary-tooth category)'}
                            </span>
                          </div>
                          <span className="tabular-nums font-semibold text-slate-700">
                            Model confidence: {(d.confidence * 100).toFixed(1)}%
                          </span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {assessment.case_id ? (
                  <div className="flex flex-wrap items-center gap-3 pt-1">
                    <button
                      type="button"
                      disabled={generatingPdf}
                      onClick={handleGenerateReport}
                      className="inline-flex items-center gap-2 rounded-lg border border-sky-200 bg-sky-50 px-3.5 py-2 text-xs font-semibold text-sky-700 hover:bg-sky-100 disabled:opacity-50"
                    >
                      <FileText className="h-4 w-4" />
                      {generatingPdf ? 'Generating PDF...' : 'Generate Assessment PDF Report'}
                    </button>
                    {generatedReport ? (
                      <a
                        href={api.reportDownloadUrl(generatedReport.id)}
                        className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-emerald-700"
                      >
                        <Download className="h-4 w-4" />
                        Download PDF
                      </a>
                    ) : null}
                  </div>
                ) : null}
              </div>
            )
          ) : (
            <p className="text-xs text-slate-500">
              {modelStatus?.available
                ? 'Upload and submit a dental photograph to run YOLOv8s object-detection inference (baseline_phase7) and generate an annotated visualization.'
                : 'Upload and submit an image to validate storage. While no trained checkpoint is loaded locally, the API explicitly returns model_unavailable with zero fabricated predictions.'}
            </p>
          )}
        </Card>
      </div>

      {/* Prominent Required Phase 8 Disclaimer */}
      <div className="flex gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs leading-relaxed text-amber-950" role="note">
        <ShieldAlert className="mt-0.5 h-5 w-5 shrink-0 text-amber-700" />
        <p>{PHASE8_DISCLAIMER}</p>
      </div>
    </div>
  );
}
