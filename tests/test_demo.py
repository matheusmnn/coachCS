import pytest

from coachcs import DemoParseError, load_demo


def test_load_demo_exposes_header_and_deaths(demo):
    assert demo.header()["map_name"]
    deaths = demo.all_deaths()
    assert len(deaths) > 0
    assert {"attacker_steamid", "user_steamid", "weapon"} <= set(deaths.columns)


def test_load_demo_raises_on_garbage(tmp_path):
    bad = tmp_path / "bad.dem"
    bad.write_bytes(b"not a demo")
    with pytest.raises(DemoParseError):
        load_demo(str(bad))
