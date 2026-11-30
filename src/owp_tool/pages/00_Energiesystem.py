import base64
import datetime as dt
import json
import os
from copy import deepcopy

import altair as alt
import pandas as pd
import pyomo.environ as pyo
import streamlit as st
from helpers import (
    energy_system_from_zip, footer, format_sep, load_icon_base64s,
    read_elp_components, read_widget_settings, settings_from_zip
)
from pyomo.opt import check_available_solvers
from streamlit import session_state as ss

st.set_page_config(
    layout='wide',
    page_icon=os.path.join(os.path.dirname(__file__), '..', 'img',  'page_icon_ZNES.png')
    )

# %% MARK: Read Input Data
@st.cache_data
def read_input_data():
    '''Read in input data all at once.'''
    inputpath = os.path.abspath(os.path.join(
        os.path.dirname(__file__), '..', 'input'
        ))
    all_heat_load = pd.read_csv(
        os.path.join(inputpath, 'heat_load.csv'),
        sep=';', index_col=0, parse_dates=True
        )
    eco_data = pd.read_csv(
        os.path.join(inputpath, 'eco_data.csv'),
        sep=';', index_col=0, parse_dates=True
        )

    return all_heat_load, eco_data


def init_ss_widget(widget_key, ss_variable, default_value):
    """
    Make widget stateful.

    Parameters
    ----------

    widget_key : str
        Key string set within the constructor of the widget.

    ss_variable : str
        Variable name the widget saves its value in the session state and
        therefore between pages.

    default_value : any
        The default value of the widget. Do not set a default value in the
        widget.
    """
    # Saved with the energy system, so that it can be edited after loading
    ss.setdefault('widget_settings', {})[ss_variable] = widget_key
    if widget_key not in ss:
        if ss_variable not in ss:
            ss[ss_variable] = default_value
        ss[widget_key] = ss[ss_variable]


def reset_ss_vars(*args):
    """
    Pop one or more variables from session state.

    Parameters
    ----------

    args : tuple(str)
        Tuple of strings passed to args parameter of widget
    """
    for arg in args:
        if arg in ss:
            ss.pop(arg)


# %% MARK: Parameters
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


def set_widget(widget_key, ss_variable, value):
    """Set the value of a widget initialized with init_ss_widget."""
    ss[widget_key] = value
    ss[ss_variable] = value


def loaded_series(column, container):
    """Return a time series of the loaded energy system as own data.

    The files of time series set to 'Eigene Daten' are not part of a saved
    energy system, only their values. Without an attached file, these values
    are used. Returns None if no loaded energy system contains the series.
    """
    data = ss.get('data_uploaded')
    if data is None or column not in data.columns:
        return None
    container.info(
        'Verwendet werden die Daten des geladenen Energiesystems '
        f'**{ss.es_uploaded}**. Lade eine Datei hoch, um sie zu ersetzen.'
    )
    return data[[column]].rename_axis('Date').copy()


def load_energy_system():
    """Load an uploaded energy system into the widgets of this page.

    The page rebuilds the time series and param_opt from its widgets on every
    run. Therefore, the uploaded values and widget settings are written into
    the session state of the widgets once, when the file is uploaded. The
    energy system can then be edited like a configured one, also after the
    file is removed.
    """
    if ss.own_es is None:
        return

    data, param_opt, param_units = energy_system_from_zip(ss.own_es)
    ss.es_uploaded = ss.own_es.name
    ss.data_uploaded = data
    ss.param_opt_uploaded = param_opt
    ss.pop('elp_loaded', None)
    ss.pop('elp_loaded_charges', None)

    # Keys are numbered units (e.g. "hp1", "hp2"), longnames knows types
    nr_units = {}
    for unit in param_units:
        unit_cat = unit.rstrip('0123456789')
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
            set_widget(widget_key, ss_variable, param_opt[param] * factor)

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
        set_widget('select_calc_network', 'calc_network', calc_network)

    if param_opt.get('Solver') in solvers:
        set_widget('select_solver', 'solver', param_opt['Solver'])

    if 'TimeLimit' in param_opt:
        time_limit = param_opt['TimeLimit']
        set_widget(
            'ToggleTimeLimit', 'is_time_limited', time_limit is not None
        )
        if time_limit is not None:
            set_widget('num_input_TimeLimit', 'TimeLimit', time_limit / 60)

    # param_opt only holds the sums of the electricity price components, so
    # the year with the same sums is selected
    charges = (
        param_opt.get('elec_consumer_charges_grid'),
        param_opt.get('elec_consumer_charges_self')
    )
    elp_year = None
    for year, components in ss.bound_inputs.items():
        year_charges = (
            elp_charge(components['Netzbezug']),
            elp_charge(components['Eigennutzung'])
        )
        if (int(year) in ss.all_el_prices.index.year
                and charges == year_charges):
            elp_year = int(year)
            break
    if charges == (0, 0):
        set_widget('use_elp_toggle', 'use_elp', False)
    elif elp_year is not None:
        set_widget('use_elp_toggle', 'use_elp', True)
        set_widget(
            'select_el_prices_comp_year', 'el_price_comp_year', elp_year
        )
    # Changes made in the table before do not belong to the loaded system
    ss.pop('el_elements', None)

    settings = settings_from_zip(ss.own_es)
    if settings is None:
        # Older versions saved no widget settings, so their time series are
        # used as own data
        for column, (widget_key, ss_variable) in own_data_selections.items():
            if column in data.columns:
                set_widget(widget_key, ss_variable, 'Eigene Daten')
        # The page tells which sums of changed components were saved
        if charges != (0, 0) and elp_year is None and None not in charges:
            ss.elp_loaded_charges = charges
    else:
        widget_settings = read_widget_settings(settings)
        for ss_variable, (widget_key, value) in widget_settings.items():
            set_widget(widget_key, ss_variable, value)
        # A solver of a local installation may be missing here
        if ss.get('solver') not in solvers:
            ss.pop('select_solver', None)
            ss.pop('solver', None)
        # The table cannot be set via the session state, so the loaded
        # components become its data
        elp = read_elp_components(settings)
        if elp is not None:
            ss.elp_loaded = elp


if 'eco_data' not in ss:
    ss.all_heat_load, ss.eco_data = read_input_data()

    ss.all_el_prices = ss.eco_data['el_spot_price'].to_frame()
    ss.all_el_emissions = ss.eco_data['ef_om'].to_frame()
    ss.all_gas_prices = ss.eco_data['gas_price'].to_frame()
    ss.all_co2_prices = ss.eco_data['co2_price'].to_frame()
    ss.all_solar_heat_flow = ss.eco_data[[
        'solar_heat_flow_schleswig',
        'solar_heat_flow_chemnitz',
        'solar_heat_flow_stuttgart'
    ]]

unitpath = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', 'input', 'param_units.json')
    )
with open(unitpath, 'r', encoding='utf-8') as file:
    ss.param_units_all = json.load(file)

optpath = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', 'input', 'param_opt.json')
    )
with open(optpath, 'r', encoding='utf-8') as file:
    ss.param_opt = json.load(file)
# Values without a widget on the page come from an uploaded energy system
ss.param_opt.update(ss.get('param_opt_uploaded', {}))

unitinputpath = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', 'input', 'unit_inputs.json')
    )
with open(unitinputpath, 'r', encoding='utf-8') as file:
    ss.unit_inputs = json.load(file)

boundinputpath = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', 'input', 'param_bound.json')
    )
with open(boundinputpath, 'r', encoding='utf-8') as file:
    ss.bound_inputs = json.load(file)

tooltippath = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', 'input', 'tooltips.json')
    )
with open(tooltippath, 'r', encoding='utf-8') as file:
    ss.tt = json.load(file)

# %% MARK: Sidebar
with st.sidebar:
    st.subheader('Offene Wärmespeicherplanung')

    logo_inno = os.path.join(
        os.path.dirname(__file__), '..', 'img', 'Logo_InnoNord_OWP.png'
        )
    st.image(logo_inno, width='stretch')

    logo = os.path.join(
        os.path.dirname(__file__), '..', 'img', 'Logo_ZNES_mitUnisV2.svg'
        )
    st.image(logo, width='stretch')

    st.markdown('''---''')

    st.subheader('Assoziierte Projektpartner')
    logo_bo = os.path.join(
        os.path.dirname(__file__), '..', 'img', 'Logo_Boben_Op.svg'
        )
    st.image(logo_bo, width='stretch')

    logo_gp = os.path.join(
        os.path.dirname(__file__), '..', 'img', 'Logo_GP_Joule.svg'
        )
    st.image(logo_gp, width='stretch')

    logo_sw = os.path.join(
        os.path.dirname(__file__), '..', 'img',
        'Logo_Klimaschutzmanagement.svg'
        )
    st.image(logo_sw, width='stretch')

    logo_sw = os.path.join(
        os.path.dirname(__file__), '..', 'img',
        'Logo_Kreis_Schleswig-Flensburg.svg'
        )
    st.image(logo_sw, width='stretch')

    logo_sw = os.path.join(
        os.path.dirname(__file__), '..', 'img', 'Logo_SW_Flensburg.svg'
        )
    st.image(logo_sw, width='stretch')


tab_heat, tab_net, tab_system, tab_units, tab_supply, tab_misc = st.tabs(
    ['Wärme', 'Netz', 'System', 'Anlagen', 'Versorgung', 'Sonstiges']
)

# %% MARK: Heat Load
with tab_heat:
    st.markdown(
        (
            '<small>*In diesem Tab werden die Daten für die Wärmeversorgung '
            'definiert. Für die Städte Flensburg und Sønderborg stehen reale '
            'Erzeugungsdaten (Wärmelast und Verluste) zur Verfügung. '
            'Alternativ können eigene Zeitreihen in stündlicher Auflösung '
            'verwendet werden. Bei den vorhandenen Datensätzen kann ein '
            'exakter Zeitraum ausgewählt werden. Darüber hinaus können die '
            'Daten zur Anpassung an individuelle Anwendungsfälle skaliert '
            'werden.*</small>'
        ),
        unsafe_allow_html=True
    )

    st.header('Wärmeversorgungsdaten')

    col_sel, col_vis = st.columns([1, 2], gap='large')

    init_ss_widget(
        widget_key='select_heat_load',
        ss_variable='dataset_name',
        default_value='Flensburg'
    )

    ss.dataset_name = col_sel.selectbox(
        'Wähle die Wärmelastdaten aus, die im System zu verwenden sind',
        [*ss.all_heat_load.columns, 'Eigene Daten'],
        placeholder='Wärmelastendaten', help=ss.tt['select_heat_load'],
        key='select_heat_load'
    )

    heat_load = pd.DataFrame()
    heat_load_missing = False
    if ss.dataset_name == 'Eigene Daten':
        ss.heat_load_year = None
        user_file = col_sel.file_uploader(
            'Datensatz einlesen', type=['csv', 'xlsx'],
            help=ss.tt['own_data_heat_load'], key='own_data_heat_load'
            )
        if user_file is None:
            heat_load = loaded_series('heat_demand', col_sel)
            if heat_load is None:
                heat_load_missing = True
                col_sel.info(
                    'Bitte fügen Sie eine Datei ein.'
                    )
                heat_load = pd.DataFrame({
                        'Date': [pd.Timestamp('2025-01-01')],
                        'heat_demand': [0.0],
                    })
        else:
            filename = user_file.name.lower()
            if filename.endswith('csv'):
                heat_load = pd.read_csv(
                    user_file, sep=';', index_col=0, parse_dates=True
                )
            elif filename.endswith('xlsx'):
                heat_load = pd.read_excel(user_file, index_col=0)

    else:
        user_file = None
        heat_load_years = ss.all_heat_load.loc[
            ~ss.all_heat_load[ss.dataset_name].isna(), ss.dataset_name
            ].index.year.unique()
        # No year is set after own data, and datasets cover different years
        if ss.get('heat_load_year') not in heat_load_years:
            ss.pop('heat_load_year', None)
            ss.pop('select_hl_year', None)
        init_ss_widget(
            widget_key='select_hl_year',
            ss_variable='heat_load_year',
            default_value=heat_load_years[-1]
        )
        ss.heat_load_year = col_sel.selectbox(
            'Wähle das Jahr der Wärmelastdaten aus',
            heat_load_years,
            placeholder='Betrachtungsjahr',
            on_change=reset_ss_vars,
            args=('date_picker_heat_load', 'hl_dates'),
            key='select_hl_year'
        )
        yearmask = ss.all_heat_load.index.year == ss.heat_load_year
        heat_load = ss.all_heat_load.loc[
            yearmask, ss.dataset_name
            ].copy().to_frame()

        if ss.dataset_name != 'Eigene Daten':

            init_ss_widget(
                widget_key='prec_dates_heat_load',
                ss_variable='precise_dates_hl',
                default_value=False
            )
            ss.precise_dates_hl = col_sel.toggle(
                'Exakten Zeitraum wählen', key='prec_dates_heat_load'
            )
            if ss.precise_dates_hl:
                init_ss_widget(
                    widget_key='date_picker_heat_load',
                    ss_variable='hl_dates',
                    default_value=(
                        dt.date(int(ss.heat_load_year), 3, 28),
                        dt.date(int(ss.heat_load_year), 7, 2)
                    )
                )
                ss.hl_dates = col_sel.date_input(
                    'Zeitraum auswählen:',
                    min_value=dt.date(int(ss.heat_load_year), 1, 1),
                    max_value=dt.date(int(ss.heat_load_year), 12, 31),
                    format='DD.MM.YYYY',
                    help=ss.tt['date_picker_heat_load'],
                    key='date_picker_heat_load'
                    )
                ss.hl_dates = [
                    dt.datetime(
                        year=d.year, month=d.month, day=d.day
                    ) for d in ss.hl_dates
                ]
                heat_load = heat_load.loc[ss.hl_dates[0]:ss.hl_dates[1], :]

            init_ss_widget(
                widget_key='toggle_scale_hl',
                ss_variable='scale_hl',
                default_value=False
            )
            ss.scale_hl = col_sel.toggle(
                'Daten skalieren', key='toggle_scale_hl'
            )
            if ss.scale_hl:
                init_ss_widget(
                    widget_key='select_scale_method_hl',
                    ss_variable='scale_method_hl',
                    default_value='Haushalte'
                )
                ss.scale_method_hl = col_sel.selectbox(
                    'Methode',
                    ['Haushalte', 'Gesamtlast', 'Faktor', 'Erweitert'],
                    help=ss.tt['scale_method_hl'], key='select_scale_method_hl'
                    )
                if ss.scale_method_hl == 'Haushalte':
                    if ss.dataset_name == 'Flensburg':
                        base_households = 50000
                        tt_households = ss.tt['scale_households_hl_fl']
                    elif ss.dataset_name == 'Sonderburg':
                        base_households = 13000
                        tt_households = ss.tt['scale_households_hl_so']
                    init_ss_widget(
                        widget_key='num_input_scale_households_hl',
                        ss_variable='scale_households_hl',
                        default_value=base_households
                    )
                    ss.scale_households_hl = col_sel.number_input(
                        'Anzahl Haushalte',
                        min_value=1, step=100, help=tt_households,
                        key='num_input_scale_households_hl'
                        )
                    heat_load[ss.dataset_name] *= ss.scale_households_hl / base_households
                elif ss.scale_method_hl == 'Gesamtlast':
                    total_heat_load = (
                        heat_load[ss.dataset_name].sum()
                    )
                    init_ss_widget(
                        widget_key='num_input_scale_total_hl',
                        ss_variable='scaled_total_heat_load',
                        default_value=total_heat_load
                    )
                    ss.scaled_total_heat_load = col_sel.number_input(
                        'Gesamtwärmelast in MWh',
                        min_value=0.0,
                        help=ss.tt['scale_total_hl'],
                        key='num_input_scale_total_hl'
                    )
                    heat_load[ss.dataset_name] *= (
                        ss.scaled_total_heat_load / total_heat_load
                    )
                elif ss.scale_method_hl == 'Faktor':
                    init_ss_widget(
                        widget_key='num_input_scale_factor_hl',
                        ss_variable='scale_factor_hl',
                        default_value=1.0
                    )
                    ss.scale_factor_hl = col_sel.number_input(
                        'Skalierungsfaktor', step=0.1, min_value=0.0,
                        help=ss.tt['scale_factor_hl'],
                        key='num_input_scale_factor_hl'
                        )
                    heat_load[ss.dataset_name] *= ss.scale_factor_hl
                elif ss.scale_method_hl == 'Erweitert':
                    init_ss_widget(
                        widget_key='num_input_scale_amp_hl',
                        ss_variable='scale_amp_hl',
                        default_value=1.0
                    )
                    ss.scale_amp_hl = col_sel.number_input(
                        'Stauchungsfaktor', step=0.1, min_value=0.0,
                        help=ss.tt['scale_amp_hl'], key='num_input_scale_amp_hl'
                        )
                    init_ss_widget(
                        widget_key='num_input_scale_off_hl',
                        ss_variable='scale_off_hl',
                        default_value=1.0
                    )
                    ss.scale_off_hl = col_sel.number_input(
                        'Offset', step=0.1, help=ss.tt['scale_off_hl'],
                        key='num_input_scale_off_hl'
                        )
                    heat_load_median = heat_load[ss.dataset_name].median()
                    heat_load[ss.dataset_name] = (
                        (heat_load[ss.dataset_name] - heat_load_median)
                        * ss.scale_amp_hl + heat_load_median + ss.scale_off_hl
                        )
                    # negative_mask = heat_load[dataset_name] < 0
                    if (heat_load[ss.dataset_name] < 0).values.any():
                        st.error(
                            'Durch die Skalierung resultiert eine negative '
                            + 'Wärmelast. Bitte den Offset anpassen.'
                            )

    col_vis.subheader('Wärmelastdaten')

    if not heat_load_missing:
        heat_load.rename(
            columns={heat_load.columns[0]: 'heat_demand'}, inplace=True
            )
        heat_load.index.names = ['Date']
        heat_load.reset_index(inplace=True)

        col_vis.altair_chart(
            alt.Chart(heat_load).mark_line(color='#EC6707').encode(
                y=alt.Y('heat_demand', title='Stündliche Wärmelast in MWh'),
                x=alt.X('Date', title='Datum')
            ),
            width='stretch'
        )

    col_min, col_med, col_max, col_sum = col_vis.columns([1, 1, 1, 1])
    demand_min = format_sep(heat_load['heat_demand'].min(), dec=2)
    col_min.metric('Minimum in MWh', demand_min, border=True)
    demand_med = format_sep(heat_load['heat_demand'].mean(), dec=2)
    col_med.metric('Mittelwert in MWh', demand_med, border=True)
    demand_max = format_sep(heat_load['heat_demand'].max(), dec=2)
    col_max.metric('Maximum in MWh',demand_max,border=True)
    demand_sum = format_sep(heat_load['heat_demand'].sum(), dec=2)
    col_sum.metric('Gesamtlast in MWh', demand_sum, border=True)
    heat_load['heat_demand'].describe()

    col_sel.subheader('Wärmeerlöse')

    init_ss_widget(
        widget_key='heat_revenue',
        ss_variable='select_heat_price',
        default_value=ss.param_opt['heat_price']
    )
    ss.select_heat_price = col_sel.number_input(
        'Wärmeerlös in €/MWh',
        help=ss.tt['heat_revenue'], key='heat_revenue'
        )
    ss.param_opt['heat_price'] = ss.select_heat_price

# %% MARK: Network
with tab_net:
    st.markdown(
        (
            '<small>*In diesem Tab wird definiert, wie die Kosten des '
            'Wärmenetzes berücksichtigt werden. Es kann zwischen spezifischen '
            'Netzkosten, Gesamtnetzkosten oder keiner Berücksichtigung von '
            'Netzkosten gewählt werden. Bei spezifischen Netzkosten sind die '
            'Trassenlänge sowie die spezifischen Kosten anzugeben.*</small>'
        ),
        unsafe_allow_html=True
    )
    st.header('Wärmenetz')

    init_ss_widget(
        widget_key='select_calc_network',
        ss_variable='calc_network',
        default_value='Spezifische Kosten'
    )
    ss.calc_network = st.selectbox(
        'Wähle die Kalkulationsmethode aus, die zu berücksichtigen ist',
        ['Spezifische Kosten', 'Gesamtkosten', 'Keine Netzkosten'],
        placeholder='Kalkulationsmethode Wärmenetz',
        # help=ss.tt['calc_network'],
        key='select_calc_network'
    )

    if ss.calc_network == 'Spezifische Kosten':
        ss.param_opt['calc_network'] = 'specific'

        init_ss_widget(
            widget_key='num_input_net_distance',
            ss_variable='net_distance',
            default_value=ss.param_opt['net_dist']
        )
        ss.net_distance = st.number_input(
            'Trassenlänge in km',
            format='%0.3f',
            help=ss.tt['net_dist'],
            key='num_input_net_distance'
        )
        ss.param_opt['net_dist'] = ss.net_distance

        col_spec_mw, col_abs = st.columns([1, 1], gap='large')
        # Invest cost
        init_ss_widget(
            widget_key='num_input_net_inv_spez',
            ss_variable='net_inv_spez',
            default_value=ss.param_opt['net_inv_spez']
        )
        ss.net_inv_spez = col_spec_mw.number_input(
            'Spez. Investitionskosten in €/m',
            help=ss.tt['net_inv_spez_mw'],
            key=f'num_input_net_inv_spez'
        )
        ss.param_opt['net_inv_spez'] = ss.net_inv_spez

        net_inv_abs = (
            ss.param_opt['net_inv_spez'] * ss.param_opt['net_dist'] * 1000
        )
        net_inv_abs = format_sep(net_inv_abs, dec=0)
        col_abs.metric(
            'Gesamte Investitionskosten in €',
            value=net_inv_abs
        )

        # Fixed operation cost
        col_spec_mw, col_abs = st.columns([1, 1], gap='large')
        init_ss_widget(
            widget_key='num_input_net_op_cost_fix',
            ss_variable='net_op_cost_fix',
            default_value=ss.param_opt['net_op_cost_fix']
        )
        ss.net_op_cost_fix = col_spec_mw.number_input(
            'Spez. Fixkosten in €/m',
            help=ss.tt['net_op_cost_fix'],
            key=f'num_input_net_op_cost_fix'
        )
        ss.param_opt['net_op_cost_fix'] = ss.net_op_cost_fix

        net_fix_abs = (
            ss.param_opt['net_op_cost_fix'] * ss.param_opt['net_dist'] * 1000
        )
        net_fix_abs = format_sep(net_fix_abs, dec=0)
        col_abs.metric(
            'Gesamte Fixkosten in €/a', value=net_fix_abs
        )

        # Variable operation cost
        col_spec_mw, col_abs = st.columns([1, 1], gap='large')
        init_ss_widget(
            widget_key='num_input_net_op_cost_var',
            ss_variable='net_op_cost_var',
            default_value=ss.param_opt['net_op_cost_var']
        )
        ss.net_op_cost_var = col_spec_mw.number_input(
            'Spez. variable Kosten in €/MWh',
            help=ss.tt['net_op_cost_var'],
            key=f'num_input_net_op_cost_var'
        )
        ss.param_opt['net_op_cost_var'] = ss.net_op_cost_var

        net_var_abs = (
            ss.param_opt['net_op_cost_var'] * heat_load['heat_demand'].sum()
        )

        col_var_cost, col_demand_sum = col_abs.columns([1, 1], gap='large')
        net_var_abs = format_sep(net_var_abs, dec=0)
        col_var_cost.metric(
            'Gesamte variable Kosten in €/a', value=net_var_abs
        )
        col_demand_sum.metric(
            'Gesamtlast in MWh',
            value=demand_sum
        )

    elif ss.calc_network == 'Gesamtkosten':
        ss.param_opt['calc_network'] = 'total'
        init_ss_widget(
            widget_key='num_input_net_inv_total',
            ss_variable='net_inv_total',
            default_value=ss.param_opt['net_inv_total']
        )
        ss.net_inv_total = st.number_input(
            'Gesamte Investitionskosten in €',
            # help=ss.tt['invest_net_total'],
            key='num_input_net_inv_total'
        )
        ss.param_opt['net_inv_total'] = ss.net_inv_total

        init_ss_widget(
            widget_key='num_input_net_op_cost_fix_total',
            ss_variable='net_op_cost_fix_total',
            default_value=ss.param_opt['net_op_cost_fix_total']
        )
        ss.net_op_cost_fix_total = st.number_input(
            'Fixe jährliche Betriebskosten in €',
            # help=ss.tt['cost_net_fix_total'],
            key='num_input_net_op_cost_fix_total'
        )
        ss.param_opt['net_op_cost_fix_total'] = ss.net_op_cost_fix_total

        init_ss_widget(
            widget_key='num_input_net_op_cost_var_total',
            ss_variable='net_op_cost_var_total',
            default_value=ss.param_opt['net_op_cost_var_total']
        )
        ss.net_op_cost_var_total = st.number_input(
            'Variable jährliche Betriebskosten in €',
            # help=ss.tt['net_inv_spez_mw'],
            key='num_input_net_op_cost_var_total'
        )
        ss.param_opt['net_op_cost_var_total'] = ss.net_op_cost_var_total
    
    elif ss.calc_network == 'Keine Netzkosten':
        ss.param_opt['calc_network'] = 'total'
        ss.param_opt['net_inv_total'] = 0
        ss.param_opt['net_op_cost_fix_total'] = 0
        ss.param_opt['net_op_cost_var_total'] = 0

        st.warning(
            'Bei der Optimierung werden keine Netzkosten berücksichtigt. '
            + 'Das bedeutet, dass Investitions-, variable und fixe '
            + 'Betriebskosten für den Netzanschluss beziehungsweise für die '
            + 'Infrastruktur zum Transport und zur Verteilung der Wärme nicht '
            + 'in die Berechnung einfließen werden.\n\n'
            + 'Somit stellen die ausgewiesen Wärmegestehungskosten '
            + 'ausschließlich die Kosten der Erzeugung innerhalb der '
            + 'betrachteten Systems dar. Würden zusätzliche Netzkosten '
            + 'einbezogen, würden sich die Wärmegestehungskosten entsprechend '
            + 'erhöhen.'
        )

# %% MARK: Energy System
with tab_system:
    st.markdown(
        (
            '<small>*In diesem Tab werden die Wärmeversorgungsanlagen '
            'ausgewählt und ihre Anzahl (Fenster neben der jeweiligen '
            'Abbildung) ausgewählt. In dem Tab Anlagen sind diese '
            'anschließend zu parametrisieren.*</small>'
        ),
        unsafe_allow_html=True
    )
    st.header('Auswahl des Wärmeversorgungssystem')

    col_system, col_unit = st.columns([1, 2], gap='large')

    # st.elements.utils._shown_default_value_warning = True

    if 'param_units' not in ss:
        ss.param_units = {}
    if 'units_multiselect' not in ss:
        if 'units' in ss:
            ss.units_multiselect = ss.units
        else:
            ss.units_multiselect = []
    if 'units' not in ss:
        ss.units = []

    ss.units = col_unit.multiselect(
        'Wähle die Wärmeversorgungsanlagen aus, die im System verwendet werden '
        + 'können.',
        options=list(shortnames.keys()),
        placeholder='Wärmeversorgungsanlagen',
        key='units_multiselect'
        )

    col_vis_unit, col_nr_unit = col_system.columns([0.8, 0.2])

    topopath = os.path.abspath(
        os.path.join(os.path.dirname(__file__), '..', 'img', 'es_topology_')
        )
    col_vis_unit.image(f'{topopath}header.png', width='stretch')
    if 'nr_units' not in ss:
        ss.nr_units = {}
    if ss.units:
        for unit in ss.units:
            col_vis_unit, col_nr_unit = col_system.columns(
                [0.8, 0.2], vertical_alignment='center'
            )
            col_vis_unit.image(
                f'{topopath+shortnames[unit]}.png', width='stretch'
                )

            if unit in ss.nr_units:
                init_nr_units = ss.nr_units[unit]
            else:
                init_nr_units = 1

            ss.nr_units[unit] = col_nr_unit.number_input(
                f'Anzahl {unit}', value=init_nr_units, 
                min_value=1, max_value=99, step=1,
                label_visibility='collapsed', key=f'nr_units{unit}'
            )

        removed_units = [u for u in ss.nr_units.keys() if u not in ss.units]
        for unit_cat in removed_units:
            ss.nr_units.pop(unit_cat, None)
            to_delete = [
                u for u in ss.param_units
                if longnames[u.rstrip('0123456789')] == unit_cat
                ]
            for key in to_delete:
                ss.param_units.pop(key, None)

        for u, params in ss.param_units_all.items():
            if longnames[u] in ss.units:
                for i in range(1, ss.nr_units[longnames[u]]+1):
                    if f'{u}{i}' not in ss.param_units.keys():
                        ss.param_units[f'{u}{i}'] = deepcopy(params)

        for unit_cat in ss.units:
            current_count = ss.nr_units[unit_cat]
            to_delete = [
                u for u in ss.param_units
                if longnames[u.rstrip('0123456789')] == unit_cat
                and int(u[len(u.rstrip('0123456789')):]) > current_count
                ]
            for key in to_delete:
                ss.param_units.pop(key, None)

    st.header('Eigenes Wärmeversorgungssystem laden')

    esfile = st.file_uploader(
        'Datei auswählen:', type='zip',
        help=ss.tt['own_es'], key='own_es', on_change=load_energy_system
    )
    if esfile is not None:
        st.success(
            f'Das Energiesystem **{esfile.name}** ist geladen. Alle '
            'Einstellungen lassen sich wie gewohnt bearbeiten.'
        )

# %% MARK: Unit Parameters
comb_opt_params = ['cap_max', 'cap_min', 'Q_max', 'Q_min', 'A_max', 'A_min']
disp_opt_params = ['cap_N', 'Q_N', 'A_N']

with tab_units:
    st.markdown(
        (
            '<small>*In diesem Tab werden die wirtschaftlichen und technischen '
            'Parameter der zuvor gewählten Wärmeversorgungsanlagen '
            'festgelegt. Die hinterlegten Werte basieren auf Literaturdaten '
            'und sollten bei Bedarf für die jeweilige Simulation angepasst '
            'werden. Für jede Anlage kann zudem entschieden werden, ob die '
            'Kapazität optimiert werden soll. Ist diese Option aktiviert, '
            'wird neben dem optimalen Betrieb auch die wirtschaftlich '
            'optimale Anlagengröße bestimmt. Bleibt der Schalter deaktiviert, '
            'ist die Kapazität vorzugeben und es wird ausschließlich der '
            'optimale Einsatz der Anlage berechnet.*</small>'
        ),
        unsafe_allow_html=True
    )
    st.header('Parametrisierung der Wärmeversorgungsanlagen')

    placeholder_infeasable = st.empty()

    if ss.param_units:
        ss.param_units = dict(sorted(ss.param_units.items()))

    for unit, unit_params in ss.param_units.items():
        unit_cat = unit.rstrip('0123456789')
        unit_nr = unit[len(unit_cat):]

        with st.expander(f'{longnames[unit_cat]} {unit_nr}'):
            col_tech, col_econ = st.columns(2, gap='large')

            col_tech.subheader('Technische Parameter')
            unit_params['invest_mode'] = col_tech.toggle(
                'Kapazität optimieren', value=unit_params['invest_mode'],
                key=f'toggle_{unit}_invest_mode',
                help=ss.tt.get(f'toggle_invest', None)
            )
            for uinput, uinfo in ss.unit_inputs['Technische Parameter'].items():
                if uinput in unit_params:
                    if unit_params['invest_mode'] and uinput in disp_opt_params:
                        continue
                    if not unit_params['invest_mode'] and uinput in comb_opt_params:
                        continue

                    if uinfo['type'] == 'bool':
                        unit_params[uinput] = col_tech.toggle(
                            uinfo['name'],
                            value=unit_params[uinput],
                            key=f'toggle_{unit}_{uinput}',
                            help=ss.tt.get(f'toggle_{uinput}', None)
                        )
                    else:
                        if uinfo['unit'] == '%':
                            unit_params[uinput] *= 100
                        if uinfo['unit'] == '':
                            label = uinfo['name']
                        else:
                            label = f"{uinfo['name']} in {uinfo['unit']}"
                        unit_params[uinput] = (
                            col_tech.number_input(
                                label,
                                value=float(
                                    unit_params[uinput]
                                    ),
                                min_value=uinfo['min'],
                                max_value=uinfo['max'],
                                step=(uinfo['max']-uinfo['min'])/100,
                                format=uinfo['format'],
                                key=f'input_{unit}_{uinput}',
                                help=ss.tt.get(f'input_{uinput}', None)
                                )
                            )
                        if uinfo['unit'] == '%':
                            unit_params[uinput] /= 100

            col_econ.subheader('Ökonomische Parameter')
            for uinput, uinfo in ss.unit_inputs['Ökonomische Parameter'].items():
                if uinput in unit_params:
                    if unit_cat == 'sol':
                        if uinput == 'inv_spez':
                            label = f"{uinfo['name']} in €/m²"
                        elif uinput == 'op_cost_fix':
                            label = f"{uinfo['name']} in €/MWh"
                        else:
                            label = f"{uinfo['name']} in {uinfo['unit']}"
                    elif (unit_cat == 'tes') and (uinfo['unit'] != '%'):
                        label = f"{uinfo['name']} in €/MWh"
                    else:
                        label = f"{uinfo['name']} in {uinfo['unit']}"

                    tooltip = ss.tt.get(f'input_{uinput}', None)
                    if unit_cat == 'sol' and uinput == 'op_cost_var':
                        tooltip = ss.tt.get(f'input_{uinput}_{unit_cat}', None)

                    if uinfo['unit'] == '%':
                        unit_params[uinput] *= 100
                    unit_params[uinput] = (
                        col_econ.number_input(
                            label,
                            value=float(
                                unit_params[uinput]
                                ),
                            min_value=uinfo['min'],
                            max_value=uinfo['max'],
                            step=(uinfo['max']-uinfo['min'])/100,
                            key=f'input_{unit}_{uinput}',
                            help=tooltip
                            )
                        )
                    if uinfo['unit'] == '%':
                        unit_params[uinput] /= 100

# %% MARK: Solar Thermal
# if 'Solarthermie' in ss.units:
with tab_supply:
    st.markdown(
        (
            '<small>*In diesem Tab werden, abhängig von den zuvor getroffenen '
            'Auswahlentscheidungen, alle erforderlichen Daten für die '
            'jeweiligen Brennstoffe sowie die solare Einstrahlung definiert.*'
            '</small>'
        ),
        unsafe_allow_html=True
    )
    if 'Solarthermie' in ss.units:
        with st.expander('Solarthermiedaten'):
            st.markdown(
                (
                    '<small>*Es kann zwischen drei vordefinierten Standorten '
                    '(Nord: Schleswig, Zentral: Chemnitz, Süd: Stuttgart) '
                    'sowie eigenen Datensätzen gewählt werden. Für die '
                    'vorhandenen Datensätze kann ein exakter Zeitraum '
                    'ausgewählt und die Daten bei Bedarf skaliert werden, um '
                    'sie an individuelle Anwendungsfälle anzupassen. Achtung: '
                    'Die Länge der Zeitreihe der solaren Einstrahlung muss '
                    'der Zeitreihen der Wärmelast entsprechen.*</small>'
                ),
                unsafe_allow_html=True
            )
            st.subheader('Solarthermiedaten')
            col_sol, col_vis_sol = st.columns([1, 2], gap='large')

            init_ss_widget(
                widget_key='select_solarthermal',
                ss_variable='select_sol',
                default_value='Schleswig'
            )
            ss.select_sol = col_sol.selectbox(
                'Wähle den Ort für die solare Einstrahlung aus', 
                ['Schleswig', 'Chemnitz', 'Stuttgart', 'Eigene Daten'],
                help=ss.tt['select_sol'],
                key='select_solarthermal'
            )

            if ss.select_sol in ['Schleswig', 'Chemnitz', 'Stuttgart']:
                solar_heat_flow_years = list(
                    ss.all_solar_heat_flow.index.year.unique()
                )
                if ss.heat_load_year:
                    default_solar_heat_flow_years = ss.heat_load_year
                else:
                    default_solar_heat_flow_years = 2024
                init_ss_widget(
                    widget_key='select_solar_heat_flow_years',
                    ss_variable='solar_heat_flow_year',
                    default_value=default_solar_heat_flow_years
                )
                ss.solar_heat_flow_year = col_sol.selectbox(
                    'Wähle das Jahr für die solaren Einstrahlung aus',
                    solar_heat_flow_years,
                    placeholder='Betrachtungsjahr',
                    on_change=reset_ss_vars,
                    args=('date_picker_solarthermal', 'sol_dates'),
                    key='select_solar_heat_flow_years'
                )

                sol_year_mask = (
                    ss.all_solar_heat_flow.index.year
                    == ss.solar_heat_flow_year
                )
                sol_col_name = f'solar_heat_flow_{ss.select_sol.lower()}'
                solar_heat_flow = ss.all_solar_heat_flow.loc[
                    sol_year_mask, sol_col_name
                    ].copy().to_frame()
                solar_heat_flow.rename(
                    columns={sol_col_name: 'solar_heat_flow'},
                    inplace=True
                )

                init_ss_widget(
                    widget_key='prec_dates_solarthermal',
                    ss_variable='precise_dates_sol',
                    default_value=False
                )
                ss.precise_dates_sol = col_sol.toggle(
                    'Exakten Zeitraum wählen', key='prec_dates_solarthermal'
                    )
                if ss.precise_dates_sol:
                    init_ss_widget(
                        widget_key='date_picker_solarthermal',
                        ss_variable='sol_dates',
                        default_value=(
                            dt.date(int(ss.solar_heat_flow_year), 3, 28),
                            dt.date(int(ss.solar_heat_flow_year), 7, 2)
                        )
                    )
                    ss.sol_dates = col_sol.date_input(
                        'Zeitraum auswählen:',
                        min_value=dt.date(
                            int(ss.solar_heat_flow_year), 1, 1
                        ),
                        max_value=dt.date(
                            int(ss.solar_heat_flow_year), 12, 31
                        ),
                        format='DD.MM.YYYY',
                        help=ss.tt['date_picker'],
                        key='date_picker_solarthermal'
                        )
                    ss.sol_dates = [
                        dt.datetime(
                            year=d.year, month=d.month, day=d.day
                        ) for d in ss.sol_dates
                    ]
                    solar_heat_flow = solar_heat_flow.loc[
                        ss.sol_dates[0]:ss.sol_dates[1], :
                    ]

                if any(heat_load):
                    nr_steps_hl = len(heat_load.index)
                    nr_steps_sol = len(solar_heat_flow.index)
                    if nr_steps_hl != nr_steps_sol:
                        st.error(
                            'Die Anzahl der Zeitschritte der Wärmelastdaten '
                            + f'({nr_steps_hl}) stimmt nicht mit denen der '
                            + f' Gaspreiszeitreihe ({nr_steps_sol}) überein. '
                            + 'Bitte die Daten angleichen.'
                            )

                init_ss_widget(
                    widget_key='toggle_scale_sol',
                    ss_variable='scale_sol',
                    default_value=False
                )
                ss.scale_sol = col_sol.toggle(
                    'Scale data', key='toggle_scale_sol'
                )
                if ss.scale_sol:
                    init_ss_widget(
                        widget_key='selectbox_scale_method_sol',
                        ss_variable='scale_method_sol',
                        default_value='Factor'
                    )
                    scale_method_sol = col_sol.selectbox(
                        'Method', ['Factor'],
                        help=ss.tt['scale_method_sol'],
                        key='scale_method_sol'
                        )
                    if scale_method_sol == 'Factor':
                        init_ss_widget(
                            widget_key='num_input_scale_factor_sol',
                            ss_variable='scale_factor_sol',
                            default_value=1.0
                        )
                        ss.scale_factor_sol = col_sol.number_input(
                            'Scaling factor', step=0.1,
                            min_value=0.0,
                            help=ss.tt['scale_factor_sol'],
                            key='num_input_scale_factor_sol'
                            )
                        solar_heat_flow['solar_heat_flow'] *= (
                            ss.scale_factor_sol
                    )

            elif ss.select_sol == 'Eigene Daten':
                solar_heat_flow = loaded_series('solar_heat_flow', col_sol)
                if solar_heat_flow is None:
                    col_sol.info('Aktuell nicht verfügbar')
                    solar_heat_flow = pd.DataFrame({
                            'Date': [pd.Timestamp('2025-01-01')],
                            'solar_heat_flow': [0.0],
                        })

            solar_heat_flow.reset_index(inplace=True)
            solar_heat_flow['solar_heat_flow'] *= 1e6
            col_vis_sol.altair_chart(
                alt.Chart(solar_heat_flow).mark_line(color='#EC6707').encode(
                    y=alt.Y('solar_heat_flow',
                            title='Spezifische Einstrahlung in Wh/m²'),
                    x=alt.X('Date', title='Datum')
                ),
                width='stretch'
            )
            solar_heat_flow['solar_heat_flow'] *= 1e-6

# %% MARK: Electricity
    el_units = [
        'Wärmepumpe', 'Elektrodenheizkessel', 'Gas- und Dampfkraftwerk',
        'Blockheizkraftwerk'
        ]
    if any(unit in ss.units for unit in el_units):
        with st.expander('Elektrizitätsversorgungsdaten'):
            st.markdown(
                (
                    '<small>*Es sind sowohl Stromzeitreihen als auch zugehörige '
                    'Emissionsfaktoren zu definieren. Für beide Größen kann '
                    'zwischen variablen, konstanten oder eigenen Datensätzen '
                    'gewählt werden. Bei den vordefinierten Daten kann ein '
                    'exakter Zeitraum ausgewählt und die Zeitreihen bei '
                    'Bedarf skaliert werden, um sie an individuelle '
                    'Anwendungsfälle anzupassen. Zudem kann die '
                    'Berücksichtigung zusätzlicher Strompreisbestandteile '
                    'aktiviert werden. Achtung: Die Länge der Zeitreihe der '
                    'Strompreise und Emissionfaktoren muss der Zeitreihen der '
                    'Wärmelast entsprechen.*</small>'
                ),
                unsafe_allow_html=True
            )
            st.subheader('Elektrizitätsversorgungsdaten')
            col_elp, col_vis_el = st.columns([1, 2], gap='large')

            init_ss_widget(
                widget_key='select_electricity',
                ss_variable='select_el',
                default_value='Variabel'
            )
            ss.select_el = col_elp.selectbox(
                'Preisvariante', 
                ['Variabel', 'Konstant', 'Eigene Daten'],
                key='select_electricity'
            )

            if ss.select_el == 'Variabel':
                el_prices_years = list(ss.all_el_prices.index.year.unique())

                if ss.heat_load_year:
                    default_el_year = ss.heat_load_year
                else:
                    default_el_year = 2024
                init_ss_widget(
                    widget_key='select_el_prices_year',
                    ss_variable='el_prices_year',
                    default_value=default_el_year
                )
                ss.el_prices_year = col_elp.selectbox(
                    'Wähle das Jahr der Strompreisdaten aus',
                    el_prices_years,
                    placeholder='Betrachtungsjahr',
                    on_change=reset_ss_vars,
                    args=('date_picker_el_prices', 'el_dates'),
                    key='select_el_prices_year'
                )
                el_prices = ss.all_el_prices[
                    ss.all_el_prices.index.year == ss.el_prices_year
                    ].copy()
                el_subheader = 'Spotmarkt Strompreise'
                el_title = 'Day-Ahead Spotmarkt Strompreise in €/MWh'

                init_ss_widget(
                    widget_key='prec_dates_el_prices',
                    ss_variable='precise_dates_el',
                    default_value=False
                )
                ss.precise_dates_el = col_elp.toggle(
                    'Exakten Zeitraum wählen', key='prec_dates_el_prices'
                    )
                if ss.precise_dates_el:
                    init_ss_widget(
                        widget_key='date_picker_el_prices',
                        ss_variable='el_dates',
                        default_value=(
                            dt.date(int(ss.el_prices_year), 3, 28),
                            dt.date(int(ss.el_prices_year), 7, 2)
                        )
                    )
                    ss.el_dates = col_elp.date_input(
                        'Zeitraum auswählen:',
                        min_value=dt.date(int(ss.el_prices_year), 1, 1),
                        max_value=dt.date(int(ss.el_prices_year), 12, 31),
                        format='DD.MM.YYYY',
                        help=ss.tt['date_picker_el_prices'],
                        key='date_picker_el_prices'
                        )
                    ss.el_dates = [
                        dt.datetime(
                            year=d.year, month=d.month, day=d.day
                        ) for d in ss.el_dates
                    ]
                    el_prices = el_prices.loc[ss.el_dates[0]:ss.el_dates[1], :]

                if any(heat_load):
                    nr_steps_hl = len(heat_load.index)
                    nr_steps_el = len(el_prices.index)
                    if nr_steps_hl != nr_steps_el:
                        st.error(
                            'Die Anzahl der Zeitschritte der Wärmelastdaten '
                            + f'({nr_steps_hl}) stimmt nicht mit denen der '
                            + f' Strompreiszeitreihe ({nr_steps_el}) überein. '
                            + 'Bitte die Daten angleichen.'
                            )

                init_ss_widget(
                    widget_key='toggle_scale_el',
                    ss_variable='scale_el',
                    default_value=False
                )
                ss.scale_el = col_elp.toggle(
                    'Daten skalieren', key='toggle_scale_el'
                )
                if ss.scale_el:
                    init_ss_widget(
                        widget_key='select_scale_method_el',
                        ss_variable='scale_method_el',
                        default_value='Faktor'
                    )
                    ss.scale_method_el = col_elp.selectbox(
                        'Methode', ['Faktor', 'Erweitert'],
                        help=ss.tt['scale_method_el'],
                        key='select_scale_method_el'
                        )
                    if ss.scale_method_el == 'Faktor':
                        init_ss_widget(
                            widget_key='num_input_scale_factor_el',
                            ss_variable='scale_factor_el',
                            default_value=1.0
                        )
                        ss.scale_factor_el = col_elp.number_input(
                            'Skalierungsfaktor',
                            step=0.1, min_value=0.0,
                            help=ss.tt['scale_factor_el'],
                            key='num_input_scale_factor_el'
                            )
                        el_prices['el_spot_price'] *= ss.scale_factor_el
                    elif ss.scale_method_el == 'Erweitert':
                        init_ss_widget(
                            widget_key='num_input_scale_amp_el',
                            ss_variable='scale_amp_el',
                            default_value=1.0
                        )
                        ss.scale_amp_el = col_elp.number_input(
                            'Stauchungsfaktor',
                            step=0.1, min_value=0.0,
                            help=ss.tt['scale_amp_el'],
                            key='num_input_scale_amp_el'
                            )
                        init_ss_widget(
                            widget_key='num_input_scale_off_el',
                            ss_variable='scale_off_el',
                            default_value=1.0
                        )
                        ss.scale_off_el = col_elp.number_input(
                            'Offset', step=0.1,
                            help=ss.tt['scale_off_el'],
                            key='num_input_scale_off_el'
                            )
                        el_prices_median = el_prices['el_spot_price'].median()
                        el_prices['el_spot_price'] = (
                            (el_prices['el_spot_price'] - el_prices_median)
                            * ss.scale_amp_el + el_prices_median
                            + ss.scale_off_el
                            )

            elif ss.select_el == 'Konstant':
                el_prices = ss.all_el_prices.loc[heat_load['Date']]
                el_em = ss.all_el_emissions.loc[heat_load['Date']]

                init_ss_widget(
                    widget_key='num_input_constant_el_value',
                    ss_variable='constant_el_value',
                    default_value=80.00
                )
                ss.constant_el_value = col_elp.number_input(
                    'Strompreise in €/MWh', step=1.00,
                    key='num_input_constant_el_value'
                )
                el_prices['el_spot_price'] = ss.constant_el_value
                el_subheader = 'Strompreise'
                el_title = 'Strompreise in €/MWh'

            elif ss.select_el == 'Eigene Daten':
                user_file_el = col_elp.file_uploader(
                    'Datensatz einlesen', type=['csv', 'xlsx'],
                    help=ss.tt['own_data_el'], key='own_data_el'
                    )
                if user_file_el is None:
                    el_prices = loaded_series('el_spot_price', col_elp)
                    if el_prices is None:
                        col_elp.info(
                            'Bitte fügen Sie eine Datei ein.'
                            )
                        el_prices = pd.DataFrame({
                                'Date': [pd.Timestamp('2025-01-01')],
                                'el_spot_price': [0.0],
                            })
                else:
                    filename = user_file_el.name.lower()
                    if filename.endswith('csv'):
                        user_file_el = pd.read_csv(
                            user_file_el, sep=';', index_col=0,
                            parse_dates=True
                            )
                    elif filename.endswith('xlsx'):
                        user_file_el = pd.read_excel(user_file_el, index_col=0)
                    el_prices = user_file_el[['el_spot_price']].copy()
                el_subheader = 'Strompreise'
                el_title = 'Strompreise in €/MWh'

            col_vis_el.subheader(f'{el_subheader}')
            el_prices.reset_index(inplace=True)
            col_vis_el.altair_chart(
                alt.Chart(el_prices).mark_line(color='#00395B').encode(
                    y=alt.Y(
                        'el_spot_price',
                        title=f'{el_title}'
                        ),
                    x=alt.X('Date', title='Datum')
                    ),
                width='stretch'
                )

# %% MARK: El. price comps
            init_ss_widget(
                widget_key='use_elp_toggle',
                ss_variable='use_elp',
                default_value=True
            )
            ss.use_elp = col_elp.toggle(
                'Berücksichtigung zusätzlicher Strompreisbestandteile',
                key='use_elp_toggle'
            )

            if not ss.use_elp:
                ss.param_opt['elec_consumer_charges_grid'] = 0.0
                ss.param_opt['elec_consumer_charges_self'] = 0.0
            else:
                col_elp.markdown(
                    '#### Strompreisbestandteile in ct/kWh',
                    help=ss.tt['el_elements']
                )

                el_prices_comp_year = list(
                    ss.all_el_prices.index.year.unique()
                )
                if ss.heat_load_year:
                    default_el_price_comp_year = ss.heat_load_year
                else:
                    default_el_price_comp_year = 2024
                init_ss_widget(
                    widget_key='select_el_prices_comp_year',
                    ss_variable='el_price_comp_year',
                    default_value=default_el_price_comp_year
                )
                ss.el_price_comp_year = col_elp.selectbox(
                    'Wähle das Jahr der Daten aus',
                    el_prices_comp_year,
                    placeholder='Betrachtungsjahr',
                    key='select_el_prices_comp_year'
                )

                # The changes of a loaded energy system are its data in the
                # year they were made for, as the table cannot be set
                elp_loaded = ss.get('elp_loaded')
                if (elp_loaded is not None
                        and elp_loaded['year'] == ss.el_price_comp_year):
                    elp_data = elp_loaded['components']
                else:
                    elp_data = ss.bound_inputs[str(ss.el_price_comp_year)]
                st.session_state['edited_elp'] = deepcopy(elp_data)

                st.session_state['edited_elp'] = col_elp.data_editor(
                    st.session_state['edited_elp'],
                    width='stretch',
                    disabled=['index', 0],
                    key='el_elements'
                )

                elp_sum = col_elp.dataframe(
                    pd.DataFrame(
                        st.session_state['edited_elp']
                    ).sum().to_frame(name='Summe').T,
                    width='stretch',
                    key='elp_sum'
                )

                edited_elp = st.session_state['edited_elp']

                ss.param_opt['elec_consumer_charges_grid'] = elp_charge(
                    edited_elp['Netzbezug']
                )
                ss.param_opt['elec_consumer_charges_self'] = elp_charge(
                    edited_elp['Eigennutzung']
                )

                # Older versions only saved the sums of changed components
                loaded_charges = ss.get('elp_loaded_charges')
                charges = (
                    ss.param_opt['elec_consumer_charges_grid'],
                    ss.param_opt['elec_consumer_charges_self']
                )
                if loaded_charges is not None and charges != loaded_charges:
                    col_elp.warning(
                        'Vom geladenen Energiesystem sind nur die Summen der '
                        'Strompreisbestandteile bekannt: Netzbezug '
                        f'{format_sep(loaded_charges[0] / 10)} ct/kWh, '
                        'Eigennutzung '
                        f'{format_sep(loaded_charges[1] / 10)} ct/kWh. Sie '
                        'passen zu keinem Jahr. Bitte die Werte in der '
                        'Tabelle prüfen.'
                    )


# %% MARK: Emissionsfactor electricity
            st.markdown('#### Emissionsfaktor Elektrizität')
            col_emi, col_vis_emi = st.columns([1, 2], gap='large')

            init_ss_widget(
                widget_key='select_ef_electricity',
                ss_variable='select_ef_el',
                default_value='Variabel'
            )
            ss.select_ef_el = col_emi.selectbox(
                'Methodik der Emissionsbilanzierung', 
                ['Variabel', 'Konstant', 'Eigene Daten'],
                key='select_ef_electricity'
            )

            if ss.select_ef_el == 'Variabel':
                ss.ef_el_years = list(
                    ss.all_el_prices.index.year.unique()
                )
                if ss.heat_load_year:
                    default_ef_el_year = ss.heat_load_year
                else:
                    default_ef_el_year = 2024
    
                init_ss_widget(
                    widget_key='select_ef_el_year',
                    ss_variable='ef_el_year',
                    default_value=default_ef_el_year
                )
                ss.ef_el_year = col_emi.selectbox(
                    'Wähle das Jahr der Strompreisdaten aus',
                    ss.ef_el_years,
                    placeholder='Betrachtungsjahr',
                    on_change=reset_ss_vars,
                    args=('date_picker_el_ems', 'el_em_dates'),
                    key='select_ef_el_year'
                )
                el_em = ss.all_el_emissions[
                    ss.all_el_emissions.index.year == ss.ef_el_year
                    ].copy()

                init_ss_widget(
                    widget_key='toggle_prec_dates_el_em',
                    ss_variable='precise_dates_el_em',
                    default_value=False
                )
                ss.precise_dates_el_em = col_emi.toggle(
                    'Exakten Zeitraum wählen', key='toggle_prec_dates_el_em'
                    )
                if ss.precise_dates_el_em:
                    init_ss_widget(
                        widget_key='date_picker_el_ems',
                        ss_variable='el_em_dates',
                        default_value=(
                            dt.date(int(ss.ef_el_year), 3, 28),
                            dt.date(int(ss.ef_el_year), 7, 2)
                        )
                    )

                    ss.el_em_dates = col_emi.date_input(
                        'Zeitraum auswählen:',
                        min_value=dt.date(int(ss.ef_el_year), 1, 1),
                        max_value=dt.date(int(ss.ef_el_year), 12, 31),
                        format='DD.MM.YYYY',
                        help=ss.tt['date_picker'],
                        key='date_picker_el_ems'
                    )
                    ss.el_em_dates = [
                        dt.datetime(
                            year=d.year, month=d.month, day=d.day
                        ) for d in ss.el_em_dates
                    ]
                    el_em = el_em.loc[ss.el_em_dates[0]:ss.el_em_dates[1], :]

                if any(heat_load):
                    nr_steps_hl = len(heat_load.index)
                    nr_steps_el_em = len(el_em.index)
                    if nr_steps_hl != nr_steps_el_em:
                        st.error(
                            'Die Anzahl der Zeitschritte der Wärmelastdaten '
                            + f'({nr_steps_hl}) stimmt nicht mit denen der '
                            + f' Gaspreiszeitreihe ({nr_steps_el_em}) überein. '
                            + 'Bitte die Daten angleichen.'
                        )

                init_ss_widget(
                    widget_key='toggle_scale_el_em',
                    ss_variable='scale_el_em',
                    default_value=False
                )
                ss.scale_el_em = col_emi.toggle(
                    'Daten skalieren', key='toggle_scale_el_em'
                )
                if ss.scale_el_em:
                    init_ss_widget(
                        widget_key='select_scale_method_el_em',
                        ss_variable='scale_method_el_em',
                        default_value='Faktor'
                    )
                    ss.scale_method_el_em = col_emi.selectbox(
                        'Methode', ['Faktor', 'Erweitert'],
                        help=ss.tt['scale_method_el_em'],
                        key='select_scale_method_el_em'
                        )
                    if ss.scale_method_el_em == 'Faktor':
                        init_ss_widget(
                            widget_key='num_input_scale_factor_el_em',
                            ss_variable='scale_factor_el_em',
                            default_value=1.0
                        )
                        ss.scale_factor_el_em = col_emi.number_input(
                            'Skalierungsfaktor', 
                            step=0.1, min_value=0.0,
                            help=ss.tt['scale_factor_el_em'],
                            key='num_input_scale_factor_el_em'
                        )
                        el_em['ef_om'] *= ss.scale_factor_el_em
                    elif ss.scale_method_el_em == 'Erweitert':
                        init_ss_widget(
                            widget_key='num_input_scale_amp_el_em',
                            ss_variable='scale_amp_el_em',
                            default_value=1.0
                        )
                        ss.scale_amp_el_em = col_emi.number_input(
                            'Stauchungsfaktor', 
                            step=0.1,  min_value=0.0,
                            help=ss.tt['scale_amp_el_em'],
                            key='num_input_scale_amp_el_em'
                        )
                        init_ss_widget(
                            widget_key='num_input_scale_off_el_em',
                            ss_variable='scale_off_el_em',
                            default_value=1.0
                        )
                        ss.scale_off_el_em = col_emi.number_input(
                            'Offset', step=0.1,
                            help=ss.tt['scale_off_el_em'],
                            key='num_input_scale_off_el_em'
                            )
                        el_em_median = el_em['ef_om'].median()
                        el_em['ef_om'] = (
                            (el_em['ef_om'] - el_em_median)
                            * ss.scale_amp_el_em + el_em_median
                            + ss.scale_off_el_em
                            )

            elif ss.select_ef_el == 'Konstant':
                el_em = ss.all_el_emissions.loc[heat_load['Date']]

                init_ss_widget(
                    widget_key='num_input_constant_el_em_value',
                    ss_variable='constant_el_em_value',
                    default_value=350.00
                )
                ss.constant_el_em_value = col_emi.number_input(
                    'Emissionsfaktor Strommix in kg CO₂/MWh',
                    step=1.00,
                    key='num_input_constant_el_em_value'
                )
                el_em['ef_om'] = ss.constant_el_em_value

            elif ss.select_ef_el == 'Eigene Daten':
                user_file_ef_el = col_emi.file_uploader(
                    'Datensatz einlesen', type=['csv', 'xlsx'],
                    help=ss.tt['own_data_ef_el'],
                    key='own_data__ef_el'
                    )
                if user_file_ef_el is None:
                    el_em = loaded_series('ef_om', col_emi)
                    if el_em is None:
                        col_emi.info(
                            'Bitte fügen Sie eine Datei ein.'
                            )
                        el_em = pd.DataFrame({
                                'Date': [pd.Timestamp('2025-01-01')],
                                'ef_om': [0.0],
                            })
                else:
                    filename = user_file_ef_el.name.lower()
                    if filename.endswith('csv'):
                        user_file_ef_el = pd.read_csv(
                            user_file_ef_el, sep=';', index_col=0,
                            parse_dates=True
                            )
                    elif filename.endswith('xlsx'):
                        user_file_ef_el = pd.read_excel(
                            user_file_ef_el, index_col=0
                        )
                    el_em = user_file_ef_el[['ef_om']].copy()

            col_vis_emi.subheader('Emissionsfaktoren des Strommixes')
            el_em.reset_index(inplace=True)
            col_vis_emi.altair_chart(
                alt.Chart(el_em).mark_line(color='#74ADC0').encode(
                    y=alt.Y(
                        'ef_om',
                        title='Emissionsfaktor des Gesamtmix kg/MWh'
                        ),
                    x=alt.X('Date', title='Datum')
                    ),
                width='stretch'
                )

# %% MARK: Gas
    gas_units = [
        'Gaskessel', 'Gas- und Dampfkraftwerk', 'Blockheizkraftwerk'
        ]
    if any(unit in ss.units for unit in gas_units):
        with st.expander('Gasversorgungsdaten'):
            st.markdown(
                (
                    '<small>*Es sind Gaspreisdaten sowie zugehöriger '
                    'Emissionsfaktor und CO₂-Preisdaten zu definieren. Für '
                    'alle Größen kann zwischen variablen, konstanten oder '
                    'eigenen Datensätzen gewählt werden. Für die '
                    'vordefinierten Daten kann ein exakter Zeitraum '
                    'ausgewählt und die Daten bei Bedarf skaliert werden, um '
                    'sie an individuelle Anwendungsfälle anzupassen. Bei der '
                    'Auswahl des Brennstoffs sind Werte für Erdgas als '
                    'Default hinterlegt, können jedoch z.B. für Biogas '
                    'entsprechend angepasst werden. Achtung: Die Länge der '
                    'Zeitreihe der Gas- und CO₂-Preise muss der Zeitreihe der '
                    'Wärmelast entsprechen.*</small>'
                ),
                unsafe_allow_html=True
            )

                
            st.subheader('Gasversorgungsdaten')
            col_gas, col_vis_gas = st.columns([1, 2], gap='large')

            init_ss_widget(
                widget_key='select_gas_supply',
                ss_variable='select_gas',
                default_value='Variabel'
            )
            ss.select_gas = col_gas.selectbox(
                'Preisvariante', 
                ['Variabel', 'Konstant', 'Eigene Daten'],
                key='select_gas_supply'
            )

            if ss.select_gas == 'Variabel':
                gas_prices_years = list(ss.all_gas_prices.index.year.unique())
                if ss.heat_load_year:
                    default_gas_year = ss.heat_load_year
                else:
                    default_gas_year = 2024
                init_ss_widget(
                    widget_key='select_gas_prices_year',
                    ss_variable='gas_prices_year',
                    default_value=default_gas_year
                )
                ss.gas_prices_year = col_gas.selectbox(
                    'Wähle das Jahr der Gaspreisdaten aus',
                    gas_prices_years,
                    placeholder='Betrachtungsjahr',
                    on_change=reset_ss_vars,
                    args=('date_picker_gas_prices', 'gas_dates'),
                    key='select_gas_prices_year'
                )
                gas_prices = ss.all_gas_prices[
                    ss.all_gas_prices.index.year == ss.gas_prices_year
                    ].copy()

                init_ss_widget(
                    widget_key='prec_dates_gas_prices',
                    ss_variable='precise_dates_gas',
                    default_value=False
                )
                ss.precise_dates_gas = col_gas.toggle(
                    'Exakten Zeitraum wählen', key='prec_dates_gas_prices'
                    )
                if ss.precise_dates_gas:
                    init_ss_widget(
                        widget_key='date_picker_gas_prices',
                        ss_variable='gas_dates',
                        default_value=(
                            dt.date(int(ss.gas_prices_year), 3, 28),
                            dt.date(int(ss.gas_prices_year), 7, 2)
                        )
                    )
                    ss.gas_dates = col_gas.date_input(
                        'Zeitraum auswählen:',
                        min_value=dt.date(int(ss.gas_prices_year), 1, 1),
                        max_value=dt.date(int(ss.gas_prices_year), 12, 31),
                        format='DD.MM.YYYY',
                        help=ss.tt['date_picker'],
                        key='date_picker_gas_prices'
                        )
                    ss.gas_dates = [
                        dt.datetime(
                            year=d.year, month=d.month, day=d.day
                        ) for d in ss.gas_dates
                    ]
                    gas_prices = gas_prices.loc[
                        ss.gas_dates[0]:ss.gas_dates[1], :
                    ]

                if any(heat_load):
                    nr_steps_hl = len(heat_load.index)
                    nr_steps_gas = len(gas_prices.index)
                    if nr_steps_hl != nr_steps_gas:
                        st.error(
                            'Die Anzahl der Zeitschritte der Wärmelastdaten '
                            + f'({nr_steps_hl}) stimmt nicht mit denen der '
                            + f' Gaspreiszeitreihe ({nr_steps_gas}) überein. '
                            + 'Bitte die Daten angleichen.'
                            )

                init_ss_widget(
                    widget_key='toggle_scale_gas',
                    ss_variable='scale_gas',
                    default_value=False
                )
                ss.scale_gas = col_gas.toggle(
                    'Daten skalieren', key='toggle_scale_gas'
                )
                if ss.scale_gas:
                    init_ss_widget(
                        widget_key='select_scale_method_gas',
                        ss_variable='scale_method_gas',
                        default_value='Faktor'
                    )
                    ss.scale_method_gas = col_gas.selectbox(
                        'Methode', ['Faktor', 'Erweitert'],
                        help=ss.tt['scale_method_gas'],
                        key='select_scale_method_gas'
                        )
                    if ss.scale_method_gas == 'Faktor':
                        init_ss_widget(
                            widget_key='num_input_scale_factor_gas',
                            ss_variable='scale_factor_gas',
                            default_value=1.0
                        )
                        ss.scale_factor_gas = col_gas.number_input(
                            'Skalierungsfaktor',
                            step=0.1, min_value=0.0,
                            help=ss.tt['scale_factor_gas'],
                            key='num_input_scale_factor_gas'
                            )
                        gas_prices['gas_price'] *= ss.scale_factor_gas
                    elif ss.scale_method_gas == 'Erweitert':
                        init_ss_widget(
                            widget_key='num_input_scale_amp_gas',
                            ss_variable='scale_amp_gas',
                            default_value=1.0
                        )
                        ss.scale_amp_gas = col_gas.number_input(
                            'Stauchungsfaktor', 
                            step=0.1, min_value=0.0,
                            help=ss.tt['scale_amp_gas'],
                            key='num_input_scale_amp_gas'
                            )
                        init_ss_widget(
                            widget_key='num_input_scale_off_gas',
                            ss_variable='scale_off_gas',
                            default_value=1.0
                        )
                        ss.scale_off_gas = col_gas.number_input(
                            'Offset', step=0.1,
                            help=ss.tt['scale_amp_gas'],
                            key='num_input_scale_off_gas'
                            )
                        gas_prices_median = gas_prices['gas_price'].median()
                        gas_prices['gas_price'] = (
                            (gas_prices['gas_price'] - gas_prices_median)
                            * ss.scale_amp_gas + gas_prices_median
                            + ss.scale_off_gas
                            )

            elif ss.select_gas == 'Konstant':
                gas_prices = ss.all_gas_prices.loc[heat_load['Date']]

                init_ss_widget(
                    widget_key='num_input_constant_gas_value',
                    ss_variable='constant_gas_value',
                    default_value=65.00
                )
                ss.constant_gas_value = col_gas.number_input(
                    'Gaspreis in €/MWh', step=1.00,
                    key='num_input_constant_gas_value'
                )
                gas_prices['gas_price'] = ss.constant_gas_value

            elif ss.select_gas == 'Eigene Daten':
                user_file_gas = col_gas.file_uploader(
                    'Datensatz einlesen', type=['csv', 'xlsx'],
                    help=ss.tt['own_data_gas'], key='own_data_gas'
                    )
                if user_file_gas is None:
                    gas_prices = loaded_series('gas_price', col_gas)
                    if gas_prices is None:
                        col_gas.info(
                            'Bitte fügen Sie eine Datei ein.'
                            )
                        gas_prices = pd.DataFrame({
                                'Date': [pd.Timestamp('2025-01-01')],
                                'gas_price': [0.0],
                            })
                else:
                    filename = user_file_gas.name.lower()
                    if filename.endswith('csv'):
                        user_data_gas = pd.read_csv(
                            user_file_gas, sep=';', index_col=0,
                            parse_dates=True
                            )
                    elif filename.endswith('xlsx'):
                        user_data_gas = pd.read_excel(user_file_gas, index_col=0)
                    gas_prices = user_data_gas[['gas_price']].copy()

            col_gas.markdown('#### Emissionsfaktor Gas')
            init_ss_widget(
                widget_key='num_input_ef_gas',
                ss_variable='ef_gas',
                default_value=ss.param_opt['ef_gas']
            )
            ss.ef_gas = col_gas.number_input(
                'Emissionsfaktor in t CO₂/MWh',
                help=ss.tt['ef_gas'], format='%.4f',
                key='num_input_ef_gas'
                )
            ss.param_opt['ef_gas'] = ss.ef_gas

            col_vis_gas.subheader('Gaspreis')

            gas_prices.reset_index(inplace=True)
            col_vis_gas.altair_chart(
                alt.Chart(gas_prices).mark_line(color='#B54036').encode(
                    y=alt.Y(
                        'gas_price', title='Gaspreise in €/MWh'
                        ),
                    x=alt.X('Date', title='Datum')
                    ),
                width='stretch'
                )

# %% MARK: CO₂
            st.markdown('#### CO₂-Preisdaten')
            col_co2, col_vis_co2 = st.columns([1, 2], gap='large')

            init_ss_widget(
                widget_key='select_co2_supply',
                ss_variable='select_co2',
                default_value='Variabel'
            )
            ss.select_co2 = col_co2.selectbox(
                'Preisvariante', 
                ['Variabel', 'Konstant', 'Eigene Daten'],
                key='select_co2_supply'
            )

            if ss.select_co2 == 'Variabel':
                co2_prices_years = list(ss.all_co2_prices.index.year.unique())
                if ss.heat_load_year:
                    default_co2_year = ss.heat_load_year
                else:
                    default_co2_year = 2024

                init_ss_widget(
                    widget_key='select_co2_prices_year',
                    ss_variable='co2_prices_year',
                    default_value=default_co2_year
                )
                ss.co2_prices_year = col_co2.selectbox(
                    'Wähle das Jahr für die CO₂-Preise aus',
                    co2_prices_years,
                    placeholder='Betrachtungsjahr',
                    on_change=reset_ss_vars,
                    args=('date_picker_co2_prices', 'co2_dates'),
                    key='select_co2_prices_year'
                )
                co2_prices = ss.all_co2_prices[
                    ss.all_co2_prices.index.year == ss.co2_prices_year
                    ].copy()

                init_ss_widget(
                    widget_key='prec_dates_co2_prices',
                    ss_variable='precise_dates_co2',
                    default_value=False
                )
                ss.precise_dates_co2 = col_co2.toggle(
                    'Exakten Zeitraum wählen',
                    key='prec_dates_co2_prices'
                    )
                if ss.precise_dates_co2:
                    init_ss_widget(
                        widget_key='date_picker_co2_prices',
                        ss_variable='co2_dates',
                        default_value=(
                            dt.date(int(ss.co2_prices_year), 3, 28),
                            dt.date(int(ss.co2_prices_year), 7, 2)
                        )
                    )
                    ss.co2_dates = col_co2.date_input(
                        'Zeitraum auswählen:',
                        min_value=dt.date(int(ss.co2_prices_year), 1, 1),
                        max_value=dt.date(int(ss.co2_prices_year), 12, 31),
                        format='DD.MM.YYYY',
                        help=ss.tt['date_picker'],
                        key='date_picker_co2_prices'
                        )
                    ss.co2_dates = [
                        dt.datetime(
                            year=d.year, month=d.month, day=d.day
                        ) for d in ss.co2_dates
                    ]
                    co2_prices = co2_prices.loc[
                        ss.co2_dates[0]:ss.co2_dates[1], :
                    ]

                if any(heat_load):
                    nr_steps_hl = len(heat_load.index)
                    nr_steps_co2 = len(co2_prices.index)
                    if nr_steps_hl != nr_steps_co2:
                        st.error(
                            'Die Anzahl der Zeitschritte der Wärmelastdaten '
                            + f'({nr_steps_hl}) stimmt nicht mit denen der '
                            + f' CO₂-Preiszeitreihe ({nr_steps_co2}) überein. '
                            + 'Bitte die Daten angleichen.'
                            )

                init_ss_widget(
                    widget_key='toggle_scale_co2',
                    ss_variable='scale_co2',
                    default_value=False
                )
                ss.scale_co2 = col_co2.toggle(
                    'Daten skalieren', key='toggle_scale_co2'
                )
                if ss.scale_co2:
                    init_ss_widget(
                        widget_key='select_scale_method_co2',
                        ss_variable='scale_method_co2',
                        default_value='Faktor'
                    )
                    ss.scale_method_co2 = col_co2.selectbox(
                        'Methode', ['Faktor', 'Erweitert'],
                        help=ss.tt['scale_method_co2'],
                        key='select_scale_method_co2'
                        )
                    if ss.scale_method_co2 == 'Faktor':
                        init_ss_widget(
                            widget_key='num_input_scale_factor_co2',
                            ss_variable='scale_factor_co2',
                            default_value=1.0
                        )
                        ss.scale_factor_co2 = col_co2.number_input(
                            'Skalierungsfaktor', 
                            step=0.1, min_value=0.0,
                            help=ss.tt['scale_factor_co2'],
                            key='num_input_scale_factor_co2'
                        )
                        co2_prices['co2_price'] *= ss.scale_factor_co2
                    elif ss.scale_method_co2 == 'Erweitert':
                        init_ss_widget(
                            widget_key='num_input_scale_amp_co2',
                            ss_variable='scale_amp_co2',
                            default_value=1.0
                        )
                        ss.scale_amp_co2 = col_co2.number_input(
                            'Stauchungsfaktor', 
                            step=0.1,  min_value=0.0,
                            help=ss.tt['scale_amp_co2'],
                            key='num_input_scale_amp_co2'
                        )
                        init_ss_widget(
                            widget_key='num_input_scale_off_co2',
                            ss_variable='scale_off_co2',
                            default_value=1.0
                        )
                        ss.scale_off_co2 = col_co2.number_input(
                            'Offset', step=0.1,
                            help=ss.tt['scale_off_co2'],
                            key='num_input_scale_off_co2'
                            )
                        co2_prices_median = co2_prices['co2_price'].median()
                        co2_prices['co2_price'] = (
                            (co2_prices['co2_price'] - co2_prices_median)
                            * ss.scale_amp_co2 + co2_prices_median
                            + ss.scale_off_co2
                            )

            elif ss.select_co2 == 'Konstant':
                co2_prices = ss.all_co2_prices.loc[heat_load['Date']]

                init_ss_widget(
                    widget_key='num_input_constant_co2_value',
                    ss_variable='constant_co2_value',
                    default_value=30.00
                )
                ss.constant_co2_value = col_co2.number_input(
                    'CO₂-Zertifikatpreis in €/t CO₂', step=1.00,
                    key='num_input_constant_co2_value'
                )
                co2_prices['co2_price'] = ss.constant_co2_value

            elif ss.select_co2 == 'Eigene Daten':
                user_file_co2 = col_co2.file_uploader(
                    'Datensatz einlesen', type=['csv', 'xlsx'],
                    help=ss.tt['own_data_gas'], key='own_data_co2'
                    )
                if user_file_co2 is None:
                    co2_prices = loaded_series('co2_price', col_co2)
                    if co2_prices is None:
                        col_co2.info(
                            'Bitte fügen Sie eine Datei ein.'
                            )
                        co2_prices = pd.DataFrame({
                                'Date': [pd.Timestamp('2025-01-01')],
                                'co2_price': [0.0],
                            })
                else:
                    filename = user_file_co2.name.lower()
                    if filename.endswith('csv'):
                        user_data_gas = pd.read_csv(
                            user_file_co2, sep=';', index_col=0,
                            parse_dates=True
                            )
                    elif filename.endswith('xlsx'):
                        user_data_co2 = pd.read_excel(user_file_co2, index_col=0)
                    co2_prices = user_data_co2[['co2_price']].copy()
    
            col_vis_co2.subheader('CO₂-Preise')

            co2_prices.reset_index(inplace=True)
            col_vis_co2.altair_chart(
                alt.Chart(co2_prices).mark_line(color='#74ADC0').encode(
                    y=alt.Y(
                        'co2_price',
                        title='CO₂-Preise in €/t'
                        ),
                    x=alt.X('Date', title='Datum')
                    ),
                width='stretch'
                )

# %% MARK: Aggregate Data
ss.data = heat_load
if 'Solarthermie' in ss.units:
    ss.data['solar_heat_flow'] = solar_heat_flow['solar_heat_flow']
if any(unit in ss.units for unit in el_units):
    ss.data['el_spot_price'] = el_prices['el_spot_price']
    ss.data['ef_om'] = el_em['ef_om']
if any(unit in ss.units for unit in gas_units):
    ss.data['gas_price'] = gas_prices['gas_price']
    ss.data['co2_price'] = co2_prices['co2_price']
ss.data.set_index('Date', inplace=True, drop=True)

# %% MARK: Sonstiges
with tab_misc:
    st.markdown(
        (
            '<small>*In diesem Tab sind sonstige Parameter zu definieren. Dazu '
            'gehören wirtschaftliche sowie optimierungsspezifische Parameter. '
            'Für die Dauer der Optimierung ist die Wahl des Solvers und der '
            'MIP Gap entscheidend. Zudem ist es möglich die maximale '
            'Simulationsdauer zu begrenzen.*</small>'
        ),
        unsafe_allow_html=True
    )
    st.header('Sonstige Parameter')

    col_econ, col_opt = st.columns([1, 1], gap='large')

    col_econ.subheader('Wirtschaft')

    init_ss_widget(
        widget_key='num_input_capital_interest',
        ss_variable='capital_interest',
        default_value=ss.param_opt['capital_interest']*100
    )
    ss.capital_interest = col_econ.number_input(
        'Kapitalzins in %',
        help=ss.tt['capital_interest'],
        key='num_input_capital_interest'
        )
    ss.param_opt['capital_interest'] = ss.capital_interest / 100

    init_ss_widget(
        widget_key='num_input_lifetime',
        ss_variable='lifetime',
        default_value=ss.param_opt['lifetime']
    )
    ss.lifetime = col_econ.number_input(
        'Betrachtungsdauer in Jahre',
        help=ss.tt['lifetime'],
        key='num_input_lifetime'
        )
    ss.param_opt['lifetime'] = ss.lifetime

    init_ss_widget(
        widget_key='num_input_energy_tax',
        ss_variable='energy_tax',
        default_value=ss.param_opt['energy_tax']
    )
    ss.energy_tax = col_econ.number_input(
        'Energiesteuer in €/MWh',
        help=ss.tt['energy_tax'],
        key='num_input_energy_tax'
        )
    ss.param_opt['energy_tax'] = ss.energy_tax

    init_ss_widget(
        widget_key='num_input_vNNE',
        ss_variable='vNNE',
        default_value=ss.param_opt['vNNE']
    )
    ss.vNNE = col_econ.number_input(
        'Vermiedene Netznutzungsentgelte in €/MWh',
        help=ss.tt['vNNE'],
        key='num_input_vNNE'
        )
    ss.param_opt['vNNE'] = ss.vNNE

    col_opt.subheader('Optimierung')

    init_ss_widget(
        widget_key='select_solver',
        ss_variable='solver',
        default_value='HiGHS'
    )
    ss.solver = col_opt.selectbox(
        'Solver', options=solvers, help=ss.tt['solver'],
        key='select_solver'
        )
    ss.param_opt['Solver'] = ss.solver

    if ss.param_opt['Solver'] == 'HiGHS':
        if not check_available_solvers('appsi_highs'):
            col_opt.error(
                'Der Solver `HiGHS` ist auf diesem System nicht verfügbar. '
                + 'Bitte verwenden Sie einen anderen Solver.'
                )
    else:
        if not check_available_solvers(ss.param_opt['Solver'].lower()):
            col_opt.error(
                f'Der Solver `{ss.param_opt["Solver"]}` ist auf diesem System '
                + 'nicht verfügbar. Bitte verwenden Sie einen anderen Solver.'
                )

    init_ss_widget(
        widget_key='num_input_MIPGap',
        ss_variable='MIPGap',
        default_value=ss.param_opt['MIPGap']*100
    )
    ss.MIPGap = col_opt.number_input(
        'MIP Gap in %',
        help=ss.tt['MIPGap'],
        key='num_input_MIPGap'
        )
    ss.param_opt['MIPGap'] = ss.MIPGap / 100

    init_ss_widget(
        widget_key='ToggleTimeLimit',
        ss_variable='is_time_limited',
        default_value=False
    )
    ss.is_time_limited = col_opt.toggle(
        'Simulationsdauer begrenzen',
        help=ss.tt['ToggleTimeLimit'],
        key='ToggleTimeLimit'
        )
    if ss.is_time_limited:
        init_ss_widget(
            widget_key='num_input_TimeLimit',
            ss_variable='TimeLimit',
            default_value=10
        )
        ss.TimeLimit = col_opt.number_input(
            'Zeitlimit in Minuten',
            key='num_input_TimeLimit'
            )
        ss.param_opt['TimeLimit'] = ss.TimeLimit * 60
    else:
        ss.param_opt['TimeLimit'] = None

    st.markdown('''---''')

    with st.container(border=True):
        st.page_link(
            'pages/01_Optimierung.py', label='**Zur Optimierung**',
            icon='📝', width='stretch'
            )

# %%: Troubleshooting
# The check uses the data of the optimization, i.e. the time series of this
# page or of an uploaded energy system, with the same index for all columns
Q_tot_max = 0
residual_heat_demand = ss.data['heat_demand'].copy()
solar_heat_flow_opt = ss.data.get('solar_heat_flow', 0)
for unit, unit_params in ss.param_units.items():
    unit_cat = unit.rstrip('0123456789')
    if unit_params['invest_mode']:
        if unit_cat not in ['sol', 'tes']:
            Q_tot_max += unit_params['cap_max']
        elif unit_cat == 'sol':
            residual_heat_demand -= unit_params['A_max'] * solar_heat_flow_opt
        elif unit_cat == 'tes':
            Q_tot_max += unit_params['Q_max'] * unit_params['Q_out_to_cap']
    else:
        if unit_cat not in ['sol', 'tes']:
            Q_tot_max += unit_params['cap_N']
        elif unit_cat == 'sol':
            residual_heat_demand -= unit_params['A_N'] * solar_heat_flow_opt
        elif unit_cat == 'tes':
            Q_tot_max += unit_params['Q_N'] * unit_params['Q_out_to_cap']

if Q_tot_max != 0:
    if residual_heat_demand.max() > Q_tot_max:
        placeholder_infeasable.error(
            'Die gewählten Wärmeanlagen genügen nicht um den maximalen '
            + 'Wärmebedarf zu decken. Mögliche Ansätze zur Lösung des '
            + 'Problems könnten sein:\n\n'
            + '- Erhöhe die installierte oder maximal zu installierende'
            + ' Leistung der Anlagen\n\n'
            + '- Füge andere Anlagen hinzu oder erhöhe die Anzahl der '
            + 'vorhandenen Anlagen\n\n'
            + '- Füge einen Wärmespeicher hinzu'
            )

# %% MARK: Footer
icon_path = os.path.join(os.path.dirname(__file__), '..', 'img', 'icons')
icon_base64s = load_icon_base64s(icon_path)

footer(icon_base64s)
