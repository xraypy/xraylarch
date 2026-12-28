#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
RIXS profile toolbar
====================

A modified version of the SILX profile toolbar (silx >= 3).

All the profiles taken on one or more RIXS planes are overlaid in a single,
shared 1D plot, each one with its own color (the same color is used for the
ROI drawn on the 2D plot).
"""
import weakref
from itertools import count, cycle
from collections.abc import Iterator
from typing import Any

from silx.gui import qt
from silx.gui.plot.Profile import ProfileToolBar
from silx.gui.plot.tools.profile import core, manager

from larch.utils.logging import getLogger

_logger = getLogger("larch.qtrixs.profiletoolbar")

_DEFAULT_OVERLAY_COLORS = cycle(['#1F77B4', '#AEC7E8', '#FF7F0E', '#FFBB78',
                                 '#2CA02C', '#98DF8A', '#D62728', '#FF9896',
                                 '#9467BD', '#C5B0D5', '#8C564B', '#C49C94',
                                 '#E377C2', '#F7B6D2', '#7F7F7F', '#C7C7C7',
                                 '#BCBD22', '#DBDB8D', '#17BECF', '#9EDAE5'])

#: numbering shared by all the profile managers: the legends must be unique
#: because the profiles of several RIXS planes are drawn in the same 1D plot
_PROFILE_NUMBERS: Iterator[int] = count(1)


class _OverlayProfile(qt.QObject):
    """Profile "window" drawing the profile of one ROI as curve(s) in a shared
    1D plot, following the interface expected by silx's ProfileManager"""

    sigClose = qt.Signal()

    def __init__(self, profilePlot: Any, legend: str, color: str) -> None:
        super().__init__()
        self._plotRef = weakref.ref(profilePlot)
        self._legend: str = legend
        self._color: str = color
        self._legends: list[str] = []

    # interface used by silx's ProfileManager / ProfileRoiMixIn
    def setRoiProfile(self, roi: Any) -> None:
        pass

    def prepareWidget(self, roi: Any) -> None:
        pass

    def geometry(self) -> Any:
        """Empty geometry: nothing to restore when the profile is removed"""
        return qt.QRect()  # type: ignore[attr-defined]  # dynamic Qt binding

    def show(self) -> None:
        plot = self._plotRef()
        if plot is not None:
            plot.show()

    def _removeCurves(self, plot: Any) -> None:
        for legend in self._legends:
            plot.remove(legend=legend, kind="curve")
        self._legends = []

    def setProfile(self, data: Any) -> None:
        plot = self._plotRef()
        if plot is None:
            return
        isNew = not self._legends
        self._removeCurves(plot)
        if data is None:
            return
        if isinstance(data, core.CurveProfileData):
            curves = [(self._legend, data.profile)]
        elif isinstance(data, core.CurvesProfileData):
            curves = [(f"{self._legend} {desc.name or idx}", desc.profile)
                      for idx, desc in enumerate(data.profiles)]
        else:
            _logger.warning("Unsupported profile type: %s", type(data).__name__)
            return
        plot.setGraphTitle("Profiles")
        plot.getXAxis().setLabel(data.xLabel)
        for legend, profile in curves:
            plot.addCurve(data.coords, profile, legend=legend,
                          color=self._color, resetzoom=False)
            self._legends.append(legend)
        if isNew:
            # keep the user zoom when an existing profile is updated
            plot.resetZoom()


class _RixsProfileManager(manager.ProfileManager):
    """Profile manager overlaying all the profiles in a single 1D plot"""

    def __init__(self, parent: Any, plot: Any, profilePlot: Any,
                 overlayColors: Iterator[str]) -> None:
        super().__init__(parent, plot)
        self.setSingleProfile(False)  # overlay the profiles
        self._profilePlot = profilePlot
        self._overlayColors: Iterator[str] = overlayColors
        self._roiColors: weakref.WeakKeyDictionary[Any, str] = (
            weakref.WeakKeyDictionary())

    def setProfileWindow(self, profileWindow: Any) -> None:
        """Compatibility with ProfileToolBar: the profile plot is given at init"""
        if profileWindow is not None:
            self._profilePlot = profileWindow

    def _roiColor(self, roi: Any) -> str:
        # sub-ROIs (e.g. the lines of a cross) share the color of their parent
        roi = roi.getFocusProxy() or roi
        if roi not in self._roiColors:
            self._roiColors[roi] = next(self._overlayColors)
        return self._roiColors[roi]

    def _updateRoiColor(self, roi: Any) -> None:
        roi.setColor(self._roiColor(roi))

    def _updateRoiColors(self) -> None:
        rois: list[Any] = self._rois  # type: ignore[has-type]  # untyped silx base
        for roi in rois:
            self._updateRoiColor(roi)

    def createProfileWindow(self, plot: Any, roi: Any) -> _OverlayProfile:
        plotTitle = plot.getGraphTitle() or "RIXS"
        legend = f"{plotTitle}: profile {next(_PROFILE_NUMBERS)}"
        return _OverlayProfile(self._profilePlot, legend, self._roiColor(roi))

    def initProfileWindow(self, profileWindow: Any, roi: Any) -> None:
        profileWindow.show()

    def clearProfileWindow(self, profileWindow: Any) -> None:
        profileWindow.setProfile(None)
        profileWindow.deleteLater()


class RixsProfileToolBar(ProfileToolBar):
    """RIXS-adapted Profile (=Cuts) toolbar"""

    def __init__(self, parent: Any | None = None, plot: Any | None = None,
                 profileWindow: Any | None = None,
                 overlayColors: Iterator[str] | None = None,
                 title: str = 'RIXS profile') -> None:
        """Constructor

        :param plot: the 2D plot on which the profile ROIs are drawn
        :param profileWindow: the 1D plot where all profiles are overlaid
        :param overlayColors: iterator over the colors of the profiles
        """
        if profileWindow is None:
            from larch.qtlib.plot1D import Plot1D
            profileWindow = Plot1D(title="Profiles")
        self._profilePlot = profileWindow
        self._overlayColors: Iterator[str] = overlayColors or _DEFAULT_OVERLAY_COLORS
        super().__init__(parent=parent, plot=plot, profileWindow=profileWindow)
        self.setWindowTitle(title)

    def createProfileManager(self, parent: Any, plot: Any) -> _RixsProfileManager:
        return _RixsProfileManager(parent, plot, self._profilePlot,
                                   self._overlayColors)

    def getProfilePlot(self) -> Any:
        """Returns the 1D plot where the profiles are displayed"""
        return self._profilePlot


if __name__ == '__main__':
    pass
