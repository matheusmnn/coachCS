class DemoParseError(Exception):
    """A demo não pôde ser lida/parseada."""


class PlayerNotFound(Exception):
    """Nenhum jogador na demo bate com o steamid/nome informado."""
