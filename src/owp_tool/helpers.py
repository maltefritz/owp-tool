import base64
import datetime as dt
import io
import json
import math
import os
import re
import zipfile
from importlib import metadata

import pandas as pd
import streamlit as st


def read_license():
    """Return the license text of the dashboard.

    An installed package (regular or editable) ships its license file in its
    metadata. Without an installation, the license file of the source checkout
    is used. Returns None if no license file is available.
    """
    try:
        dist = metadata.distribution('owp-tool')
    except metadata.PackageNotFoundError:
        pass
    else:
        for name in dist.metadata.get_all('License-File') or ['LICENSE']:
            text = dist.read_text(f'licenses/{name}') or dist.read_text(name)
            if text:
                return text

    licpath = os.path.join(os.path.dirname(__file__), '..', '..', 'LICENSE')
    if os.path.isfile(licpath):
        with open(licpath, 'r', encoding='utf-8') as file:
            return file.read()
    return None


def zip_files(files):
    """Return a zip archive of the given files as bytes.

    The archive is built in memory, so nothing is written to the package
    directory, which can be read-only in an installation. ``files`` maps the
    file names in the archive to their content (str or bytes).
    """
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return buffer.getvalue()


SETTINGS_FILE = 'settings.json'
SETTINGS_VERSION = 1
DATE_TAG = '__date__'

# Session state keys holding the state of the pages instead of a widget
# setting. Settings read from an archive must not replace them.
SETTINGS_RESERVED_KEYS = {
    'data', 'data_uploaded', 'param_opt', 'param_opt_uploaded',
    'param_units', 'param_units_all', 'units', 'units_multiselect',
    'nr_units', 'es_uploaded', 'own_es', 'widget_settings', 'unit_inputs',
    'bound_inputs', 'tt', 'eco_data', 'edited_elp', 'el_elements',
}
SETTINGS_KEY_PATTERN = re.compile(r'^[A-Za-z][A-Za-z0-9_]*$')


def _encode_setting(value):
    """Convert a widget value to JSON types, dates as tagged ISO strings."""
    if isinstance(value, dt.datetime):
        return {DATE_TAG: value.date().isoformat()}
    if isinstance(value, dt.date):
        return {DATE_TAG: value.isoformat()}
    if isinstance(value, (list, tuple)):
        return [_encode_setting(item) for item in value]
    item = getattr(value, 'item', None)
    if callable(item):  # numpy scalar, e.g. a year of a pandas index
        return value.item()
    return value


def _decode_setting(value):
    """Inverse of _encode_setting. Raises ValueError for unknown types.

    A list of dates becomes a tuple, as the date range widgets expect.
    """
    if isinstance(value, dict):
        if set(value) == {DATE_TAG}:
            return dt.date.fromisoformat(value[DATE_TAG])
        raise ValueError(f'Unknown setting value: {value!r}')
    if isinstance(value, list):
        items = [_decode_setting(item) for item in value]
        if not all(isinstance(item, dt.date) for item in items):
            raise ValueError(f'Unknown setting value: {value!r}')
        return tuple(items)
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    raise ValueError(f'Unknown setting value: {value!r}')


def collect_widget_settings(session_state):
    """Return the widget settings of the session for an archive.

    Covers the widgets registered by init_ss_widget on the energy system
    page, e.g. the selection of the time series. Maps the session state
    variable of each widget to its widget key and its current value.
    """
    settings = {}
    widgets = session_state.get('widget_settings', {})
    for variable, widget_key in widgets.items():
        if variable in session_state:
            settings[variable] = {
                'key': widget_key,
                'value': _encode_setting(session_state[variable]),
            }
    return settings


def collect_settings(session_state):
    """Return the settings of the session for an archive.

    Besides the widget settings, they contain the electricity price
    components with the user's changes and their year. The table of the
    components cannot be set via the session state, so the loaded values
    become its data instead.
    """
    settings = {'widgets': collect_widget_settings(session_state)}
    components = session_state.get('edited_elp')
    year = session_state.get('el_price_comp_year')
    if components is not None and year is not None:
        settings['elp'] = {
            'year': _encode_setting(year),
            'components': {
                column: {
                    name: _encode_setting(value)
                    for name, value in values.items()
                }
                for column, values in components.items()
            },
        }
    return settings


def read_widget_settings(settings):
    """Return the usable widget settings read from an archive.

    Maps each session state variable to its widget key and value. Entries
    that do not name a widget setting or hold an unknown value are skipped,
    so a damaged or edited file cannot replace the state of the pages.
    """
    usable = {}
    widgets = settings.get('widgets') if isinstance(settings, dict) else None
    if not isinstance(widgets, dict):
        return usable
    for variable, entry in widgets.items():
        if not isinstance(entry, dict):
            continue
        widget_key = entry.get('key')
        names = (variable, widget_key)
        if not all(
            isinstance(name, str) and SETTINGS_KEY_PATTERN.match(name)
            and name not in SETTINGS_RESERVED_KEYS
            and not name.startswith(('all_', 'own_data'))
            for name in names
        ):
            continue
        try:
            value = _decode_setting(entry.get('value'))
        except ValueError:
            continue
        usable[variable] = (widget_key, value)
    return usable


def _is_number(value):
    """True for finite int and float values, but not for booleans."""
    return (
        isinstance(value, (int, float)) and not isinstance(value, bool)
        and math.isfinite(value)
    )


def read_elp_components(settings):
    """Return the electricity price components read from an archive.

    Returns a dict with the year and the components by column and name in
    ct/kWh, or None if the archive contains no or unusable components.
    """
    elp = settings.get('elp') if isinstance(settings, dict) else None
    if not isinstance(elp, dict):
        return None
    year = elp.get('year')
    components = elp.get('components')
    if (isinstance(year, bool) or not isinstance(year, int)
            or not isinstance(components, dict)
            or not {'Netzbezug', 'Eigennutzung'} <= set(components)):
        return None
    for values in components.values():
        if not isinstance(values, dict) or not all(
            isinstance(name, str) and _is_number(value)
            for name, value in values.items()
        ):
            return None
    return {'year': year, 'components': components}


def energy_system_to_zip(data, param_opt, param_units, settings=None):
    """Return the energy system as zip archive (bytes) for the download.

    ``settings`` are the settings from collect_settings. With them, a loaded
    energy system can be edited like a configured one.
    """
    files = {
        'data_input.csv': data.to_csv(sep=';'),
        'param_opt.json': json.dumps(param_opt, indent=4, sort_keys=True),
        'param_units.json': json.dumps(param_units, indent=4, sort_keys=True),
    }
    if settings is not None:
        files[SETTINGS_FILE] = json.dumps(
            {'version': SETTINGS_VERSION, **settings},
            indent=4, sort_keys=True
        )
    return zip_files(files)


def energy_system_from_zip(file):
    """Read an energy system from a zip archive saved by the dashboard.

    Returns the input data, the optimization and the unit parameters.
    """
    with zipfile.ZipFile(file) as archive:
        with archive.open('data_input.csv') as csvfile:
            data = pd.read_csv(csvfile, sep=';', index_col=0, parse_dates=True)
        param_opt = json.loads(archive.read('param_opt.json').decode('utf-8'))
        param_units = json.loads(
            archive.read('param_units.json').decode('utf-8')
        )
    return data, param_opt, param_units


def settings_from_zip(file):
    """Read the settings from an energy system archive.

    Returns None for archives of versions that did not save them. Use
    read_widget_settings and read_elp_components to get the usable parts.
    """
    with zipfile.ZipFile(file) as archive:
        if SETTINGS_FILE not in archive.namelist():
            return None
        return json.loads(archive.read(SETTINGS_FILE).decode('utf-8'))


# %% MARK: Loading a saved energy system
shortnames = {
    'Wärmepumpe': 'hp',
    'Gas- und Dampfkraftwerk': 'ccet',
    'Blockheizkraftwerk': 'ice',
    'Solarthermie': 'sol',
    'Gaskessel': 'gb',
    'Elektrodenheizkessel': 'eb',
    'Externe Wärmequelle': 'exhs',
    'Wärmespeicher': 'tes'
}
longnames = {
    'hp': 'Wärmepumpe',
    'ccet': 'Gas- und Dampfkraftwerk',
    'ice': 'Blockheizkraftwerk',
    'sol': 'Solarthermie',
    'gb': 'Gaskessel',
    'eb': 'Elektrodenheizkessel',
    'exhs': 'Externe Wärmequelle',
    'tes': 'Wärmespeicher'
}

solvers = ['Gurobi', 'SCIP', 'HiGHS']

# Widgets showing a value of param_opt: widget key, session state variable
# and factor between the shown and the stored value
param_opt_widgets = {
    'heat_price': ('heat_revenue', 'select_heat_price', 1),
    'net_dist': ('num_input_net_distance', 'net_distance', 1),
    'net_inv_spez': ('num_input_net_inv_spez', 'net_inv_spez', 1),
    'net_op_cost_fix': ('num_input_net_op_cost_fix', 'net_op_cost_fix', 1),
    'net_op_cost_var': ('num_input_net_op_cost_var', 'net_op_cost_var', 1),
    'net_inv_total': ('num_input_net_inv_total', 'net_inv_total', 1),
    'net_op_cost_fix_total': (
        'num_input_net_op_cost_fix_total', 'net_op_cost_fix_total', 1
    ),
    'net_op_cost_var_total': (
        'num_input_net_op_cost_var_total', 'net_op_cost_var_total', 1
    ),
    'ef_gas': ('num_input_ef_gas', 'ef_gas', 1),
    'capital_interest': (
        'num_input_capital_interest', 'capital_interest', 100
    ),
    'lifetime': ('num_input_lifetime', 'lifetime', 1),
    'energy_tax': ('num_input_energy_tax', 'energy_tax', 1),
    'vNNE': ('num_input_vNNE', 'vNNE', 1),
    'MIPGap': ('num_input_MIPGap', 'MIPGap', 100),
}

# Widget key and session state variable of the dataset selection of each time
# series, by the column of the time series in the data
own_data_selections = {
    'heat_demand': ('select_heat_load', 'dataset_name'),
    'solar_heat_flow': ('select_solarthermal', 'select_sol'),
    'el_spot_price': ('select_electricity', 'select_el'),
    'ef_om': ('select_ef_electricity', 'select_ef_el'),
    'gas_price': ('select_gas_supply', 'select_gas'),
    'co2_price': ('select_co2_supply', 'select_co2'),
}


def elp_charge(components):
    """Sum electricity price components in ct/kWh to a charge in €/MWh."""
    return round(sum(val * 10 for val in components.values()), 2)


def read_input_json(name):
    """Read a JSON file of the input folder, e.g. 'tooltips.json'."""
    path = os.path.join(os.path.dirname(__file__), 'input', name)
    with open(path, 'r', encoding='utf-8') as file:
        return json.load(file)


def _set_widget(widget_key, ss_variable, value):
    """Set the value of a widget initialized with init_ss_widget.

    The variable keeps the value while the widget is not shown, e.g. as long
    as the energy system page has not been opened.
    """
    st.session_state[widget_key] = value
    st.session_state[ss_variable] = value


def _unit_category(unit):
    """Return the type of a numbered unit, e.g. 'hp' for 'hp1'.

    Raises ValueError for keys that are no numbered unit of a known type.
    """
    unit_cat = unit.rstrip('0123456789')
    if unit_cat not in longnames or unit_cat == unit:
        raise ValueError(f'Unknown unit: {unit!r}')
    return unit_cat


def load_energy_system():
    """Load the energy system uploaded on the home page into the session.

    Callback of the file uploader. The energy system page rebuilds the time
    series and param_opt from its widgets on every run. Therefore, the
    uploaded values and widget settings are written into the session state
    of the widgets once. The energy system can then be edited like a
    configured one. Afterwards, the home page switches to the energy system
    page.
    """
    ss = st.session_state
    file = ss.get('own_es')
    if file is None:
        return

    try:
        data, param_opt, param_units = energy_system_from_zip(file)
        settings = settings_from_zip(file)
        unit_cats = {unit: _unit_category(unit) for unit in param_units}
    except (zipfile.BadZipFile, KeyError, ValueError, AttributeError):
        ss.es_load_error = (
            f'Die Datei **{file.name}** lässt sich nicht als Energiesystem '
            'laden. Bitte eine Datei wählen, die auf der Seite Optimierung '
            'über „Energiesystem speichern“ erstellt wurde.'
        )
        return

    ss.es_uploaded = file.name
    ss.data_uploaded = data
    ss.param_opt_uploaded = param_opt
    ss.pop('elp_loaded', None)
    ss.pop('elp_loaded_charges', None)

    # Keys are numbered units (e.g. "hp1", "hp2"), longnames knows types
    nr_units = {}
    for unit, unit_cat in unit_cats.items():
        name = longnames[unit_cat]
        nr_units[name] = max(nr_units.get(name, 0), int(unit[len(unit_cat):]))
    ss.units = [name for name in shortnames if name in nr_units]
    ss.units_multiselect = ss.units
    ss.nr_units = nr_units

    # Widgets with a default value are created anew with the uploaded values
    prefixes = tuple(
        f'{kind}_{unit}_'
        for unit in {*ss.get('param_units', {}), *param_units}
        for kind in ('input', 'toggle')
    )
    nr_unit_keys = {f'nr_units{name}' for name in shortnames}
    for key in list(ss.keys()):
        if key.startswith(prefixes) or key in nr_unit_keys:
            del ss[key]
    ss.param_units = param_units

    for param, (widget_key, ss_variable, factor) in param_opt_widgets.items():
        if param in param_opt:
            _set_widget(widget_key, ss_variable, param_opt[param] * factor)

    if 'calc_network' in param_opt:
        net_totals = [
            param_opt.get(param, 0) for param in (
                'net_inv_total', 'net_op_cost_fix_total',
                'net_op_cost_var_total'
            )
        ]
        if param_opt['calc_network'] == 'specific':
            calc_network = 'Spezifische Kosten'
        elif any(net_totals):
            calc_network = 'Gesamtkosten'
        else:
            calc_network = 'Keine Netzkosten'
        _set_widget('select_calc_network', 'calc_network', calc_network)

    if param_opt.get('Solver') in solvers:
        _set_widget('select_solver', 'solver', param_opt['Solver'])

    if 'TimeLimit' in param_opt:
        time_limit = param_opt['TimeLimit']
        _set_widget(
            'ToggleTimeLimit', 'is_time_limited', time_limit is not None
        )
        if time_limit is not None:
            _set_widget('num_input_TimeLimit', 'TimeLimit', time_limit / 60)

    # param_opt only holds the sums of the electricity price components, so
    # the year with the same sums is selected
    charges = (
        param_opt.get('elec_consumer_charges_grid'),
        param_opt.get('elec_consumer_charges_self')
    )
    el_price_years = ss.all_el_prices.index.year
    elp_year = None
    for year, components in read_input_json('param_bound.json').items():
        year_charges = (
            elp_charge(components['Netzbezug']),
            elp_charge(components['Eigennutzung'])
        )
        if int(year) in el_price_years and charges == year_charges:
            elp_year = int(year)
            break
    if charges == (0, 0):
        _set_widget('use_elp_toggle', 'use_elp', False)
    elif elp_year is not None:
        _set_widget('use_elp_toggle', 'use_elp', True)
        _set_widget(
            'select_el_prices_comp_year', 'el_price_comp_year', elp_year
        )
    # Changes made in the table before do not belong to the loaded system
    ss.pop('el_elements', None)

    if settings is None:
        # Older versions saved no widget settings, so their time series are
        # used as own data
        for column, (widget_key, ss_variable) in own_data_selections.items():
            if column in data.columns:
                _set_widget(widget_key, ss_variable, 'Eigene Daten')
        # The energy system page names the sums of changed components
        if charges != (0, 0) and elp_year is None and None not in charges:
            ss.elp_loaded_charges = charges
    else:
        widget_settings = read_widget_settings(settings)
        for ss_variable, (widget_key, value) in widget_settings.items():
            _set_widget(widget_key, ss_variable, value)
        # A solver of a local installation may be missing here
        if ss.get('solver') not in solvers:
            ss.pop('select_solver', None)
            ss.pop('solver', None)
        # The table cannot be set via the session state, so the loaded
        # components become its data
        elp = read_elp_components(settings)
        if elp is not None:
            ss.elp_loaded = elp

    # The home page switches to the energy system page, which confirms
    ss.es_loaded_switch = True
    ss.es_loaded_notice = True


def img_to_base64(image_path):
    with open(image_path, 'rb') as f:
        return base64.b64encode(f.read()).decode()

def load_icon_base64s(icon_path):
    return {
        "mail64": img_to_base64(os.path.join(icon_path, 'mail_icon_bw.svg')),
        "orcid64": img_to_base64(os.path.join(icon_path, 'orcid_icon_bw.svg')),
        "github64": img_to_base64(os.path.join(icon_path, 'github_icon_bw.svg')),
        "linkedin64": img_to_base64(os.path.join(icon_path, 'linkedin_icon_bw.svg')),
    }

def show_footer_dialog(icon_base64s):
    @st.dialog("Kontaktdaten")
    def footer_context():
        st.markdown(f"""
        <div style='font-size: 1.0em;'>
            <!-- Personenblock Malte -->
            <div style='margin-bottom: 0.5em;'>
                <strong>Malte Fritz</strong>
                <img src="https://avatars.githubusercontent.com/u/35224977?v=4" width="32" style="margin: 0 10px;"><br>
            </div>
            <p style="margin-bottom: 0.3em;">malte.fritz@hs-flensburg.de</p>
            <a href="mailto:malte.fritz@hs-flensburg.de" style="text-decoration: none;">
                <img src="data:image/svg+xml;base64,{icon_base64s['mail64']}" width="32" style="margin: 10px 10px 10px 0;">
            </a>
            <a href="https://orcid.org/my-orcid?orcid=0009-0001-5843-0973" style="text-decoration: none;">
                <img src="data:image/svg+xml;base64,{icon_base64s['orcid64']}" width="29" style="margin: 0 10px;">
            </a>
            <a href="https://github.com/maltefritz" style="text-decoration: none;">
                <img src="data:image/svg+xml;base64,{icon_base64s['github64']}" width="30" style="margin: 0 10px;">
            </a>
            <a href="https://www.linkedin.com/in/malte-fritz-515259100" style="text-decoration: none;">
                <img src="data:image/svg+xml;base64,{icon_base64s['linkedin64']}" width="35" style="margin: 0 10px;">
            </a>
            <br><br><br>
            <!-- Personenblock Jonas -->
            <div style='margin-bottom: 0.5em;'>
                <strong>Jonas Freißmann</strong>
                <img src="https://avatars.githubusercontent.com/u/57762052?v=4" width="32" style="margin: 0 10px;"><br>
            </div>
            <p style="margin-bottom: 0.3em;">jonas.freissmann@hs-flensburg.de</p>
            <a href="mailto:jonas.freissmann@hs-flensburg.de" style="text-decoration: none;">
                <img src="data:image/svg+xml;base64,{icon_base64s['mail64']}" width="32" style="margin: 10px 10px 10px 0;">
            </a>
            <a href="https://orcid.org/0009-0007-6432-5479" style="text-decoration: none;">
                <img src="data:image/svg+xml;base64,{icon_base64s['orcid64']}" width="29" style="margin: 0 10px;">
            </a>
            <a href="https://github.com/jfreissmann" style="text-decoration: none;">
                <img src="data:image/svg+xml;base64,{icon_base64s['github64']}" width="30" style="margin: 0 10px;">
            </a>
            <a href="https://www.linkedin.com/in/jonas-frei%C3%9Fmann-8a6401368/" style="text-decoration: none;">
                <img src="data:image/svg+xml;base64,{icon_base64s['linkedin64']}" width="35" style="margin: 0 10px;">
            </a>
        </div>
        """, unsafe_allow_html=True)
    return footer_context

def footer(icon_base64s):
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.divider()

    pad_left, col_in, col_nl, col_bot, col_hs, col_help, pad_right = st.columns(7)

    def button_html(text, url, color):
        return f"""
        <div style="text-align: center;">
            <a href="{url}" target="_blank">
                <button style="
                    background-color: {color};
                    border: none;
                    color: white;
                    font-size: 16px;
                    padding: 10px 20px;
                    border-radius: 5px;
                    cursor: pointer;">{text}</button>
            </a>
        </div>
        """

    col_in.markdown(button_html("Inno!Nord", "https://inno-nord-projekt.de/", "#00395B"), unsafe_allow_html=True)
    col_nl.markdown(button_html("Newsletter", "https://seu2.cleverreach.com/f/370472-374367/", "#74ADC0"), unsafe_allow_html=True)
    col_hs.markdown(button_html("HS Flensburg", "https://hs-flensburg.de/", "#EC6707"), unsafe_allow_html=True)
    col_help.markdown(button_html("Dokumentation", "https://owp-tool.readthedocs.io/de/latest/index.html", "#B54036"), unsafe_allow_html=True)

    if col_bot.button(
        '© Malte Fritz & Jonas Freißmann :material/open_in_new:',
        type='tertiary', width='stretch', key='contact_button'
    ):
        show_footer_dialog(icon_base64s)()

def format_sep(value, dec=2):
    return f"{value:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
