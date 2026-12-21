"""Property tests for the dry-run scheduler's output generation."""

from __future__ import annotations

import asyncio
import hashlib
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
from panpath import PanPath
from pipen.defaults import ProcOutputType

from pipen_dry import PipenDryScheduler


SETTINGS = settings(
    max_examples=50,
    deadline=None,
    database=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)

# Keys may be arbitrary text (empty, unicode, dashes, etc.).
_keys = st.text(
    alphabet=st.characters(blacklist_categories=("Cs",)),
    min_size=0,
    max_size=12,
)
# Path segments must stay valid single components on the local filesystem.
_segment = st.text(
    alphabet=st.sampled_from(list("abcXYZ019-_") + ["ü", "é", "中", "日", "ß"]),
    min_size=1,
    max_size=8,
)
_segments = st.lists(_segment, min_size=1, max_size=3)
_dir_items = st.lists(
    st.tuples(_keys, _segments),
    min_size=1,
    max_size=4,
    unique_by=lambda item: item[0],
).map(
    lambda pairs: [
        (key, ProcOutputType.DIR, segments) for key, segments in pairs
    ]
)
_mixed_items = st.lists(
    st.tuples(
        _keys,
        st.sampled_from(
            [ProcOutputType.FILE, ProcOutputType.DIR, ProcOutputType.VAR]
        ),
        _segments,
    ),
    min_size=0,
    max_size=5,
    unique_by=lambda item: item[0],
)


def _ensure_dir(items, used_keys):
    """Append a DIR output with a fresh key if none is present."""
    if any(typ == ProcOutputType.DIR for _, typ, _ in items):
        return items
    key = "dry-dir-output"
    n = 0
    while key in used_keys:
        n += 1
        key = f"dry-dir-output-{n}"
    return items + [(key, ProcOutputType.DIR, ("dir-out",))]


@pytest.fixture(scope="module")
def work_root(tmp_path_factory):
    return tmp_path_factory.mktemp("pipen_dry_property")


def _make_job(root: Path, index: int, items):
    """Create a minimal Job-like object with PanPath output specs."""
    shutil.rmtree(root, ignore_errors=True)
    meta = root / "meta"
    meta.mkdir(parents=True)
    out_map = {}
    out_types = {}
    paths = {}
    for pos, (key, typ, segments) in enumerate(items):
        path = root / "job-outputs" / f"item{pos}"
        for seg in segments:
            path = path / seg
        if typ == ProcOutputType.FILE:
            # A real pipen job prepares the parent directory before submit.
            path.parent.mkdir(parents=True, exist_ok=True)
        paths[key] = path
        out_map[key] = SimpleNamespace(spec=PanPath(str(path)))
        out_types[key] = typ
    job = SimpleNamespace(
        index=index,
        rc_file=PanPath(str(meta / "job.rc")),
        stdout_file=PanPath(str(meta / "stdout.txt")),
        stderr_file=PanPath(str(meta / "stderr.txt")),
        _output_types=out_types,
        output=out_map,
    )
    return job, paths


def _run_submit(job, workdir: Path):
    scheduler = PipenDryScheduler(str(workdir))
    return asyncio.run(scheduler.submit_job(job))


def _assert_dir_output(path: Path):
    assert path.is_dir(), f"DIR output was not created as a directory: {path}"
    files = [p for p in path.rglob("*") if p.is_file()]
    assert files, (
        "DIR output must contain a placeholder file so downstream "
        f"non-empty checks do not fail: {path}"
    )
    # Nothing actually executed, so any placeholder files must be empty.
    for f in files:
        assert f.read_text() == "", f"placeholder file must be empty: {f}"


@SETTINGS
@given(index=st.integers(0, 100000), items=_dir_items)
def test_submit_job_dir_outputs_contain_empty_placeholder(work_root, index, items):
    """Every DIR output gets nested dirs and at least one empty placeholder file."""
    digest = hashlib.sha256(repr((index, items)).encode()).hexdigest()[:16]
    root = work_root / "dir_only" / digest
    job, paths = _make_job(root, index, items)

    result = _run_submit(job, root)

    assert result == f"DRY-{index}"
    assert Path(str(job.rc_file)).read_text() == "0"
    assert Path(str(job.stdout_file)).read_text() == ""
    assert Path(str(job.stderr_file)).read_text() == ""
    for key, _, _ in items:
        _assert_dir_output(paths[key])


@SETTINGS
@given(index=st.integers(0, 100000), raw_items=_mixed_items)
def test_submit_job_mixed_output_contract_and_idempotency(
    work_root, index, raw_items
):
    """submit_job honors FILE/DIR/VAR contracts and is idempotent."""
    items = _ensure_dir(raw_items, {k for k, _, _ in raw_items})
    digest = hashlib.sha256(repr((index, items)).encode()).hexdigest()[:16]
    root = work_root / "mixed" / digest
    job, paths = _make_job(root, index, items)

    first = _run_submit(job, root)
    second = _run_submit(job, root)

    assert first == second == f"DRY-{index}"
    assert Path(str(job.rc_file)).read_text() == "0"
    assert Path(str(job.stdout_file)).read_text() == ""
    assert Path(str(job.stderr_file)).read_text() == ""

    for key, typ, _ in items:
        path = paths[key]
        if typ == ProcOutputType.FILE:
            assert path.is_file() and path.read_text() == ""
        elif typ == ProcOutputType.DIR:
            _assert_dir_output(path)
        else:
            assert not path.exists(), (
                f"VAR output must not create filesystem paths: {path}"
            )
