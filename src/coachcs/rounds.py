from __future__ import annotations

import bisect
from dataclasses import dataclass

from .demo import Demo


@dataclass
class Round:
    number: int
    start_tick: int
    end_tick: int
    winner: str  # "T" ou "CT"


def live_rounds(demo: Demo) -> list[Round]:
    """Rounds vivos: janela [freeze_end, round_end]. O início vem do
    `round_freeze_end` imediatamente anterior a cada `round_end`, então
    warmup e freeze-time ficam fora (viram round None). Renumera por ordem."""
    re = demo.events("round_end")
    re = re.dropna(subset=["tick"]).drop_duplicates(subset=["tick"]).sort_values("tick")
    fz = demo.events("round_freeze_end")
    freeze_ticks = sorted(int(t) for t in fz["tick"].dropna())

    rounds: list[Round] = []
    for i, (_, row) in enumerate(re.iterrows(), start=1):
        end = int(row["tick"])
        idx = bisect.bisect_left(freeze_ticks, end) - 1
        start = freeze_ticks[idx] if idx >= 0 else 0
        rounds.append(
            Round(number=i, start_tick=start, end_tick=end, winner=str(row["winner"]))
        )
    return rounds


def round_number_of_tick(rounds: list[Round], tick: int) -> int | None:
    """Número do round a que um tick pertence (start_tick < tick <= end_tick)."""
    for r in rounds:
        if r.start_tick < tick <= r.end_tick:
            return r.number
    return None
