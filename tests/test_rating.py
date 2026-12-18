from coachcs.metrics.rating import hltv_rating_approx, player_rating
from coachcs.roster import roster


def test_rating_formula_exact():
    # reconstrução conhecida do Rating 2.0:
    # impact = 2.13*kpr + 0.42*apr - 0.41
    # rating = 0.0073*KAST + 0.3591*kpr - 0.5329*dpr + 0.2372*impact + 0.0032*adr + 0.1587
    # KAST em pontos percentuais (70.0). Valor conferido à mão = 1.0970606 → 1.10.
    r = hltv_rating_approx(kast_pct=70.0, kpr=0.70, dpr=0.65, adr=80.0, apr=0.10)
    assert round(r, 2) == 1.10


def test_player_rating_plausible(demo):
    r = player_rating(demo, roster(demo)[0].steamid)
    assert 0.0 <= r <= 3.0
