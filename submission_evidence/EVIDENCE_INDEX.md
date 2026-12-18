# SecureCommerce Lab — Submission Evidence Index

## 1. Purpose and Provenance

This supplementary collection supports the academic report
and technical demonstration through selected, traceable
evaluation and runtime assurance artifacts.

Technical baseline:

`61d974ffecc0d54d2b360ffe26fa30de65dcb28e`

The collection contains 25 designated evidence artifacts
copied without content modification from the original
evaluation directories. Historical source provenance is
retained in the original records.

This package supports academic inspection and reproducibility
within the documented experimental scope. It is not a
production security certification.

## 2. Evaluation Inventory

| Evidence collection | Observations | Interpretation |
|---|---:|---|
| Historical functional regression | 126/126 passed | Selected legitimate functional behaviour |
| Historical defensive component verification | 34/34 passed | Selected component assertions |
| Synthetic model consistency | 10/10 matched | Agreement with declared model properties |
| Historical performance measurements | 180 | Three legitimate catalogue workloads |
| Historical consolidated inventory | 350 | Heterogeneous observations |
| Supplemental component assurance | 13/13 passed | Separate supplementary collection |
| Historical control identifiers represented | 9/18 | Evidence representation |
| Control identifiers across both collections | 13/18 | Combined evidence representation |

Ten supplemental assertions repeat existing account policy
tests, while three represent additional component assertions.

The supplemental collection does not modify the historical
350-observation inventory.

## 3. Functional and Defensive Verification

| Artifact | Purpose |
|---|---|
| [CP-60D functional regression](phase05/cp60d-functional-regression.xml) | Original JUnit evidence for 126 selected functional tests |
| [CP-65 control assurance](phase06/cp65-control-assurance.xml) | Original JUnit evidence for nine selected defensive assertions |
| [CP-65 control records](phase06/cp65-control-records.json) | Structured control observations derived from the earlier assurance batch |
| [CP-70 control assurance](phase07/cp70-control-assurance.xml) | Original JUnit evidence for 25 additional historical control assertions |
| [CP-70 control records](phase07/cp70-control-records.json) | Original structured observations retained for provenance |
| [CP-70R corrected control records](phase07/cp70r-control-records.json) | Corrected control attribution for consolidated analysis |
| [CP-73E component assurance](quality/cp73e-component-assurance.xml) | Ten supplemental account policy assertions |
| [CP-73E primary assurance](quality/cp73e-primary-assurance.xml) | Three additional assertions covering text encoding, tracking identifiers and token validation |
| [CP-73E supplemental records](quality/cp73e-supplemental-control.json) | Separate structured collection of 13 supplemental assertions |

The CP-70R correction reassigns ten authorisation helper
observations from SC-15 to SC-14. It does not introduce
new experimental measurements.

## 4. ADEF and Model-Based Evaluation

| Artifact | Purpose |
|---|---|
| [CP-66 model results](phase06/cp66-model-results.json) | Three synthetic defense-layer studies and their declared properties |
| [CP-68 ADEF report — JSON](phase06/cp68-adef-report.json) | Machine-readable historical intermediate evaluation report |
| [CP-68 ADEF report — Markdown](phase06/cp68-adef-report.md) | Human-readable historical intermediate evaluation report |
| [CP-71 consolidated analysis](phase07/cp71-results/analysis.json) | Corrected historical consolidated evaluation |
| [Control coverage data](phase07/cp71-results/control-coverage.csv) | Imported control observation distribution |
| [Control coverage figure](phase07/cp71-results/control-coverage.png) | Visual representation of historical control evidence |

Earlier Phase 06 reports are retained unchanged as historical
artifacts. The corrected Phase 07 analysis and final quality
review provide the later evaluation interpretation.

Synthetic models demonstrate consistency with declared
protective properties. They do not establish empirical
attack prevention or causal defense-layer effectiveness.

## 5. Performance Evaluation

| Artifact | Purpose |
|---|---|
| [CP-67 catalogue benchmark](phase06/cp67-catalogue-performance.json) | Original dataset of 180 measured latency observations |
| [Median latency data](phase07/cp71-results/performance.csv) | Historical descriptive performance comparison |
| [Median latency figure](phase07/cp71-results/performance.png) | Visual comparison of measured median latency |
| [Latency comparison](quality/cp73f-performance/latency-comparison.csv) | Reconciled performance and tail-latency comparison |
| [Latency distribution data](quality/cp73f-performance/latency-distribution.csv) | Distribution statistics from the original benchmark |
| [Latency distribution figure](quality/cp73f-performance/latency-distribution.png) | Quartile-based visualisation with retained outliers |
| [CP-73F analysis manifest](quality/cp73f-performance/manifest.json) | Analytical provenance and methodological limitations |

The supplemental distribution analysis reuses the original
180 latency observations. No additional performance
measurements were collected.

| Workload | Median overhead | P95 overhead |
|---|---:|---:|
| Catalogue listing | 42.29% | 31.79% |
| Product search | 26.52% | 14.42% |
| Product detail | 16.06% | 42.18% |

Results describe one sequential, in-process benchmark
on a single virtual machine. They do not establish
statistical significance, production performance or
causal overhead attributable to individual controls.

## 6. Secured Runtime Assurance

| Artifact | Purpose |
|---|---|
| [CP-73G deployment record](quality/cp73g-deployment.txt) | Historical secured deployment verification |
| [CP-73G runtime verification](quality/cp73g-runtime-verification.txt) | Process hardening, least privilege and legitimate HTTP smoke checks |
| [CP-73G source checksums](quality/cp73g-source-SHA256SUMS.txt) | Reference manifest for secured deployment source integrity |

Historical runtime verification established 29/29 source
matches, 16/16 runtime dependency metadata matches and
four successful legitimate HTTP smoke checks.

Only the secured deployment was synchronised and verified.
These records do not establish current runtime state,
reference deployment equivalence or complete attack
prevention effectiveness.

## 7. Authoritative Supporting Documentation

- [Final Technical Quality Review](../documentation/FINAL_QUALITY_REVIEW.md)
- [ADEF Evaluation Methodology](../documentation/ADEF_EVALUATION_METHODOLOGY.md)
- [Phase 07 Evaluation](../documentation/PHASE_07_EVALUATION.md)
- [Defense-in-Depth Design](../documentation/DEFENSE_IN_DEPTH.md)
- [Threat-Control Mapping](../documentation/THREAT_CONTROL_MAPPING.md)
- [Operational Risk Assessment](../documentation/OPERATIONAL_RISK_ASSESSMENT.md)
- [Runtime Security](../documentation/RUNTIME_SECURITY.md)
- [Final STRIDE Report v2.0](../threat_model/SCL_STRIDE_Report_v2.0.pdf)
- [Final STRIDE Model v2.0](../threat_model/SCL_STRIDE_Threat_Model_v2.0.json)
- [Final Data Flow Diagram v2.0](../threat_model/SCL_DFD_v2.0.png)

Version 2.0 is the authoritative operational threat model.
Version 1.0 remains preserved as a historical baseline.

## 8. Interpretation and Limitations

- Functional pass rates describe selected legitimate workflows.
- Control pass rates describe selected component assertions.
- Evidence representation is not a measure of risk reduction.
- Empirical ASR, APR and FPR remain unavailable.
- Synthetic models are not empirical ablation experiments.
- Historical measurements retain their original provenance.
- All eleven operational threats remain open.
- Formal residual risk acceptance has not been established.
- The application is an isolated academic laboratory,
  not a production-ready e-commerce platform.

## 9. Evidence Integrity

The [SHA-256 manifest](SHA256SUMS.txt) records the original
fingerprints of all 25 packaged evidence artifacts.

From the repository root, run:

    cd submission_evidence
    sha256sum -c SHA256SUMS.txt

All 25 entries should pass verification.

Matching checksums establish content consistency with the
recorded reference fingerprints. They do not independently
authenticate the evidence producer or establish complete
experimental validity.
