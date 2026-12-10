import ast
import re
import unittest
from pathlib import Path

import pandas as pd
from promotores_kpi_dashboard.combo_catalog import component_sales
from promotores_kpi_dashboard.dashboard_data import sin_alcohol_mask


APP_FILE = Path(__file__).resolve().parents[1] / "promotores_kpi_dashboard" / "app.py"
FUNCTIONS = {"sku_269_mask", "innovations_core_mask", "sku_selection_mask", "selected_combo_descriptions", "water_combo_mask", "beer_combo_mask", "nabs_combo_mask", "latones_combo_mask"}
tree = ast.parse(APP_FILE.read_text(encoding="utf-8"))
module = ast.Module(
    body=[node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in FUNCTIONS],
    type_ignores=[],
)
namespace = {"pd": pd, "re": re, "COMBO_OPTION_PREFIX": "COMBO/PROMO: ", "component_sales": component_sales, "sin_alcohol_mask": sin_alcohol_mask}
exec(compile(module, str(APP_FILE), "exec"), namespace)


class Sku269Tests(unittest.TestCase):
    def test_brahma_quilmes_and_combo_but_not_other_269(self):
        sales = pd.DataFrame([
            ("15624", "BRAHMA CAN 4X6 269", "BRAHMA", "CERVEZAS"),
            ("63068", "QUILMES CLASICA CAN 4X6 269CC", "QUILMES CLASICA", "CERVEZAS"),
            ("900473", "COMBO BRAH&QUIL 269 CC SUR", "", ""),
            ("31073", "PDT TONICA CAN 4X6 269CC", "PASO DE LOS TOROS", "GASEOSAS"),
            ("31434", "BRAHMA CAN 4X4 710CC", "BRAHMA", "CERVEZAS"),
            ("900460", "COMBO LITRO BRAHMA Y QUILMES", "", ""),
        ], columns=["articulo_codigo", "articulo_descripcion", "marca", "division"])
        sales["producto"] = sales["articulo_descripcion"]
        sales["marca_unificada"] = sales["marca"]
        sales["sku_search_text"] = sales["articulo_descripcion"]
        expected = [True, True, True, False, False, False]
        self.assertEqual(namespace["sku_269_mask"](sales).tolist(), expected)
        self.assertEqual(namespace["sku_selection_mask"](sales, ["269 TODOS"]).tolist(), expected)

    def test_confirmed_combo_components_match_brand_and_caliber(self):
        sales = pd.DataFrame({
            "articulo_codigo": ["900503", "900505", "900999"],
            "articulo_descripcion": ["PROMO SIN DETALLE"] * 3,
            "producto": ["PROMO SIN DETALLE"] * 3,
            "marca": [""] * 3,
            "marca_unificada": [""] * 3,
            "sku_search_text": ["PROMO SIN DETALLE"] * 3,
        })
        select = namespace["sku_selection_mask"]
        self.assertEqual(select(sales, ["PURE GOLD TODOS"]).tolist(), [True, False, False])
        self.assertEqual(select(sales, ["RED BULL TODOS"]).tolist(), [False, True, False])

    def test_combo_900484_counts_for_sin_alcohol(self):
        sales = pd.DataFrame({
            "articulo_codigo": ["900484", "900999"],
            "articulo_descripcion": ["Copia COMBO 0.0 KT (JUNIO)", "OTRO COMBO"],
            "producto": ["", ""],
            "marca": ["", ""],
            "marca_unificada": ["", ""],
            "sku_search_text": ["COPIA COMBO 0.0 KT JUNIO", "OTRO COMBO"],
        })
        self.assertEqual(namespace["sku_selection_mask"](sales, ["SIN ALCOHOL TODOS"]).tolist(), [True, False])

    def test_combo_900488_counts_for_each_confirmed_brand(self):
        sales = pd.DataFrame({
            "articulo_codigo": ["900517", "900488"],
            "articulo_descripcion": ["COMBO BRAH&QUIL 269 cc SUR", "Copia COMBO BRAH&QUIL 269 cc SUR"],
            "producto": ["", ""],
            "marca": ["", ""],
            "marca_unificada": ["", ""],
            "sku_search_text": ["COMBO BRAH&QUIL 269 CC SUR", "COPIA COMBO BRAH&QUIL 269 CC SUR"],
        })
        select = namespace["sku_selection_mask"]
        self.assertEqual(select(sales, ["BRAHMA TODOS"]).tolist(), [True, True])
        self.assertEqual(select(sales, ["QUILMES TODOS"]).tolist(), [True, True])

    def test_innovations_core_includes_ft_without_changing_269(self):
        sales = pd.DataFrame({
            "articulo_codigo": ["63068", "32471", "900516", "900489", "31434"],
            "articulo_descripcion": [
                "QUILMES CLASICA CAN 4X6 269CC",
                "BRAHMA FT LIMON CAN 4X6 473CC",
                "COMBO BRAHMA FT",
                "Copia COMBO BRAHMA FT",
                "BRAHMA CAN 4X4 710CC",
            ],
            "marca": ["QUILMES CLASICA", "BRAHMA FT LIMON", "", "", "BRAHMA"],
            "marca_unificada": ["QUILMES CLASICA", "BRAHMA FT LIMON", "", "", "BRAHMA"],
            "producto": ["", "", "", "", ""],
        })
        sales["sku_search_text"] = sales["articulo_descripcion"]
        select = namespace["sku_selection_mask"]
        self.assertEqual(select(sales, ["269 TODOS"]).tolist(), [True, False, False, False, False])
        self.assertEqual(select(sales, ["INNOVACIONES CORE TODOS"]).tolist(), [True, True, True, True, False])

    def test_andes_origen_group_excludes_eco_de_los_andes(self):
        sales = pd.DataFrame({
            "articulo_codigo": ["31206", "900481", "2439", "900444"],
            "articulo_descripcion": ["ANDES ORIGEN RUBIA 710", "COMBO LATONES MIX", "ECO DE LOS ANDES AGUA", "COMBO ECO ANDES AGUA"],
            "producto": ["", "", "", ""],
            "marca": ["ANDES ORIGEN RUBIA", "", "AGUAS ECO", ""],
            "marca_unificada": ["ANDES ORIGEN", "", "ECO DE LOS ANDES", ""],
            "sku_search_text": ["ANDES ORIGEN RUBIA 710", "COMBO LATONES MIX", "ECO DE LOS ANDES AGUA", "COMBO ECO ANDES AGUA"],
        })
        self.assertEqual(namespace["sku_selection_mask"](sales, ["ANDES ORIGEN TODOS"]).tolist(), [True, True, False, False])


if __name__ == "__main__":
    unittest.main()
