from decimal import Decimal
import csv
from pathlib import Path


def test_components_reconcile_with_chess_combo_totals():
    root = Path(__file__).resolve().parents[1]
    with (root / 'combo_hectolitros.csv').open(encoding='utf-8-sig', newline='') as f:
        totals = {r['codigo']: Decimal(r['hl_por_combo']) for r in csv.DictReader(f)
                  if 'DDV_Composicion_30_Combos.xlsx' in r['nota']}
    with (root / 'combo_componentes.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = [r for r in csv.DictReader(f) if r['codigo'] in totals]
    assert len(totals) == 30
    assert len(rows) == len({(r['codigo'], r['articulo_componente']) for r in rows}) == 91
    for code, volume in totals.items():
        assert volume == sum(Decimal(r['hl_por_combo']) for r in rows if r['codigo'] == code)
    assert totals['900528'] == Decimal('0.07986')
    assert totals['900512'] == Decimal('0.568')
    assert totals['900548'] == Decimal('11.352')
    assert next(Decimal(r['hl_por_combo']) for r in rows
                if r['codigo'] == '900512' and r['articulo_componente'] == '31206') == Decimal('0.0568')
