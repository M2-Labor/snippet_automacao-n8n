"""Executa o validador do workflow n8n em um único comando.

Uso::

    python run.py
"""

from __future__ import annotations

import subprocess  # nosec B404 - bootstrap local roda o alvo
import sys
from pathlib import Path

TARGET_SCRIPT = Path(__file__).resolve().parent / "validador.py"


def main() -> int:
    """Executa ``validador.py`` com o interpretador atual.

    Returns:
        Código de saída da validação (0 = workflow válido).
    """
    return subprocess.call([sys.executable, str(TARGET_SCRIPT)])  # nosec B603 - args fixos


if __name__ == "__main__":
    sys.exit(main())
