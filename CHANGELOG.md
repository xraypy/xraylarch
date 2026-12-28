# Changelog

Notable changes to this project should be documented in this file.
The GitHub Release Notes will also be useful

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).


## [2026.4.0 - not released yet]

### Larix
- add a browser for FeffDB, a database of Feff paths (work in progress), to
  import paths for Feff fitting
- EXAFS: background subtraction can use a chi(k) standard, from another group
  or from a FeffDB path
- Feff fitting: better reports for fits from saved sessions, fix saving of
  fit results
- curve fitting: show full fit report, fix "Update Model"
- fix merged groups overwriting existing groups with the same name
- tables and results pages resize with the window
- limit list of recent sessions to 25

### Other GUIs
- qtrixs: make it work again with silx 3 and PyQt6, add help message in the
  console. This is a temporary fix, waiting for a full refactoring

### Library
- `autobk`: add `std_feffpath` option, refine amplitude and energy shift of
  the chi(k) standard
- `feffpath`: read paths from FeffDB with `feffdb[id_or_label]`, raise
  `ValueError` if the path is not found
- `energy_align`: use the better algorithm from Larix, fix the default fit
  range that was missing the edge
- `fluo_corr`: normalize with the same pre-edge ranges and e0 as the group
- `rebin_xafs`: much faster, with identical results
- XRF: fix ROI net counts, background was subtracted for one channel less
- fix reading old `gse_escan` XAFS files
- fix import errors when pyepics is not installed
- remove `larch.datagroups` and the references to `sloth`

### Docs/Examples
- docs and examples use more Python and less Larch language
- add examples using FeffDB for `feffpath` and `autobk`
- add RIXS data of GaMnN, used by the RIXS Jupyter notebook

### Project
- add AI policy and pull request template
- drop `tomli` and `tomli_w` dependencies, remove usage of `six`
- no more desktop shortcuts for the old Larch CLI and GUI
- configure `ruff` and `mypy`, add more tests


## [2026.3.1 - 2026-08-15]

### Project
- move sitka to be a 'wxgui' optional dependency


## [2026.3.0 - 2026-08-14]

### Larix
- better dark mode on Windows
- better setting e0 from XASnorm form, forcing to group e0 value
- fix setting of e0 for groups during processing, say for merged groups
- force edge_step to 'auto' to re-trigger finding edge_step for
   more cases of Copy Parmeters
- show E0 and use absolute energies in Pre-edge Peak fitting
- show mu(e0) from interpolated, not nearest value
- add 'sort alphabetically' to File List
- add Invert Selection to File List
- add drag-and-drop support for file reads to File List
- fix annoying double-scrolling window in CIF Browser
- better dark/light colors for EditableList Box
- check for 'yplot' or 'ydat' for data tasks
- use both norm and dnorm/de for energy auto-energy alignment
- better handling of loading saved Feffit models
- cleanups for curvefitting, correctly getting uncertainty arrays,
  saving results

### Other GUIs
- RIXS updates + fix sever bug with Jupyter and Wx matplotlib backend
- fix deadlocking Jupyter kernel from ipython wx gui
- xrd1d; fix invocation of pyFAI with ponifile
- work (incomplete) toward start of larch_xrf_viewer, that could be
  used interactively
- add sitka icons
- better dark mode on Windows

### Library
- fix `larch.plot`/RIXS imports eagerly loading `larch.wxlib`, which forced
  IPython's "%gui wx" hook and could deadlock a Jupyter kernel
- RIXS: split `RixsData.reset()` into `reset_crop`/`reset_cuts`, fix
  `norm()` to properly min-max normalize both RIXS planes, and add a
  `tick_step` option to `plot_rixs`/`plot_rixs_cuts` for evenly spaced
  energy ticks
- RIXS: add sample-name glob filter to `rixs_esrf_fame.search_samples`
- Fixed inverted fpp in diffkk
- more hardening of feffdat object that are not fully initialized
- initialize feffdat filename
- allow e0 to be not on the supplied energy grid
- fix typo in feffdat.py

### Project
- add dependency for sitka_spruce hdf5 browser, and desktop shortcut
- add many pure-Python processing examples, translated from .lar files
- update dos for FEFF to make it clear that N cannot be a variable.
- drop Python 3.10 support
- updated install scripts and binary installers


## [2026.2.2 - 2026-06-17]

### Larix
 - xasnorm: fix "Copy to Selected Goups" buttons to not copy too many
   parameters from the currently displayed group.

### Other GUIs
 - gsemap viewer: several small fixes for map building from rawmap folders.


### Exampes/Docs:
 - work in progress to update docs to more modern Sphinx extension,
   notably for 'subfigures' in the docs.

### Distribution/Install/General:
 - update macOS installer link
 - fix fetching of "nightly build"

## [2026.2.0 - 2026-05-22]

#### xraylarch library

 - move everything related to `larch.xrd.struct2xas` to `larixite` (in
   view of future separate development)
 - some refactoring to better force numpy scalars to plain python
   numeric types
 - feffit: update defaut feffit param bounds
 - feffit: add more per-path 'magic values' (nleg, degen, vfermi, etc)
   in addtion to reff in the code setup, tweak start param values
 - feffit: more checks for saving/copying feffit fit parameters
 - feffit: delay of asteval-expression evaluation for constraints
 - feffit: fix feffit 13-path example to have more robust handling for
   how parameters and constrainte are defined
 - hdf5 handling: better decoding of scalar-like byte data.
 - fix use of `numpy.trapezoid` for numpy 2.
 - fix passing style in bokeh plots, and add style option for
   its multi_plot

### Larix

 - xasnorm: add user-named settings for configurations of XAS
   Normalization Paramters. That is, the user can save and reload (in
   later sessions) chosen parameters for differ data categories, with
   examples for 'S XANES' and 'Theoretical Calculations'.
 - xasnorm: energy_calib can now auto_align a set of selected groups,
   better handling of large-ish differences in e0 values
 - xasnorm: some improvements in auto_nnorm and copying the 'show_*'
   options
 - exafs: add user-named settings for configurations of EXAFS
   Parameters, as for XAS Normalization.
 - io: fix import bug in specfile_writer.py
 - io: fix exporting CSV files.
 - exafs: add save/load of users EXAFS parameters to named config
 - exafs: default bkgclamp values as ints, not floats
 - xydata: cleanup for reading and using xydata
 - feffit: better creation of Parameters for feffit, including earlier
   loading of builtin Path values (reff, etc) and function (sigma2_*,
   etc)

 - using latest wxutils dark-mode detection: good on macOS, "forcing
   to Light mode for now" on Windows, poor on Linux.
 - better handling of out-of-bounds Plot cursor values.

### XRF Fitting
 - fitting GUI tweaks
 - fitting: better checking for setting values for Choice boxes
 - fitting: use timestamp as fit label for XRF fits
 - fitting: Font/Color simplification

### Other GUIs
 - gsemap viewer: use auto_reverse, cleanups
 - gsemap_viewer: fix for importing and using XRF fit result.
 - xrf epics control: command-line arguments improved, with
 - xrf epics control: many cleanups, improved support for single MCAs,
   and enable set calibration for single MCA/Ketek.

### Exampes/Docs:

 - update Feff_ZnSe ipython examples
 - update CIF/Feff Jupyter example #1
 - add Jupyter example of using amcsd database to extract CIFs and run
   Feff

### Distribution/Install/General:
  - update dependencies (larixite, silx, wxutils)
  - use machine architecture in GetLarch.sh, now defaulting to arm64
    for most macOS machines
  - update github actions to properly activate conda environment


## [2026.1.2 - 2026-03-10]

### xraylarch library:
 - fix reading bytes/string values from hdf5 files in h5group (#608, patrick-austin)
 - many fixes to common wx widgets (including Larch Buffer) for dark mode.
 - many fixes for using updated wxutils, especially with darkmode detection, and new model for widget colors.

### Larix:

 - calculate emin, emax after initialising e0 in rebin_xafs (#610, patrick-austin)
 - make sure un-built feffit model is built (and so restored) before replacing the displayed model, as for a new group (George Sterbinsky)
 - Structur2XAS: add configurable PRINT card values to Struct2XAS.make_input_feff (#606, Helen Engelhardt)
 - update FEFF header parsing to avoid false matches in author and title lines (#604, liqunkang)
 - feffit panel: add copy-parameer-expression buttons, with dialog to copy Feffit Path Parameters from one path to others (Shelly Kelly)
 - better informing analysis panels to fill_form() with a newly installed group
 - prefer column names from Column label over label line when reading column files.
 - better test for energy in array label to identify xas data
 - many small fixes for better support of Dark Mode and switching Dark/Light modea


### Other GUIS:
 - XRF_Map: put adding of highlights to maps in try/except clauses
 - XRF Maps: better fix for ways to identify xspress3 hdf5 file
 - XRF Epics Control: many additions to show more controls for Xspress3 Epics interface
 - XRF Display: many fixes for dark mode
 - XRD1D: tweaks to layout, background subtraction, color modes

### Distribution/Install/General:
 - add pymatgen from conda-forge to constructor script
 - update wxmplot and wxutils versions, for beter dark mode
 - add dioptas as optional install package
 - build matplotlib font cache on  (build icons) to reduce startup time for first exe launch
 - update versions and formatting for GetLarch scripts, add explicit spglib from conda-forge
 - update constructor package list



## [2026.1.0 - 2026-01-19]

### xralyarch library:
 - move wxmplot plotting tools to larch/plot module, to make more consistent with boken and plotly plotting options
 - many fixes and use of common utilities to plotting functions for all of wxmplot, bokeh, plotly
 - better detection if wxmplot is running with a Jupyter environment for more interactive plots there.
 - `read_xdi()` now uses a pure-Python XDI reader.  This allows detecting the encoding before the file is read,
       which avoids some oddities for various encodings. It allows is slightly more tolerant of non-XAS data, and
       preseveres more commment lines.
 - some updates to beamline reader code to better guess array labels.
 - slowly but progressing on remove many leading underscores for function names,
 - better handling of param_group with Feffit in Python.
 - fix Feff Paths to use and report the full path of the filename, and use that in the Path geometry label,
      to allow identical paths to be used as separate paths.
 - fix reported path degeneracy in Feff Path report (thanks Chris Joseph)
 - add better numpy-json encoder using b64 encoding, and use by default (still supporting older versions!).
 - add `geometry`, with angles, to feffpath object.
 - fix boxcar averaging to be simpler

### Larix:
 - in all of Feffit, Pre-edge Peak Fitting, and General Curve Fitting, the "current fit" is now properly
      recognized for each group, so that switching groups may completely replace the model shown in the main panels
 - normalization: fix use of vertical offset in normalization plots.
 - normalization: fix remembering explicit setting of edge_step when changing groups
 - normalization: copying a group retains energy reference by default.
 - normalization: even better "copy parameters" behavior.
 - normalization: fix auto_step and also copy_parameter not always resetting parameters for current group
 - normalization: better inheritig of e0 and 'auto_e0' from Athena group
 - pre-edge peaks: fix recognizing 'background components' when loading pre-edge peak from saved session
 - pre-edge peaks: fix exporting fit result
 - pre-edge peaks: fix exporting table of components (thanks, Christion Dewey).
 - pre-edge peaks: fix seting 'form' when reloading fit using step function (thanks, Christion Dewey).
 - curvefit: improve consistency with prepeaks_panel
 - curvefit: fix adding model component not always working.
 - feffit: fix reading and plotting Feff calculations without data.
 - feffit: each Feff Path shows a small table of geometry data, including leg lenghths and angles.
 - rebin dialog: fix to setting name of output group and set "boxcar" as default method.
 - deglitch dialog: fixes to masking data
 - smoothing dialog: set boxcar smoothing to default.
 - when startig up with locked session files, allow marking all session lock files as 'delete'

### Other GUIs
 - Viewer/Controller overhauled to change from "foreground/background" MCA to support unlimited multiple spectra,
     and have a "spectra browser" to choose which one or many to show, with familiar ListBrowser selector.  Also,
     several of the options for how to display data are not active check-boxes above the plot.
 - Mapviewer updated to use this new XRF display, with each XRF Map per session having a list of spectra that
     can be displayed with the spectra browser.
 - Mapviewer replace unused "area stats" to showing legend of positions drawn on map, with simple numerical
     labels shown on map.
 - fixes to better support single-element MCA XRF detector, including supporting energy calibration from ndarray.
 - many small fixes for XRF fitting GUI with new XRFDisplay
 - improve pileup auto-scaling, relying on incident energy being known or guessable
 - better peak_finder function
 - add PV for incident energy (and units) so that the MCA can have incident energy set
 - make sure epics mca is fully updated (for better roi drawing)
 - support XRD masks with values > 1
 - in XRD 1D Viewer: XRD files are exported to XY with X being 2theta in degrees.

### development and maintainence:
 - add shortcut/app to run Jupyter Notebook in the Python environment installed with xraylarch
 - add conda init to GetLarch shell installer
 - attempted but abondoned trying to get macos miniconda environment to work in gh actions.
 - allow using XRAYLARCH_NO_PLOT environment variable to effectively disable plotting for testing
 - install pytest-xvfb only on linux
 - add pymatgen as a conda dependency for testing
 - update minimal versions for many dependencies
 - update constructor config and GetLarch scripts

### docs ocs and examples:
 - converted many examples from 'larch scripts' to  Python scripts
 - add many examples using Jupyter, including with using wxmplot plotting.


## [2025.3.0 - 2025-09-10]

### Larix improvements and bugfixes:
 - the FileList in Larix and many related Windows (to import data,
   etc), has a richer set of options with Right Mouse Button.  These
   also have "keyboard shortcuts" or "accelerators" (Ctrl- / Alt-
   keys) that do most actions to move and select groups. This allows
   much faster and easier manipulation of the list of datasets.

 - Saving Session Files is now more robust against certain classes of
   errors.  It will also happen in a background thread to avoid
   hanging Larix for large projects.

 - Loading Session Files now shows a more complete list of "non XAS
   Data groups" that can be imported.

 - on startup, Larix defines a "Session ID" (almost random) used for
   autosaving sessions, but now uses a separate "Session Name" that
   will be used for an explicitly Saved Session.  This will be set
   from the name of the first loaded dataset, but can be changed if
   using "Save Session As".

 - on startup, a Lock File using the Session ID will be created, and
   removed only when Larix is shutdown cleanly.

 - on startup, any existing Lock Files -- which might signal a Session
   that crashed or is running in another process -- and their
   corresponding auto-saved Session will be shown in a Dialog as
   available for Import or for having the Lock File removed.

 - the "Session Name" above will be shown in the Larix Title Bar.
 - Plot Windows will have Title Bars that include the Session Name and
   the Analysis Panel (or the Data Processing Window) that generated
   the plot.

 - Configuration of plotting options such as linewidths, colors,
   themes, and so forth is now both easier and more robust. Many of
   the plotting routines have had "hardcoded" values for such plot
   attributes removed.  The "plot" tab is "Edit Preferences" now has
   only a "Save Plot Configuration" to save the configuration of the
   current Plot Window #1 to ".larch/wxmplot.yaml".  This allows the
   configuration to be set from the Plot Window Configuration frame.
   This configuration file (which could be edited) will be loaded on
   startup and used for all plots.

 - The pre_edge range shown for XAS Normalization is more accurately
   displayed.

 - Very short pre-edge ranges better sets the backgroud form to
   "Constant".

 - More fixes so the EXAFS processing is re-done when groups are copied.
 - The XY Data Analysis Panel now allows settings which X and Y arrays
   to use for a Group.

 - Some simplifications in CurveFit Layout.
 - Fix for proper normalization of data in Pre-edge Panel.
 - Several fixes for showing Feffit Results.
 - A general attempt to have better and more consistent Fond sizes.


### xraylarch library:
 - better allow out-of-order constraint expressions in feffit Parameters
 - fixes to propagating uncertainties to Path Parameters
 - Make sure energy data is monotonically increasing in "rebin_xafs"
 - Fix reading edge_step in autobk.
 - many improvements to json-serialization for Session files, and
   avoiding some recursion errors and problems saving some numpy
   arrays. Add serialization of uncertainties ufloats.
 - improvements and simplification of saving session files.
 - load_session() now obeys the order of groups supplied in xasgroups argument.
 - many improvements to xafsplots functions to use `wmplot.yaml`
   theme, and to better use relative z-order values.
 - plotting chi(E) now better includes the edge-step.

### Other GUIs:
 - XRF Display: avoid flashing of ROI label

### General development and maintenance:
 - update minimum version of several required packages.
 - seveeral updates to dependencies.
 - support for Python 3.9 is dropped.
 - remove IPython InteractiveShell calls
 - allow writing TOML file with tomli_w, but preferring yaml over toml.

## [2025.2.1 - 2025-07-29]

### Larix improvements and bugfixes:
 -  allow adding feff paths without data
 -  cleanups for XAS auto-normalization, and avoiding overprocessing
 -  revert to using read_gsexdi for 'epics stepscan' data, cleanups
 -  exafs_panel: avoid reproccessing all groups with form
    values/setting for current group.
 -  move data processing tasks to separate module, and to use the file
    list from main window
 -  add register/run callbacks from controller for when the Larix
    Groupname changes -- used for data proceesing tasks
 -  fix bad_channels when reading in multi-element detector data
 -  editing plot preferences will push to current plot displays
 -  exafs_panel: better separation of plotting and processing parameters
 -  exafs_panel: better isolation of group processing parameters, and
    copy of parameters.
 -  lincombo: fix fits in k-space (thanks AJ Kropf), and LCF can now
    use chi*k**3
 -  lincombo: add popup warning when asking to fit data in k-space
    when chi(k) is not yet available
 -  feffit: add csv_path_report() method to FeffitDataset, use
    tabulate if installed.


## xraylarch library:
 - fix a bug in mback_norm method (tj-eldridge <thomas.eldridge@esrf.frr)
 - tolerate very short pre-edge and normalization ranges, reducing
   npre and nnorm if necessary
 - increase max size of column file
 - more uniform use of numpy asmatrix
 - general cleanups, force group to have a __name__ attribute
 - fix support older sessions/projects
 - fix error with polyfit and very short post-edge regions
 - fix Rixs bm16 update (Mauro Rovezzi <mauro.rovezzi@esrf.fr>)
 - better close for SQLite databases.
 - fix correlated Debye model: force path coords to float
 - xafsplots:  add scale_window to plot_chir()
 - add dict_report method to FeffPath to return plain dict of values

### Other GUIs:
 - XRF Map: read dtfactor directly from HDF5 if available, otherwise
   try to compute it.
 - XRF Map: even more straightforward Read Master
 - XRF Map: remove use of scandb in read_xrm master file, skip empty rows
 - XRF Map: dont trim sinograms on XRD data
 - Larch GUI: make sure larch buffer starts showing end of output text

### General development and maintenance:
 - add issue templates
 - add darkdetect to dependcies, update constructor script
 - make sure darkdetect dependency installs with plain pip install
 - update MANIFEST, using pyproject.toml, remove setup.cfg
 - update readme, change format
 - add function and `larch -n` CLI option to install nightly build.
 - add bash scripts to run tests with more care for temporary resources.


## [2025.2.0 - 2025-05-25]

### Larix improvements and bugfixes:

 - many improvements to importing and showing XY data
 - add initial working Curve Fitting Panel for XY and XAS data.
 - add "XAS MODE" when reading XAS data, including 'calculation'
 - better reading of FEFF/FDMNES calculated XAS spectra, use "mode=calculation" when reading these files.
 - re-arrange Plotting choices for XAS Normalization Panel
 - re-arrange Plotting choices for EXAFS  Panel
 - allow "Plot relative to E0" - either Group's E0 or elements nominal E0 in XAS Normalization Panel
 - allow "Plot-on-Choose Group" to be optional in XAS Normalization and EXAFS Panel
 - add colored console logger
 - add Constat+StepModel (arctan/error function) to pre-edge peak baselines, some related tweaks
 - tweak colors and how pre-edge baselines are plotted
 - fix exporting feffit results in filtered chi(k)
 - add plot theme of '<Auto>' to use system dark/light mode
 - add stderr columns to linear combination output files
 - save element/edge on selection, save in group config
 - fix identifying reference groups from Athena Project files.
 - better use of functions from xafsplots -- more reproducible plots.
 - better consistency of Panel form data and Group's config -- auto-saving when a Panel is hidden and re-exposed.
 - better saving og element/edge in XAS Normalization Panel
 - allow showing EK0 on EXAFS Panel
 - import and expand fit models from lmfit, defining step/rectangle functions by form (linear, atan, erf, ..)
 - show tracebacks but fail gracefully when trying to import broken analysis panels
 - make sure ynorm is defined before trying to plot in XY Data panel
 - setting Displayed Panels is now under Edit Preferences, and choices can be saved for future sessions.
 - fix setting energy range for linear Combo plots
 - when importing session, make sure the datatype-appropriate panel is shown
 - more consistent font weights, using Bold for all "results tables".

### Other GUIs:

 - XRF Map: fix adding highlighted areas, saving points
 - XRF Map: do not rescale tomo reconstruction with mean value
 - XRF Display/Control: add ROI countrates for each detector
 - XRF Display/Control: add color warnings for ROI, OCR, deadtime
 - XRF Display/Control: make sure to read xrf calibration if needed

### xraylarch library:

 - fix typos in rebin
 - more error-checking for pre-edge details
 - force polyfit to always return a list of coefficients
 - add step models to pre_edge prepeaks models
 - return smoothing default method back to "boxcar"
 - use read_ascii for epics scanfiles
 - many improvements to `xafsplots` functions
 - refactor xyz2struct: Use vectorized np.max for coordinate calculation
 - better error checking for encoding ndarrays
 - xafs/autobk.py: reduce impact of spline clamps by a factor of 10
 - xafs/pre_edge.py: add 'iscalc' option to set tiny pre-edge range, and pre_edge=constant for calculated XAS.
 - fix autorange for plot_bkg() with multiple traces

### General development and maintenance:

 - refactoring and cleanup of some tests
 - update numpy.testing usage
 - remove support of pymca from deglitch
 - remove pandas dependencies
 - using scipy-based spike removal in place of numpy and pandas
 - more usage of pathlib where possible for Path names and removing files
 - better use of GitHub Actions on Pull Requests
 - improve tests to allow DISPLAY for some preliminary GUI testing
 - add darkdetect dependency, working toward better support for DARK v LIGHT mode
 - allow numpy>2 and Python 3.13, using Python 3.13 by default.
 - update license and pointers to license


## [2025.1.1 - 2025-01-12]

### Fixes

 - bugfix for generating and running Feff for XAFS calculations -- fixed PRINT flag
 - more error checking in find_e0 for coercing to numpy arrays.
 - add spline interpolation option for XAFS re-binning
 - updated the binary Installers and GetLarch Installation scripts to use the latest conda/mamba packages.
 - some doc updates

## [0.9.66 - not released]

### Added

  - XAS_Viewer/CSV export: add EXAFS arrays and the possiblity to save individual files (#393)
  - examples/Jupyter: notebook showing a simple reading and visualization of RIXS data
  - `larch.io.rixs_esrf_id26` to read RIXS data from ESRF/ID26 beamline (old Spec format)
  - `larch.plot.plot_rixsdata` to visualize RIXS planes and cuts in pure Matplotlib

### Changed

  - improved `larch.io.rixsdata.RixsData` for taking line cuts and crop the RIXS plane

### Fixed

## [0.9.65 - 2022-07-05]

### Changed

- LCF: eliminate combinations with very low weight (#387)
- XAS Viewer:  Add "Clear Session" menu item

### Fixed

- XAS_Viewer/normalization: fix Y offset (#389)
- XAS_Viewer/normalization: avoid plotting errors for "Plot Selected" with >100 Spectra selected.
- XAS_Viewer/exafs: Make sure that E0 and Rbkg are correctly copied to other group
- XAS_Viewer/exafs: "copy to selected" now forces re-processing of selected groups.
- XAS_VIewer/session file: Importing of only selected groups from Session file now works properly.
- XAS_VIewer/session file: better merging of top-level data, especially feff cache on import.
- XAS_Viewer/Linux: better checks to avoid initialiing wx objects with 0 size.
- better docstrings for some data/io functions, starting to use `autodoc` in docs.
- doc: fix Angstrom rendering in HTML
- doc: work toward better XAS Viewer doc.



## [0.9.64 - 2022-06-22]

### Fixed

- Fix launching of gse_mapviewer (#386)

## [0.9.63 - 2022-06-21]

### Fixed

- Many bug fixes and improvements (#383, #382, #381, #379, #357, plus others)

## [0.9.62 - 2022-06-08]

### Fixed

  - XAS_Viewer: Feff-fitting paths (and so also parameters) are refreshed for
    each fit (#377, #374)
  - XAS_Viewer: most main windows are now resizable (#372)
  - Better checking and auto-pip-installing of wxutls and wxmplot (#376)

## [0.9.61 - 2022-05-26]

### Added

  - XAS Viewer: Entries for the fit histories of pre-edge peak fitting and Feff
    fitting can now be erased.

### Fixed

  - XAS Viewer: the merging of groups now works ;).
  - XAS Viewer: setting and energy shift for a group will copy that shift to
    other groups with the same energy reference. There is a preference setting
    to turn off this automated copying of energy shifts.
  - XAS Viewer: fixed very slow plotting -- now just back to normal "not fast".
  - XAS Viewer: dialogs have generally better sizes.
  - XAS Viewer: fixes for plotting of Pre-edge peak fits.
  - XAS Viewer: improvements in Journal entries for some processed groups.
  - XAS Viewer: fixes for combining default and per-group configuration.

## [0.9.60 - 2022-05-23]

### Added

  - each Group of XAFS data will have a Journal - a list of entries with (label,
    value, timestamp) that will be used to record processing steps. The XAFS
    processing functions will write the parameters they were called with to this
    Journal. Users can add notes as Journal entries too.

  - XAS Viewer allows editing of program-wide Preferences, that set the default
    values and settings for the various analysis steps and program behavior.

  - In many windows showing analysis results, XAS Viewer supports setting the
    plot window number (1 through 9) so that more than one or two plot windows
    can be shown at a time.

  - Session-wide Project files (.larix extension) can now be saved and reloaded.
    These files contain essentially all the arrays for each Group of data,
    including Journals, processing results, and fit histories. The "processing
    workspaces" for pre-edge peak fitting, PCA, Linear Combinations,
    Regressions, and Feff fitting. These Session files can be saved/loaded by
    plain Python commands. When loading these into XAS Viewer, the fit histories
    and workspaces will be available. To allow better debugging and tracking of
    provenance, these Session Files include "configuration" data about the
    Session (python, larch version, etc) and a complete set of Larch commands
    for the session, though session commands are not "restored". The files are
    compressed and use a customized JSON encoding.

  - These Session files are now auto-saved by XAS Viewer periodically (every 15
    minutes of activity, by default, and rotated so that a small number (3, by
    default) of the most recent auto-saved files are kept. On startup, "restore
    the last session" is available (Ctrl-I).

### Fixed

  - XAS Viewer PCA fixed.
  - XAS Viewer now displays how each Group was created, for example
    "-log(i1/i0)".
  - XAS Viewer panels have more uniform energy range settings, relative to E0,
    per group.
  - XAS Viewer has more consistent coloring and font sizes.
  - XAS Viewer Quit dialog now lists the last saved Session file.
  - XAS Viewer now works even harder to keep _xasgroups correct.
  - pycifrw added as a dependency from conda-forge
  - copying parameters from one group to another is much improved.
  - rebinning of EXAFS data better avoids duplicate energies.
  - a few bugs with the handling of some CIFs were improved
  - Feff calculations now default to L3 edge for Z>= 60.
  - Python 3.10 is better supported, Python 3.7 seems to still work.

## [0.9.59 - 2022-04-01]

[Release announcement]()

### Added
 - Reading files from [FDMNES](http://fdmnes.neel.cnrs.fr/).
 - XAS Viewer allows reading in a reference spectrum from the same file as a spectrum.
 - XAS_Viewer better supports each spectrum having an "energy reference spectrum". This
    can be set on reading spectra, or afterwards.  Recalibratng energies can propogate
    calibrations to spectra that share a reference.
 - XAS Viewer better supports an "energy shift" for each spectrum -- this can be copied
    to other spectra or "undone" to go back to the original  (as read-in) data.
 - XAS Viewer: data can be deglitched while plotting in "k" space"
 - XAS Viewer: "flattened" spectra can be used for linear analysis in more places.
 - Example using Jupyter and Fe pre-edge peaks.

### Changed
 - XAS Viewer: the action of the "pin icon" for selecting points from a plot has now changed.
    Previously hitting the pin icon meant "use most recently clicked point on plot".  Now,
    hitting the pin icon starts a timer which will look for mouse clicks *after* hitting
    the pin icon:
       a) if there are new mouse clicks on the plot, wait at least 3 seconds, and return
	  the most recent position.
       b) if there are no mouse clicks after 15 seconds, return the most recent position
	   (even before clicking on the pin)


### Fixed
 - Reading columns names from one line header, and for files that announce as XDI but
    break XDI specs (say, by having >128 columns).
 - Better handling of CIFs with partial occupancy when generating feff.inp.
 - NLEG is set to 6 by default when generating feff.inp.
 - By default, hydrogen atoms are removed when generating feff.inp (XAS Viewer and cif2feff)
 - Athena project files with very long journals are better supported.
 - Some permission problems for installation of Applicatons on MacOS have been avoided.
 - "get current working directory" is now tested uniformly for permission errors.
 - MapViewer: more robust and flexible search for tomographic rotation axis.
 - Fix for spec/HDF5 files with broken "scan" link.
 - XRF Display spectral fiitting: faster, better guesss for parameter scales, and show
    filled eigenvectors (wxmplot 0.9.49)
 - MapViewer / XRF Display: much improved ADD ROIs, including pushing XRF ROIs added in
    XRF Display back to the list in Mapviewer.
 - MapViewer: The order of ROIs added is now preserved, including for work arrays and
    Abundances from XRF analysis.


### Removed
 - Plugins are now completely removed
 - 32-bit  Windows is no longer supported: libraries and executables have been removed.
 - Cromer-Libermann is more deprecated and hidden (but not completely gone, yet)

## [0.9.58 - 2022-01-16]

[Release announcement](https://millenia.cars.aps.anl.gov/pipermail/ifeffit/2022-January/010373.html)

### Added
 - [xas_viewer] add '-' operator in file reader

### Fixed
 - bug in `larch.io.specfile_reader` with the upgrade to `silx==1.0.0` ([#332](https://github.com/xraypy/xraylarch/issues/332))
 - bug with loading deprecated `numpy` functions ([#335](https://github.com/xraypy/xraylarch/issues/335))
 - installation instructions in documentation ([#333](https://github.com/xraypy/xraylarch/issues/333))

### Removed
 - deprecated plugins mechanism

## [0.9.57 - 2021-12-02]

[Release announcement](https://millenia.cars.aps.anl.gov/pipermail/ifeffit/2021-December/010345.html)

### Added
 - Read RIXS files from BM16 at ESRF.
 - Option `--devel` in `GetLarch.sh` to install from source.
 - xas_viewer
   - `File->Save as`

### Changed
 - Module `rixsdata` moved from `larch.qtrixs` to `larch.io`
 - Force UTF8 encoding in `read_ascii`
 - xas_viewer
   - `File->Save` overwrites by default.
   - Better deglitching dialog, including viewing data as chi(E).
   - Loading a Peak Model is now allowed at any time.
   - Default Project filenames are taken from timestamp.

### Fixed
  - Problem with yaml load in `GetLarch.sh`
  - Problem in interpolation with nearly repeated x values
  - Messages reporting progress when processing XRF Maps
  - Reading Athena Project files with non-ASCII characters


## [0.9.56 - 2021-10-20]
[Release announcement](https://millenia.cars.aps.anl.gov/pipermail/ifeffit/2021-October/010319.html)

## [0.9.55 - 2021-07-19]
[Release announcement](https://millenia.cars.aps.anl.gov/pipermail/ifeffit/2021-July/010261.html)

### Fixed
 - Larch's GUI applications on non-US Windows 10 machines.
 - There was a serious bug (possibly since Larch 0.9.52) for using wxPython applications with Python>=3.8 and wxPython>=4.1.0.
 - Fixes for turning CIF structures into Feff inputs and running Feff:
    - more external CIF files from Crystallography Open Database and Materials Project can be converted to Feff.inp.
    - external Feff.inp files can be loaded and run.
    - the name of the folder created for any Feff calculation can be renamed before running Feff.
 - Fixed a bug on the EXAFS / background subtraction panel on "copied groups" to ensure that processing parameters (kweight, rbkg, etc) are kept separate.

### Changed
 - the plot selection choice in the XAS normalization panel for "one group" and "selected groups" are no longer reset each time a data set is selected.

### Added
 - A reference spectrum can now be set for any XAFS spectrum.
 - For linear combination fitting, a single energy shift can be varied during the fit, shifting the unknown data to match the combination of a (presumably aligned) set of standards.
 - For pre-edge peak fitting and Feff Path fitting, entries in the "fit history" can have user-specified labels which can be more meaningful than the default "Fit #1", "Fit #2", etc.
 - testing is now done only with Github Actions, not with the appveyor service.

## [0.9.53 - 2021-07-02]
[Release message](https://millenia.cars.aps.anl.gov/pipermail/ifeffit/2021-July/010251.html)

### Fixed
- XAS viewer
  - fixed various bugs in Spec/BLISS files importer -- silx version 0.15.2 is now required.
  - "GetLarch.sh" and "GetLarch.bat" scripts now use "miniforge", should provide faster downloads and installs.
  - fixed (hopefully) random Text controls events on startup on Windows.
  - several small improvement feffpath and feffit functions for better  managing Path Parameters with lmfit

### Added
- XAS viewer
  - Add GUI Browser for CIF Files from American Mineralogist Crystal Structure Database
  - Code for converting CIF files to feff6/8 input files, GUI form to run Feff, organize results in users .larch/feff folder
  - Feff Path Browser for import Feff.dat files from .larch/feff
  - Feffit Tab added to XAS Viewer for (1 data set) Feff Fitting, with history  of fits, saving of fit script.
  - EXAFS Panel can show chi(q) data.

## [0.9.52 - 2021-06-13]
### Added
- XAS viewer
  - support for ESRF BLISS HDF5 files

## [0.9.51 - 2021-04-22]
### Fixed
- XAS viewer
  - Parameters saved in an Athena Project File are now correctly saved and read
    into XAS Viewer (thanks Tyler Valentine!)

### Added
- XAS viewer
  - "Apply to all marked groups" feature for pre-edge peak fitting.
  - import multiple scans from a Spec file.
- There are binary installers for Windows, MacOSX, and Linux.
- "GetLarch.sh" and "GetLarch.bat" scripts.
