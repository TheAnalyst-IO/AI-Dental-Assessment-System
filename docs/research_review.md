# Research Review and Verified References

**Project:** AI-Assisted Dental Image Assessment and Virtual Treatment Planning System  
**Verification Method:** All scholarly citations below were verified directly via CrossRef REST API (`api.crossref.org/works/<DOI>`), Zenodo REST API (`zenodo.org/api/records/14827784`), and live HTTP checks performed on **2026-12-22**. No papers, authors, URLs, or metrics have been fabricated.

---

## 1. Candidate Base Paper (Primary Dataset Paper)

### Ahmed et al. (2025) — *Scientific Data*
- **Title:** Annotated intraoral image dataset for dental caries detection
- **Authors:** Syed Muhammad Faizan Ahmed, Muhammad Huzaifa Ghori, Aamna Khalid, Ayesha Nooruddin, Niha Adnan, Abhishek Lal, Fahad Umer
- **Journal:** *Scientific Data* (Springer Nature), Volume 12, Issue 1, Article 1297
- **Published:** 2025-07-25
- **DOI:** [https://doi.org/10.1038/s41597-025-05647-9](https://doi.org/10.1038/s41597-025-05647-9) (HTTP 200 verified; resolves to `https://www.nature.com/articles/s41597-025-05647-9`)
- **Paper License:** Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 (`CC BY-NC-ND 4.0`) — `https://creativecommons.org/licenses/by-nc-nd/4.0`
- **Associated Dataset:** Zenodo Record `14827784` — DOI [https://doi.org/10.5281/zenodo.14827784](https://doi.org/10.5281/zenodo.14827784) (Dataset license: **CC BY 4.0**, Open Access)
- **Relevance to This Project:** Directly matches our Module 1 scope (intraoral RGB photograph caries detection). Provides 6,313 annotated images across mixed and permanent dentitions in YOLO, COCO, Pascal VOC, and LabelMe bounding-box formats.
- **Note on Reported Benchmark Results:** Search summaries of the publisher/PubMed index report that five object detection models were benchmarked (YOLOv5s, YOLOv8s, YOLOv11, SSD-MobileNet-v2, Faster R-CNN), with YOLOv8s achieving the highest reported mAP@0.5 of `0.841`. This figure is **attributed strictly to the published study** (not our model) and should be cross-checked directly against the full text of the paper prior to thesis citation.
- **Note on Unverified Companion Code Link:** A GitHub URL referencing `MeDenTec/Tooth_decay_detection_in_intraoral_images` appeared in search snippets, but returned **HTTP 404** when checked on 2026-12-22 (`orgs/MeDenTec/repos` also returned HTTP 404). It is therefore **excluded** as a verified source.

---

## 2. Related Peer-Reviewed Dental Caries Detection Papers

### 2.1 Felsch et al. (2023) — *npj Digital Medicine*
- **Title:** Detection and localization of caries and hypomineralization on dental photographs with a vision transformer model
- **Authors:** Marco Felsch, Ole Meyer, Anne Schlickenrieder, Paula Engels, Jule Schönewolf, Felicitas Zöllner, Roswitha Heinrich-Weltzien, Marc Hesenius, Reinhard Hickel, Volker Gruhn, Jan Kühnisch
- **Journal:** *npj Digital Medicine*, Volume 6, Issue 1, Article 198
- **Published:** 2023-10-25
- **DOI:** [https://doi.org/10.1038/s41746-023-00944-2](https://doi.org/10.1038/s41746-023-00944-2) (HTTP 200 verified)
- **License:** Creative Commons Attribution 4.0 (`CC BY 4.0`)
- **Relevance:** Demonstrates transformer-based detection and localization on clinical dental photographs across caries and hypomineralization, underscoring the importance of distinguishing caries from developmental enamel defects.

### 2.2 Liu et al. (2024) — *BMC Oral Health*
- **Title:** Oral screening of dental calculus, gingivitis and dental caries through segmentation on intraoral photographic images using deep learning
- **Authors:** Yi Liu, Yuxi Cheng, Yang Song, Daoheng Cai, Niankun Zhang
- **Journal:** *BMC Oral Health*, Volume 24, Issue 1, Article 1287
- **Published:** 2024-10-25
- **DOI:** [https://doi.org/10.1186/s12903-024-05072-1](https://doi.org/10.1186/s12903-024-05072-1) (HTTP 200 verified)
- **License:** `CC BY-NC-ND 4.0`
- **Relevance:** Illustrates multi-condition segmentation on intraoral photographs (calculus, gingivitis, caries), showing why task selection depends heavily on pixel-level mask availability.

### 2.3 Krothapalli & Kapalavayi (2025) — *Journal of Global Oral Health*
- **Title:** Deep learning in dental diagnostics: Caries detection through smartphone photographs – A systematic review
- **Authors:** Niranjani Krothapalli, Neelima Cherukumalli Kapalavayi
- **Journal:** *Journal of Global Oral Health*, Volume 8, pp. 91–97
- **Published:** 2025-12-06
- **DOI:** [https://doi.org/10.25259/JGOH_30_2025](https://doi.org/10.25259/JGOH_30_2025) (HTTP 200 verified)
- **License:** Not specified in CrossRef metadata (check publisher page before reusing figures/text).
- **Relevance:** Synthesizes deep learning performance on smartphone intraoral photographs, highlighting tele-dentistry potential alongside key failure modes: lighting inconsistency, saliva reflections, plaque/calculus confusion, and lower sensitivity for early non-cavitated lesions.

### 2.4 Acosta et al. (2025/2026) — *Japanese Dental Science Review*
- **Title:** Diagnostic accuracy and feasibility of artificial intelligence-driven smartphone imaging for dental caries detection: A systematic review
- **Authors:** Joseph Macadaeg Acosta, Alexander Patera Nugraha, Kunhua Yang, Juan Ramón Vanegas Sáenz, Aobo Ma, Pagaporn Pantuwadee Pisarnturakit, Guang Hong
- **Journal:** *Japanese Dental Science Review*, Volume 62, pp. 14–25
- **Published:** DOI accepted 2025-11 (`2025.11.001`); CrossRef issue date `2026-12`
- **DOI:** [https://doi.org/10.1016/j.jdsr.2025.11.001](https://doi.org/10.1016/j.jdsr.2025.11.001) (HTTP 200 verified)
- **License:** `CC BY-NC-ND 4.0` (Elsevier TDM terms also listed in CrossRef)
- **Relevance:** Evaluates AI-driven smartphone imaging for caries detection (including YOLO variants and lightweight CNNs), supporting mobile/educational screening prototypes while emphasizing human clinical oversight.

---

## 3. Verified Clinical & Educational References (Module 2 & Module 3)

These official public health and dental organization pages were checked live on **2026-12-22** (HTTP 200 verified) and ground the educational information displayed in Virtual Dental Simulation and Treatment Planning:

| Organization | Resource Title | Verified URL |
| --- | --- | --- |
| **World Health Organization (WHO)** | Oral Health — Fact Sheet | [https://www.who.int/news-room/fact-sheets/detail/oral-health](https://www.who.int/news-room/fact-sheets/detail/oral-health) |
| **American Dental Association (ADA)** | Caries Management Clinical Practice Guidelines | [https://www.ada.org/resources/research/science-and-research-institute/evidence-based-dental-research/caries-management-clinical-practice-guidelines](https://www.ada.org/resources/research/science-and-research-institute/evidence-based-dental-research/caries-management-clinical-practice-guidelines) |
| **American Dental Association (ADA)** | Caries Risk Assessment and Management | [https://www.ada.org/resources/ada-library/oral-health-topics/caries-risk-assessment-and-management](https://www.ada.org/resources/ada-library/oral-health-topics/caries-risk-assessment-and-management) |
| **ADA MouthHealthy** | Cavities (Patient Education) | [https://www.mouthhealthy.org/all-topics-a-z/cavities](https://www.mouthhealthy.org/all-topics-a-z/cavities) |
| **CDC (U.S.)** | Cavities (Tooth Decay) — About | [https://www.cdc.gov/oral-health/about/cavities-tooth-decay.html](https://www.cdc.gov/oral-health/about/cavities-tooth-decay.html) |
| **CDC (U.S.)** | Oral Health Prevention | [https://www.cdc.gov/oral-health/prevention/index.html](https://www.cdc.gov/oral-health/prevention/index.html) |

> **Clinical Framework Reference (Educational Staging):** Coronal caries educational stage descriptions in Module 2 align with the conceptual progression of the **International Caries Detection and Assessment System (ICDAS)** ordinal scale (0 = sound, 1–2 = initial enamel change, 3–4 = localized breakdown / underlying dentin shadow, 5–6 = distinct/extensive cavity with visible dentin). Automated staging is **not** performed by the AI model unless clinically verified ICDAS labels exist in the dataset.

---

## 4. Proposed Research Contribution / Integration Gap

Existing literature commonly addresses individual tasks in isolation:
- Caries detection/localization on photographs (Ahmed et al., 2025; Felsch et al., 2023)
- Multi-condition intraoral segmentation (Liu et al., 2024)
- Systematic reviews of smartphone AI screening (Krothapalli & Kapalavayi, 2025; Acosta et al., 2025/2026)

This project's academic contribution is **workflow integration** rather than claiming a novel clinical neural architecture: uniting (1) honest, reproducible AI caries object-detection assessment, (2) interactive 2D educational dental simulation, (3) source-attributed non-diagnostic treatment-planning education, and (4) persistent case management with PDF reporting inside one cohesive, locally runnable software system.
