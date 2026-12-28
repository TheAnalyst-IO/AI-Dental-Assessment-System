import type {
  AssessmentRead,
  CaseDetailRead,
  CaseNoteRead,
  CaseRead,
  DashboardSummaryRead,
  HealthRead,
  ModelMetricsRead,
  ModelStatusRead,
  ReportRead,
  TreatmentInformationRead,
  UploadedImageRead,
  VirtualDentalCaseRead,
} from '../types/api';

const API_BASE = (import.meta.env.VITE_API_BASE_URL as string | undefined) || '/api/v1';

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      ...(init?.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }),
      ...(init?.headers || {}),
    },
  });

  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const data = await response.json();
      if (data && typeof data.detail === 'string') {
        detail = data.detail;
      }
    } catch {
      // Keep default status message when body is not JSON.
    }
    throw new ApiError(detail, response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}

export function uploadImageWithProgress(
  file: File,
  caseId: number | null,
  onProgress?: (percent: number) => void,
): Promise<UploadedImageRead> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open('POST', `${API_BASE}/images/upload`);

    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable && onProgress) {
        onProgress(Math.round((event.loaded / event.total) * 100));
      }
    };

    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        try {
          resolve(JSON.parse(xhr.responseText) as UploadedImageRead);
        } catch {
          reject(new ApiError('Invalid JSON response from upload endpoint.', xhr.status));
        }
      } else {
        let message = `Upload failed (${xhr.status})`;
        try {
          const parsed = JSON.parse(xhr.responseText);
          if (parsed?.detail) message = parsed.detail;
        } catch {
          // ignore
        }
        reject(new ApiError(message, xhr.status));
      }
    };

    xhr.onerror = () => reject(new ApiError('Network error while uploading image.', 0));

    const formData = new FormData();
    formData.append('file', file);
    if (caseId !== null) {
      formData.append('case_id', String(caseId));
    }
    xhr.send(formData);
  });
}

export const api = {
  apiBase: API_BASE,
  getHealth: () => request<HealthRead>('/health'),
  getModelStatus: () => request<ModelStatusRead>('/models/status'),
  getModelMetrics: () => request<ModelMetricsRead>('/models/metrics'),
  getDashboardSummary: () => request<DashboardSummaryRead>('/dashboard/summary'),

  listCases: (params?: { q?: string; status?: string }) => {
    const qs = new URLSearchParams();
    if (params?.q?.trim()) qs.set('q', params.q.trim());
    if (params?.status && params.status !== 'all') qs.set('status', params.status);
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<CaseRead[]>(`/cases${suffix}`);
  },
  getCase: (id: number) => request<CaseDetailRead>(`/cases/${id}`),
  createCase: (payload: { title: string; description?: string; virtual_case_id?: number | null }) =>
    request<CaseRead>('/cases', { method: 'POST', body: JSON.stringify(payload) }),
  updateCase: (
    id: number,
    payload: { title?: string; description?: string; status?: string; virtual_case_id?: number | null },
  ) => request<CaseRead>(`/cases/${id}`, { method: 'PATCH', body: JSON.stringify(payload) }),
  deleteCase: (id: number) => request<void>(`/cases/${id}`, { method: 'DELETE' }),
  addNote: (caseId: number, payload: { author_label: string; note_text: string }) =>
    request<CaseNoteRead>(`/cases/${caseId}/notes`, { method: 'POST', body: JSON.stringify(payload) }),
  deleteNote: (caseId: number, noteId: number) =>
    request<void>(`/cases/${caseId}/notes/${noteId}`, { method: 'DELETE' }),

  imageContentUrl: (imageId: number) => `${API_BASE}/images/${imageId}/content`,

  runAssessment: (payload: { image_id: number; case_id?: number | null; confidence_threshold?: number }) =>
    request<AssessmentRead>('/assessments', { method: 'POST', body: JSON.stringify(payload) }),
  assessmentVisualizationUrl: (assessmentId: number) => `${API_BASE}/assessments/${assessmentId}/visualization`,
  listAssessments: (caseId?: number) =>
    request<AssessmentRead[]>(caseId ? `/assessments?case_id=${caseId}` : '/assessments'),

  listVirtualCases: () => request<VirtualDentalCaseRead[]>('/virtual-cases'),
  listTreatmentInfo: () => request<TreatmentInformationRead[]>('/treatment-info'),

  listReports: (caseId?: number) =>
    request<ReportRead[]>(caseId ? `/reports?case_id=${caseId}` : '/reports'),
  createReport: (payload: {
    case_id: number;
    assessment_id?: number | null;
    include_original_image?: boolean;
    condition_key?: string | null;
  }) => request<ReportRead>('/reports', { method: 'POST', body: JSON.stringify(payload) }),
  reportDownloadUrl: (reportId: number) => `${API_BASE}/reports/${reportId}/download`,
};
