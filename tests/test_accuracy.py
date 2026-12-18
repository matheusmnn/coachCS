from coachcs.metrics.accuracy import accuracy
from coachcs.roster import roster


def test_accuracy_ranges(demo):
    a = accuracy(demo, roster(demo)[0].steamid)
    assert a.kills >= 0 and a.deaths >= 0
    assert a.headshots <= a.kills
    assert a.hs_pct is None or 0.0 <= a.hs_pct <= 1.0
    if a.kills == 0:
        assert a.hs_pct is None  # sem divisão por zero
