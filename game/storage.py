"""Сохранение и чтение результатов в формате JSON. Участник №2."""
from . import mechanics
from .settings import DIFFICULTIES

read_scores = save_session = write_scores = None
if hasattr(mechanics, "Game"):
    try:
        from .results import read_scores, save_session, write_scores
    except ModuleNotFoundError as error:
        if error.name != f"{__package__}.results":
            raise


def load_records(path):
    records = dict.fromkeys(DIFFICULTIES, 0)
    if read_scores is not None:
        records.update(read_scores(path))
    return records


def record_session(directory, player, game):
    if save_session is not None:
        save_session(directory / "sessions", player, game)
