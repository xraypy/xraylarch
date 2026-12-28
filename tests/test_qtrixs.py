"""Offscreen smoke tests for the larch.qtrixs widgets"""
import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("silx.gui.qt", exc_type=ImportError)
pytest.importorskip("ipykernel")

from silx.gui import qt  # noqa: E402
from silx.gui.plot.tools.profile import rois  # noqa: E402

from larch.io.rixsdata import RixsData  # noqa: E402
from larch.qtrixs.items import RixsItem  # noqa: E402
from larch.qtrixs.plotrixs import RixsMainWindow, RixsPlot2D  # noqa: E402
from larch.qtrixs.window import RixsAppWindow  # noqa: E402

CROP_AREA: tuple[float, float, float, float] = (7108, 6390, 7120, 6410)


@pytest.fixture(scope="module")
def qapp() -> Iterator[Any]:
    yield qt.QApplication.instance() or qt.QApplication([])


@pytest.fixture
def rixs() -> RixsData:
    """RIXS plane gridded from columns, as for experimental data"""
    ene_in, ene_out = np.meshgrid(np.linspace(7100, 7130, 31),
                                  np.linspace(6385, 6415, 31))
    data = RixsData()
    data.sample_name = "test"
    data._x, data._y = ene_in.ravel(), ene_out.ravel()
    data._z = np.exp(-((data._x - 7114) / 4)**2 - ((data._y - 6400) / 3)**2)
    data.ene_in_label, data.ene_out_label, data.ene_et_label = "in", "out", "et"
    data.grid_rixs_from_col(ene_grid=0.5)
    return data


@pytest.fixture
def main_window(qapp: Any, rixs: RixsData) -> Iterator[RixsMainWindow]:
    window = RixsMainWindow()
    window.addData(rixs)
    yield window
    window.close()


def _add_profile(plot: RixsPlot2D, position: float) -> Any:
    roi = rois.ProfileImageHorizontalLineROI()
    roi.setPosition(position)
    manager = plot.profile.getProfileManager()
    manager.getRoiManager().addRoi(roi)
    manager.requestUpdateAllProfile()
    _wait_profiles(plot)
    return roi


def _wait_profiles(plot: RixsPlot2D) -> None:
    manager = plot.profile.getProfileManager()
    for _ in range(500):
        qt.QApplication.processEvents()
        if not manager.hasPendingOperations():
            return
        qt.QThread.msleep(10)
    raise AssertionError("profiles not computed")


@pytest.mark.parametrize("rixs_et", [False, True])
@pytest.mark.parametrize("crop", [False, CROP_AREA])
def test_main_window_plot(main_window: RixsMainWindow, rixs: RixsData,
                          crop: Any, rixs_et: bool) -> None:
    main_window.plot(0, 1, crop=crop, rixs_et=rixs_et, nlevels=5)
    plot = main_window.getPlotWindow(1)
    expected = rixs.rixs_et_map if rixs_et else rixs.rixs_map
    np.testing.assert_array_equal(plot.getImage().getData(), expected)
    assert np.all(np.isfinite(plot.getDefaultColormap().getVRange()))
    assert plot.getAllCurves()  # contours
    assert ("CROP" in plot.getGraphTitle()) == bool(crop)


def test_profiles_from_two_plots(main_window: RixsMainWindow) -> None:
    """same title on both planes: the profiles must not replace each other"""
    plots = []
    for index in (1, 2):
        main_window.plot(0, index, nlevels=5)
        plots.append(main_window.getPlotWindow(index))
    roi_list = [_add_profile(plot, 6400) for plot in plots]
    profile_plot = main_window.getProfileWindow()
    assert len(profile_plot.getAllCurves()) == 2
    plots[0].profile.getProfileManager().getRoiManager().removeRoi(roi_list[0])
    assert len(profile_plot.getAllCurves()) == 1


def test_profile_update_keeps_zoom(main_window: RixsMainWindow) -> None:
    main_window.plot(0, 1, nlevels=5)
    plot = main_window.getPlotWindow(1)
    roi = _add_profile(plot, 6400)
    profile_plot = main_window.getProfileWindow()
    before = profile_plot.getAllCurves()[0].getYData()
    profile_plot.getXAxis().setLimits(7110, 7118)
    roi.setPosition(6403)
    _wait_profiles(plot)
    assert not np.array_equal(profile_plot.getAllCurves()[0].getYData(), before)
    assert profile_plot.getXAxis().getLimits() == pytest.approx((7110, 7118))


def _set_checked(window: RixsAppWindow, item: RixsItem, checked: bool) -> None:
    # the views give the check state as int
    state = qt.Qt.Checked if checked else qt.Qt.Unchecked
    window._model.setData(window._model.indexFromItem(item),
                          getattr(state, "value", state), qt.Qt.CheckStateRole)


def test_app_window_check_item(qapp: Any, rixs: RixsData) -> None:
    """ticking an item shows its RIXS plane in the first 2D plot"""
    window = RixsAppWindow(with_ipykernel=False)
    item = RixsItem("test", window._model.rootItem, data=rixs)
    window._model.appendRow(item)
    assert item.plotWindowsIndexes == ["1"]
    _set_checked(window, item, True)
    assert item.isChecked
    plot = window._plotArea.getPlotWindow(1)
    assert item.currentPlotWindow is plot
    np.testing.assert_array_equal(plot.getImage().getData(), rixs.rixs_map)
    window.close()


def test_app_window_uncheck_item(qapp: Any, rixs: RixsData) -> None:
    """unticking an item clears its own plane only, even with equal names"""
    window = RixsAppWindow(with_ipykernel=False)
    items = [RixsItem("test", window._model.rootItem, data=rixs) for _ in range(2)]
    for item in items:
        window._model.appendRow(item)
    plot = window._plotArea.getPlotWindow(1)
    _set_checked(window, items[0], True)
    _set_checked(window, items[1], True)  # replaces the first plane
    _set_checked(window, items[0], False)
    assert plot.getImage() is not None
    _set_checked(window, items[1], False)
    assert plot.getImage() is None
    assert not plot.getAllCurves()  # contours
    window.close()


@pytest.mark.parametrize("in_experiment", [False, True])
def test_app_window_load_files(qapp: Any, rixs: RixsData, tmp_path: Path,
                               monkeypatch: pytest.MonkeyPatch,
                               in_experiment: bool) -> None:
    good, bad = tmp_path / "good_rixs.h5", tmp_path / "bad_rixs.h5"
    rixs.save_to_h5(str(bad))  # without 'writer_version' it is not loaded
    rixs.writer_version = "1.5.1"
    rixs.save_to_h5(str(good))
    monkeypatch.setattr(qt.QFileDialog, "getOpenFileNames",
                        lambda *args, **kws: ([str(bad), str(good)], ""))
    window = RixsAppWindow(with_ipykernel=False)
    parent = window._model.rootItem
    if in_experiment:
        parent = window._view.addExperiment()
        window._view.setCurrentIndex(window._model.indexFromItem(parent))
    window._view.loadFiles()
    items = list(window._view.rixsItems())
    assert len(items) == 1
    assert items[0].parentItem is parent
    _set_checked(window, items[0], True)
    assert window._plotArea.getPlotWindow(1).getImage() is not None
    window.close()


@pytest.mark.parametrize("close", ["close", "onClose"])
def test_application_starts(close: str) -> None:
    """the application starts (with its IPython kernel) and exits when closed"""
    code = (
        "from silx.gui import qt\n"
        "from larch.qtrixs import application, window\n"
        "def showEvent(self, event):\n"
        f"    qt.QTimer.singleShot(500, self.{close})\n"
        "window.RixsAppWindow.showEvent = showEvent\n"
        "application.main(['qtrixs'])\n"
        "import sys\n"
        "print('CLOSED', file=sys.__stdout__)\n"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True,
                            text=True, timeout=30, stdin=subprocess.DEVNULL)
    assert result.returncode == 0, result.stderr
    assert "CLOSED" in result.stdout
