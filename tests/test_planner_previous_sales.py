import pandas as pd

import planificador_promotores as planner


def test_previous_sales_exact_dates_and_missing(monkeypatch):
    monkeypatch.setattr(planner, "focus_sales", lambda sales, focus: sales[sales["business"].eq(focus)])
    edited = pd.DataFrame([dict(promotor="MARIANO HERRERA", supervisor="CASCO HERNAN", objetivo=100, planificado=10)])
    days = pd.DataFrame([dict(supervisor="CASCO HERNAN", restan=5)])
    sales = pd.DataFrame([
        dict(promotor="MARIANO HERRERA", fecha=pd.Timestamp(date), hl=hl, business=business)
        for date, hl, business in [
            ("2026-12-17", 12, "CZA"), ("2026-12-17", -2, "CZA"),
            ("2026-12-17", 90, "UNG"), ("2026-12-24", 3, "CZA"),
        ]
    ])
    monkeypatch.setattr(planner, "sales_metrics", lambda *args: pd.DataFrame([
        dict(promotor="MARIANO HERRERA", real=3, media_real=5, acum_actual=13, acum_ant=10)
    ]))
    result = planner.build_focus_progress(edited, days, sales, "CZA", pd.Timestamp("2026-12-24"))
    assert result.iloc[0]["venta_7"] == 10
    assert pd.isna(result.iloc[0]["venta_14"])
    rendered = []
    monkeypatch.setattr(planner.st, "markdown", lambda text, **kwargs: rendered.append(text))
    planner.render_progress_table("CZA", result)
    assert "VENTA -7 DIAS" in rendered[0]
    assert "VENTA -14 DIAS" in rendered[0]
    assert "Sin datos" in rendered[0]
