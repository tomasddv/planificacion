import os

import app


def test_missing_objectives_never_use_july_targets():
    result = app.default_objectives()
    assert result.empty
    assert list(result.columns) == ["seccion", "item", "OBJ VTAS"]


def test_current_objectives_preferred_over_newer_backup(tmp_path):
    current = tmp_path / "OBJETIVOS.xlsx"
    backup = tmp_path / "objetivos julio.xlsx"
    current.touch()
    backup.touch()
    os.utime(current, (1, 1))
    os.utime(backup, (2, 2))
    assert app.latest_objectives_file_in_folder(tmp_path) == current


def test_missing_objectives_invalidates_sales_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(app, "PROJECT_ROOT", tmp_path)
    target = tmp_path / ".cloud_data" / "planificacion"
    monkeypatch.setattr(app, "download_workbook_from_drive", lambda *args: False)
    target.mkdir(parents=True)
    (target / "ventadiaria.txt").write_text("sales")
    calls = []
    import gdown
    monkeypatch.setattr(app, "download_daily_from_drive", lambda *args: False)

    monkeypatch.setattr(gdown, "download", lambda **kwargs: calls.append(kwargs))
    monkeypatch.setattr(gdown, "download_folder", lambda **kwargs: [])
    app.resolve_google_drive_folder("TEST_OBJECTIVE_SOURCE", "planificacion")
    assert any(call.get("id") == app.DEFAULT_DRIVE_FILE_IDS["OBJETIVOS.xlsx"] for call in calls)
