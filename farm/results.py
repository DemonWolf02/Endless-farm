"""Итоги игровых сессий"""

import json
from datetime import datetime
from pathlib import Path

from .products import Product


RESULTS_PATH = Path(__file__).resolve().parents[1] / "results" / "results.json"


def save_result(
    *,
    player: str,
    difficulty: str,
    duration_seconds: float,
    revenue: int,
    balance: int,
    sold_products: dict[Product, int],
    farm_state: dict[str, object],
    path: Path = RESULTS_PATH,
) -> None:
    """Добавить итог сессии в историю. Длительность - в секундах."""
    try:
        contents = path.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        contents = ""

    history = json.loads(contents) if contents else []
    if not isinstance(history, list):
        raise ValueError("История итогов должна быть списком")

    history.append({
        "player": player,
        "difficulty": difficulty,
        "finished_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "duration_seconds": duration_seconds,
        "revenue": revenue,
        "balance": balance,
        "sold_products": {product.value: amount for product, amount in sold_products.items()},
        "farm_state": farm_state,
    })

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(history, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
