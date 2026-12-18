from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from ..demo import Demo
from ..roster import resolve_player
from ..rounds import live_rounds, round_number_of_tick

# CS2 MM é 64 tick; o header não expõe tickrate.
# shortcut: tickrate fixo 64; upgrade: derivar do stream se surgir demo não-64.
TICKRATE = 64


def was_traded(
    death_tick: int,
    attacker_steamid: str,
    deaths_df: pd.DataFrame,
    tickrate: float,
    window_s: float = 5.0,
) -> bool:
    """O jogador foi trocado: quem o matou (attacker_steamid) morreu dentro
    da janela de `window_s` segundos após a morte dele."""
    window_ticks = window_s * tickrate
    killer_deaths = deaths_df[
        (deaths_df["user_steamid"] == attacker_steamid)
        & (deaths_df["tick"] > death_tick)
        & (deaths_df["tick"] <= death_tick + window_ticks)
    ]
    return len(killer_deaths) > 0


@dataclass
class Kast:
    rounds: int
    kast_rounds: int
    kast_pct: float  # fração 0..1
    assists: int


def kast(demo: Demo, who: str) -> Kast:
    steamid = resolve_player(demo, who).steamid
    rounds_list = live_rounds(demo)
    deaths = demo.all_deaths()

    def rounds_of(df) -> set[int]:
        out = {round_number_of_tick(rounds_list, int(t)) for t in df["tick"]}
        out.discard(None)
        return out

    kill_rounds = rounds_of(deaths[deaths["attacker_steamid"].astype(str) == steamid])
    assist_df = deaths[deaths["assister_steamid"].astype(str) == steamid]
    assist_rounds = rounds_of(assist_df)
    my_deaths = deaths[deaths["user_steamid"].astype(str) == steamid]
    died_rounds = rounds_of(my_deaths)

    kast_rounds = 0
    for r in rounds_list:
        survived = r.number not in died_rounds
        traded = False
        if not survived:
            in_round = my_deaths[
                my_deaths["tick"].map(
                    lambda t: round_number_of_tick(rounds_list, int(t)) == r.number
                )
            ]
            for _, d in in_round.iterrows():
                if was_traded(int(d["tick"]), str(d["attacker_steamid"]), deaths, TICKRATE):
                    traded = True
                    break
        if (r.number in kill_rounds) or (r.number in assist_rounds) or survived or traded:
            kast_rounds += 1

    n = max(len(rounds_list), 1)
    return Kast(
        rounds=len(rounds_list),
        kast_rounds=kast_rounds,
        kast_pct=kast_rounds / n,
        assists=int(len(assist_df)),
    )
