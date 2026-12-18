from __future__ import annotations

import pandas as pd
from demoparser2 import DemoParser

from .errors import DemoParseError


class Demo:
    """Wrapper fino sobre o demoparser2. É a única parte que toca a API do parser."""

    def __init__(self, parser: DemoParser, header: dict):
        self._parser = parser
        self._header = header
        # Parsear a demo é caro; cada evento é parseado uma vez e reaproveitado.
        self._event_cache: dict[str, pd.DataFrame] = {}
        self._player_info: pd.DataFrame | None = None

    def header(self) -> dict:
        return self._header

    def events(self, name: str) -> pd.DataFrame:
        if name not in self._event_cache:
            try:
                self._event_cache[name] = self._parser.parse_event(name)
            except (KeyboardInterrupt, SystemExit):
                raise
            except BaseException as e:  # DemoParser.Exception e PanicException do Rust
                raise DemoParseError(f"falha ao ler o evento '{name}': {e}") from e
        return self._event_cache[name]

    def all_deaths(self) -> pd.DataFrame:
        return self.events("player_death")

    def player_info(self) -> pd.DataFrame:
        if self._player_info is None:
            try:
                self._player_info = self._parser.parse_player_info()
            except (KeyboardInterrupt, SystemExit):
                raise
            except BaseException as e:
                raise DemoParseError(f"falha ao ler player_info: {e}") from e
        return self._player_info


def load_demo(path: str) -> Demo:
    parser = DemoParser(path)
    # parse_header cedo para detectar arquivo inválido já no load.
    try:
        header = parser.parse_header()
    except (KeyboardInterrupt, SystemExit):
        raise
    except BaseException as e:  # DemoParser.Exception e PanicException do Rust
        raise DemoParseError(f"não consegui ler a demo '{path}': {e}") from e
    return Demo(parser, header)
