from coachcs.rounds import live_rounds


def test_live_rounds_are_sequential_and_bounded(demo):
    rs = live_rounds(demo)
    assert len(rs) >= 1
    assert [r.number for r in rs] == list(range(1, len(rs) + 1))  # sem warmup, contínuo
    assert all(r.start_tick < r.end_tick for r in rs)
    assert all(r.winner in ("T", "CT") for r in rs)
    # o round começa no fim do freeze (não no tick 0) — exclui warmup/freeze
    assert rs[0].start_tick > 0
