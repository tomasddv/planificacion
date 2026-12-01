import pandas as pd

from app import (apply_dimension_filters, combine_current_with_history,
                 combine_monthly_history, historical_sales_files_in_folder, window_stats)


def test_december_windows_use_november_and_october():
    dates = pd.bdate_range('2026-10-01', '2026-11-30', freq='C', weekmask='Mon Tue Wed Thu Fri Sat')
    monthly = pd.DataFrame({'fecha': dates, 'hl': range(1, len(dates) + 1)})
    current = pd.DataFrame({'fecha': pd.to_datetime(['2026-12-01']), 'hl': [1000]})
    combined = combine_current_with_history(current, monthly)
    stats = window_stats(combined, pd.Timestamp('2026-12-01'))
    for days in (7, 14, 21, 28):
        expected = combined.tail(days)['hl']
        assert stats[days]['promedio'] == expected.mean()
        assert stats[days]['mediana'] == expected.median()
    assert len({stats[n]['promedio'] for n in stats}) == 4


def test_newer_archive_replaces_month_without_dropping_real_duplicate_rows():
    old = pd.DataFrame({'fecha': pd.to_datetime(['2026-10-30', '2026-11-02']), 'hl': [10, 999]})
    new = pd.DataFrame({'fecha': pd.to_datetime(['2026-11-02'] * 2), 'hl': [20, 20]})
    history = combine_monthly_history([old, new])
    assert history['hl'].tolist() == [10, 20, 20]
    current = pd.DataFrame({'fecha': pd.to_datetime(['2026-12-01']), 'hl': [30]})
    assert combine_current_with_history(current, history)['hl'].sum() == 80


def test_filters_and_cutoff_apply_to_monthly_windows():
    monthly = pd.DataFrame({'fecha': pd.to_datetime(['2026-11-28'] * 2),
                            'hl': [20, 900], 'unidad_negocio': ['CZA', 'UNG']})
    current = pd.DataFrame({'fecha': pd.to_datetime(['2026-12-01', '2026-12-02']),
                            'hl': [40, 500], 'unidad_negocio': ['CZA', 'CZA']})
    history = apply_dimension_filters(monthly, {'unidad_negocio': ['CZA']})
    combined = combine_current_with_history(current, history)
    assert window_stats(combined, pd.Timestamp('2026-12-01'))[7]['promedio'] == 30


def test_venta_noviembre_is_a_history_source_not_bultos(tmp_path):
    for name in ['venta noviembre.txt', 'ventadiaria.txt', 'ventadiaria bultos noviembre.txt']:
        (tmp_path / name).touch()
    found = historical_sales_files_in_folder(tmp_path, tmp_path / 'ventadiaria.txt')
    assert [path.name for path in found] == ['venta noviembre.txt']
