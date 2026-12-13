import sys
from pathlib import Path

import shutil
import tempfile

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


@pytest.fixture
def tmp_run_dir():
    path = Path(tempfile.mkdtemp(prefix=".pytest-tmp-", dir=ROOT))
    yield path
    shutil.rmtree(path, ignore_errors=True)
