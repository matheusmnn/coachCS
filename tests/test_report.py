from coachcs.report import build_report, render_text
from coachcs.roster import roster


def test_build_and_render(demo):
    rep = build_report(demo, roster(demo)[0].steamid)
    txt = render_text(rep)
    assert rep.map_name
    assert str(rep.deaths.by_bucket["granada"]) in txt  # o texto expõe mortes por granada
    assert "HS" in txt
    assert "aproximado" in txt.lower()  # rating rotulado como aproximação
