"""Offscreen smoke tests for the larch.qtrixs widgets"""
import os
from collections.abc import Iterator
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


def test_app_window_check_item(qapp: Any, rixs: RixsData) -> None:
    """ticking an item shows its RIXS plane in the first 2D plot"""
    window = RixsAppWindow(with_ipykernel=False)
    item = RixsItem("test", window._model.rootItem, data=rixs)
    window._model.appendRow(item)
    window.updateModel()
    assert item.plotWindowsIndexes == ["1"]
    # the views give the check state as int
    state = getattr(qt.Qt.Checked, "value", qt.Qt.Checked)
    window._model.setData(window._model.indexFromItem(item), state,
                          qt.Qt.CheckStateRole)
    assert item.isChecked
    plot = window._plotArea.getPlotWindow(1)
    assert item.currentPlotWindow is plot
    np.testing.assert_array_equal(plot.getImage().getData(), rixs.rixs_map)
    window.close()
