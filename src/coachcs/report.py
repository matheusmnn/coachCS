from __future__ import annotations

from dataclasses import dataclass

from .demo import Demo
from .metrics.accuracy import Accuracy, accuracy
from .metrics.deaths import DeathsByCause, deaths_by_cause
from .metrics.kast import Kast, kast
from .metrics.rates import RoundRates, round_rates
from .metrics.rating import player_rating
from .metrics.utility import UtilityUsage, utility_usage
from .roster import Player, resolve_player


@dataclass
class PlayerReport:
    player: Player
    map_name: str
    deaths: DeathsByCause
    accuracy: Accuracy
    utility: UtilityUsage
    rates: RoundRates
    kast: Kast
    rating: float


def build_report(demo: Demo, who: str) -> PlayerReport:
    player = resolve_player(demo, who)
    return PlayerReport(
        player=player,
        map_name=str(demo.header().get("map_name", "")),
        deaths=deaths_by_cause(demo, player.steamid),
        accuracy=accuracy(demo, player.steamid),
        utility=utility_usage(demo, player.steamid),
        rates=round_rates(demo, player.steamid),
        kast=kast(demo, player.steamid),
        rating=player_rating(demo, player.steamid),
    )


def report_dict(report: PlayerReport) -> dict:
    a, u, r, d, k = (
        report.accuracy,
        report.utility,
        report.rates,
        report.deaths,
        report.kast,
    )
    return {
        "player": {"name": report.player.name, "steamid": report.player.steamid},
        "map_name": report.map_name,
        "rating": float(report.rating),
        "rating_label": "Rating 2.0 aproximado (não é o 3.0 oficial da HLTV)",
        "accuracy": {
            "kills": a.kills,
            "deaths": a.deaths,
            "kd": a.kd,
            "headshots": a.headshots,
            "hs_pct": a.hs_pct,
        },
        "rates": {
            "rounds": r.rounds,
            "adr": r.adr,
            "kpr": r.kpr,
            "dpr": r.dpr,
            "survival_pct": r.survival_pct,
            "multikills": {str(k_): v for k_, v in r.multikills.items()},
        },
        "kast": {"kast_pct": k.kast_pct, "assists": k.assists},
        "deaths": {
            "total": d.total,
            "by_bucket": dict(d.by_bucket),
            "grenade_round_numbers": list(d.grenade_round_numbers),
        },
        "utility": {
            "thrown": dict(u.thrown),
            "thrown_total": u.thrown_total,
            "per_round": u.per_round,
            "he_damage": u.he_damage,
        },
    }


def render_text(report: PlayerReport) -> str:
    a = report.accuracy
    u = report.utility
    r = report.rates
    d = report.deaths
    hs = "-" if a.hs_pct is None else f"{a.hs_pct * 100:.1f}%"
    mk = ", ".join(f"{k}k: {v}" for k, v in sorted(r.multikills.items()) if v)

    lines = [
        f"Relatório — {report.player.name}  ({report.map_name}, {r.rounds} rounds)",
        "=" * 56,
        f"Rating 2.0 (aproximado, não é o 3.0 oficial da HLTV): {report.rating:.2f}",
        "",
        "Fragging",
        f"  K-D: {a.kills}-{a.deaths}  (K/D {a.kd:.2f})",
        f"  HS%: {hs}   ({a.headshots} de {a.kills} kills)",
        f"  ADR: {r.adr:.1f}   KAST: {report.kast.kast_pct * 100:.1f}%",
        f"  KPR: {r.kpr:.2f}   DPR: {r.dpr:.2f}   Sobrevivência: {r.survival_pct * 100:.1f}%",
        f"  Multi-kills: {mk or 'nenhum'}",
        "",
        "Mortes por causa",
    ]
    for bucket, count in d.by_bucket.items():
        lines.append(f"  {bucket}: {count}")
    if d.grenade_round_numbers:
        lines.append(
            f"  → morreu de granada nos rounds: "
            f"{', '.join(map(str, d.grenade_round_numbers))}"
        )
    lines += [
        "",
        "Utility",
        f"  Jogadas: he {u.thrown['he']}, flash {u.thrown['flash']}, "
        f"smoke {u.thrown['smoke']}, molotov {u.thrown['molotov']} "
        f"({u.per_round:.2f}/round)",
        f"  Dano de HE: {u.he_damage}",
    ]
    return "\n".join(lines)
