# Final Dataset Audit

## Source archive

- Public release asset: `training_data.zip`
- Size: 242,340,118 bytes
- SHA256: `ECD313D39D947876733DF7DBB5940E99D2391D04FAAC3FD0A0F8329108021A9D`
- The archive is intentionally excluded from Git.

## Raw contents

| Category | Count |
|---|---:|
| AI-generated images | 45 |
| Other still images | 21 |
| Existing video slices | 5 |
| Videos | 3 |
| Total decodable images | 71 |
| Existing annotation/config files | 0 |

All 71 images decoded successfully. No exact duplicate image files were found. The archive also contains macOS metadata, which the preparation script ignores.

## Prepared dataset

The GPU-server preparation run extracted and perceptually deduplicated video frames, then produced:

| Split | Images |
|---|---:|
| Train | 66 |
| Validation | 16 |
| Test | 23 |
| Total | 105 |

AI-generated images are train-only. Frames from the same source video remain in one split to prevent temporal leakage.

## Limitations and required review

- The source archive contains no human ground-truth labels.
- The imagery is dominated by crowded, wide-angle reading-room scenes.
- `free` and object-only `suspected` seats are underrepresented.
- Pseudo labels are suitable for bootstrapping but are not valid final ground truth.
- Every validation and test label must be reviewed before final metrics are reported.
- Detection mAP and seat-state Macro-F1 must be reported separately.
