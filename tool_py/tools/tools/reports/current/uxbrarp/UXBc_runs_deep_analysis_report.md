# UXBc Runs Deep Analysis

- run_count: **4**

- unique_test_count: **1**

- output_mismatch_count: **0**

## Status pivot

| layer | status | count | rate |
| --- | --- | --- | --- |
| ast | NO_REPORT | 4 | 1.0 |
| mir | NO_REPORT | 4 | 1.0 |
| x64_ast | NO_REPORT | 4 | 1.0 |
| mir_x64 | NO_REPORT | 4 | 1.0 |

## Broken layers

| broken_layer | run_count | unique_test_count | sample_tests | sample_cause |
| --- | --- | --- | --- | --- |
| RUNNER_REPORT_MISSING | 4 | 1 |  | reports/differential_report.json yok |

## Test summary

| source | run_count | features | ast_pass | mir_pass | x64_ast_pass | mir_x64_pass | ast_mir_equal_false | broken_layers | sample_cause |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | 4 | basic_unknown | 0 | 0 | 0 | 0 | 0 | RUNNER_REPORT_MISSING:4 | reports/differential_report.json yok |

## Feature summary

| feature | run_count | unique_test_count | ast_pass_rate | mir_pass_rate | x64_ast_pass_rate | mir_x64_pass_rate | ast_mir_mismatch_count | top_broken_layers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| basic_unknown | 4 | 1 | 0.0 | 0.0 | 0.0 | 0.0 | 0 | RUNNER_REPORT_MISSING:4 |

## Mismatches

| source | run_id | features | ast_output | mir_output | cause |
| --- | --- | --- | --- | --- | --- |