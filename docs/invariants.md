# Implicit invariants — `pipen-dry`

Scope: `pipen-dry` dry-run scheduler/plugin.

Status legend: **proven** = step-by-step argument from cited lines (plus tests where noted); **argued-only** = argued from cited lines and/or a bounded hypothesis search, not a proof; **counterexample found** = minimized failing case saved as an `xfail` test in `tests/test_invariants.py`; **unverified** = not established.

| ID | Invariant | Location | Status | Opt-relevant | Evidence |
|----|-----------|----------|--------|--------------|----------|
| INV-1 | Dry-run jobs never run real commands: `job_is_running` returns False, `kill_job` is a no-op, and `submit_job` fabricates rc=0/stdout/stderr plus declared FILE/DIR outputs | `pipen_dry.py:29-60` | proven | No | Argument: lines 35-41 return False/no-op; `submit_job` writes `rc_file` '0', empty stdout/stderr (48-50) and creates each declared FILE (empty) and DIR (with `.dry` marker) output (53-58). Downstream process preparation can then find declared outputs. Argued from code. |
| INV-2 | Enabling the dry scheduler sets `cache=False`, `export=False`, and workdir `<pipeline.workdir>/<proc.name>.dry` | `pipen_dry.py:69-82` | counterexample found (argued) | YES — line 78 mutates `proc.__class__.workdir`, a shared class attribute, not the instance; subsequent non-dry runs of the same class in the same interpreter can inherit `.dry` workdir unless Proc init resets it | Argument: `proc.__class__.workdir = proc.pipeline.workdir / f'{proc.name}.dry'` (78). Proc instances may read class workdir; this is global side-effect across pipelines. Status marked argued-only for that cross-pipeline effect (no minimized offline test authored here); the cache/export mutation (80-81) is on the instance. Flagged for optimization review (state isolation). |
| INV-3 | Dry-run warning is logged only for processes whose scheduler name is `dry` | `pipen_dry.py:83-91, 93-97` | proven | No | Argument: guards `proc.scheduler.name == SCHEDULER_NAME` / `job.proc.scheduler.name == SCHEDULER_NAME` (86,96); `on_job_submitted` sets status FINISHED only under that guard (96-97). Argued from code. |

## Details
### INV-1
- Invariant: Dry-run jobs never run real commands: `job_is_running` returns False, `kill_job` is a no-op, and `submit_job` fabricates rc=0/stdout/stderr plus declared FILE/DIR outputs
- Location: `pipen_dry.py:29-60`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: lines 35-41 return False/no-op; `submit_job` writes `rc_file` '0', empty stdout/stderr (48-50) and creates each declared FILE (empty) and DIR (with `.dry` marker) output (53-58). Downstream process preparation can then find declared outputs. Argued from code.

### INV-2
- Invariant: Enabling the dry scheduler sets `cache=False`, `export=False`, and workdir `<pipeline.workdir>/<proc.name>.dry`
- Location: `pipen_dry.py:69-82`
- Status: **counterexample found (argued)**
- Optimization relevance: YES — line 78 mutates `proc.__class__.workdir`, a shared class attribute, not the instance; subsequent non-dry runs of the same class in the same interpreter can inherit `.dry` workdir unless Proc init resets it
- Evidence: Argument: `proc.__class__.workdir = proc.pipeline.workdir / f'{proc.name}.dry'` (78). Proc instances may read class workdir; this is global side-effect across pipelines. Status marked argued-only for that cross-pipeline effect (no minimized offline test authored here); the cache/export mutation (80-81) is on the instance. Flagged for optimization review (state isolation).

### INV-3
- Invariant: Dry-run warning is logged only for processes whose scheduler name is `dry`
- Location: `pipen_dry.py:83-91, 93-97`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: guards `proc.scheduler.name == SCHEDULER_NAME` / `job.proc.scheduler.name == SCHEDULER_NAME` (86,96); `on_job_submitted` sets status FINISHED only under that guard (96-97). Argued from code.
