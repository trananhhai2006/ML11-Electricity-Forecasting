"""Kiểm tra tài liệu, tính toàn vẹn mã và các bảng dựng từ dự báo đã khóa."""
import json
from pathlib import Path
import re
import shutil

import nbformat
import pandas as pd
import pytest

from scripts import audit_v2
from src.metrics import evaluate


def test_study_materials():
    documents = [Path("README.md"), Path("reports/VAN_DAP.md"), *Path("docs").glob("*.md")]
    questions = set(re.findall(r"(?m)^\d+\. \*\*(.+?)\*\*", documents[1].read_text(encoding="utf8")))
    sources = [(f, f.read_text(encoding="utf8")) for f in documents]
    for path in sorted(Path("notebooks").glob("*.ipynb")):
        book = nbformat.read(path, as_version=4)
        nbformat.validate(book)
        assert book.metadata.kernelspec.name == "ml11"
        for index, cell in enumerate(book.cells):
            if cell.cell_type == "code":
                compile(cell.source, str(path), "exec")
                assert index > 0 and book.cells[index-1].cell_type == "markdown"
            else:
                sources.append((path, cell.source))
        review = book.cells[-1].source
        prompts = re.split(r"(?m)^### \d+\. ", review)[1:]
        assert len(prompts) >= 15
        for prompt in prompts:
            assert prompt.splitlines()[0] in questions
            assert "**Trả lời ngắn.**" in prompt and "**Giải thích.**" in prompt
    for path, source in sources:
        for link in re.findall(r"\]\(([^)]+)\)", source):
            if not link.startswith(("https:", "http:", "#", "mailto:")):
                dest = path.parent / link.split("#")[0]
                assert dest.exists(), (path, link)
                assert dest.name in {p.name for p in dest.parent.iterdir()}, (path, link)


def test_reject_unrecorded_source(monkeypatch):
    config = json.loads(Path("results/experiments/lock.json").read_text())["config"]
    digest = audit_v2.digest
    monkeypatch.setattr(audit_v2, "digest", lambda p: "0" * 64 if p.name == "neural.py" else digest(p))
    with pytest.raises(ValueError):
        audit_v2.check_sources(config)


def test_full_replay(tmp_path):
    # Chấm lại trong thư mục riêng. Kiểm cả 9 phép kiểm định và mọi nhóm.
    (tmp_path / "metrics").mkdir()
    (tmp_path / "predictions").mkdir()
    shutil.copyfile("results/predictions/test.npz", tmp_path / "predictions/test.npz")
    evaluate(tmp_path)
    for name in ("test.csv", "groups.csv", "wilcoxon.csv"):
        pd.testing.assert_frame_equal(
            pd.read_csv(tmp_path / "metrics" / name),
            pd.read_csv(Path("results/metrics") / name),
            rtol=1e-10, atol=0,
        )
