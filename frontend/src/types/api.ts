export interface HealthRead {
  status: string;
  app_name: string;
  version: string;
  environment: string;
  database_connected: boolean;
  ai_model_available: boolean;
  disclaimer: string;
}

export interface ModelStatusRead {
  available: boolean;
  status: string;
  active_model_name: string | null;
  active_model_version: string | null;
  task_type: string | null;
  architecture: string | null;
  dataset_source: string | null;
  checkpoint_sha256?: string | null;
  checkpoint_size_bytes?: number | null;
  class_mapping?: Record<string, string> | null;
  device?: string;
  cuda_available?: boolean;
  available_ram_mb?: number | null;
  default_confidence_threshold?: number;
  iou_threshold?: number;
  load_time_ms?: number | null;
  evaluation_metrics: Record<string, unknown> | null;
  message: string;
}

export interface ModelMetricsRead {
  model_name: string;
  model_version: string;
  architecture: string;
  framework: string;
  license: string;
  dataset_source: string;
  checkpoint_available: boolean;
  training_summary: Record<string, number | string>;
  test_metrics: {
    overall: { precision: number; recall: number; mAP50: number; mAP50_95: number };
    class_D: { label: string; description: string; precision: number; recall: number; AP50: number; AP50_95: number };
    class_d: { label: string; description: string; precision: number; recall: number; AP50: number; AP50_95: number };
  };
  disclaimer: string;
}

export interface VirtualDentalCaseRead {
  id: number;
  code: string;
  title: string;
  condition_category: string;
  tooth_code: string;
  affected_surface: string;
  severity_label: string;
  educational_summary: string;
  is_simulated: boolean;
  tooth_highlights: {
    region?: string;
    stage?: number;
    color_token?: string;
  } | null;
  reference_source: string;
  created_at: string;
}

export interface TreatmentInformationRead {
  id: number;
  condition_key: string;
  title: string;
  overview: string;
  general_care_options: string[];
  professional_pathway: string[];
  prevention_tips: string[];
  source_name: string;
  source_url: string;
  safety_disclaimer: string;
  updated_at: string;
}

export interface UploadedImageRead {
  id: number;
  case_id: number | null;
  stored_filename: string;
  original_filename: string;
  content_type: string;
  file_size_bytes: number;
  width_px: number;
  height_px: number;
  sha256_checksum: string;
  uploaded_at: string;
}

export interface DetectionItem {
  class_id: number;
  class_name: 'D' | 'd' | string;
  confidence: number;
  bbox_xyxy: [number, number, number, number];
}

export interface AssessmentPredictionsPayload {
  model_available?: boolean;
  model_name?: string;
  model_version?: string;
  device?: string;
  image_width?: number;
  image_height?: number;
  confidence_threshold?: number;
  iou_threshold?: number;
  inference_time_ms?: number;
  total_detections?: number;
  count_D?: number;
  count_d?: number;
  detections?: DetectionItem[];
  disclaimer_required?: boolean;
  [key: string]: unknown;
}

export interface AssessmentRead {
  id: number;
  case_id: number | null;
  image_id: number;
  model_version_id: number | null;
  status: string;
  summary: string;
  confidence_threshold: number;
  predictions: AssessmentPredictionsPayload | null;
  annotated_image_path: string | null;
  disclaimer: string;
  created_at: string;
  model_available?: boolean;
  has_visualization?: boolean;
}

export interface CaseNoteRead {
  id: number;
  case_id: number;
  author_label: string;
  note_text: string;
  created_at: string;
  updated_at: string;
}

export interface CaseRead {
  id: number;
  case_reference: string;
  title: string;
  description: string | null;
  status: string;
  virtual_case_id: number | null;
  created_at: string;
  updated_at: string;
}

export interface CaseDetailRead extends CaseRead {
  virtual_case: VirtualDentalCaseRead | null;
  images: UploadedImageRead[];
  assessments: AssessmentRead[];
  notes: CaseNoteRead[];
}

export interface ReportRead {
  id: number;
  case_id: number;
  assessment_id: number | null;
  report_filename: string;
  file_size_bytes: number;
  includes_ai_predictions: boolean;
  generated_at: string;
}

export interface DashboardSummaryRead {
  total_cases: number;
  total_images: number;
  total_assessments: number;
  total_virtual_cases: number;
  total_reports: number;
  ai_model: ModelStatusRead;
  recent_cases: CaseRead[];
  disclaimer: string;
}
