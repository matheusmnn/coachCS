from coachcs.metrics.utility import utility_usage
from coachcs.roster import roster


def test_utility_usage(demo):
    u = utility_usage(demo, roster(demo)[0].steamid)
    assert u.thrown_total == sum(u.thrown.values())
    assert u.per_round >= 0.0
    assert u.he_damage >= 0
    assert set(u.thrown) == {"he", "flash", "smoke", "molotov"}
