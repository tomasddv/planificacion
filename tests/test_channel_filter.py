import pandas as pd

from promotores_kpi_dashboard.dashboard_data import (
    build_route_days,
    build_route_groups,
    channel_from_subchannel,
    load_client_channels,
)


def test_channel_classification():
    assert channel_from_subchannel("AUTOSERVICIO IND") == "AS"
    assert channel_from_subchannel("ALMACEN AUTOSERV") == "AS"
    assert channel_from_subchannel("KIOSCO/MAXIKIOSC") == "K+T"
    assert channel_from_subchannel("ALMACEN") == "K+T"
    assert channel_from_subchannel("REG RESTAURANTE") == "REF"
    assert channel_from_subchannel("REG BAR") == "REF"
    assert channel_from_subchannel("CLIE PEOPLE") == ""


def test_report_channels_reach_both_route_views(tmp_path):
    report = pd.DataFrame({
        "Cliente": ["101", "102", "103"],
        "Descripcion subcanal": ["AUTOSERVICIO IND", "KIOSCO VENTANA", "REG BAR"],
    })
    path = tmp_path / "reporte de clientes.xlsx"
    report.to_excel(path, index=False)
    channels = load_client_channels(path)
    routes = pd.DataFrame({
        "vendedor": ["7"] * 3,
        "ruta": ["1"] * 3,
        "cliente": ["101", "102", "103"],
        "razon_social": ["A", "B", "C"],
        "lu": ["X"] * 3,
        "ma": [""] * 3,
        "mi": [""] * 3,
        "ju": [""] * 3,
        "vi": [""] * 3,
        "sa": [""] * 3,
        "do": [""] * 3,
    }).merge(channels, on="cliente", how="left")
    promoters = pd.DataFrame({"vendedor": ["7"], "promotor": ["PROMOTOR"]})
    grouped = build_route_groups(routes, promoters)
    daily = build_route_days(routes, [pd.Timestamp("2026-12-14")], promoters)

    assert grouped.set_index("cliente")["canal"].to_dict() == {"101": "AS", "102": "K+T", "103": "REF"}
    assert daily.set_index("cliente")["canal"].to_dict() == {"101": "AS", "102": "K+T", "103": "REF"}
