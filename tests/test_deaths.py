from coachcs.metrics.deaths import bucket_for_weapon, deaths_by_cause
from coachcs.roster import roster


def test_grenade_bucket_maps_fire_and_he():
    assert bucket_for_weapon("hegrenade") == "granada"
    assert bucket_for_weapon("inferno") == "granada"  # dano de molotov/incendiária
    assert bucket_for_weapon("molotov") == "granada"
    assert bucket_for_weapon("ak47") == "rifle"
    assert bucket_for_weapon("algo_desconhecido") == "outro"


def test_deaths_by_cause_consistent(demo):
    players = roster(demo)
    d = deaths_by_cause(demo, players[0].steamid)
    assert d.total == sum(d.by_bucket.values())  # nada se perde
    assert d.total >= 0
    assert set(d.by_bucket) >= {"granada", "outro"}
