export interface VerifiedPaper {
  citation: string;
  title: string;
  journal: string;
  published: string;
  doiUrl: string;
  license: string;
  relevance: string;
  isBasePaper?: boolean;
}

export const VERIFIED_PAPERS: VerifiedPaper[] = [
  {
    citation: 'Ahmed et al. (2025)',
    title: 'Annotated intraoral image dataset for dental caries detection',
    journal: 'Scientific Data, 12(1), Article 1297',
    published: '2025-07-25',
    doiUrl: 'https://doi.org/10.1038/s41597-025-05647-9',
    license: 'Paper: CC BY-NC-ND 4.0 | Dataset: CC BY 4.0',
    relevance: 'Primary candidate dataset: 6,313 intraoral RGB images with object-detection bounding boxes (d / D).',
    isBasePaper: true,
  },
  {
    citation: 'Felsch et al. (2023)',
    title: 'Detection and localization of caries and hypomineralization on dental photographs with a vision transformer model',
    journal: 'npj Digital Medicine, 6(1), Article 198',
    published: '2023-10-25',
    doiUrl: 'https://doi.org/10.1038/s41746-023-00944-2',
    license: 'CC BY 4.0',
    relevance: 'Demonstrates distinguishing caries from developmental enamel defects on clinical photographs.',
  },
  {
    citation: 'Liu et al. (2024)',
    title: 'Oral screening of dental calculus, gingivitis and dental caries through segmentation on intraoral photographic images using deep learning',
    journal: 'BMC Oral Health, 24(1), Article 1287',
    published: '2024-10-25',
    doiUrl: 'https://doi.org/10.1186/s12903-024-05072-1',
    license: 'CC BY-NC-ND 4.0',
    relevance: 'Shows multi-condition segmentation requires pixel-level masks unavailable in bounding-box-only sets.',
  },
  {
    citation: 'Krothapalli & Kapalavayi (2025)',
    title: 'Deep learning in dental diagnostics: Caries detection through smartphone photographs – A systematic review',
    journal: 'Journal of Global Oral Health, 8, pp. 91–97',
    published: '2025-12-06',
    doiUrl: 'https://doi.org/10.25259/JGOH_30_2025',
    license: 'Check publisher page',
    relevance: 'Highlights smartphone imaging limitations: lighting variation, saliva glare, and early enamel lesions.',
  },
  {
    citation: 'Acosta et al. (2025/2026)',
    title: 'Diagnostic accuracy and feasibility of artificial intelligence-driven smartphone imaging for dental caries detection: A systematic review',
    journal: 'Japanese Dental Science Review, 62, pp. 14–25',
    published: 'DOI Nov 2025 / Vol Dec 2026',
    doiUrl: 'https://doi.org/10.1016/j.jdsr.2025.11.001',
    license: 'CC BY-NC-ND 4.0',
    relevance: 'Evaluates YOLO variants and lightweight CNNs while reinforcing clinician oversight.',
  },
];

export const DATASET_METADATA = {
  title: 'Annotated intraoral image dataset for dental caries detection',
  zenodoRecordId: '14827784',
  doiUrl: 'https://doi.org/10.5281/zenodo.14827784',
  apiUrl: 'https://zenodo.org/api/records/14827784',
  license: 'CC BY 4.0 (Open Access)',
  publishedDate: '2025-02-07',
  declaredImageCount: '6,313 intraoral RGB photographs',
  task: 'Object detection (bounding boxes around teeth with visible decay)',
  labels: [
    { code: 'D', meaning: 'Permanent-tooth category (class ID 0; possible affected-tooth region)' },
    { code: 'd', meaning: 'Primary-tooth category (class ID 1; possible affected-tooth region)' },
  ],
  doesNotProvide: [
    'Confirmed dental diagnosis',
    'Disease severity grading (e.g., early vs. advanced / ICDAS scores)',
    'Exact pixel-level lesion segmentation masks or cavity boundaries',
    'Lesion depth or disease progression prediction',
    'FDI tooth numbering (11–48)',
    'Clinical treatment requirements or prescriptions',
  ],
  files: [
    { name: 'Benchmarking Dataset.zip', size: '1,496.83 MiB', md5: '852520f16faf65f4704ee06bd82561fa', status: 'Audited in Colab (2,141 clean imgs)' },
    { name: 'Dataset.zip', size: '1,503.10 MiB', md5: '89307871ac2f08f4a8f3a7da1f18db31', status: 'Not used (unsplit archive)' },
    { name: 'Data tree.txt', size: '4,133 bytes', md5: 'a56d8d3964bb2352d5ebb706c7a763dc', status: 'Downloaded & inspected' },
  ],
};

export const CLINICAL_SOURCES = [
  { name: 'WHO — Oral Health Fact Sheet', url: 'https://www.who.int/news-room/fact-sheets/detail/oral-health' },
  {
    name: 'ADA — Caries Management Clinical Practice Guidelines',
    url: 'https://www.ada.org/resources/research/science-and-research-institute/evidence-based-dental-research/caries-management-clinical-practice-guidelines',
  },
  {
    name: 'ADA — Caries Risk Assessment and Management',
    url: 'https://www.ada.org/resources/ada-library/oral-health-topics/caries-risk-assessment-and-management',
  },
  { name: 'ADA MouthHealthy — Cavities', url: 'https://www.mouthhealthy.org/all-topics-a-z/cavities' },
  { name: 'CDC — Cavities (Tooth Decay)', url: 'https://www.cdc.gov/oral-health/about/cavities-tooth-decay.html' },
  { name: 'CDC — Oral Health Prevention', url: 'https://www.cdc.gov/oral-health/prevention/index.html' },
];
