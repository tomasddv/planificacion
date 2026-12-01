import pandas as pd

from app import business_window_stats


def test_business_windows_share_total_dates_including_days_without_sales():
    df = pd.DataFrame({'fecha': pd.to_datetime(['2026-11-30', '2026-12-01', '2026-12-01']),
                       'unidad_negocio': ['CZA', 'CZA', 'UNG'], 'hl': [20, 40, 10]})
    daily = df.groupby('fecha', as_index=False)['hl'].sum()
    result = business_window_stats(df, daily, pd.Timestamp('2026-12-01'))
    assert result[7]['CZA'] == {'promedio': 30, 'mediana': 30}
    assert result[7]['UNG'] == {'promedio': 5, 'mediana': 5}


def test_missing_business_is_not_zero_and_future_sales_are_excluded():
    df = pd.DataFrame({'fecha': pd.to_datetime(['2026-11-30', '2026-12-02']),
                       'unidad_negocio': ['CZA', 'UNG'], 'hl': [20, 100]})
    daily = df.groupby('fecha', as_index=False)['hl'].sum()
    result = business_window_stats(df, daily, pd.Timestamp('2026-12-01'))
    assert result[7]['CZA']['promedio'] == 20
    assert pd.isna(result[7]['UNG']['promedio'])
