from __future__ import annotations

from dataclasses import dataclass

from .demo import Demo


@dataclass
class Round:
    number: int
    start_tick: int
    end_tick: int
    winner: str  # "T" ou "CT"


def live_rounds(demo: Demo) -> list[Round]:
    """Rounds vivos a partir de `round_end`. Dedupe por tick e renumera
    sequencialmente por ordem de tick (robusto a warmup/overtime/duplicatas)."""
    re = demo.events("round_end")
    re = re.dropna(subset=["tick"]).drop_duplicates(subset=["tick"]).sort_values("tick")
    rounds: list[Round] = []
    prev_end = 0
    for i, (_, row) in enumerate(re.iterrows(), start=1):
        end = int(row["tick"])
        rounds.append(
            Round(number=i, start_tick=prev_end, end_tick=end, winner=str(row["winner"]))
        )
        prev_end = end
    return rounds


def round_number_of_tick(rounds: list[Round], tick: int) -> int | None:
    """Número do round a que um tick pertence (start_tick < tick <= end_tick)."""
    for r in rounds:
        if r.start_tick < tick <= r.end_tick:
            return r.number
    return None
