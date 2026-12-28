import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AssessmentPage } from '../pages/AssessmentPage';
import { CasesPage } from '../pages/CasesPage';
import { DashboardPage } from '../pages/DashboardPage';
import { ReportsPage } from '../pages/ReportsPage';
import { SimulationPage } from '../pages/SimulationPage';
import { TreatmentPlanningPage } from '../pages/TreatmentPlanningPage';

function mockFetchRoutes(routes: Record<string, { status?: number; body: unknown }>) {
  return vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === 'string' ? input : input.toString();
    const method = (init?.method || 'GET').toUpperCase();
    const keyWithMethod = `${method} ${url}`;
    const match =
      routes[keyWithMethod] ||
      Object.entries(routes).find(([k]) => !k.includes(' ') && url.includes(k))?.[1];
    if (!match) {
      return new Response(JSON.stringify({ detail: `Unmocked ${method} ${url}` }), { status: 404 });
    }
    return new Response(JSON.stringify(match.body), {
      status: match.status ?? 200,
      headers: { 'Content-Type': 'application/json' },
    });
  });
}

describe('DentalAI Frontend Verification Tests', () => {
  beforeEach(() => {
    vi.stubGlobal('URL', {
      ...URL,
      createObjectURL: vi.fn(() => 'blob:mock-preview'),
      revokeObjectURL: vi.fn(),
    });
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('renders Dashboard empty state honestly with model unavailable status', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetchRoutes({
        '/dashboard/summary': {
          body: {
            total_cases: 0,
            total_images: 0,
            total_assessments: 0,
            total_virtual_cases: 4,
            total_reports: 0,
            ai_model: {
              available: false,
              status: 'model_unavailable',
              active_model_name: null,
              active_model_version: null,
              task_type: null,
              architecture: null,
              dataset_source: null,
              evaluation_metrics: null,
              message: 'AI model not yet available.',
            },
            recent_cases: [],
            disclaimer: 'Academic prototype only.',
          },
        },
      }),
    );

    render(
      <MemoryRouter>
        <DashboardPage />
      </MemoryRouter>,
    );

    expect(await screen.findByText('AI Model Not Yet Available')).toBeInTheDocument();
    expect(screen.getByText('No saved cases yet')).toBeInTheDocument();
    expect(screen.getByText('4')).toBeInTheDocument();
  });

  it('shows clear error state when Dashboard backend call fails', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => new Response(JSON.stringify({ detail: 'Server down' }), { status: 500 })),
    );

    render(
      <MemoryRouter>
        <DashboardPage />
      </MemoryRouter>,
    );

    expect(await screen.findByText('Backend connection unavailable')).toBeInTheDocument();
  });

  it('validates image file type on Assessment page and shows honest model unavailable banner', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetchRoutes({
        '/models/status': {
          body: {
            available: false,
            status: 'model_unavailable',
            message: 'AI model not yet available for inference.',
          },
        },
        '/cases': { body: [] },
      }),
    );

    const user = userEvent.setup({ applyAccept: false });
    render(
      <MemoryRouter>
        <AssessmentPage />
      </MemoryRouter>,
    );

    expect(
      await screen.findByText('AI Model Not Yet Available — Honest Unavailable State Active'),
    ).toBeInTheDocument();

    const fileInput = screen.getByTestId('image-file-input');
    const badFile = new File(['hello'], 'notes.txt', { type: 'text/plain' });
    await user.upload(fileInput, badFile);

    expect(await screen.findByRole('alert')).toHaveTextContent(/Unsupported image format/i);
  });

  it('allows selecting teeth and switching simulated virtual cases', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetchRoutes({
        '/virtual-cases': {
          body: [
            {
              id: 1,
              code: 'SIM-HEALTHY-11',
              title: 'Healthy Maxillary Central Incisor (Simulated)',
              condition_category: 'healthy',
              tooth_code: '11',
              affected_surface: 'Labial',
              severity_label: 'Sound surface',
              educational_summary: 'Simulated healthy example.',
              is_simulated: true,
              tooth_highlights: null,
              reference_source: 'WHO',
              created_at: '2026-12-22T00:00:00Z',
            },
            {
              id: 2,
              code: 'SIM-EARLY-36',
              title: 'Early-Stage Enamel Change (Simulated)',
              condition_category: 'early_caries',
              tooth_code: '36',
              affected_surface: 'Occlusal',
              severity_label: 'Early enamel change',
              educational_summary: 'Simulated early lesion.',
              is_simulated: true,
              tooth_highlights: null,
              reference_source: 'ADA',
              created_at: '2026-12-22T00:00:00Z',
            },
          ],
        },
      }),
    );

    const user = userEvent.setup();
    render(
      <MemoryRouter>
        <SimulationPage />
      </MemoryRouter>,
    );

    expect(await screen.findByText('Simulated / Educational Examples Only')).toBeInTheDocument();
    await user.click(screen.getByText('Early-Stage Enamel Change'));
    expect(screen.getByText(/Tooth 36 — Lower Left First Molar/)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /Tooth 26/i }));
    expect(screen.getByText(/Tooth 26 — Upper Left First Molar/)).toBeInTheDocument();
  });

  it('renders sourced non-prescriptive educational pathways on Treatment Planning page', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetchRoutes({
        '/treatment-info': {
          body: [
            {
              id: 1,
              condition_key: 'early_caries',
              title: 'Possible Early-Stage Decay — Educational Information',
              overview: 'Educational overview only.',
              general_care_options: ['Discuss plaque-control techniques.'],
              professional_pathway: ['In-person clinical examination.'],
              prevention_tips: ['Limit frequent free-sugar snacks.'],
              source_name: 'ADA',
              source_url: 'https://www.ada.org/',
              safety_disclaimer: 'Not a diagnosis.',
              updated_at: '2026-12-22T00:00:00Z',
            },
          ],
        },
        '/cases': { body: [] },
      }),
    );

    render(
      <MemoryRouter>
        <TreatmentPlanningPage />
      </MemoryRouter>,
    );

    expect(await screen.findByText('Professional Dental Assessment Required')).toBeInTheDocument();
    expect(screen.getByText('Open verified source')).toHaveAttribute('href', 'https://www.ada.org/');
  });

  it('creates and displays a case in Case History', async () => {
    let created = false;
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = typeof input === 'string' ? input : input.toString();
        const method = (init?.method || 'GET').toUpperCase();
        if (url.includes('/virtual-cases')) {
          return new Response(JSON.stringify([]), { status: 200 });
        }
        if (method === 'POST' && url.includes('/cases')) {
          created = true;
          return new Response(
            JSON.stringify({
              id: 10,
              case_reference: 'CASE-2026-ABCD1234',
              title: 'Test Academic Case',
              description: 'Demo',
              status: 'draft',
              virtual_case_id: null,
              created_at: '2026-12-22T00:00:00Z',
              updated_at: '2026-12-22T00:00:00Z',
            }),
            { status: 201 },
          );
        }
        return new Response(
          JSON.stringify(
            created
              ? [
                  {
                    id: 10,
                    case_reference: 'CASE-2026-ABCD1234',
                    title: 'Test Academic Case',
                    description: 'Demo',
                    status: 'draft',
                    virtual_case_id: null,
                    created_at: '2026-12-22T00:00:00Z',
                    updated_at: '2026-12-22T00:00:00Z',
                  },
                ]
              : [],
          ),
          { status: 200 },
        );
      }),
    );

    const user = userEvent.setup();
    render(
      <MemoryRouter>
        <CasesPage />
      </MemoryRouter>,
    );

    await user.click(await screen.findByRole('button', { name: /New Case/i }));
    await user.type(screen.getByPlaceholderText(/Lower Molar Demonstration Case/i), 'Test Academic Case');
    await user.click(screen.getByRole('button', { name: 'Create Case' }));

    await waitFor(() => {
      expect(screen.getByText('CASE-2026-ABCD1234')).toBeInTheDocument();
    });
  });

  it('generates a PDF report record and exposes download link on Reports page', async () => {
    vi.stubGlobal(
      'fetch',
      mockFetchRoutes({
        'GET /api/v1/reports': { body: [] },
        '/cases': {
          body: [
            {
              id: 3,
              case_reference: 'CASE-2026-REP00001',
              title: 'Report Demo Case',
              description: null,
              status: 'draft',
              virtual_case_id: null,
              created_at: '2026-12-22T00:00:00Z',
              updated_at: '2026-12-22T00:00:00Z',
            },
          ],
        },
        'POST /api/v1/reports': {
          status: 201,
          body: {
            id: 7,
            case_id: 3,
            assessment_id: null,
            report_filename: 'report_CASE-2026-REP00001_abc.pdf',
            file_size_bytes: 4096,
            includes_ai_predictions: false,
            generated_at: '2026-12-22T00:00:00Z',
          },
        },
      }),
    );

    const user = userEvent.setup();
    render(
      <MemoryRouter initialEntries={['/reports']}>
        <Routes>
          <Route path="/reports" element={<ReportsPage />} />
        </Routes>
      </MemoryRouter>,
    );

    expect(await screen.findByText('No PDF reports generated yet')).toBeInTheDocument();
    await user.selectOptions(screen.getByRole('combobox'), '3');
    await user.click(screen.getByRole('button', { name: /Generate PDF/i }));

    expect(await screen.findByText('report_CASE-2026-REP00001_abc.pdf')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Download/i })).toHaveAttribute(
      'href',
      '/api/v1/reports/7/download',
    );
  });

  it('renders mocked YOLOv8s D/d predictions, confidence, visualization, and disclaimer', async () => {
    // MOCKED TEST DATA ONLY — never represents live unverified model output.
    const originalXhr = window.XMLHttpRequest;
    class MockXHR {
      upload: { onprogress: ((e: ProgressEvent) => void) | null } = { onprogress: null };
      onload: (() => void) | null = null;
      onerror: (() => void) | null = null;
      status = 201;
      responseText = JSON.stringify({
        id: 42,
        case_id: 9,
        stored_filename: 'mock.png',
        original_filename: 'tooth.png',
        content_type: 'image/png',
        file_size_bytes: 1200,
        width_px: 640,
        height_px: 480,
        sha256_checksum: 'abcdef1234567890abcdef1234567890',
        uploaded_at: '2026-12-28T00:00:00Z',
      });
      open() {}
      send() {
        setTimeout(() => {
          this.onload?.();
        }, 0);
      }
    }
    vi.stubGlobal('XMLHttpRequest', MockXHR);
    vi.stubGlobal(
      'fetch',
      mockFetchRoutes({
        '/models/status': {
          body: {
            available: true,
            status: 'ready',
            active_model_name: 'YOLOv8s',
            active_model_version: 'baseline_phase7',
            device: 'cpu',
            default_confidence_threshold: 0.25,
            message: 'Mocked model ready.',
          },
        },
        '/cases': {
          body: [
            {
              id: 9,
              case_reference: 'CASE-2026-MOCK0009',
              title: 'Mocked Case',
              description: null,
              status: 'draft',
              virtual_case_id: null,
              created_at: '2026-12-28T00:00:00Z',
              updated_at: '2026-12-28T00:00:00Z',
            },
          ],
        },
        'POST /api/v1/assessments': {
          status: 201,
          body: {
            id: 55,
            case_id: 9,
            image_id: 42,
            model_version_id: 1,
            status: 'completed',
            model_available: true,
            has_visualization: true,
            annotated_image_path: 'pred_mock.jpg',
            confidence_threshold: 0.25,
            summary: 'Detected 2 AI-predicted regions.',
            disclaimer: 'Requires independent review by a qualified dental professional.',
            created_at: '2026-12-28T00:00:00Z',
            predictions: {
              total_detections: 2,
              count_D: 1,
              count_d: 1,
              inference_time_ms: 48.2,
              detections: [
                { class_id: 0, class_name: 'D', confidence: 0.89, bbox_xyxy: [10, 20, 80, 90] },
                { class_id: 1, class_name: 'd', confidence: 0.78, bbox_xyxy: [120, 30, 190, 95] },
              ],
            },
          },
        },
      }),
    );

    const user = userEvent.setup({ applyAccept: false });
    render(
      <MemoryRouter>
        <AssessmentPage />
      </MemoryRouter>,
    );

    expect(await screen.findByText(/YOLOv8s Ready/i)).toBeInTheDocument();
    expect(screen.getByText(/do not constitute a confirmed diagnosis/i)).toBeInTheDocument();

    const fileInput = screen.getByTestId('image-file-input');
    await user.upload(fileInput, new File(['pngdata'], 'tooth.png', { type: 'image/png' }));
    await user.click(screen.getByRole('button', { name: /Upload & Run Assessment/i }));

    expect(await screen.findByText(/Model confidence: 89.0%/i)).toBeInTheDocument();
    expect(screen.getByText(/Model confidence: 78.0%/i)).toBeInTheDocument();
    expect(screen.getByAltText('Annotated AI prediction visualization')).toHaveAttribute(
      'src',
      '/api/v1/assessments/55/visualization',
    );
    expect(screen.getByRole('button', { name: /Generate Assessment PDF Report/i })).toBeInTheDocument();

    vi.stubGlobal('XMLHttpRequest', originalXhr);
  });

  it('displays honest non-healthy wording on zero detections', async () => {
    class MockXHR {
      upload: { onprogress: ((e: ProgressEvent) => void) | null } = { onprogress: null };
      onload: (() => void) | null = null;
      status = 201;
      responseText = JSON.stringify({
        id: 43,
        case_id: null,
        stored_filename: 'mock0.png',
        original_filename: 'empty.png',
        content_type: 'image/png',
        file_size_bytes: 500,
        width_px: 300,
        height_px: 200,
        sha256_checksum: '0000111122223333',
        uploaded_at: '2026-12-28T00:00:00Z',
      });
      open() {}
      send() {
        setTimeout(() => this.onload?.(), 0);
      }
    }
    vi.stubGlobal('XMLHttpRequest', MockXHR);
    vi.stubGlobal(
      'fetch',
      mockFetchRoutes({
        '/models/status': {
          body: { available: true, status: 'ready', active_model_version: 'baseline_phase7', message: 'Ready' },
        },
        '/cases': { body: [] },
        'POST /api/v1/assessments': {
          status: 201,
          body: {
            id: 56,
            case_id: null,
            image_id: 43,
            model_version_id: 1,
            status: 'completed',
            model_available: true,
            has_visualization: true,
            annotated_image_path: 'pred_zero.jpg',
            confidence_threshold: 0.25,
            summary: 'No AI-predicted regions passed the threshold. This result does NOT indicate a healthy mouth.',
            disclaimer: 'Requires review.',
            created_at: '2026-12-28T00:00:00Z',
            predictions: { total_detections: 0, count_D: 0, count_d: 0, detections: [] },
          },
        },
      }),
    );

    const user = userEvent.setup({ applyAccept: false });
    render(
      <MemoryRouter>
        <AssessmentPage />
      </MemoryRouter>,
    );

    await user.upload(screen.getByTestId('image-file-input'), new File(['x'], 'empty.png', { type: 'image/png' }));
    await user.click(screen.getByRole('button', { name: /Upload & Run Assessment/i }));

    expect(await screen.findByText('No Regions Passed the Model Threshold')).toBeInTheDocument();
    expect(screen.getByText(/does NOT indicate a healthy mouth/i)).toBeInTheDocument();
  });
});
