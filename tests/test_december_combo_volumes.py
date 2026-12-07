import pandas as pd
import pytest

from app import PROJECT_ROOT


@pytest.mark.parametrize('code,total',[(900520,0.12),(900530,0.09),(900535,0.09),(900526,0.41)])
def test_validated_caffita_component_volumes_match_total(code,total):
    components=pd.read_csv(PROJECT_ROOT/'combo_componentes.csv')
    catalog=pd.read_csv(PROJECT_ROOT/'combo_hectolitros.csv')
    rows=components.loc[components.codigo.eq(code)]
    assert not rows.empty
    assert rows.hl_por_combo.notna().all()
    assert rows.hl_por_combo.sum()==pytest.approx(total)
    assert catalog.loc[catalog.codigo.eq(code),'hl_por_combo'].tolist()==pytest.approx([total])


def test_mixed_combo_keeps_water_out_of_ung():
    components=pd.read_csv(PROJECT_ROOT/'combo_componentes.csv')
    rows=components.loc[components.codigo.eq(900526)]
    totals=rows.groupby('unidad_negocio').hl_por_combo.sum()
    assert totals['AGUAS ECO']==pytest.approx(0.09)
    assert totals['UNG']==pytest.approx(0.32)
