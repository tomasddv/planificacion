from io import StringIO
from functools import lru_cache
from pathlib import Path
import re
from time import time
from urllib.request import urlopen
import unicodedata

import pandas as pd


CATALOG_URL = "https://raw.githubusercontent.com/tomasddv/caffitastream/main/combo_componentes.csv"
LOCAL_CATALOG = Path(__file__).with_name("combo_componentes.csv")
COLUMNS = {"codigo", "articulo_componente", "descripcion", "marca", "calibre", "division", "unidad_negocio"}


@lru_cache(maxsize=2)
def _load_combo_catalog(refresh_bucket: int) -> pd.DataFrame:
    try:
        with urlopen(CATALOG_URL, timeout=5) as response:
            source = StringIO(response.read().decode("utf-8-sig"))
            catalog = pd.read_csv(source, dtype=str).fillna("")
        if not COLUMNS.issubset(catalog.columns):
            raise ValueError("Catalogo remoto incompleto")
    except (OSError, UnicodeError, ValueError):
        catalog = pd.read_csv(LOCAL_CATALOG, dtype=str).fillna("")
    if not COLUMNS.issubset(catalog.columns):
        raise ValueError("El catalogo de combos no tiene las columnas esperadas")
    return catalog.drop_duplicates(["codigo", "articulo_componente"])


def load_combo_catalog() -> pd.DataFrame:
    return _load_combo_catalog(int(time() // 600))


def component_mask(ventas: pd.DataFrame, selected_codes: set[str]) -> pd.Series:
    if not selected_codes:
        return pd.Series(False, index=ventas.index)
    catalog = load_combo_catalog()
    combo_codes = catalog.loc[catalog["articulo_componente"].isin(selected_codes), "codigo"]
    return ventas["articulo_codigo"].astype(str).isin(combo_codes)


def _combo_name(value: str) -> tuple[str, bool]:
    name = unicodedata.normalize("NFKD", str(value)).encode("ascii", "ignore").decode("ascii").upper()
    name = re.sub(r"[^A-Z0-9]+", " ", name).strip()
    is_copy = False
    while name.startswith("COPIA "):
        name = name[6:].strip()
        is_copy = True
    return name, is_copy


def component_sales(ventas: pd.DataFrame | None = None) -> pd.DataFrame:
    catalog = load_combo_catalog().copy()
    if ventas is not None and not ventas.empty:
        sold = ventas.reindex(columns=["articulo_codigo", "articulo_descripcion"], fill_value="").drop_duplicates().copy()
        sold["name_copy"] = sold["articulo_descripcion"].map(_combo_name)
        sold["name"] = sold["name_copy"].str[0]
        sold["is_copy"] = sold["name_copy"].str[1]
        known = sold[sold["articulo_codigo"].isin(catalog["codigo"]) & ~sold["is_copy"]]
        originals = known.groupby("name")["articulo_codigo"].agg(lambda codes: set(codes))
        unique = {name: next(iter(codes)) for name, codes in originals.items() if name and len(codes) == 1}
        copies = sold[sold["is_copy"] & ~sold["articulo_codigo"].isin(catalog["codigo"])].copy()
        copies["original"] = copies["name"].map(unique)
        copies = copies.dropna(subset=["original"])[["articulo_codigo", "original"]].drop_duplicates()
        # A code is inherited only when all its sold names resolve to the same original.
        unambiguous = copies.groupby("articulo_codigo")["original"].nunique()
        copies = copies[copies["articulo_codigo"].isin(unambiguous[unambiguous.eq(1)].index)]
        inherited = copies.merge(catalog, left_on="original", right_on="codigo", how="inner")
        if not inherited.empty:
            inherited["codigo"] = inherited["articulo_codigo"]
            catalog = pd.concat([catalog, inherited[catalog.columns]], ignore_index=True)
    catalog = catalog.rename(columns={
        "articulo_componente": "articulo_codigo",
        "descripcion": "articulo_descripcion",
    }).copy()
    catalog["producto"] = catalog["articulo_descripcion"]
    catalog["marca_unificada"] = catalog["marca"]
    catalog["calibre_unificado"] = catalog["calibre"]
    catalog["sku_search_text"] = catalog[["articulo_descripcion", "marca", "calibre"]].agg(" ".join, axis=1).str.upper()
    return catalog
