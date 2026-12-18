from __future__ import annotations

from dataclasses import dataclass

from ..demo import Demo
from ..roster import resolve_player
from ..rounds import live_rounds, round_number_of_tick
from .accuracy import accuracy


@dataclass
class RoundRates:
    rounds: int
    adr: float
    kpr: float
    dpr: float
    survival_pct: float
    multikills: dict[int, int]  # 2..5 -> nº de rounds


def round_rates(demo: Demo, who: str) -> RoundRates:
    steamid = resolve_player(demo, who).steamid
    rounds_list = live_rounds(demo)
    n = max(len(rounds_list), 1)

    acc = accuracy(demo, who)
    kpr = acc.kills / n
    dpr = acc.deaths / n

    deaths = demo.all_deaths()

    # ADR: dano como atacante, com teto de 100 por vítima por round (estilo HLTV).
    hurt = demo.events("player_hurt")
    mine_hurt = hurt[hurt["attacker_steamid"].astype(str) == steamid].copy()
    total_capped = 0.0
    if len(mine_hurt) > 0:
        mine_hurt["rnd"] = mine_hurt["tick"].map(
            lambda t: round_number_of_tick(rounds_list, int(t))
        )
        # dano de warmup/entre-rounds (sem round) não conta pro ADR
        mine_hurt = mine_hurt[mine_hurt["rnd"].notna()]
        grouped = mine_hurt.groupby(["rnd", "user_steamid"])["dmg_health"].sum()
        total_capped = float(grouped.clip(upper=100).sum())
    adr = total_capped / n

    # Kills por round (atacante) -> survival e multikills.
    my_kills = deaths[deaths["attacker_steamid"].astype(str) == steamid]
    kills_per_round: dict[int, int] = {}
    for t in my_kills["tick"]:
        rn = round_number_of_tick(rounds_list, int(t))
        if rn is not None:
            kills_per_round[rn] = kills_per_round.get(rn, 0) + 1

    multikills = {2: 0, 3: 0, 4: 0, 5: 0}
    for k in kills_per_round.values():
        bucket = min(k, 5)
        if bucket >= 2:
            multikills[bucket] += 1

    # Sobrevivência: rounds em que o jogador NÃO morreu.
    my_deaths = deaths[deaths["user_steamid"].astype(str) == steamid]
    died_rounds = {
        round_number_of_tick(rounds_list, int(t)) for t in my_deaths["tick"]
    }
    died_rounds.discard(None)
    survival_pct = (len(rounds_list) - len(died_rounds)) / n

    return RoundRates(
        rounds=len(rounds_list),
        adr=adr,
        kpr=kpr,
        dpr=dpr,
        survival_pct=survival_pct,
        multikills=multikills,
    )
