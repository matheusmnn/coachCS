from __future__ import annotations

import argparse
import sys

from .demo import load_demo
from .errors import DemoParseError, PlayerNotFound
from .report import build_report, render_text


def main(argv: list[str] | None = None) -> int:
    # Nomes de CS2 trazem caracteres fora do cp1252 (ex.: ★); evita crash no console Windows.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    parser = argparse.ArgumentParser(
        prog="coachcs", description="Relatório de métricas de uma demo de CS2."
    )
    parser.add_argument("demo", help="caminho para o arquivo .dem")
    parser.add_argument(
        "--player", required=True, help="steamid64 ou nome do jogador na demo"
    )
    args = parser.parse_args(argv)

    try:
        demo = load_demo(args.demo)
        report = build_report(demo, args.player)
    except (DemoParseError, PlayerNotFound) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1

    print(render_text(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
