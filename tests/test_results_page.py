"""Tests for the results page ``pages/02_Simulationsergebnisse.py``.

The page runs from the installed package. CI installs the package
regularly, so these tests check what the built package ships.
"""
from pathlib import Path

from streamlit.testing.v1 import AppTest

import owp_tool

PKG_DIR = Path(owp_tool.__file__).parent


def test_results_page_with_ten_units_of_a_type(monkeypatch):
    """Units numbered 10 or higher are shown like any other unit.

    The page and the report look up the color of a unit by its type without
    the number, also if the number has two digits. Gas boiler 10 is the
    cheapest one, so that it produces heat and appears in the results.
    """
    # streamlit run puts the folder of the main script on the import path
    monkeypatch.syspath_prepend(str(PKG_DIR))
    at = AppTest.from_file(str(PKG_DIR / 'Home.py'), default_timeout=120)
    at.run()
    at.switch_page('pages/00_Energiesystem.py').run()
    at.multiselect(key='units_multiselect').set_value(['Gaskessel']).run()
    at.number_input(key='nr_unitsGaskessel').set_value(10).run()
    at.number_input(key='input_gb10_op_cost_var').set_value(0.0).run()

    data = at.session_state['data'].iloc[:24].copy()
    param_opt = dict(at.session_state['param_opt'])
    param_opt.update({'Solver': 'HiGHS', 'TimeLimit': 30, 'MIPGap': 0.05})
    at.switch_page('pages/01_Optimierung.py')
    at.session_state['data'] = data
    at.session_state['param_opt'] = param_opt
    at.run()
    [b for b in at.button if 'Optimierung starten' in b.label][0].click().run()
    at.switch_page('pages/02_Simulationsergebnisse.py').run()

    assert not at.exception
    shown_units = [
        option for multiselect in at.multiselect
        for option in multiselect.options
    ]
    assert 'Gaskessel 10' in shown_units, 'gas boiler 10 produces heat'

    # The report draws units without a known color in grey
    from reporting import generate_html_report
    html = generate_html_report(
        energy_system=at.session_state['energy_system'],
        overview_caps=at.session_state['overview_caps'],
        param_units=at.session_state['param_units'],
        param_opt=at.session_state['param_opt'],
        unit_inputs=at.session_state['unit_inputs'],
        img_path=str(PKG_DIR / 'img'),
    )
    assert '#999999' not in html
