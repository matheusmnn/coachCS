from __future__ import annotations

import pandas as pd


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
