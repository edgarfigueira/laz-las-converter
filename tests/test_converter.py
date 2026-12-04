import queue
import sys
from pathlib import Path

import laspy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
import main as converter  # noqa: E402


def _make_las(path: Path, n_points: int = 50, compressed: bool = False):
    path.parent.mkdir(parents=True, exist_ok=True)
    header = laspy.LasHeader(point_format=3, version="1.2")
    las = laspy.LasData(header)
    las.x = np.linspace(0, 10, n_points)
    las.y = np.linspace(0, 10, n_points)
    las.z = np.linspace(0, 5, n_points)
    las.write(str(path), do_compress=compressed)


def test_validate_paths(tmp_path: Path):
    in_dir = tmp_path / "in"
    out_dir = tmp_path / "out"
    in_dir.mkdir()

    assert converter.validate_paths("", str(out_dir))[2] == "err_empty_in"
    assert converter.validate_paths(str(in_dir), "   ")[2] == "err_empty_out"
    assert converter.validate_paths(str(tmp_path / "missing"), str(out_dir))[2] == "err_invalid_in"
    assert converter.validate_paths(str(in_dir), str(in_dir))[2] == "err_overlap_dirs"
    assert converter.validate_paths(str(in_dir), str(in_dir / "sub"))[2] == "err_overlap_dirs"

    p_in, p_out, err = converter.validate_paths(str(in_dir), str(out_dir))
    assert err is None
    assert p_in == in_dir
    assert p_out == out_dir


def test_discover_files_case_insensitive(tmp_path: Path):
    _make_las(tmp_path / "a.laz", compressed=True)
    _make_las(tmp_path / "sub" / "B.LAZ", compressed=True)
    _make_las(tmp_path / "c.LAS", compressed=False)

    laz, las = converter.discover_files(tmp_path)
    assert [p.name for p in laz] == ["a.laz", "B.LAZ"]
    assert [p.name for p in las] == ["c.LAS"]


def test_roundtrip_and_mixed_warning(tmp_path: Path):
    in_dir = tmp_path / "in"
    out_dir = tmp_path / "out"
    _make_las(in_dir / "sub" / "cloud.LAZ", n_points=25, compressed=True)
    _make_las(in_dir / "extra.las", n_points=10, compressed=False)

    q = queue.Queue()
    worker = converter.ConverterThread(
        in_dir=in_dir,
        out_dir=out_dir,
        direction="auto",
        preserve=True,
        overwrite=False,
        q=q,
        lang="es",
    )
    worker.run()

    assert worker.converted == 1
    assert worker.skipped == 0
    assert worker.failed == 0
    dest = out_dir / "sub" / "cloud.las"
    assert dest.exists()
    assert not dest.with_name(dest.name + ".tmp").exists()

    with laspy.open(dest) as reader:
        assert reader.header.point_count == 25

    logs = []
    while not q.empty():
        kind, payload = q.get_nowait()
        if kind == "log":
            logs.append(payload)
    assert any("[aviso]" in line for line in logs)


def test_stop_flag_mid_chunk_cleans_tmp(tmp_path: Path):
    in_dir = tmp_path / "in"
    out_dir = tmp_path / "out"
    _make_las(in_dir / "big.las", n_points=100, compressed=False)

    q = queue.Queue()
    worker = converter.ConverterThread(
        in_dir=in_dir,
        out_dir=out_dir,
        direction="las2laz",
        preserve=True,
        overwrite=False,
        q=q,
        lang="en",
        chunk_size=10,
    )
    # Trigger stop_flag after first chunk via a small wrapper on _convert_stream
    orig_open = laspy.open

    def patched_open(*args, **kwargs):
        ctx = orig_open(*args, **kwargs)
        if kwargs.get("mode") == "r":
            orig_iter = ctx.chunk_iterator

            def iter_and_stop(size):
                for idx, pts in enumerate(orig_iter(size)):
                    if idx == 1:
                        worker.stop_flag = True
                    yield pts

            ctx.chunk_iterator = iter_and_stop
        return ctx

    converter.laspy.open = patched_open
    try:
        worker.run()
    finally:
        converter.laspy.open = orig_open

    assert worker.converted == 0
    assert worker.failed == 0
    dest = out_dir / "big.laz"
    assert not dest.exists()
    assert not dest.with_name(dest.name + ".tmp").exists()


def test_translations_complete():
    base_keys = set(converter.TRANSLATIONS["pt"].keys())
    for lang in ("en", "es"):
        assert set(converter.TRANSLATIONS[lang].keys()) == base_keys
