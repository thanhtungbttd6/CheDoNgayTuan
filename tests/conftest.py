import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture
def kho(tmp_path, monkeypatch):
    monkeypatch.setenv("CDNT_THU_MUC_DU_LIEU", str(tmp_path))
    from chedongaytuan.du_lieu.kho import Kho
    k = Kho(tmp_path / "thu.db")
    yield k
    k.dong()
