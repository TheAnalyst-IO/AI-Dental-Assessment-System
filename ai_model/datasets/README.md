# AI Datasets Directory

Raw dataset archives and extracted images are **gitignored** to keep the repository lightweight and respect data redistribution practices.

## Verified Primary Dataset

- **Title:** Annotated intraoral image dataset for dental caries detection
- **Authors:** Syed Muhammad Faizan Ahmed, Muhammad Huzaifa Ghori, Aamna Khalid, Ayesha Nooruddin, Niha Adnan, Abhishek Lal, Fahad Umer (Aga Khan University)
- **Zenodo Record:** `14827784`
- **DOI:** https://doi.org/10.5281/zenodo.14827784
- **API Metadata:** https://zenodo.org/api/records/14827784
- **License:** Creative Commons Attribution 4.0 International (**CC BY 4.0**)
- **Accompanying Paper:** *Scientific Data* (2025), 12(1), Article 1297 — https://doi.org/10.1038/s41597-025-05647-9 (paper license: CC BY-NC-ND 4.0)

## Files Hosted on Zenodo

| Filename | Exact Size (bytes) | MD5 Checksum |
| --- | ---: | --- |
| `Benchmarking Dataset.zip` | 1,569,536,122 | `852520f16faf65f4704ee06bd82561fa` |
| `Dataset.zip` | 1,576,115,314 | `89307871ac2f08f4a8f3a7da1f18db31` |
| `Data tree.txt` | 4,133 | `a56d8d3964bb2352d5ebb706c7a763dc` |

## Verify Free Space & Checksums

Run the helper script before downloading:

```powershell
python ai_model/datasets/verify_dataset.py
```

Pass `--file` after manually downloading an archive to verify its MD5 checksum against the official Zenodo record metadata.
