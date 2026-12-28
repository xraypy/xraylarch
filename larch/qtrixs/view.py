#!/usr/bin/env python
# coding: utf-8
"""
RIXS data view
"""
import os
from silx.gui import qt

from larch.qtlib.view import TreeView
from larch.utils import get_cwd
from larch.io.rixsdata import RixsData
from larch.utils.logging import getLogger
from .items import RixsItem

_logger = getLogger("larch.qtrixs.view")


class RixsTreeView(TreeView):

    def __init__(self, parent=None):
        super(RixsTreeView, self).__init__(parent)

    def loadFiles(self):
        paths, _ = qt.QFileDialog.getOpenFileNames(
            self, 'Select Files to Load', get_cwd(),
            'RixsData Files (*rixs.h5)')

        if not paths:
            return

        parentItem = self._loadParentItem()
        for path in paths:
            self.addFile(path, parentItem)

    def addFile(self, path=None, parentItem=None):
        if path is None:
            return

        if parentItem is None:
            parentItem = self._loadParentItem()

        try:
            rdata = RixsData()
            rdata.load_from_h5(path)
        except Exception:
            _logger.error("Cannot load %s", path, exc_info=True)
            return
        if rdata.rixs_map is None:
            _logger.error("No RIXS data loaded from %s", path)
            return

        # Create a tree item for the file and add it to the experiment item.
        item = RixsItem(rdata.sample_name, parentItem, data=rdata)
        self.model().appendRow(item)

    def rixsItems(self):
        for index in self.model().visitModel():
            item = self.model().itemFromIndex(index)
            if isinstance(item, RixsItem):
                yield item


class RixsListView(qt.QListView):
    """Simple List View used in larch.qtrixs.plotrixs.RixsMainWindow"""

    def __init__(self, parent=None):
        super(RixsListView, self).__init__(parent)


if __name__ == '__main__':
    pass
