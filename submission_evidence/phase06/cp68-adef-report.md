# SecureCommerce Lab - ADEF Evaluation Report

## 1. Evidence Inventory

Total observations: 325.

| Evidence type | Observations |
|---|---:|
| FUNCTIONAL | 126 |
| CONTROL | 9 |
| SIMULATION | 10 |
| PERFORMANCE | 180 |
| SECURITY | 0 |

## 2. Quantitative Metrics

| Metric | Numerator | Denominator | Result |
|---|---:|---:|---:|
| ASR | 0 | 0 | N/A |
| APR | 0 | 0 | N/A |
| FPR | 0 | 0 | N/A |
| FTPR | 126 | 126 | 100.00% |
| CVPR | 9 | 9 | 100.00% |
| SOR | 10 | 10 | 100.00% |

## 3. Synthetic Defense Layer Contributions

| Model | Control | Individual | Combined | Gain (pp) |
|---|---|---:|---:|---:|
| ABL-01 | SC-04 | 50.00% | 100.00% | 50.00 |
| ABL-01 | SC-05 | 50.00% | 100.00% | 50.00 |
| ABL-02 | SC-10 | 33.33% | 100.00% | 66.67 |
| ABL-02 | SC-11 | 33.33% | 100.00% | 66.67 |
| ABL-02 | SC-12 | 33.33% | 100.00% | 66.67 |
| ABL-03 | SC-16 | 50.00% | 100.00% | 50.00 |
| ABL-03 | SC-17 | 50.00% | 100.00% | 50.00 |

## 4. Performance Evaluation

| Workload | Reference median (ms) | Secured median (ms) | Overhead |
|---|---:|---:|---:|
| catalogue-listing | 0.5183 | 0.7375 | 42.29% |
| normal-product-search | 0.5500 | 0.6959 | 26.52% |
| product-detail | 0.5577 | 0.6473 | 16.06% |

## 5. Limitations

- Functional results describe 126 selected historical cases.
- Control results describe nine selected component assertions.
- Simulation results describe declared synthetic properties.
- Performance results describe one in-process VM benchmark.
- Checksums do not independently establish evidence authenticity.
- No reviewed empirical attack outcome evidence is available.
- The combined inventory is not a sample of independent attacks.

## 6. Evidence Traceability

Generation baseline: a480683467e29beeb5b82cdaa207e669ec908315.

Generation source state: working_tree.

- evidence/phase05/cp60d-functional-regression.xml
  SHA-256: a12a07e13ef348ca5c6fa964e7e5fe7f60802afc02db41dedcdfb33804aa8648
- evidence/phase06/cp65-control-assurance.xml
  SHA-256: d6d8399447e37cbf3b35eb82f5f513ebcb1e6b289b55d326b92714c5627f9807
- evidence/phase06/cp65-control-records.json
  SHA-256: 546a616261c54b24aaa2959b3150a14f1912768c8e4f7f741fcb8900d2a3ecea
- evidence/phase06/cp66-model-results.json
  SHA-256: d20c4d60d12cb3ed265ef4d2d86390f6e783d26af9f12da9c6e14acced8b9e57
- evidence/phase06/cp67-catalogue-performance.json
  SHA-256: f539655f823870244a5f380805b7f7b12a8aef2368b68f21bac3c4de34a02d90
