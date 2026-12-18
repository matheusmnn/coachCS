import os

import pytest

from coachcs import load_demo

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "sample.dem")


@pytest.fixture
def demo():
    if not os.path.exists(FIXTURE):
        pytest.skip(
            "tests/fixtures/sample.dem ausente — coloque uma demo MM de CS2 "
            "para rodar os testes de integração"
        )
    return load_demo(FIXTURE)
