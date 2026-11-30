import base64
import datetime as dt
import io
import json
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


def energy_system_to_zip(data, param_opt, param_units, settings=None):
    """Return the energy system as zip archive (bytes) for the download.

    ``settings`` are the widget settings from collect_widget_settings. With
    them, a loaded energy system can be edited like a configured one.
    """
    files = {
        'data_input.csv': data.to_csv(sep=';'),
        'param_opt.json': json.dumps(param_opt, indent=4, sort_keys=True),
        'param_units.json': json.dumps(param_units, indent=4, sort_keys=True),
    }
    if settings is not None:
        files[SETTINGS_FILE] = json.dumps(
            {'version': SETTINGS_VERSION, 'widgets': settings},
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


def widget_settings_from_zip(file):
    """Read the widget settings from an energy system archive.

    Returns None for archives of versions that did not save them.
    """
    with zipfile.ZipFile(file) as archive:
        if SETTINGS_FILE not in archive.namelist():
            return None
        settings = json.loads(archive.read(SETTINGS_FILE).decode('utf-8'))
    return read_widget_settings(settings)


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
