from datetime import date
from types import SimpleNamespace

import pandas as pd
import pytest

import app


@pytest.mark.parametrize('day,weight', [(7,1), (8,1), (24,0.5), (25,0), (26,0), (31,0.5), (5,0.5), (6,0)])
def test_december_operational_weights(day, weight):
    holidays = app.argentina_holidays_for_years([2026])
    assert app.selling_day_weight(pd.Timestamp(2026,12,day),holidays) == weight


@pytest.mark.parametrize('library_available', [True,False])
def test_december_total_and_elapsed_days(monkeypatch, library_available):
    calendar = SimpleNamespace(country_holidays=lambda *a,**kw: {
        date(2026,12,7):'Tourism',date(2026,12,8):'Holiday',date(2026,12,25):'Christmas'})
    monkeypatch.setattr(app,'holidays',calendar if library_available else None)
    assert app.selling_days_in_month(pd.Timestamp('2026-12-07')) == 22.5
    assert app.weighted_selling_days(pd.Timestamp('2026-12-01'),pd.Timestamp('2026-12-07')) == 5.5
    assert pd.Timestamp('2026-12-07') not in app.argentina_holidays_for_years([2026])
    assert pd.Timestamp('2026-12-08') not in app.argentina_holidays_for_years([2026])
    assert app.weighted_selling_days(pd.Timestamp('2026-12-01'),pd.Timestamp('2026-12-08')) == 6.5
    assert app.projected_month_trend(650, pd.Timestamp('2026-12-08')) == 2250


def test_overrides_do_not_change_other_years():
    assert app.selling_day_weight(pd.Timestamp('2027-12-24'),set()) == 1
    assert app.selling_day_weight(pd.Timestamp('2027-12-31'),set()) == 1
