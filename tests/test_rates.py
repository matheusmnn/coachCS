from coachcs.metrics.rates import round_rates
from coachcs.roster import roster


def test_round_rates_consistent(demo):
    r = round_rates(demo, roster(demo)[0].steamid)
    assert r.rounds >= 1
    assert r.adr >= 0.0
    assert 0.0 <= r.survival_pct <= 1.0
    assert set(r.multikills) == {2, 3, 4, 5}
    assert all(v >= 0 for v in r.multikills.values())
