from pathlib import Path

from farmops.device.fake_adapter import FakeAdapter
from farmops.navigation.navigator import Module, Navigator

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def test_navigator_detects_module_in_dry_run_without_launching():
    adapter = FakeAdapter(FIXTURES / "alipay_farm")
    navigator = Navigator.from_file()
    assert navigator.enter(Module.TAOBAO_FARM, adapter, dry_run=True) is True
    assert adapter.actions == []


def test_navigator_launches_package_in_live_mode():
    adapter = FakeAdapter(FIXTURES / "alipay_farm")
    navigator = Navigator.from_file()
    navigator.enter(Module.TAOBAO_FARM, adapter, dry_run=False)
    assert adapter.actions == [("launch", "com.taobao.taobao", None)]


def test_navigator_rejects_wrong_module_page():
    adapter = FakeAdapter(FIXTURES / "alipay_farm")
    navigator = Navigator.from_file()
    assert navigator.enter(Module.ALIPAY_FARM, adapter, dry_run=True) is True
