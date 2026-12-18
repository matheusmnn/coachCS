from coachcs.report import build_report, render_text, report_dict
from coachcs.roster import roster


def test_report_dict_shape(demo):
    rep = build_report(demo, roster(demo)[0].steamid)
    d = report_dict(rep)
    assert d["player"]["name"] == rep.player.name
    assert d["map_name"] == rep.map_name
    assert isinstance(d["rating"], float)
    assert "granada" in d["deaths"]["by_bucket"]
    assert set(d["utility"]["thrown"]) == {"he", "flash", "smoke", "molotov"}


def test_build_and_render(demo):
    rep = build_report(demo, roster(demo)[0].steamid)
    txt = render_text(rep)
    assert rep.map_name
    assert str(rep.deaths.by_bucket["granada"]) in txt  # o texto expõe mortes por granada
    assert "HS" in txt
    assert "aproximado" in txt.lower()  # rating rotulado como aproximação
