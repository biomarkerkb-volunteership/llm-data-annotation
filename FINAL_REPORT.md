# LLM-Assisted Recuration of BiomarkerKB Records — Final Report

## 1. Project Overview

This project developed an LLM-assisted recuration system to identify annotation errors, propose corrections, and validate BiomarkerKB records against their cited scientific literature.

The system assists human curators without directly modifying the BiomarkerKB database.

## 2. Datasets

| Dataset | Records | Unique Biomarker IDs | QC Issues |
|---|---:|---:|---:|
| Top 50 Biomarkers | 96 | 90 | 60 |
| EDRN Biomarkers | 312 | 67 | 624 |

The Top 50 dataset was used for development and evaluation, while the EDRN dataset was used to test generalization.

## 3. Methodology

- **Quality Control:** Deterministic checks identify controlled vocabulary violations, missing fields, formatting inconsistencies, and invalid identifiers.
- **QC Rewriting:** An LLM generates structured correction proposals for flagged fields.
- **Literature Retrieval:** PubMed abstracts and available PMC full text are retrieved using the cited evidence source.
- **Evidence Validation:** Eight annotation fields are assessed against the retrieved literature, with supporting quotations, confidence scores, and correction proposals.
- **Human Review:** Records containing proposed corrections, unsupported annotations, insufficient evidence, or low-confidence assessments are flagged for curator review.

## 4. Evaluation Results

The Week 9 evaluation was conducted using the Week 8 batch outputs and 37 reviewed records from the 50-record gold-standard dataset, covering 148 field-level comparisons.

### Overall Error-Detection Performance

| Metric | QC Only | QC + Evidence Validation |
|---|---:|---:|
| Precision | 100% | 97.6% |
| Recall | 92.5% | 100% |
| F1-score | 96.1% | 98.8% |

### Per-Field Performance

| Field | Precision | Recall |
|---|---:|---:|
| Assessed biomarker entity | 50% | 100% |
| Assessed entity type | 100% | 100% |
| Change type | 100% | 100% |
| Aspect type | 100% | 100% |

### Key Findings

- Evidence validation identified three annotation errors missed by rule-based QC.
- The combined workflow produced one false positive involving gene nomenclature.
- Of 102 correction proposals comparable with reviewed gold values, 99 matched exactly, achieving **97.1% exact agreement**.
- Insufficient evidence and low confidence were the most common reasons for review.
- Samples of 20 proposed corrections and 10 biomarker-role assessments were prepared for curator review.

Detailed results are available in [WEEK9_EVALUATION.md](recuration_pipeline/WEEK9_EVALUATION.md).

## 5. Generalization

Dataset-specific settings were moved into JSON configuration files to support different input datasets, column mappings, delimiters, and execution settings.

| Configuration | Records Checked by QC | End-to-End Records Tested in Week 10 |
|---|---:|---:|
| Top 50 | 96 | 2 |
| EDRN | 312 | 5 |
| Modified EDRN subset | 5 | 5 |

The modified EDRN subset contained renamed columns and used CSV formatting. All three configurations were successfully tested without requiring dataset-specific changes to the Python implementation.

## 6. Final Batch Results

The final Top 50 batch was completed using the generalized workflow.

| Metric | Result |
|---|---:|
| Total records processed | 96/96 |
| Literature sources resolved | 95 |
| Literature retrieval success rate | 98.96% |
| Records with completed evidence validation | 94 |
| Field-level assessments | 752 |
| QC correction proposals | 60 |
| Records requiring human review | 94 |
| Records marked as accepted | 2 |

Checkpoint recovery was successfully demonstrated during an interrupted batch execution.

The high human-review rate reflects conservative review criteria and does not represent the annotation error rate.

Final results are available in `recuration_pipeline/week10_results/top50/`.

The Week 9 evaluation metrics were calculated separately using the earlier Week 8 outputs.

## 7. Repository Handoff

Related Python modules were consolidated, historical scripts were archived, and evaluation datasets and previous results were preserved.

Regression testing confirmed that QC results remained unchanged across all three dataset configurations following refactoring.

The repository includes configuration files, source code, evaluation results, final batch outputs, and execution instructions.

## 8. Limitations

- Only 37 of the 50 gold-standard records were fully reviewed.
- Independent curator feedback remains pending.
- Reviewed gold-standard labels were unavailable for biomarker-role evaluation.
- One final batch record had a missing PMID, and another received an incomplete structured LLM response.
- Limited source text and LLM interpretation errors can affect validation quality.
- Model-reported confidence scores are not statistically calibrated.
- Full end-to-end EDRN processing was limited to selected records.

## 9. Conclusion

The project successfully developed a reusable LLM-assisted recuration system combining deterministic quality control and literature-based evidence validation.

The combined approach achieved 97.6% precision, 100% recall, and 98.8% F1-score for error detection on the reviewed evaluation subset.

The final batch produced outputs for all 96 Top 50 records, demonstrating the system's ability to support evidence-based biomarker curation while maintaining human oversight.