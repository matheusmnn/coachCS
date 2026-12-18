from __future__ import annotations

from dataclasses import dataclass

from .demo import Demo
from .errors import PlayerNotFound


@dataclass
class Player:
    steamid: str
    name: str


def roster(demo: Demo) -> list[Player]:
    """Jogadores dos times T (2) e CT (3), deduplicados por steamid."""
    info = demo.player_info()
    players: list[Player] = []
    seen: set[str] = set()
    for _, row in info.iterrows():
        steamid = str(row["steamid"])
        if row.get("team_number") not in (2, 3):
            continue
        if steamid in seen:
            continue
        seen.add(steamid)
        players.append(Player(steamid=steamid, name=str(row["name"])))
    return players


def resolve_player(demo: Demo, who: str) -> Player:
    for p in roster(demo):
        if who == p.steamid or who == p.name:
            return p
    raise PlayerNotFound(f"nenhum jogador bate com '{who}'")
