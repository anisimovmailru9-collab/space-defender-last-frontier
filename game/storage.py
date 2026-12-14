"""Сохранение и чтение результатов в формате JSON. Участник №2."""
import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from .mechanics import Game, Status
from .settings import DIFFICULTIES


def read_scores(path: Path) -> dict[str, int]:
    """Загрузить рекорды, заменяя пропуски и некорректные значения нулями."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    scores = {}
    for key in DIFFICULTIES:
        score = data.get(key, 0)
        scores[key] = score if type(score) is int and score >= 0 else 0
    return scores


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
            temp_path = Path(handle.name)
            json.dump(data, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        temp_path.replace(path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def write_scores(path: Path, scores: dict[str, int]) -> None:
    """Заменить файл рекордов после успешной записи во временный файл."""
    _write_json(path, scores)


def save_session(directory: Path, player: str, game: Game) -> Path:
    """Записать одну партию в отдельный файл и вернуть путь к нему."""
    path = directory / f"{uuid4().hex}.json"
    _write_json(path, {
        "player": player,
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "difficulty": game.difficulty.key,
        "outcome": "aborted" if game.status is Status.PLAYING else game.status.name.lower(),
        "score": game.score,
        "wave": game.wave_index + 1,
        "hull": game.hull,
        "defense": game.defense,
    })
    return path


def load_records(path: Path) -> dict[str, int]:
    """Загрузить рекорды для меню."""
    return read_scores(path)


def record_session(directory: Path, player: str, game: Game) -> None:
    """Сохранить партию в подкаталоге sessions."""
    save_session(directory / "sessions", player, game)
