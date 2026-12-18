~~~~~~~~~~
What's New
~~~~~~~~~~

v0.2.1 -- XXX (Dec XX, 2026)
============================

New Features
------------

- Load a saved energy system from a dialog on the home page, after which the
  dashboard switches to the energy system page
- Save the widget settings with the energy system (dataset, year, period and
  scaling of the time series, price variants and changed electricity price
  components), so that a loaded energy system can be edited like a configured
  one

Improvements
------------

- Limit the capital interest to 0 to 100 % and the lifetime to 1 to 100
  years, setting values outside of these ranges, e.g. of older saved energy
  systems, to the nearest bound
- Explain a lifetime below one year or an interest of -100 % or less instead
  of dividing by zero in the optimization

Documentation
-------------

- Restructure the documentation and add a page on the data sources of the
  default data, with references in a central bibliography
- Add a short introduction to oemof.solph and the representation of an energy
  system with its components
- Document the energy system optimization and the modeling approach of the
  units
- Add the tutorial *Wärmespeicher* on the sizing and operation of heat storages
- Add the tutorial *Quartierskonzept*, which reproduces three supply variants
  of the final report of the energetic district concept Steinbergkirche and
  compares the results with the report
- Adjust the layout of the documentation (uniform table width, centered
  captions)

Fixes
-----

- Fix ``ZeroDivisionError`` with a capital interest of 0 % in the present value
  factor and the levelized cost of heat
- Fix ``KeyError`` in the results with units numbered 10 or higher (e.g. the
  tenth gas boiler)
- Fix ``KeyError`` on the results page and grey charts in the report for units
  numbered 10 or higher
- Fix gas boilers drawn grey in the report
- Fix emissions of gas being 1000 times too low, because the emission factor
  of gas (t/MWh) was not converted to kg/MWh
- Fix emission factor of gas in the report being shown in t/MWh, although it
  is labeled in kg/MWh

Contributors
------------

- `@maltefritz <https://github.com/maltefritz>`__
- `@jfreissmann <https://github.com/jfreissmann>`__


v0.2.0 -- Wonderful Warehouse (Dec 12, 2026)
============================================

New Features
------------

- Load a saved energy system from a dialog on the home page, after which the
  dashboard switches to the energy system page
- Save the widget settings with the energy system (dataset, year, period and
  scaling of the time series, price variants and changed electricity price
  components), so that a loaded energy system can be edited like a configured
  one

Improvements
------------

- Load energy systems saved with older versions, using their time series as
  own data and reporting changed electricity price components, of which these
  files only contain the sums
- Report files that are no saved energy system instead of failing
- Describe in the tooltip of the upload what a loaded energy system restores
- Move the loading of energy systems and the shared unit and solver names to
  ``helpers.py``
- Add tests for saving and loading energy systems via the home page
- Improve and develope documentation

Fixes
-----

- Fix ``KeyError`` when loading a saved energy system
- Fix loaded parameters being replaced by the values of the widgets (e.g.
  capital interest or network costs) and the empty unit selection after
  loading
- Fix loss of loaded time series when switching pages
- Fix capacity check using the heat load of the tab *Wärme* instead of the data
  of the optimization and never reporting a problem with solar thermal units
- Fix ``NameError`` with own solar thermal data
- Fix empty year selection after switching from own heat load data back to a
  dataset

Contributors
------------

- `@maltefritz <https://github.com/maltefritz>`__
- `@jfreissmann <https://github.com/jfreissmann>`__
- `@Coelopsychis <https://github.com/Coelopsychis>`__


v0.1.0 -- Royal Renaming (Nov 25, 2026)
=======================================

New Features
------------

- Add command ``owp-tool`` to start the dashboard from any directory after the
  installation (alternatively ``python -m owp_tool``)

Improvements
------------

- Update oemof.solph to v0.6.5
- Update highspy to v1.15.1
- Use the HiGHS interface of oemof.solph instead of calling Pyomo directly
- Add suite of tests for all stages of ``model.py`` (energy system build,
  parametrization, solvers & solving, results postprocessing, and KPI
  calculation)
- Keep solver logs in memory instead of writing them into the package
  directory
- Create downloads and read uploads in memory instead of using a temporary
  folder in the package directory
- Remove the button that saved the input data into the package directory (the
  energy system download contains the same files)
- Define the version only once in the package (``pyproject.toml`` and the
  documentation read it from there)
- Declare the license as SPDX expression in the package metadata (PEP 639)
- Add classifiers, keywords and links to the documentation, issues and
  changelog to the package metadata
- Rename the project from ``owp_milp_optimization`` to ``owp-tool`` (package,
  import name ``owp_tool``, GitHub repository and documentation)
- Describe the installation from PyPI and the start with ``owp-tool`` in the
  README and the documentation
- Add GitHub workflow that publishes releases to PyPI (pre-releases to
  TestPyPI)

Fixes
-----

- Fix charges on input flows
- Fix energy tax of gas boiler in postprocessing
- Fix missing limit of charging and discharging power of thermal storages with
  fixed capacity (results of existing energy systems may change)
- Fix detection of infeasible optimization problems with HiGHS
- Fix handling of SCIP reaching the time limit without a feasible solution
- Fix ``PermissionError`` on Windows when running another optimization with
  HiGHS
- Fix ``FileNotFoundError`` for the license file on the home page when the
  dashboard runs from an installed package
- Fix ``PermissionError`` on the optimization page when the package directory
  is read-only

Contributors
------------

- `@maltefritz <https://github.com/maltefritz>`__
- `@jfreissmann <https://github.com/jfreissmann>`__


v0.0.6 -- Maximum Memorization (Jun 24, 2026)
=============================================

New Features
------------

- Add more locations for solar thermal heat flow data
- Add datepicker and scale method for solar thermal heat flow
- Add short instructions for energy system and results
- Separate data in electricity supply expander
- Separate data in gas supply expander

Improvements
------------

- Extend statefulness to the entire tool
- Improve robustness of result processing
- Add further information about the user selected heat load
- Rename peak load boiler to gas boiler
- Adjust subheader and title labeling of constant and own electricty price data
- Add new and improve old tooltips
- Remove user survey qr code and link in the sidebar
- Remove unused TEHG Bonus

Fixes
-----

- Fix postprocessing calculation bug of net costs
- Fix typos

Contributors
------------

- `@maltefritz <https://github.com/maltefritz>`__
- `@jfreissmann <https://github.com/jfreissmann>`__
- `@Coelopsychis <https://github.com/Coelopsychis>`__


v0.0.5 -- Rapid Report (Apr 29, 2026)
=====================================

New Features
------------

- Add automated result report
- Add net costs methods 'total' and 'exclude net'
- Configure color theme

Improvements
------------

- Improve tool statefulnes
- Update README installation reference to current package structure
- Improve result visualization
- Add new and improve old tooltips

Fixes
-----

- Add graceful error handling for early move into results or conclusion
- Fix solar data to not already include collector efficiency
- Fix co2 price bug where emission factor for gas is multiplied twice
- Fix critical bug when defining conversion factors
- Fix pandas dataframe error
- Fix error with large data set plots in altair
- Fix typos

Contributors
------------

- `@maltefritz <https://github.com/maltefritz>`__
- `@jfreissmann <https://github.com/jfreissmann>`__


v0.0.4 -- Furious Facts (Nov 03, 2025)
======================================

New Features
------------

- Allow constant electricity and gas prices
- Allow user changes for additional el. price fees and taxes
- Allow relative investment and operational cost subsidies
- Add basic network cost calculation

Improvements
------------

- Add newer heat load data from the district heating system of Flensburg (2024)
- Add newer heat price time series (2024)
- Update streamlit version

Fixes
-----

- Fix typos
- Fix links

Contributors
------------

- `@maltefritz <https://github.com/maltefritz>`__
- `@jfreissmann <https://github.com/jfreissmann>`__


v0.0.3 -- Subtle Support (May 14, 2025)
=======================================

New Features
------------

- Add support for SCIP solver
- Add tooltips
- Add check if units are able to supply the necessary heat load
- Add warnings for infeasable optimization problems
- Add solver availability check
- Improve formatting of numbers
- Add basic documentation structure
- Add helpful links

Improvements
------------

- Update energy system model to work with new oemof.solph version

Fixes
-----

- Fix multiple typos

Contributors
------------

- `@maltefritz <https://github.com/maltefritz>`__
- `@jfreissmann <https://github.com/jfreissmann>`__


v0.0.2 -- First Inspiration (Dec 03, 2024)
==========================================

New Features
------------

- Add scaling methods for time series data
- Add external heat source unit
- Enable partial design optimization of units
- Allow download of results
- Add ability to use multiple instances of a heating unit
- Add ability to aggregate unit dispatch results
- Experimental: Allow users to upload saved energy systems

Improvements
------------

- Update streamlit version

Fixes
-----

- Fix multiple typos
- Fix bugs in result calculation and visualization
- Fix session state management of unit selection

Contributors
------------

- `@maltefritz <https://github.com/maltefritz>`__
- `@jfreissmann <https://github.com/jfreissmann>`__
- `@p-snft <https://github.com/p-snft>`__


v0.0.1 -- Initial Inspiration (May 17, 2024)
============================================

New Features
------------

- Basic tool structure
- Combined design and dispatch optimization
- Heat load, energy carrier prices and emission factor time series as well as
  other data until 2023
- Result plots for total heat production, unit commitment and storage content
- Add support for Gurobi and HiGHS

Contributors
------------

- `@jfreissmann <https://github.com/jfreissmann>`__
- `@maltefritz <https://github.com/maltefritz>`__
