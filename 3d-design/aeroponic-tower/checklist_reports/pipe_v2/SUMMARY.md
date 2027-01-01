# Check results

8 plates checked: 5 with no failed line, 3 with at least one. 39.8 h and 1044 g in all.

| Plate | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | Time | Weight |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 00_FIT_TEST_PETG_print_first | pass | pass | pass | pass | pass | pass | - | - | pass | 2.7 h | 65 g |
| 00_FIT_TEST_TPU_print_first | **FAIL** | pass | pass | **FAIL** | pass | pass | - | - | pass | 0.3 h | 5 g |
| 01_pockets_print_2x | pass | pass | pass | pass | pass | pass | - | - | pass | 13.5 h | 289 g |
| 02_shower_lid_foot_collar_print_1x | pass | pass | pass | pass | pass | pass | - | - | pass | 6.5 h | 258 g |
| 03_drill_guide_print_1x | pass | pass | pass | pass | pass | pass | - | - | pass | 2.3 h | 74 g |
| 04_TPU_seals_thick_for_3.3mm_wall_print_2x | **FAIL** | pass | pass | **FAIL** | pass | pass | - | - | pass | 1.8 h | 39 g |
| 04_TPU_seals_thin_for_3.9mm_wall_print_2x | **FAIL** | pass | pass | **FAIL** | pass | pass | - | - | pass | 1.5 h | 28 g |
| 05_optional_net_cups_print_1x | pass | pass | pass | pass | pass | pass | - | - | pass | 11.1 h | 285 g |

## Line 1 fails on 3: Fits the A2L
- 00_FIT_TEST_TPU_print_first: TPU is not set up here. The A2L is open and its bed stops at 80 C, so use PLA or PETG
- 04_TPU_seals_thick_for_3.3mm_wall_print_2x: TPU is not set up here. The A2L is open and its bed stops at 80 C, so use PLA or PETG
- 04_TPU_seals_thin_for_3.9mm_wall_print_2x: TPU is not set up here. The A2L is open and its bed stops at 80 C, so use PLA or PETG

## Line 4 fails on 3: Strong at its weak point
- 00_FIT_TEST_TPU_print_first: 10 N along z: weakest 0 mm in, 27.6 MPa, 0.5x margin (assumed knock at the top: give the real load with --load), needs 2x
- 04_TPU_seals_thick_for_3.3mm_wall_print_2x: 10 N along z: weakest 0 mm in, 27.6 MPa, 0.5x margin (assumed knock at the top: give the real load with --load), needs 2x
- 04_TPU_seals_thin_for_3.9mm_wall_print_2x: 10 N along z: weakest 0 mm in, 27.6 MPa, 0.5x margin (assumed knock at the top: give the real load with --load), needs 2x
