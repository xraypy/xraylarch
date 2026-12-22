import os

import sys
import time
import json
import socket
import datetime
from functools import partial
from threading import Thread
from collections import namedtuple
from string import ascii_uppercase
from pathlib import Path

import wx
from wx.adv import AboutBox, AboutDialogInfo
import wx.lib.scrolledpanel as scrolled
import wx.lib.mixins.inspection

import wx.dataview as dv
DVSTY = dv.DV_SINGLE|dv.DV_VERT_RULES|dv.DV_ROW_LINES

import numpy as np
import scipy.stats as stats

#from matplotlib.widgets import Slider, Button, RadioButtons

from wxmplot import PlotFrame
from pyshortcuts import uname, get_cwd, bytes2str
import larch
from larch.larchlib import read_workdir, save_workdir
from larch.wxlib import (LarchPanel, LarchFrame, EditableListBox, SimpleText, TextCtrl,
                         FloatCtrl, Font, pack, Popup, Button, MenuItem, get_font,
                         Choice, Check, GridPanel, FileSave, HLine, flatnotebook,
                         HLine, OkCancel, LEFT, LarchUpdaterDialog, LarchWxApp)
from larch.wxxas.xas_dialogs import fit_dialog_window
from larch.utils import version_ge
from larch.site_config import icondir


from ..xrd import lambda_from_E, xrd1d, save1D, calculate_xvalues, read_poni
from ..xrmmap import GSEXRM_MapFile, GSEXRM_FileStatus, h5str, ensure_subgroup, DEFAULT_XRAY_ENERGY
from larch.xrmmap.gsexrm_utils import toggle_winfile

# from ..xrmmap.xrm_mapfile import remove_zigzag
from ..version import check_larchversion
from ..epics import pv_fullname
from ..wxlib.xrfdisplay import XRFDisplayFrame
from ..wxxrd.xrd1d_display import XRD1DFrame

def timestring():
    return datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S.%f')


CEN = wx.ALIGN_CENTER
LEFT = wx.ALIGN_LEFT
RIGHT = wx.ALIGN_RIGHT
ALL_CEN =  wx.ALL|CEN
ALL_LEFT =  wx.ALL|LEFT
ALL_RIGHT =  wx.ALL|RIGHT


FILE_WILDCARDS = 'X-ray Maps (*.h5)|*.h5|All files (*.*)|*.*'

XRF_ICON_FILE = 'gse_xrfmap.ico'

NOT_OWNER_MSG = """The File
   '%s'
appears to be open by another process.  Having two
processes writing to the file can cause corruption.

Do you want to take ownership of the file?
"""

NOT_GSEXRM_FILE = """The File
   '%s'
doesn't seem to be a Map File
"""

NOT_GSEXRM_FOLDER = """The Folder
   '%s'
doesn't seem to be a Map Folder
"""
FILE_ALREADY_READ = """The File
   '%s'
has already been read.
"""

FRAMESTYLE = wx.DEFAULT_FRAME_STYLE|wx.TAB_TRAVERSAL
BEAMLINE = '13-ID-E'
FACILITY = 'APS'

PLOT_TYPES = ('Single ROI Map', 'Three ROI Map', 'Correlation Plot')
PROCROWS_CHOICES = ('All', '500', '200', '100', '50', '20', '10')
PLOT_OPERS = ('/', '*', '-', '+')

LABEL_CHOICES = ('by number', 'by letter', 'use original')
CWID = 150
WWID = 100 + CWID*4


class MapAreaPanel(scrolled.ScrolledPanel):
    label  = 'Map Areas'

    def __init__(self, parent, owner=None, **kws):
        scrolled.ScrolledPanel.__init__(self, parent, -1,
                                        style=wx.GROW|wx.TAB_TRAVERSAL, **kws)

        ## GENERAL MAP AREAS
        self.owner = owner
        pane = wx.Panel(self)
        sizer = wx.GridBagSizer(3, 3)

        self.areaview = av = dv.DataViewListCtrl(pane) # , style=DVSTY)
        av.SetMinSize((775, 350))

        av.AppendTextColumn('Original Name', width=200, mode=dv.DATAVIEW_CELL_INERT)
        av.AppendTextColumn('Npts', width=80, mode=dv.DATAVIEW_CELL_INERT)
        av.AppendTextColumn('Label', width=300, mode=dv.DATAVIEW_CELL_EDITABLE)
        av.AppendToggleColumn('Select', width=120)
        av.Bind(dv.EVT_DATAVIEW_SELECTION_CHANGED, self.onAreaSelect)

        for icol in range(4):
            col = av.Columns[icol]
            col.SetSortable(True)
            col.Alignment = wx.ALIGN_LEFT

        bsize = (200, -1)

        self.newlabel = TextCtrl(pane,  '',  size=bsize, action=self.onUpdateLabel)
        self.show_cur = Button(pane, 'Show Current Area',     size=bsize, action=self.onShowCur)
        self.show_sel = Button(pane, 'Show Selected Areas',   size=bsize, action=self.onShowSel)
        self.clear    = Button(pane, 'Clear Areas',           size=bsize, action=self.onClear)
        self.delete   = Button(pane, 'Delete Selected Areas', size=bsize, action=self.onDelete)

        self.show_xrf   = Button(pane, 'Show XRF',   size=bsize, action=self.onXRF)
        self.show_xrd1d = Button(pane, 'Show 1D XRD', size=bsize, action=self.onXRD1D)
        self.show_xrd2d = Button(pane, 'Show 2D XRD', size=bsize, action=self.onXRD2D)

        self.sel_all  = Button(pane, 'All',   size=bsize, action=self.onSelAll)
        self.sel_none = Button(pane, 'None',   size=bsize, action=self.onSelNone)
        self.sel_1pt  = Button(pane, 'Single Points',   size=bsize,
                               action=self.onSelSinglePts)
        self.label_choice = Choice(pane, LABEL_CHOICES, size=bsize,
                                   action=self.onLabelChoice)
        self.label_format = TextCtrl(pane,  'a_*',  size=bsize, action=self.onLabelFormat)
        self.label_set  = Button(pane, 'Set Selected Labels',   size=bsize, action=self.onLabelSet)

        for btn in (self.show_xrd1d, self.show_xrd2d):
            btn.Disable()

        def txt(s):
            return SimpleText(pane, s)
        irow = 0
        sizer.Add(txt('Map Areas and Saved Points'),  (irow, 0), (1, 2), ALL_CEN,  2)
        irow += 1
        sizer.Add(txt('Select Areas:'),(irow, 0), (1, 1), ALL_LEFT, 2)
        sizer.Add(self.sel_none,   (irow, 1), (1, 1), ALL_LEFT, 2)
        sizer.Add(self.sel_all,    (irow, 2), (1, 1), ALL_LEFT, 2)
        sizer.Add(self.sel_1pt,   (irow, 3), (1, 1), ALL_LEFT, 2)


        irow += 1
        sizer.Add(txt('Areas On Map:'),(irow, 0), (1, 1), ALL_LEFT, 2)
        sizer.Add(self.show_cur,    (irow, 1), (1, 1), ALL_LEFT, 2)
        sizer.Add(self.show_sel,    (irow, 2), (1, 1), ALL_LEFT, 2)
        sizer.Add(self.clear,       (irow, 3), (1, 1), ALL_LEFT, 2)

        irow += 1
        sizer.Add(txt('Current Area:'),(irow, 0), (1, 1), ALL_LEFT, 2)
        sizer.Add(self.show_xrf,    (irow, 1), (1, 1), ALL_LEFT, 2)
        sizer.Add(self.show_xrd1d,  (irow, 2), (1, 1), ALL_LEFT, 2)
        sizer.Add(self.show_xrd2d,  (irow, 3), (1, 1), ALL_LEFT, 2)


        irow += 1
        sizer.Add(av, (irow, 0), (4, 5), ALL_LEFT, 2)
        irow += 4
        sizer.Add(txt('Update Current Label:'),  (irow, 0), (1, 1), ALL_CEN,  2)
        sizer.Add(self.newlabel,                 (irow, 1), (1, 1), ALL_CEN,  2)
        sizer.Add(self.delete,                  (irow, 3), (1, 1), ALL_LEFT, 2)
        irow += 1
        sizer.Add(txt('Set Selected Labels:'),  (irow, 0), (1, 1), ALL_CEN,  2)
        sizer.Add(self.label_choice,            (irow, 1), (1, 1), ALL_CEN,  2)
        irow += 1
        sizer.Add(txt('Format Rule:'),          (irow, 0), (1, 1), ALL_CEN,  2)
        sizer.Add(self.label_format,            (irow, 1), (1, 1), ALL_CEN,  2)
        sizer.Add(self.label_set,               (irow, 2), (1, 1), ALL_CEN,  2)

        pack(pane, sizer)

        msizer = wx.BoxSizer(wx.VERTICAL)
        msizer.Add(pane, 0, wx.ALIGN_LEFT|wx.ALL, 1)
        pack(self, msizer)
        self.SetupScrolling()

    def get_rowdata(self, row=None):
        if row is None:
            row = self.areaview.GetSelectedRow()
        if row in (None, wx.NOT_FOUND):
            return None
        name = self.areaview.GetTextValue(row, 0)
        npts = int(self.areaview.GetTextValue(row, 1))
        label = self.areaview.GetTextValue(row, 2)
        sel = self.areaview.GetValue(row, 3)
        return [name, npts, label, sel]


    def get_area(self, label=None):
        rowdat = self.get_rowdata()
        if rowdat is not None:
            h5name = rowdat[0]
            label = rowdat[2]
        if label is not None:
            for irow in range(self.areaview.GetItemCount()):
                irowdat = self.get_rowdata(row=irow)
                if label == irowdat[2]:
                    h5name = irowdat[0]
        if h5name is None:
            return {'area': None, 'label': None, 'h5name': None}
        area = self.owner.current_file.xrmmap[f"areas/{h5name}"][()]
        return {'area': area, 'label': label, 'h5name': h5name}


    def get_selected_areas(self):
        areas = []
        for irow in range(self.areaview.GetItemCount()):
            irowdat = self.get_rowdata(row=irow)
            if irowdat[3]:
                h5name = irowdat[0]
                label = irowdat[2]
                area = self.owner.current_file.xrmmap[f"areas/{h5name}"][()]
                areas.append({'area': area, 'label': label, 'h5name': h5name})
        return areas

    def onUpdateLabel(self, event=None):
        row = self.get_rowdata()
        if row is None:
            return
        new_label = self.newlabel.GetValue()
        if len(new_label) < 1:
            return
        irow = self.areaview.GetSelectedRow()
        self.areaview.SetTextValue(new_label, irow, 2)
        adat = self.get_area(label=row[2])
        h5name = adat['h5name']
        if h5name is not None:
            area = self.owner.current_file.xrmmap[f"areas/{h5name}"]
            area.attrs['description'] = new_label
            area.flush()

    def _get_add_overlay(self, imdisplay):
        meth = getattr(imdisplay, 'add_overlay', None)
        if meth is None:
            meth = getattr(imdisplay, 'add_highlight_area', None)
        return meth

    def _get_clear_overlays(self, imdisplay):
        meth = getattr(imdisplay, 'clear_overlays', None)
        if meth is None:
            meth = getattr(imdisplay, 'clear_highlight_areas', None)
        return meth

    def onShowCur(self, event=None):
        row = self.get_rowdata()
        if row is None:
            return
        adat = self.get_area(label=row[2])
        if adat['area'] is None:
            return

        if len(self.owner.im_displays) > 0:
            imd = self.owner.im_displays[-1].panel
            h, w = self.owner.current_file.get_shape()
            mask = np.zeros((h, w))
            mask[np.where(adat['area'])] = 1
            try:
                self._get_add_overlay(imd)(mask=mask, label=adat['label'])
            except:
                print("could not show area ", adat['label'])

    def onShowSel(self, event=None):
        sel = self.get_selected_areas()
        if len(self.owner.im_displays) > 0:
            imd = self.owner.im_displays[-1].panel
            h, w = self.owner.current_file.get_shape()
            for adat in sel:
                mask = np.zeros((h, w))
                mask[np.where(adat['area'])] = 1
                try:
                    self._get_add_overlay(imd)(mask=mask, label=adat['label'])
                except:
                    print("could not show area ", adat['label'])



    def onDelete(self, event=None):
        sel = self.get_selected_areas()
        anames = [s['h5name'] for s in sel]

        msg = [f" Delete {len(anames)} Areas?: Cannot be undone!"]
        msg.extend([f":  {s['label']}" for s in sel])
        msg = '\n'.join(msg)

        erase = (wx.ID_YES == Popup(self.owner, msg,
                                    'Delete Areas?', style=wx.YES_NO))

        if erase:
            xrmmap = self.owner.current_file.xrmmap
            for aname in anames:
                del xrmmap['areas/%s' % aname]

            self.set_area_choices(xrmmap)



    def onSelNone(self, event=None):
        for row in range(self.areaview.GetItemCount()):
            self.areaview.SetValue(False, row, 3)

    def onSelAll(self, event=None):
        for row in range(self.areaview.GetItemCount()):
            self.areaview.SetValue(True, row, 3)

    def onSelSinglePts(self, event=None):
        for row in range(self.areaview.GetItemCount()):
            single = int(self.areaview.GetTextValue(row, 1)) == 1
            self.areaview.SetValue(single, row, 3)


    def onAreaSelect(self, event=None):
        row = self.areaview.GetSelectedRow()
        if row in (None, wx.NOT_FOUND):
            return
        label = self.areaview.GetTextValue(row, 2)
        self.newlabel.SetValue(label)

    def onLabelChoice(self, event=None):
        pass

    def onLabelFormat(self, event=None):
        pass


    def onLabelSet(self, event=None):
        lab_choice = self.label_choice.GetStringSelection().lower().replace(' ', '_')
        fmt = self.label_format.GetValue()

        sel = self.get_selected_areas()
        labels = {}
        for adat in sel:
            labels[adat['h5name']] = adat['label']
            for ix, irow in enumerate(range(self.areaview.GetItemCount())):
                irowdat = self.get_rowdata(row=irow)
                h5name = irowdat[0]
                newlabel = h5name
                if 'by_number' in lab_choice:
                    newlabel = fmt.replace('*', f'{(ix+1):d}')
                elif 'by_letter' in lab_choice:
                    newlabel = fmt.replace('*', ascii_uppercase[ix])
                if h5name in labels:
                    self.areaview.SetTextValue(newlabel, irow, 2)

                    area = self.owner.current_file.xrmmap[f"areas/{h5name}"]
                    area.attrs['description'] = newlabel
                    area.flush()


    def onCopy(self, event=None):
        xrmfile   = self.owner.current_file
        xrmmap    = xrmfile.xrmmap
        print("Copy Area : shape", xrmfile, xrmmap.shape)


    def onLabelEdit(self, event=None, **kws):
        newlabel = event.GetValue()
        row = self.areaview.GetSelectedRow()
        if row in (None, wx.NOT_FOUND):
            return
        self.areaview.SetTextValue(label, row, 2)

    def update_xrmmap(self, xrmfile=None, set_detectors=None):
        if xrmfile is None:
            xrmfile = self.owner.current_file
        xrmmap = xrmfile.xrmmap
        self.set_area_choices(xrmmap)
        self.set_enabled_btns(xrmfile=xrmfile)


    def set_enabled_btns(self, xrmfile=None):
        if xrmfile is None:
            xrmfile = self.owner.current_file

        xrmfile.reset_flags()
        self.show_xrd2d.Enable(xrmfile.has_xrd1d)
        self.show_xrd1d.Enable(xrmfile.has_xrd1d)

    def set_area_choices(self, xrmmap):
        row = self.areaview.GetSelectedRow()
        self.areaview.DeleteAllItems()
        for name, area in xrmmap['areas'].items():
            desc = area.attrs.get('description', name)
            npts = str(int(area[()].sum()))
            self.areaview.AppendItem([name, npts, desc, False])
        self.areaview.SelectRow(row)


    def onReport(self, event=None):
        adat = self.get_area()
        aname = adat['label']
        fname = Path(self.owner.current_file.filename).fname
        deffile = f'{fname}_{aname}'
        deffile = deffile.replace('.', '_') + '.dat'
        outfile = FileSave(self, 'Save Area XRF Statistics File',
                           default_file=deffile,
                           wildcard=FILE_WILDCARDS)

        if outfile is None:
            return

        area = self.owner.current_file.xrmmap['areas/%s' % aname]
        npix = area[()].sum()
        pixtime = self.owner.current_file.pixeltime

        mca   = self.owner.current_file.get_mca_area(aname)
        dtime = mca.real_time
        info_fmt = '%i Pixels, %i ms/pixel, %.3f total seconds'
        buff = ['# Map %s, Area %s' % (self.owner.current_file.filename, aname),
                '# %i Pixels' % npix,
                '# %i ms per pixel' % int(round(1000.0*pixtime)),
                '# %.3f total seconds'  % dtime,
                '# Time (TSCALER) in ms',
                '# All other values in counts per second',
                '#----------------------------------',
                '#  ROI    Min   Max    Mean     Sigma    Median     Mode']
        for dat in self.stats_report_data:
            buff.append('  '.join(dat))
        buff.append('')
        try:
            fout = open(outfile, 'w', encoding=sys.getdefaultencoding())
            fout.write('\n'.join(buff))
            fout.close()
        except IOError:
            print('could not write %s' % outfile)

    def onExport(self, event=None):
        ofile = self.owner.current_file.export_areas()
        self.owner.message('Exported Areas to %s' % ofile)

    def onImport(self, event=None):
        wildcards = 'Area Files (*_Areas.npz)|*_Areas.npz|All files (*.*)|*.*'
        dlg = wx.FileDialog(self, message='Read Areas File',
                            defaultDir=get_cwd(),
                            wildcard=wildcards, style=wx.FD_OPEN)

        if dlg.ShowModal() == wx.ID_OK:
            fname = dlg.GetPath().replace('\\', '/')
            self.owner.current_file.import_areas(fname)
            self.owner.message('Imported Areas from %s' % fname)
            self.set_area_choices(self.owner.current_file.xrmmap)
            # self.onSelect()

    def onShowStats(self, event=None):
        if self.stats_report is None:
            return
        self.show_stats()

    def onLabel(self, event=None):
        aname = self.get_area()
        area  = self.owner.current_file.xrmmap['areas/%s' % aname]
        new_label = str(self.desc.GetValue())
        area.attrs['description'] = new_label
        self.owner.current_file.h5root.flush()
        self.set_area_choices(self.owner.current_file.xrmmap)
        self.choice.SetStringSelection(new_label)
        self.desc.SetValue(new_label)



    def onClear(self, event=None):
        if len(self.owner.im_displays) > 0:
            imd = self.owner.im_displays[-1]
            self._get_clear_overlays(imd)()

        if len(self.owner.tomo_displays) > 0:
            imd = self.owner.tomo_displays[-1]
            try:
                self._get_clear_overlays(imd)()
            except:
                pass


    def onXRF(self, event=None, as_background=False):
        row = self.get_rowdata()
        if row is None:
            return
        aname, npts, label = row[0], int(row[1]), row[2]
        adat = self.get_area(label=label)

        area = adat.get('area', None)
        if area  is None:
            return

        xrmfile = self.owner.current_file

        self._mca  = None
        self.owner.message(f"Getting XRF Spectra for area '{label}'")
        def _getmca_area(aname):
            o = self.owner
            self._mca = o.current_file.get_mca_area(aname,
                                                    dtcorrect=o.dtcor)
        mca_thread = Thread(target=_getmca_area, args=(aname,))
        mca_thread.start()
        self.owner.show_XRFDisplay()
        mca_thread.join()

        fname = Path(self.owner.current_file.filename).name
        self._mca.filename = fname
        self._mca.title = label
        self._mca.npixels = npts
        self.owner.message(f"Plotting XRF Spectra for area '{aname}'...")
        self.owner.subframes['xrfdisplay'].add_mca(self._mca,
                                                   label=f"{label}:{fname}",
                                                plot=not as_background)
        if as_background:
            self.owner.subframes['xrfdisplay'].swap_mcas()

    def onXRD1D(self, event=None, **kws):
        self.onXRD(event=event, xrd1d=True)

    def onXRD2D(self, event=None, **kws):
        self.onXRD(event=event, xrd2d=True, xrd1d=False)

    def onXRD(self, event=None, save=False, show=False,
                xrd1d=True, xrd2d=False, verbose=True):
        row = self.get_rowdata()
        if row is None:
            return
        aname, npts, label = row[0], int(row[1]), row[2]
        adat = self.get_area(label=label)

        area = adat.get('area', None)
        if area  is None:
            return

        xrmfile = self.owner.current_file

        try:
            env_names = list(xrmfile.xrmmap['config/environ/name'])
            env_vals  = list(xrmfile.xrmmap['config/environ/value'])
            for name, val in zip(env_names, env_vals):
                if 'mono.energy' in str(name).lower():
                    energy = float(val)/1000.
        except:
            if verbose:
                print('No map file and/or areas specified.')
            return

        xrmfile.reset_flags()
        if not xrmfile.has_xrd1d and not xrmfile.has_xrd2d:
            if verbose:
                print('No XRD data in map file: %s' % self.owner.current_file.filename)
            return

        ponifile = bytes2str(xrmfile.xrmmap['xrd1d'].attrs.get('calfile',''))
        ponifile = ponifile if Path(ponifile).exists() else None

        if show:
            self.owner.message(f"Plotting XRD pattern for '{label}'")
        if save:
            self.owner.message(f"Saving XRD pattern for '{label}'")
            stem = Path(self.owner.current_file.filename).name
            stem = f"{stem}_{label}"

        energy = 0.001*xrmfile.get_incident_energy()
        kwargs = dict(filename=self.owner.current_file.filename,
                      npixels=area[()].sum(), energy=energy,
                      calfile=ponifile, title=label, xrd2d=False)

        if xrd1d and xrmfile.has_xrd1d:
            self._xrd = xrmfile.get_xrd1d_area(aname, **kwargs)

            if show:
                label = f'{Path(self._xrd.filename).name}: {label}'
                self.owner.display_xrd1d(self._xrd.data1D, self._xrd.q,
                                         self._xrd.energy, label=label)
            if save:
                wildcards = '1D XRD file (*.xy)|*.xy|All files (*.*)|*.*'
                dlg = wx.FileDialog(self, 'Save file as...',
                                   defaultDir=get_cwd(),
                                   defaultFile='%s.xy' % stem,
                                   wildcard=wildcards,
                                   style=wx.FD_SAVE|wx.FD_OVERWRITE_PROMPT)
                if dlg.ShowModal() == wx.ID_OK:
                    filename = dlg.GetPath().replace('\\', '/')

                dlg.Destroy()

                print('\nSaving 1D XRD in file: %s' % (filename))
                save1D(filename, self._xrd.data1D[0], self._xrd.data1D[1], calfile=ponifile)

            ## turns off flag since it has already been displayed/saved
            xrd1d = False


        if xrd2d:
            print("Looking for 2D XRD Data")
            try:
                _xrd = xrmfile.get_xrd2d_area(aname, **kwargs)
            except:
                _xrd = None
            if _xrd is None:
                print("no 2D XRD Data")
                return

            label = f'{Path(_xrd.filename).name}: {label}'
            self.owner.display_xrd2d(_xrd.data2D, label=label, xrmfile=xrmfile)

            wildcards = '2D XRD file (*.tiff)|*.tif;*.tiff;*.edf|All files (*.*)|*.*'
            fname = xrmfile.filename + '_' + aname
            #dlg = wx.FileDialog(self, 'Save file as...',
            #                    defaultDir=get_cwd(),
            #                    defaultFile='%s.tiff' % fname,
            #                    wildcard=wildcards,
            #                    style=wx.FD_SAVE|wx.FD_OVERWRITE_PROMPT)
            #if dlg.ShowModal() == wx.ID_OK:
            #    filename = Path(dlg.GetPath()).absolute().as_posix()
            #    _xrd.save_2D(file=filename, verbose=True)
            # dlg.Destroy()


    def show_stats(self):
        # self.stats = self.xrmfile.get_area_stats(self.areaname)
        if self.stats_report is None:
            return

        self.stats_report.DeleteAllItems()
        self.stats_report_data = []

        def report_info(dname, d):
            try:
                hmean, gmean = stats.gmean(d), stats.hmean(d)
                skew, kurtosis = stats.skew(d), stats.kurtosis(d)
            except ValueError:
                hmean, gmean, skew, kurtosis = 0, 0, 0, 0

            smode = '--'
            fmt = '{:,.1f}'.format # use thousands commas, 1 decimal place
            smode = f"{float(stats.mode(d).mode):,.1f}"
            dat = (dname, fmt(d.min()), fmt(d.max()), fmt(d.mean()),
                   fmt(d.std()), fmt(np.median(d)), smode)
            self.stats_report_data.append(dat)
            self.stats_report.AppendItem(dat)

        areaname  = self.get_area()
        xrmfile   = self.owner.current_file
        xrmmap    = xrmfile.xrmmap
        ctime     = xrmfile.pixeltime

        area = xrmfile.get_area(name=areaname)
        amask = area[()]

        def match_mask_shape(det, mask):
           if mask.shape[1] == det.shape[1] - 2: # hotcols
              det = det[:,1:-1]
           if mask.shape[0] < det.shape[0]:
              det = det[:mask.shape[0]]
           return det[mask]

        if 'roistats' in area.attrs:
           for dat in json.loads(area.attrs.get('roistats','')):
               dat = tuple(dat)
               self.stats_report_data.append(dat)
               self.stats_report.AppendItem(dat)
           self.choice.Enable()
           return

        version = xrmmap.attrs.get('Version','1.0.0')

        if version_ge(version, '2.0.0'):
            d_pref = 'mca'
            d_scas = [d for d in xrmmap['scalars']]
            det_list = xrmfile.get_detector_list()
            detnames = [x for x in det_list if d_pref in x]
            d_rois = xrmfile.get_roi_list(detnames[0])

        else:
            d_addrs = [d.lower() for d in xrmmap['roimap/det_address']]
            d_names = [d for d in xrmmap['roimap/det_name']]
            d_pref = 'det'

        # MNREAL
        #for i in range(1, xrmfile.nmca+1):
        #    tname = '%s%i/realtime' % (d_pref, i)
        #    rtime = xrmmap[tname][()]
        #    if amask.shape[1] == rtime.shape[1] - 2: # hotcols
        #        rtime = rtime[:,1:-1]

        if version_ge(version, '2.0.0'):
            for scalar in d_scas:
                d = xrmmap['scalars'][scalar][()]
                d = match_mask_shape(d, amask)
                report_info(scalar, d/ctime)

            for roi in d_rois:
                for det in detnames:
                    d = xrmfile.get_roimap(roi, det=det, dtcorrect=False)
                    d = match_mask_shape(d, amask)
                    report_info('%s (%s)' % (roi, det), d/ctime)

        else:
            for idet, dname in enumerate(d_names):
                try:
                    daddr = h5str(d_addrs[idet])
                except IndexError:
                    break
                if 'mca' in daddr:
                    det = 1
                    words = daddr.split('mca')
                    if len(words) > 1:
                        det = int(words[1].split('.')[0])

                d = xrmmap['roimap/det_raw'][:,:,idet]
                d = match_mask_shape(d, amask)
                report_info(dname, d/ctime)

        if 'roistats' not in area.attrs:
           area.attrs['roistats'] = json.dumps(self.stats_report_data)
           xrmfile.h5root.flush()


#         rep = self.stats_report = dv.DataViewListCtrl(self, style=DVSTY)
#         rep.AppendTextColumn('Min',      width=90)
#         rep.AppendTextColumn('Max',      width=90)
#         rep.AppendTextColumn('Mean ',    width=90)
#         rep.AppendTextColumn('Sigma',    width=90)
#         rep.AppendTextColumn('Median',   width=90)
#         rep.AppendTextColumn('Mode',     width=90)
#         for col in range(7):
#             align = wx.ALIGN_RIGHT
#             if col == 0: align = wx.ALIGN_LEFT
#             rep.Columns[col].Sortable = False
#             rep.Columns[col].Renderer.Alignment = align
#             rep.Columns[col].Alignment = align
#
#         rep.SetMinSize((800, 300))
#         msizer.Add(rep, 1, wx.ALIGN_LEFT|wx.ALL, 1)

#     def onShow(self, event=None):
#         aname = self.get_area()
#         area  = self.owner.current_file.xrmmap['areas'][aname]
#         # zigzag = self.owner.current_file.zigzag
#         print("onShow")
#         if len(self.owner.tomo_displays) > 0:
#             imd = self.owner.tomo_displays[-1]
#             try:
#                 self._get_add_overlay(imd)(mask=mask, label=adat['label'])
#             except:
#                 print("could not show area ", adat['label'])
#
#         if len(self.owner.im_displays) > 0:
#             imd = self.owner.im_displays[-1].panel
#             h, w = self.owner.current_file.get_shape()
#             mask = np.zeros((h, w))
#             mask[np.where(area[()])] = 1
#             imdat_shape = imd.conf.data.shape
#             try:
#                 self._get_add_overlay(imd)(mask=mask, label=aname)
#             except:
#                 print("could not show area ", aname)
#
#     def onSelect(self, event=None):
#         try:
#             adataname = self.get_area()
#         except:
#             return
#         area  = self.owner.current_file.xrmmap['areas/%s' % aname]
#         npix = area[()].sum()
#         yvals, xvals = np.where(area[()])
#         pixtime = self.owner.current_file.pixeltime
#         dtime = npix*pixtime
#         info1_fmt = '%i Pixels, %.3f seconds'
#         info2_fmt = ' Range (pixels)   X: [%i:%i], Y: [%i:%i] '
#         self.info1.SetLabel(info1_fmt % (npix, dtime))
#         self.info2.SetLabel(info2_fmt % (xvals.min(), xvals.max(),
#                                          yvals.min(), yvals.max()))
#
#         self.desc.SetValue(area.attrs.get('description', aname))
#         if self.stats_report is not None:
#             self.stats_report.DeleteAllItems()
#         self.stats_report_data = []
#         if 'roistats' in area.attrs:
#            self.show_stats()

#         for aname in self.choices:
#             area  = self.owner.current_file.xrmmap['areas'][aname]
#
#             if len(self.owner.tomo_displays) > 0:
#                 imd = self.owner.tomo_displays[-1]
#                 imd.add_highlight_area(area[()], label=aname)
#
#             if len(self.owner.im_displays) > 0:
#                 imd = self.owner.im_displays[-1].panel
#                 h, w = self.owner.current_file.get_shape()
#                 highlight = np.zeros((h, w))
#                 highlight[np.where(area[()])] = 1
#                 imd.add_highlight_area(highlight, label=aname, use_label_index=True)
#                 ind = f"{len(imd.conf.highlight_areas)}"
#                 print("Self area legend ", self.area_legend)
#                 self.area_legend.AppendItem((aname, ind, True))
