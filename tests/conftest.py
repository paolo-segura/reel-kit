import pytest

from reelkit.studio import Studio


@pytest.fixture
def studio(tmp_path, monkeypatch):
    monkeypatch.setenv("REELKIT_HOME", str(tmp_path))
    s = Studio()
    s.ensure()
    return s
