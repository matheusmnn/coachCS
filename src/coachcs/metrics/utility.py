from __future__ import annotations

from dataclasses import dataclass

from ..demo import Demo
from ..roster import resolve_player
from ..rounds import live_rounds

# weapon_fire usa prefixo "weapon_"; mapeia para o tipo de utility.
_THROW_MAP = {
    "weapon_hegrenade": "he",
    "weapon_flashbang": "flash",
    "weapon_smokegrenade": "smoke",
    "weapon_molotov": "molotov",
    "weapon_incgrenade": "molotov",
}


@dataclass
class UtilityUsage:
    thrown: dict[str, int]
    thrown_total: int
    per_round: float
    he_damage: int


def utility_usage(demo: Demo, who: str) -> UtilityUsage:
    steamid = resolve_player(demo, who).steamid

    thrown = {"he": 0, "flash": 0, "smoke": 0, "molotov": 0}
    fires = demo.events("weapon_fire")
    mine = fires[fires["user_steamid"].astype(str) == steamid]
    for w in mine["weapon"].astype(str):
        kind = _THROW_MAP.get(w)
        if kind is not None:
            thrown[kind] += 1
    thrown_total = sum(thrown.values())

    rounds = max(len(live_rounds(demo)), 1)
    per_round = thrown_total / rounds

    hurt = demo.events("player_hurt")
    he_hits = hurt[
        (hurt["attacker_steamid"].astype(str) == steamid)
        & (hurt["weapon"].astype(str) == "hegrenade")
    ]
    he_damage = int(he_hits["dmg_health"].fillna(0).sum())

    return UtilityUsage(
        thrown=thrown,
        thrown_total=thrown_total,
        per_round=per_round,
        he_damage=he_damage,
    )
