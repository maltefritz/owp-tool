"""Tests for saving and loading data in the dashboard.

The dashboard runs from the installed package, whose directory can be
read-only, e.g. in a system-wide installation. Therefore, the pages build
downloads in memory and read uploads from memory instead of using folders in
the package directory. CI installs the package regularly, so the page tests
run the pages of the built package.
"""
import contextlib
import copy
import datetime as dt
import io
import json
import os
import shutil
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

import owp_tool
from owp_tool import helpers

PKG_DIR = Path(owp_tool.__file__).parent
ES_FILES = ['data_input.csv', 'param_opt.json', 'param_units.json']
RESULT_FILES = [
    'Ergebnisse_Zeitreihen.csv',
    'Ergebnisse_Kapazitäten.csv',
    'Ergebnisse_Allgemein.csv',
]
BOM = b'\xef\xbb\xbf'


@pytest.fixture
def energy_system():
    """Input data, optimization and unit parameters of a small system."""
    data = pd.DataFrame(
        {'heat_demand': [10.5, 12.0, 0.0], 'el_spot_price': [80.25, -5.0, 0.0]},
        index=pd.to_datetime(
            ['2024-01-01 00:00', '2024-01-01 01:00', '2024-01-01 02:00']
        ),
    )
    param_opt = {'Solver': 'HiGHS', 'MIPGap': 0.01, 'TimeLimit': 3600}
    param_units = {
        'hp1': {'cap_N': 40.0, 'invest_mode': False},
        'tes1': {'Q_N': 200.0, 'invest_mode': True},
    }
    return data, param_opt, param_units


def _zip_contents(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        return {name: archive.read(name) for name in archive.namelist()}


# %% Zip archives

def test_zip_files():
    """Text is stored as UTF-8, bytes unchanged, umlauts in names work."""
    data = helpers.zip_files({
        'text.csv': 'a;b\nä;ß\n',
        'Kapazitäten.csv': 'ä'.encode('utf-8-sig'),
    })
    assert _zip_contents(data) == {
        'text.csv': 'a;b\nä;ß\n'.encode('utf-8'),
        'Kapazitäten.csv': BOM + 'ä'.encode('utf-8'),
    }


def test_energy_system_zip_round_trip(energy_system):
    """A saved energy system loads again with the same data."""
    data, param_opt, param_units = energy_system
    archive = helpers.energy_system_to_zip(data, param_opt, param_units)

    assert sorted(_zip_contents(archive)) == ES_FILES
    loaded = helpers.energy_system_from_zip(io.BytesIO(archive))
    pd.testing.assert_frame_equal(loaded[0], data)
    assert loaded[1:] == (param_opt, param_units)


def test_energy_system_from_zip_of_older_versions(tmp_path, energy_system):
    """Energy systems saved by older versions of the dashboard still load.

    These versions wrote the files into a folder and zipped the folder.
    """
    data, param_opt, param_units = energy_system
    folder = tmp_path / 'energysystem'
    folder.mkdir()
    data.to_csv(folder / 'data_input.csv', sep=';')
    for name, params in [
            ('param_opt.json', param_opt), ('param_units.json', param_units)]:
        with open(folder / name, 'w', encoding='utf-8') as file:
            json.dump(params, file, indent=4, sort_keys=True)
    archive = shutil.make_archive(str(folder), 'zip', str(folder))

    loaded = helpers.energy_system_from_zip(archive)
    pd.testing.assert_frame_equal(loaded[0], data)
    assert loaded[1:] == (param_opt, param_units)
    assert helpers.settings_from_zip(archive) is None


def test_widget_settings_zip_round_trip(energy_system):
    """Widget settings are saved and read with their types.

    Years of a pandas index are numpy integers, the date range widgets need
    a tuple of dates.
    """
    session = {
        'widget_settings': {
            'dataset_name': 'select_heat_load',
            'heat_load_year': 'select_hl_year',
            'hl_dates': 'date_picker_heat_load',
            'scale_hl': 'toggle_scale_hl',
            'scale_factor_hl': 'num_input_scale_factor_hl',
            'not_rendered': 'select_not_rendered',
        },
        'dataset_name': 'Sonderburg',
        'heat_load_year': np.int32(2017),
        'hl_dates': [dt.datetime(2017, 3, 1), dt.datetime(2017, 3, 10)],
        'scale_hl': True,
        'scale_factor_hl': 2.0,
    }
    archive = helpers.energy_system_to_zip(
        *energy_system, settings=helpers.collect_settings(session)
    )

    settings = helpers.settings_from_zip(io.BytesIO(archive))
    assert helpers.read_widget_settings(settings) == {
        'dataset_name': ('select_heat_load', 'Sonderburg'),
        'heat_load_year': ('select_hl_year', 2017),
        'hl_dates': (
            'date_picker_heat_load',
            (dt.date(2017, 3, 1), dt.date(2017, 3, 10))
        ),
        'scale_hl': ('toggle_scale_hl', True),
        'scale_factor_hl': ('num_input_scale_factor_hl', 2.0),
    }


def test_widget_settings_cannot_replace_page_state():
    """Damaged or edited settings do not replace the state of the pages."""
    settings = {'widgets': {
        'data': {'key': 'select_data', 'value': 1},
        'scale_hl': {'key': 'param_units', 'value': True},
        'all_heat_load': {'key': 'select_all', 'value': 'x'},
        'bad name': {'key': 'select_bad', 'value': 'x'},
        'scale_factor_hl': {'key': 'num_input', 'value': {'x': 1}},
        'scale_amp_hl': 'not a dict',
        'dataset_name': {'key': 'select_heat_load', 'value': 'Flensburg'},
    }}

    assert helpers.read_widget_settings(settings) == {
        'dataset_name': ('select_heat_load', 'Flensburg'),
    }
    assert helpers.read_widget_settings(['not', 'a', 'dict']) == {}


ELP_CHANGED = {
    'Netzbezug': {'EEG-Umlage': 0.0, 'Netzentgelte': 9.5},
    'Eigennutzung': {'EEG-Umlage': 0.0, 'Netzentgelte': 1.25},
}


def test_elp_components_zip_round_trip(energy_system):
    """Changed electricity price components are saved with their year."""
    session = {
        'edited_elp': {
            column: {name: np.float64(value) for name, value in values.items()}
            for column, values in ELP_CHANGED.items()
        },
        'el_price_comp_year': np.int32(2023),
    }
    archive = helpers.energy_system_to_zip(
        *energy_system, settings=helpers.collect_settings(session)
    )

    settings = helpers.settings_from_zip(io.BytesIO(archive))
    assert helpers.read_elp_components(settings) == {
        'year': 2023, 'components': ELP_CHANGED
    }


@pytest.mark.parametrize('elp', [
    'not a dict',
    {'year': 2023, 'components': {'Netzbezug': ELP_CHANGED['Netzbezug']}},
    {'year': 2023, 'components': {
        **ELP_CHANGED, 'Netzbezug': {'EEG-Umlage': float('nan')}
    }},
])
def test_unusable_elp_components_are_skipped(elp):
    """Damaged or edited components are not used."""
    assert helpers.read_elp_components({'elp': elp}) is None


# %% Pages

def _package_dir_snapshot():
    """Return all paths in the package directory except bytecode caches."""
    return {
        path.relative_to(PKG_DIR) for path in PKG_DIR.rglob('*')
        if '__pycache__' not in path.parts
    }


@contextlib.contextmanager
def _read_only_package_dir():
    """Remove the write permission of all folders of the package.

    Only POSIX systems refuse to create files in such a folder. On Windows,
    the comparison of the package directory before and after remains.
    """
    if os.name != 'posix':
        yield
        return

    folders = [PKG_DIR, *(p for p in PKG_DIR.rglob('*') if p.is_dir())]
    modes = {folder: folder.stat().st_mode for folder in folders}
    try:
        for folder, mode in modes.items():
            folder.chmod(mode & ~0o222)
        yield
    finally:
        for folder, mode in modes.items():
            folder.chmod(mode)


@contextlib.contextmanager
def _installed_app():
    """Prepare running the pages of the installed package with AppTest.

    Yields a dict, which collects the data offered for download by file name.
    """
    downloads = {}
    download_button = st.download_button

    def recording_download_button(*args, **kwargs):
        data = kwargs['data']
        if hasattr(data, 'read'):
            content = data.read()
            data.seek(0)
            data = content
        downloads[kwargs['file_name']] = data
        return download_button(*args, **kwargs)

    with pytest.MonkeyPatch.context() as mp, _read_only_package_dir():
        # streamlit run puts the folder of the main script on the import path
        mp.syspath_prepend(str(PKG_DIR))
        mp.setattr(st, 'download_button', recording_download_button)
        yield downloads


def _open_energy_system_page(units=None):
    """Open the energy system page and select the given units."""
    at = AppTest.from_file(str(PKG_DIR / 'Home.py'), default_timeout=120)
    at.run()
    at.switch_page('pages/00_Energiesystem.py').run()
    if units is not None:
        at.multiselect(key='units_multiselect').set_value(units).run()
    return at


def _configure_energy_system():
    """Open the energy system page and select all units."""
    at = _open_energy_system_page()
    units = at.multiselect(key='units_multiselect')
    units.set_value(list(units.options)).run()
    return at


def _click(at, label):
    [button for button in at.button if label in button.label][0].click().run()


def _session_energy_system(at):
    """Return a copy of the energy system in the session state."""
    return copy.deepcopy((
        at.session_state['data'],
        at.session_state['param_opt'],
        at.session_state['param_units'],
    ))


@pytest.fixture(scope='module')
def user_session():
    """Save the energy system, optimize and export the results.

    The steps run once for all tests of this module, because the optimization
    is the expensive part.
    """
    snapshot = _package_dir_snapshot()
    exceptions = {}
    with _installed_app() as downloads:
        at = _configure_energy_system()
        exceptions['configure'] = list(at.exception)

        data = at.session_state['data'].iloc[:48].copy()
        param_opt = dict(at.session_state['param_opt'])
        param_opt.update({'Solver': 'HiGHS', 'TimeLimit': 30, 'MIPGap': 0.05})
        at.switch_page('pages/01_Optimierung.py')
        at.session_state['data'] = data
        at.session_state['param_opt'] = param_opt
        at.run()
        exceptions['open optimization'] = list(at.exception)

        _click(at, 'Energiesystem speichern')
        exceptions['save energy system'] = list(at.exception)
        energy_system = _session_energy_system(at)

        _click(at, 'Optimierung starten')
        exceptions['optimize'] = list(at.exception)
        at.switch_page('pages/02_Simulationsergebnisse.py').run()
        exceptions['open results'] = list(at.exception)
        _click(at, 'Daten exportieren')
        exceptions['export results'] = list(at.exception)

    return {
        'snapshot': (snapshot, _package_dir_snapshot()),
        'exceptions': exceptions,
        'downloads': downloads,
        'energy_system': energy_system,
    }


def test_pages_run_without_errors(user_session):
    """All steps run, even if the package directory is read-only."""
    assert all(not e for e in user_session['exceptions'].values()), (
        user_session['exceptions']
    )


def test_pages_leave_package_directory_unchanged(user_session):
    """Saving and exporting writes nothing into the package directory."""
    before, after = user_session['snapshot']
    assert after == before


def test_energy_system_download(user_session):
    """The energy system download contains the data of the session.

    It also contains the widget settings, e.g. the selected heat load data.
    """
    archive = user_session['downloads']['Energiesystem']
    assert sorted(_zip_contents(archive)) == sorted(
        ES_FILES + [helpers.SETTINGS_FILE]
    )

    data, param_opt, param_units = user_session['energy_system']
    loaded = helpers.energy_system_from_zip(io.BytesIO(archive))
    pd.testing.assert_frame_equal(loaded[0], data, check_freq=False)
    assert loaded[1:] == (param_opt, param_units)
    settings = helpers.settings_from_zip(io.BytesIO(archive))
    widget_settings = helpers.read_widget_settings(settings)
    assert widget_settings['dataset_name'] == ('select_heat_load', 'Flensburg')
    assert helpers.read_elp_components(settings) == {
        'year': 2024, 'components': _bound_inputs()['2024']
    }


def test_results_download(user_session):
    """The results download contains the three result tables.

    The tables with umlauts start with a BOM, so that Excel detects UTF-8.
    """
    files = _zip_contents(user_session['downloads']['Ergebnisse'])
    assert sorted(files) == sorted(RESULT_FILES)
    assert not files['Ergebnisse_Zeitreihen.csv'].startswith(BOM)
    assert files['Ergebnisse_Kapazitäten.csv'].startswith(BOM)
    assert files['Ergebnisse_Allgemein.csv'].startswith(BOM)
    general = pd.read_csv(
        io.BytesIO(files['Ergebnisse_Allgemein.csv']), sep=';',
        encoding='utf-8-sig'
    )
    assert 'Wärmegestehungskosten' in general.columns


def _on_energy_system_page(at):
    """Whether the last run showed the energy system page."""
    return any(m.key == 'units_multiselect' for m in at.get('multiselect'))


def _upload(at, archive, name='Energiesystem.zip'):
    """Upload an energy system archive in the dialog of the home page.

    After loading it, the home page switches to the energy system page.
    AppTest only follows this switch for the current run, so the energy
    system page is selected for the following runs, as in the browser.
    """
    at.switch_page('Home.py').run()
    at.button(key='load_es_button').click().run()
    uploader = [u for u in at.get('file_uploader') if u.key == 'own_es'][0]
    if not hasattr(uploader, 'upload'):
        pytest.skip('AppTest of this Streamlit version cannot upload files')
    uploader.upload(name, archive, 'application/zip')
    at.run()
    if _on_energy_system_page(at):
        at.switch_page('pages/00_Energiesystem.py')


def _upload_energy_system():
    """Upload a saved energy system in a new session.

    The energy system page has not been opened in this session, so its
    widgets do not exist yet when the energy system is loaded.
    """
    snapshot = _package_dir_snapshot()
    with _installed_app():
        at = _configure_energy_system()
        energy_system = _session_energy_system(at)
        archive = helpers.energy_system_to_zip(*energy_system)

        at = AppTest.from_file(str(PKG_DIR / 'Home.py'), default_timeout=120)
        at.run()
        _upload(at, archive)
    return at, energy_system, (snapshot, _package_dir_snapshot())


def _assert_params_equal(actual, expected):
    """Compare parameters, numbers up to rounding errors.

    The page converts some values between shown and stored units, e.g. from
    percent to fractions.
    """
    assert actual.keys() == expected.keys()
    for key, value in expected.items():
        if isinstance(value, dict):
            _assert_params_equal(actual[key], value)
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            assert actual[key] == pytest.approx(value), key
        else:
            assert actual[key] == value, key


def test_energy_system_upload():
    """An uploaded energy system is read without using the package directory.

    The home page switches to the energy system page, which confirms the
    loading and works with it, e.g. without a KeyError for numbered units.
    """
    at, (data, param_opt, param_units), snapshot = _upload_energy_system()

    assert not at.exception
    assert _on_energy_system_page(at)
    assert any('Energiesystem.zip' in note.value for note in at.success)
    pd.testing.assert_frame_equal(
        at.session_state['data'], data, check_freq=False
    )
    assert at.session_state['param_opt'] == param_opt
    assert at.session_state['param_units'] == param_units
    before, after = snapshot
    assert after == before


def test_upload_of_other_file_is_reported():
    """A file that is no saved energy system leaves the session unchanged."""
    with _installed_app():
        at = _open_energy_system_page()
        _upload(at, b'not a zip archive', name='Notizen.zip')

    assert not at.exception
    assert not _on_energy_system_page(at)
    assert any('Notizen.zip' in error.value for error in at.error)
    assert 'es_uploaded' not in at.session_state


def _bound_inputs():
    """Electricity price components in ct/kWh of every year."""
    return json.loads(
        (PKG_DIR / 'input' / 'param_bound.json').read_text(encoding='utf-8')
    )


def _charge(components):
    """Sum of electricity price components in €/MWh, as param_opt holds it."""
    return round(sum(val * 10 for val in components.values()), 2)


def test_energy_system_upload_replaces_values_of_session():
    """The page shows and keeps the values of an uploaded energy system.

    Before the upload, all units are selected, so the widgets of all tabs
    already hold values of their own.
    """
    bound_inputs = _bound_inputs()

    with _installed_app():
        at = _configure_energy_system()
        data, param_opt, param_units = _session_energy_system(at)
        param_opt.update({
            'heat_price': 91.5, 'calc_network': 'total',
            'net_inv_total': 2.5e6, 'net_op_cost_fix_total': 8.0e4,
            'net_op_cost_var_total': 4.0e4, 'ef_gas': 0.25,
            'capital_interest': 0.08, 'lifetime': 30, 'energy_tax': 6.0,
            'vNNE': 9.0, 'MIPGap': 0.05, 'TimeLimit': 1200,
            'elec_consumer_charges_grid': _charge(
                bound_inputs['2014']['Netzbezug']
            ),
            'elec_consumer_charges_self': _charge(
                bound_inputs['2014']['Eigennutzung']
            ),
        })
        param_units = {
            'gb1': param_units['gb1'],
            'gb2': {**param_units['gb1'], 'inv_spez': 123456.0},
            'hp1': {**param_units['hp1'], 'invest_mode': True},
            'tes1': param_units['tes1'],
        }
        _upload(at, helpers.energy_system_to_zip(data, param_opt, param_units))
        # The values stay when the page runs again
        at.run()

    assert not at.exception
    assert at.multiselect(key='units_multiselect').value == [
        'Wärmepumpe', 'Gaskessel', 'Wärmespeicher'
    ]
    assert at.number_input(key='nr_unitsGaskessel').value == 2
    # The page only uses the time series the units need
    pd.testing.assert_frame_equal(
        at.session_state['data'], data.drop(columns='solar_heat_flow'),
        check_freq=False
    )
    _assert_params_equal(at.session_state['param_opt'], param_opt)
    _assert_params_equal(at.session_state['param_units'], param_units)


def test_energy_system_of_older_versions_is_kept_and_editable():
    """Time series of archives without widget settings stay editable.

    They are used as own data. Streamlit empties the file uploader when the
    user switches pages, but the loaded time series stay in use until the
    user selects other data. Of changed electricity price components, these
    archives only contain the sums. No year has them, so the page names them
    instead of replacing them without notice.
    """
    with _installed_app():
        at = _configure_energy_system()
        data, param_opt, param_units = _session_energy_system(at)
        data = data.iloc[:48]
        param_opt['elec_consumer_charges_grid'] = 123.4
        param_opt['elec_consumer_charges_self'] = 6.7
        _upload(at, helpers.energy_system_to_zip(data, param_opt, param_units))
        at.switch_page('pages/01_Optimierung.py').run()
        at.switch_page('pages/00_Energiesystem.py').run()

        assert not at.exception
        assert at.selectbox(key='select_heat_load').value == 'Eigene Daten'
        pd.testing.assert_frame_equal(
            at.session_state['data'], data, check_freq=False
        )
        assert any('Energiesystem.zip' in info.value for info in at.info)
        warnings = ' '.join(warning.value for warning in at.warning)
        assert 'Netzbezug 12,34 ct/kWh' in warnings
        assert 'Eigennutzung 0,67 ct/kWh' in warnings

        at.selectbox(key='select_heat_load').set_value('Flensburg').run()

        assert not at.exception
        assert len(at.session_state['data']) > len(data)


def test_energy_system_with_settings_is_restored_and_editable():
    """A saved energy system loads with its settings and stays editable.

    The time series are built again from the restored settings, so they can
    be changed like those of a configured energy system.
    """
    dates = (dt.date(2017, 3, 1), dt.date(2017, 3, 10))
    with _installed_app() as downloads:
        at = _open_energy_system_page(['Gaskessel'])
        at.selectbox(key='select_heat_load').set_value('Sonderburg').run()
        at.selectbox(key='select_hl_year').set_value(2017).run()
        at.toggle(key='prec_dates_heat_load').set_value(True).run()
        at.date_input(key='date_picker_heat_load').set_value(dates).run()
        at.toggle(key='toggle_scale_hl').set_value(True).run()
        at.selectbox(key='select_scale_method_hl').set_value('Faktor').run()
        at.number_input(key='num_input_scale_factor_hl').set_value(2.0).run()
        at.selectbox(key='select_gas_supply').set_value('Konstant').run()
        at.number_input(key='num_input_constant_gas_value').set_value(
            50.0
        ).run()
        at.selectbox(key='select_co2_supply').set_value('Konstant').run()
        at.number_input(key='num_input_constant_co2_value').set_value(
            40.0
        ).run()
        saved = at.session_state['data'].copy()
        at.switch_page('pages/01_Optimierung.py').run()
        _click(at, 'Energiesystem speichern')

        at = _open_energy_system_page()
        _upload(at, downloads['Energiesystem'])

        assert not at.exception
        assert at.selectbox(key='select_heat_load').value == 'Sonderburg'
        assert at.selectbox(key='select_hl_year').value == 2017
        assert at.date_input(key='date_picker_heat_load').value == dates
        assert at.number_input(key='num_input_scale_factor_hl').value == 2.0
        assert at.selectbox(key='select_gas_supply').value == 'Konstant'
        pd.testing.assert_frame_equal(
            at.session_state['data'], saved, check_freq=False
        )

        at.number_input(key='num_input_scale_factor_hl').set_value(3.0).run()

        assert not at.exception
        assert list(at.session_state['data']['heat_demand']) == (
            pytest.approx(list(saved['heat_demand'] * 1.5))
        )


def test_changed_elp_components_are_restored_and_editable():
    """Changed electricity price components load for their year.

    The table cannot be set via the session state, so the loaded components
    become its data. Other years show their own components.
    """
    bound_inputs = _bound_inputs()
    changed = copy.deepcopy(bound_inputs['2023'])
    component = next(iter(changed['Netzbezug']))
    changed['Netzbezug'][component] += 1.0
    settings = {
        'widgets': {
            'use_elp': {'key': 'use_elp_toggle', 'value': True},
            'el_price_comp_year': {
                'key': 'select_el_prices_comp_year', 'value': 2023
            },
        },
        'elp': {'year': 2023, 'components': changed},
    }
    with _installed_app():
        at = _open_energy_system_page(['Wärmepumpe'])
        data, param_opt, param_units = _session_energy_system(at)
        param_opt['elec_consumer_charges_grid'] = _charge(changed['Netzbezug'])
        param_opt['elec_consumer_charges_self'] = _charge(
            changed['Eigennutzung']
        )
        _upload(at, helpers.energy_system_to_zip(
            data, param_opt, param_units, settings=settings
        ))

        assert not at.exception
        assert at.selectbox(key='select_el_prices_comp_year').value == 2023
        _assert_params_equal(at.session_state['edited_elp'], changed)
        assert at.session_state['param_opt']['elec_consumer_charges_grid'] == (
            pytest.approx(_charge(changed['Netzbezug']))
        )

        at.selectbox(key='select_el_prices_comp_year').set_value(2024).run()

        assert not at.exception
        _assert_params_equal(
            at.session_state['edited_elp'], bound_inputs['2024']
        )


# %% Capacity check

def _shows_capacity_error(at):
    """Whether the page reports that the units cannot cover the demand."""
    return any('genügen nicht' in error.value for error in at.error)


def test_capacity_check_uses_uploaded_time_series():
    """The capacity check uses the heat demand of an uploaded system."""
    with _installed_app():
        at = _configure_energy_system()
        assert not _shows_capacity_error(at)
        data, param_opt, param_units = _session_energy_system(at)
        data['heat_demand'] = 1e5
        # Without solar thermal, only the source of the heat demand matters
        param_units.pop('sol1')
        _upload(at, helpers.energy_system_to_zip(data, param_opt, param_units))

        assert not at.exception
        assert _shows_capacity_error(at)


def test_capacity_check_with_solar_thermal():
    """The capacity check works if solar thermal units are selected."""
    with _installed_app():
        at = AppTest.from_file(str(PKG_DIR / 'Home.py'), default_timeout=120)
        at.run()
        at.switch_page('pages/00_Energiesystem.py').run()
        at.multiselect(key='units_multiselect').set_value(
            ['Solarthermie', 'Gaskessel']
        ).run()
        assert not _shows_capacity_error(at)

        at.number_input(key='input_gb1_cap_N').set_value(1.0).run()

        assert not at.exception
        assert _shows_capacity_error(at)
