# pipen-dry property test mapping

- **Repo:** pipen-dry
- **Branch:** property-tests
- **Base:** origin/master
- **Command:** `/home/pwwang/github/pipen-dry/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q`
- **Test count:** 2

## tests/property/test_dry_scheduler.py::test_submit_job_dir_outputs_contain_empty_placeholder

- **Invariant:** Every DIR output of the dry scheduler is created (including nested parent directories) and contains at least one empty placeholder file so the directory is non-empty.
- **Primary fix:** 96f9f9179c352681f2084cd5889ec4f350924dcc
- **Pre-fix buggy behaviour the test should expose:** For a DIR output, `submit_job` created the directory but left it empty; any downstream check that requires an output directory to be non-empty fails. The test should fail pre-fix because no placeholder file is created inside the directory.
- **Related commits:** 96f9f9179c352681f2084cd5889ec4f350924dcc

## tests/property/test_dry_scheduler.py::test_submit_job_mixed_output_contract_and_idempotency

- **Invariant:** For arbitrary mixes of FILE/DIR/VAR outputs, submitting a dry job writes rc/stdout/stderr markers, creates FILE outputs empty and DIR outputs non-empty with empty placeholder files, leaves VAR paths untouched, and is idempotent on repeated submission.
- **Primary fix:** 96f9f9179c352681f2084cd5889ec4f350924dcc
- **Pre-fix buggy behaviour the test should expose:** A mixed map containing a DIR output leaves that directory empty, violating the non-empty directory contract; repeated submission should otherwise preserve the same output state. The test should fail pre-fix on the empty DIR output.
- **Related commits:** 96f9f9179c352681f2084cd5889ec4f350924dcc

## Per-commit mapping

| sha | date | module | subject | test / reason |
| --- | --- | --- | --- | --- |
| 96f9f9179c352681f2084cd5889ec4f350924dcc | 2025-10-27 | pipen_dry.py | fix: generate an empty file for output directory to avoid failure | tests/property/test_dry_scheduler.py::test_submit_job_dir_outputs_contain_empty_placeholder |
| 526d07f9ce3a1933f224a0d0a947282c8046c8c2 | 2021-10-04 | - | 📝 Fix typo in README | docs only |
| 669342562a3db1d18c05848cdd428a2c2e2b21a7 | 2021-10-04 | pipen_dry.py | 🚨 Fix linting | style/formatting only - blank lines added between classes, no runtime change |

## Pre-fix verification (parent run)

Each test's `pre_fix_commit` was checked out in a temporary git worktree, `tests/property/` was copied there, and the test was run with the repository venv (`PYTHONPATH=<worktree>`). "failed" = an assertion failed on pre-fix code; "errored" = collection/import error because a symbol or API used by the test did not exist yet at the pre-fix commit. Raw results: `tests/property/verification.json`.

| test nodeid | pre-fix commit | result at pre-fix | observed |
|---|---|---|---|
| `tests/property/test_dry_scheduler.py::test_submit_job_dir_outputs_contain_empty_placeholder` | `9781e2f95d937907ad8a880aa7c4a7f198be4e12` | failed (assertion) at pre-fix | 1 failed in 0.97s |
| `tests/property/test_dry_scheduler.py::test_submit_job_mixed_output_contract_and_idempotency` | `9781e2f95d937907ad8a880aa7c4a7f198be4e12` | failed (assertion) at pre-fix | 1 failed in 0.97s |

Summary: 2 mapped tests; failed (assertion): 2.
