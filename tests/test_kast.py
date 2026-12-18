import pandas as pd

from coachcs.metrics.kast import kast, was_traded
from coachcs.roster import roster


def test_was_traded_window():
    # morte do jogador no tick 100; matador "A" morre no tick 220; tickrate 64.
    deaths = pd.DataFrame([
        {"tick": 100, "attacker_steamid": "A", "user_steamid": "ME"},
        {"tick": 220, "attacker_steamid": "X", "user_steamid": "A"},
    ])
    # 220-100 = 120 ticks ≈ 1.9 s < 5 s → trocado
    assert was_traded(100, "A", deaths, tickrate=64, window_s=5.0) is True
    # janela de 1 s = 64 ticks; 120 > 64 → não trocado
    assert was_traded(100, "A", deaths, tickrate=64, window_s=1.0) is False


def test_kast_ranges(demo):
    k = kast(demo, roster(demo)[0].steamid)
    assert 0 <= k.kast_rounds <= k.rounds
    assert 0.0 <= k.kast_pct <= 1.0
    assert k.assists >= 0
