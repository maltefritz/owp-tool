"""Tests for the energy system page ``pages/00_Energiesystem.py``.

The page runs from the installed package. CI installs the package
regularly, so these tests check what the built package ships.
"""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import owp_tool

PKG_DIR = Path(owp_tool.__file__).parent


@pytest.mark.parametrize('lifetime, interest, expected', [
    (0, -5.0, (1, 0.0)),
    (150, 150.0, (100, 1.0)),
])
def test_economic_parameters_are_clamped_to_widget_bounds(
        monkeypatch, lifetime, interest, expected):
    """Values outside of the widget bounds are set to the nearest bound.

    Such values reach the session state without the widget, e.g. from an
    older saved energy system. A lifetime of 0 years would otherwise divide
    by zero in the optimization.
    """
    # streamlit run puts the folder of the main script on the import path
    monkeypatch.syspath_prepend(str(PKG_DIR))
    at = AppTest.from_file(str(PKG_DIR / 'Home.py'), default_timeout=60)
    at.run()
    at.session_state['lifetime'] = lifetime
    at.session_state['capital_interest'] = interest
    at.switch_page('pages/00_Energiesystem.py').run()

    assert not at.exception
    param_opt = at.session_state['param_opt']
    assert (param_opt['lifetime'], param_opt['capital_interest']) == expected
