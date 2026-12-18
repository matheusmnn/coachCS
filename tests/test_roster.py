import pytest

from coachcs import PlayerNotFound
from coachcs.roster import resolve_player, roster


def test_roster_and_resolve(demo):
    players = roster(demo)
    assert len(players) >= 2
    p = players[0]
    assert resolve_player(demo, p.steamid).steamid == p.steamid
    assert resolve_player(demo, p.name).steamid == p.steamid


def test_resolve_unknown_raises(demo):
    with pytest.raises(PlayerNotFound):
        resolve_player(demo, "000000000")
