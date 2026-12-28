#!/usr/bin/env python
# coding: utf-8
"""
RIXS items
"""
from silx.gui import qt
from larch.io.rixsdata import RixsData
from larch.qtlib.items import TreeItem
from larch.qtlib.plot2D import Plot2D

#: axes labels, as in larch.plot.plot_rixsdata
ENE_IN_LABEL: str = "Incoming energy (eV)"
ENE_OUT_LABEL: str = "Emitted energy (eV)"
ENE_ET_LABEL: str = "Energy transfer (eV)"


def getRixsTitle(data: RixsData) -> str:
    """Plot title: the sample name, plus the crop area if the data are cropped"""
    crop_area = getattr(data, '_crop_area', None)
    if crop_area is None:
        return data.sample_name
    return f"{data.sample_name} [CROP: {crop_area}]"


class RixsItem(TreeItem):
    """Qt item for adding RixsData to the application and handling plots interaction"""

    def __init__(self, name=None, parentItem=None, isChecked=False, data=None):

        super(RixsItem, self).__init__(name, parentItem, isChecked)
        self._plotWindows = None
        self._currentPlotWindow = None
        self._data = data

    def data(self, column, name, role):
        if role == qt.Qt.CheckStateRole:
            if column == 0:
                if self.isChecked:
                    return qt.Qt.Checked
                else:
                    return qt.Qt.Unchecked
        return super(RixsItem, self).data(column, name, role)

    def setData(self, column, name, value, role):
        if role == qt.Qt.CheckStateRole:
            # the views give an int, not equal to the enum with PyQt6
            self.isChecked = qt.Qt.CheckState(value) == qt.Qt.Checked
            return True
        return super(RixsItem, self).setData(column, name, value, role)

    def flags(self, column):
        flags = super(RixsItem, self).flags(column)
        if column == 0:
            return flags | qt.Qt.ItemIsUserCheckable
        else:
            return flags

    @property
    def currentPlotWindowIndex(self):
        if self.currentPlotWindow is not None:
            return str(self.currentPlotWindow.index())
        else:
            return None

    @currentPlotWindowIndex.setter
    def currentPlotWindowIndex(self, value):
        try:
            self._currentPlotWindowIndex = int(value)
        except ValueError:
            self.currentPlotWindow = None
        else:
            self.currentPlotWindow = self.plotWindows[self._currentPlotWindowIndex] # noqa

    @property
    def rixsData(self) -> RixsData:
        """RIXS data container"""
        return self._data

    @property
    def imageLegend(self) -> str:
        """Legend of the image in the plot, unique also for items with equal names"""
        return f"{self.legend} [{id(self):x}]"

    def _rixsPlotWindows(self) -> list[Plot2D]:
        """Plot windows where a RIXS plane can be shown (not the 1D profiles)"""
        return [pw for pw in self.plotWindows or [] if isinstance(pw, Plot2D)]

    @property
    def currentPlotWindow(self) -> Plot2D | None:
        plotWindows = self._rixsPlotWindows()
        if self._currentPlotWindow not in plotWindows:
            self._currentPlotWindow = plotWindows[0] if plotWindows else None
        return self._currentPlotWindow

    @currentPlotWindow.setter
    def currentPlotWindow(self, value):
        self._currentPlotWindow = value

    @property
    def plotWindowsIndexes(self) -> list[str]:
        return [str(pw.index()) for pw in self._rixsPlotWindows()]

    @property
    def plotWindows(self):
        return self._plotWindows

    @plotWindows.setter
    def plotWindows(self, value):
        self._plotWindows = value

    def _plot_rixs(self, plotWindow: Plot2D) -> None:
        """Plot rixs plane (full or cropped, see RixsData.crop)"""
        plotWindow.addImage(self._data.rixs_map,
                            x=self._data.ene_in,
                            y=self._data.ene_out,
                            title=getRixsTitle(self._data),
                            xlabel=ENE_IN_LABEL,
                            ylabel=ENE_OUT_LABEL,
                            legend=self.imageLegend)

    def _plot_rixs_et(self, plotWindow: Plot2D) -> None:
        """Plot rixs_et plane (full or cropped, see RixsData.crop)"""
        plotWindow.addImage(self._data.rixs_et_map,
                            x=self._data.ene_in,
                            y=self._data.ene_et,
                            title=getRixsTitle(self._data),
                            xlabel=ENE_IN_LABEL,
                            ylabel=ENE_ET_LABEL,
                            legend=self.imageLegend)

    def plot(self, crop=False, rixs_et=False, nlevels=50):
        """Data plotter"""
        plotter = self.currentPlotWindow
        if plotter is None:
            return
        plotter.reset()
        if type(crop) is tuple:
            self._data.crop(crop)
        if rixs_et:
            self._plot_rixs_et(plotter)
        else:
            self._plot_rixs(plotter)
        plotter.addContours(nlevels)
        plotter.show()
