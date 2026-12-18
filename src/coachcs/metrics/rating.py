from __future__ import annotations

from ..demo import Demo
from .kast import kast
from .rates import round_rates

# Reconstrução pública conhecida do HLTV Rating 2.0. NÃO é o Rating 3.0
# oficial (proprietário): aproximação rotulada. KAST em pontos percentuais.


def hltv_rating_approx(
    kast_pct: float, kpr: float, dpr: float, adr: float, apr: float
) -> float:
    impact = 2.13 * kpr + 0.42 * apr - 0.41
    return (
        0.0073 * kast_pct
        + 0.3591 * kpr
        - 0.5329 * dpr
        + 0.2372 * impact
        + 0.0032 * adr
        + 0.1587
    )


def player_rating(demo: Demo, who: str) -> float:
    rr = round_rates(demo, who)
    k = kast(demo, who)
    apr = k.assists / max(rr.rounds, 1)
    return hltv_rating_approx(
        kast_pct=k.kast_pct * 100.0,  # fração -> pontos percentuais
        kpr=rr.kpr,
        dpr=rr.dpr,
        adr=rr.adr,
        apr=apr,
    )
