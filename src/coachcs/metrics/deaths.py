from __future__ import annotations

from dataclasses import dataclass, field

from ..demo import Demo
from ..roster import resolve_player
from ..rounds import live_rounds, round_number_of_tick

# Mapa arma -> balde de causa de morte. Default "outro".
_BUCKETS = {
    # granada (inclui dano de fogo de molotov/incendiária)
    "hegrenade": "granada",
    "inferno": "granada",
    "molotov": "granada",
    "incgrenade": "granada",
    # rifles
    "ak47": "rifle",
    "m4a1": "rifle",
    "m4a1_silencer": "rifle",
    "m4a4": "rifle",
    "galilar": "rifle",
    "famas": "rifle",
    "aug": "rifle",
    "sg556": "rifle",
    "sg553": "rifle",
    # snipers
    "awp": "sniper",
    "ssg08": "sniper",
    "scar20": "sniper",
    "g3sg1": "sniper",
    # pistolas
    "glock": "pistol",
    "usp_silencer": "pistol",
    "hkp2000": "pistol",
    "p2000": "pistol",
    "deagle": "pistol",
    "revolver": "pistol",
    "p250": "pistol",
    "tec9": "pistol",
    "fiveseven": "pistol",
    "cz75a": "pistol",
    "elite": "pistol",
}


def bucket_for_weapon(weapon: str) -> str:
    return _BUCKETS.get(weapon, "outro")


_ALL_BUCKETS = ("rifle", "pistol", "sniper", "granada", "outro")


@dataclass
class DeathsByCause:
    total: int
    by_bucket: dict[str, int]
    grenade_round_numbers: list[int] = field(default_factory=list)


def deaths_by_cause(demo: Demo, who: str) -> DeathsByCause:
    steamid = resolve_player(demo, who).steamid
    deaths = demo.all_deaths()
    mine = deaths[deaths["user_steamid"].astype(str) == steamid]
    rounds = live_rounds(demo)

    by_bucket = {b: 0 for b in _ALL_BUCKETS}
    grenade_rounds: list[int] = []
    for _, row in mine.iterrows():
        bucket = bucket_for_weapon(str(row["weapon"]))
        by_bucket[bucket] += 1
        if bucket == "granada":
            rn = round_number_of_tick(rounds, int(row["tick"]))
            if rn is not None:
                grenade_rounds.append(rn)
    return DeathsByCause(
        total=int(len(mine)), by_bucket=by_bucket, grenade_round_numbers=grenade_rounds
    )
