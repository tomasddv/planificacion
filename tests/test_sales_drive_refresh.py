from types import SimpleNamespace

import app
import gdown


def test_refresh_prefers_current_inventory_id(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(app, "secret_or_env", lambda key, default: default)
    monkeypatch.setattr(app, "download_workbook_from_drive", lambda *args: False)
    monkeypatch.setattr(gdown, "download_folder", lambda **kw: [
        SimpleNamespace(id="older", path="venta noviembre.txt"),
        SimpleNamespace(id="live", path="ventadiaria.txt"),
    ])
    monkeypatch.setattr(gdown, "download", lambda **kw: None)
    calls = []

    def download(file_id, output):
        calls.append(file_id)
        output.write_bytes(b"Cod. Cliente\tCantidades Totales\n1\t1\n")
        return True

    monkeypatch.setattr(app, "download_daily_from_drive", download)
    target = app.resolve_google_drive_folder("DRIVE", "planificacion", force_refresh=True)
    assert calls == ["live"]
    assert (target / "ventadiaria.txt").is_file()


def test_failed_refresh_keeps_cached_actual(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "download_workbook_from_drive", lambda *args: False)
    monkeypatch.setattr(app, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(app, "secret_or_env", lambda key, default: default)
    target = tmp_path / ".cloud_data" / "planificacion"
    target.mkdir(parents=True)
    daily = target / "ventadiaria.txt"
    daily.write_bytes(b"Cod. Cliente\tCantidades Totales\n1\t1\n")
    original = daily.read_bytes()
    warnings = []
    monkeypatch.setattr(app.st.sidebar, "warning", warnings.append)
    monkeypatch.setattr(gdown, "download_folder", lambda **kw: [
        SimpleNamespace(id="live", path="ventadiaria.txt"),
    ])
    monkeypatch.setattr(gdown, "download", lambda **kw: None)
    monkeypatch.setattr(app, "download_daily_from_drive", lambda *args: False)
    assert app.resolve_google_drive_folder("DRIVE", "planificacion", force_refresh=True) == target
    assert daily.read_bytes() == original
    assert warnings
