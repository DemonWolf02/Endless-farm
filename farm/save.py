"""Сохранение и восстановление игровой сессии."""

import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from farm.game import ANIMAL_TYPES, FACTORY_TYPES, FarmGame
from farm.pasture import FieldProduct, GrassPatch
from farm.products import Product


SAVE_DIRECTORY = Path(__file__).resolve().parents[1] / "results" / "saves"


def save_path(player: str, difficulty: str) -> Path:
    """Вернуть отдельный путь для игрока и сложности."""
    identifier = hashlib.sha256(f"{difficulty}\0{player}".encode()).hexdigest()[:20]
    return SAVE_DIRECTORY / f"{identifier}.json"


def _encode_stock(stock: dict[Product, int]) -> dict[str, int]:
    return {product.value: amount for product, amount in stock.items()}


def _decode_stock(stock: dict[str, int]) -> dict[Product, int]:
    return {Product(product): amount for product, amount in stock.items()}


def save_game(game: FarmGame, path: Path) -> None:
    """Записать состояние атомарно после завершения сессии."""
    well = game.pasture.well
    data = {
        "version": 1,
        "player": game.player,
        "difficulty": game.difficulty,
        "economy": [game.economy.balance, game.economy.revenue],
        "well": [well.level, well.water],
        "warehouse": [game.warehouse.capacity, game.warehouse.level, _encode_stock(game.warehouse.stock)],
        "truck": [
            _encode_stock(game.truck._cargo), game.truck._remaining,
            game.truck._legacy_bonus, game.truck.level, game.truck._animals,
        ],
        "grass": [[patch.position, patch.remaining] for patch in game.pasture.grass if patch.is_alive],
        "products": [
            [item.product.value, item.position, item.remaining]
            for item in game.pasture.products if item.is_alive
        ],
        "animals": [
            [
                animal.kind, animal.position, animal.satiety, animal.production_timer,
                animal._hungry_time,
            ]
            for animal in game.animals
        ],
        "factories": {
            kind: {
                "level": factory.level,
                "busy": factory.is_busy,
                "remaining": factory.remaining_time,
                "total": factory._total,
                "batch_size": factory.batch_size,
                "ready": factory.has_ready_batch,
                "produced": factory.produced,
            }
            for kind, factory in game.factories.items()
        },
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = NamedTemporaryFile(
        dir=path.parent, suffix=".tmp", mode="w", encoding="utf-8", delete=False,
    )
    temporary = Path(stream.name)
    try:
        with stream:
            json.dump(data, stream, ensure_ascii=False, indent=2)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def load_game(player: str, difficulty: str, path: Path) -> FarmGame:
    """Восстановить сессию. При первом запуске создать новую ферму."""
    game = FarmGame(player, difficulty)
    if not path.exists():
        return game

    data = json.loads(path.read_text(encoding="utf-8"))
    if (data["version"], data["player"], data["difficulty"]) != (1, player, difficulty):
        raise ValueError(f"Сохранение не соответствует игроку, сложности или версии: {path}")

    game.economy._balance, game.economy._revenue = data["economy"]
    game.pasture.well._level, game.pasture.well._water = data["well"]
    _, warehouse_level, stock = data["warehouse"]
    if warehouse_level:
        game.warehouse.upgrade()
    game.warehouse._stock.update(_decode_stock(stock))
    # Старые сохранения могут содержать доплату за уже отправленный заказ.
    truck_state = data["truck"]
    cargo, game.truck._remaining, game.truck._legacy_bonus = truck_state[:3]
    if len(truck_state) >= 4:
        game.truck._level = truck_state[3]
    if len(truck_state) >= 5:
        game.truck._animals = truck_state[4]
    game.truck._cargo = _decode_stock(cargo)
    game.pasture.grass = [
        GrassPatch(tuple(position), remaining) for position, remaining in data["grass"]
    ]
    game.pasture.products = [
        FieldProduct(Product(product), tuple(position), remaining)
        for product, position, remaining in data["products"]
    ]
    for kind, position, satiety, timer, *hunger in data["animals"]:
        animal = ANIMAL_TYPES[kind](tuple(position))
        animal._satiety = satiety
        animal._production_timer = timer
        if hunger:
            animal._hungry_time = hunger[0]
        game.animals.append(animal)

    for kind, state in data["factories"].items():
        factory = FACTORY_TYPES[kind](game.warehouse)
        factory._level = state["level"]
        factory._busy = state["busy"]
        factory._remaining = state["remaining"]
        factory._total = state["total"]
        factory._batch_size = state["batch_size"]
        factory._produced = state["produced"]
        if state["ready"]:
            factory._ready = (factory.recipe.result, factory.recipe.result_amount * factory.batch_size)
        game.factories[kind] = factory

    return game
