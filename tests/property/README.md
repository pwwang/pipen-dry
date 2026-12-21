# Property tests for pipen-dry

These tests encode general invariants restored by historical fixes in pipen-dry,
primarily the dry scheduler's output-generation contract (`submit_job`).

Run from the repository root with the project environment:

```bash
/home/pwwang/github/pipen-dry/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q
```

The suite is offline and deterministic. Hypothesis properties use
`@settings(max_examples=50, deadline=None, database=None)` over generated
unicode/dash keys, nested path segments, and mixed FILE/DIR/VAR output types.
All temporary files are created under pytest's `tmp_path`.
