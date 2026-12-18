from __future__ import annotations

from dataclasses import dataclass

from ..demo import Demo
from ..roster import resolve_player


@dataclass
class Accuracy:
    kills: int
    deaths: int
    kd: float
    headshots: int
    hs_pct: float | None  # None quando kills == 0


def accuracy(demo: Demo, who: str) -> Accuracy:
    steamid = resolve_player(demo, who).steamid
    d = demo.all_deaths()
    as_attacker = d[d["attacker_steamid"].astype(str) == steamid]
    kills = int(len(as_attacker))
    headshots = int(as_attacker["headshot"].fillna(False).astype(bool).sum())
    deaths = int(len(d[d["user_steamid"].astype(str) == steamid]))
    kd = kills / max(deaths, 1)
    hs_pct = (headshots / kills) if kills > 0 else None
    return Accuracy(kills=kills, deaths=deaths, kd=kd, headshots=headshots, hs_pct=hs_pct)
