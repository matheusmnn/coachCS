from __future__ import annotations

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
