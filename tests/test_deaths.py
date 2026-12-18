from coachcs.metrics.deaths import bucket_for_weapon


def test_grenade_bucket_maps_fire_and_he():
    assert bucket_for_weapon("hegrenade") == "granada"
    assert bucket_for_weapon("inferno") == "granada"  # dano de molotov/incendiária
    assert bucket_for_weapon("molotov") == "granada"
    assert bucket_for_weapon("ak47") == "rifle"
    assert bucket_for_weapon("algo_desconhecido") == "outro"
